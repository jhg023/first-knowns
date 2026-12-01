# balanced_gpu.py -- THE GPU ENGINE for the balanced-power entries (the
# engine that hunts).
#
# A line is (family, n, k): the roots whose e-th powers have N = k*n digits,
# scanned upward; a term is a power whose digits are k distinct digits each
# used n times (balanced_reference, "THE LINES").  A052099 (squares, k = n)
# is one configuration of this engine; the same-frequency entries (cubes,
# fourth and fifth powers, every k) are the others.
#
# THE MATHEMATICS IT USES (README, "The mathematics of the engine"):
#
#   1. Every power in a CENSUS BLOCK of roots shares the decimal prefix of the
#      block's first and last powers.  The prefix decides which digit sets
#      the block's powers can have (k digits, holding every prefix digit, none
#      used more than n times there, n*sum(S) an e-th power residue mod 9).
#      A052099 judges each root by the union of those sets (mode "union");
#      the same-frequency entries judge each (root, S) PAIR (mode "set"),
#      and their blocks are smaller than a cell (sub-blocks, below), because
#      an e-th power's root has only ~N/e digits and a big block's prefix is
#      too short to pin the set.
#   2. The lowest j digits of r^e depend only on r mod 10^j.  The roots are
#      r = G*10^K + l, and l runs over a WHEEL: the residues mod 10^K whose
#      power's lowest K digits all lie in the allowed set A, grown digit by
#      digit on the device: digit j of (x + d*10^j)^e is (floor(x^e / 10^j)
#      + e*x^(e-1)*d) mod 10.
#   3. Digits K .. 2K-1 of r^e are those of (e*G*l^(e-1) + floor(l^e/10^K))
#      mod 10^K: one multiply-add of the cell's G mod 10^K per root.
#   4. A root's class mod 9 is G + l (10^K = 1 mod 9), and the set S fixes
#      the classes R_S its e-th power can take (n*sum(S) mod 9): one class at
#      e = 5, two or three at e = 2, 4, three at e = 3.
#   5. THE PLANNER (on the device).  For each census block of a chunk of
#      cells, the exact powers of its first and last roots (base-10^9 limbs)
#      give its prefix; every (block, configuration, class) it admits becomes
#      a KEY -- the cell -- counted and scattered into lists by (config,
#      sub-block j = l div 10^u, class lambda = l mod mu).  The wheel of each
#      configuration is laid out by the same (j, lambda) groups, a warp per
#      group, and every warp walks its group's list of cells.  (Round 18: a
#      cell's own prefix is tested first and only the cells that pass are
#      listed for the per-block pass; a chunk is sized by its keys.)
#   6. The survivors of 2K digits are buffered per warp; each full buffer of
#      32 has r^e mod 10^27 computed (three limbs; at K = 9 from the
#      binomial expansion of (G 10^9 + l)^e, round 18) and its digits 2K ..
#      the census floor tested (the cheap pass); what passes goes to a queue, and
#      stage 3 recomputes the root's block prefix, raises the root to the
#      e-th power in full, reads its CLEAN DEPTH from the units digit, and
#      for a fully clean tail its digit counts and DISTANCE.  Distance 0 is a
#      term.
#
# The census it reports (the same dict as balanced_search.census): per
# clean depth from the floor up, the count of pairs and the xor of (offset +
# mask(S) * XOR_MIX) mod 2^64; the fully clean count; the distances; and the
# fully clean powers at distance <= 1, listed.  Each root is judged by the
# census block holding it, so a census does not depend on how a sweep was
# cut up (P6), nor on the wheel depth (P7).
#
# Independence (CLAUDE.md rule 3): this file never imports the CPU engine
# or calls the oracle for a count; its prefixes, sets, wheels and digit
# tests are its own.  What it reads from balanced_reference.py is the census
# DEFINITION (spec, XOR_MIX).  The CPU engine and the oracle meet it only in
# gates.

import itertools
import math
import os
import pathlib
import sys
import time
from collections import OrderedDict

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))

from balanced_reference import spec, FAMILIES, XOR_MIX   # noqa: E402

try:
    import cupy as cp
    _CUPY_ERR = None
except Exception as _e:                                      # pragma: no cover
    cp = None
    _CUPY_ERR = _e

import numpy as np                                           # noqa: E402

MASK64 = (1 << 64) - 1
ENGINE_VERSION = "v4"
K_MAX = 9                 # the wheel depth cap (a residue fits 30 bits)
# mode "set": K = 9 (round 18; round 14 had declined it on memory, pricing
# every set's wheel resident at once -- the LRU holds the sets a stretch of
# line uses, and the kept tables are allocated outside CuPy's pool), and K at
# most SUB_DIGITS above the census block's digits (10^4 sub-blocks a cell)
K_MAX_SET = 9
SUB_DIGITS = 4
K9_THRASH = 0.10          # the K = 9 back-off (Engine.sweep): its trigger,
K9_BACKOFF = 4            # ... the sweeps a line then runs at K = 8,
K9_BACKOFF_MAX = 256      # ... doubling to this while retries keep failing
K9_MIN_S = 0.25           # ... and the evicting builds a probe must reach
TABLE_BUDGET = 6 << 30    # bytes of laid-out wheels kept on the device
TABLE_MAX = 1 << 27       # entries one wheel may hold (512 MiB of u32)
QCAP = 1 << 28            # stage-3 queue entries (2 GiB of u64)
NPART = 256               # ... in this many partitions, one counter each
Q_GUARD = 0.60            # a launch's EXPECTED queue may fill this much
KEYCAP = 1 << 28          # planner keys a chunk may hold (1 GiB of u32)
# THE PLANNER'S CHUNK (round 18).  A line's first chunk is CHUNK_CELLS cells;
# after every whole chunk the size doubles while its keys are under half of
# KEY_TARGET and halves while they are over twice it, up to CHUNK_MAX cells,
# per (line, wheel depth) -- so a line that is almost all infeasible (the
# cubes' 70-digit line: 0.05-0.5% of cells pass the cell prefilter) runs
# chunks of millions of cells, and a dense one (the 98-digit lines) stays
# near its key budget.  A chunk that overflows the key buffer, or whose
# feasible sub-blocks exceed CODES_MAX, is halved and redone.
CHUNK_CELLS = 1 << 16
CHUNK_MAX = 1 << 22
KEY_TARGET = 1 << 27
CODES_MAX = 1 << 28       # feasible sub-blocks a chunk classifies (u16 each)
EMIT_CAP = 1 << 16
EMIT_MAX = 1
DIST_TOP = 63
NHIST = 128
# THE ENGINE'S CEILING: the longest line it sweeps.  A pair's clean depth is
# at most its tail, at most N, and indexes stage 3's 128-entry histograms;
# every other quantity is sized from the line (limbs NR and NP per module;
# a multiply's column holds at most 8 products at 127 digits, against the
# 13 its comment allows).  127 digits is roots of
# 26 (fifth powers) to 64 (squares) digits: far past any campaign (README,
# "The ceiling").  sweep() refuses a longer line rather than overrun.
MAX_DIGITS = NHIST - 1
DEAD = 0xFFFFFFFF
BLOCK = 256


def available():
    if cp is None:
        return False
    try:
        return cp.cuda.runtime.getDeviceCount() > 0
    except Exception:
        return False


# --------------------------------------------------------------- lines
def _iroot(v, e):
    """floor(v^(1/e)): a float guess refined by integer steps (the engine's
    own; the oracle uses Newton, the CPU engine bisection)."""
    if v < 2:
        return v
    # a float guess pushed above the root, then Newton from above
    x = int(math.exp(math.log(v) / e) * (1 + 1e-9)) + 2
    while x ** e > v:
        x = ((e - 1) * x + v // x ** (e - 1)) // e
    while (x + 1) ** e <= v:
        x += 1
    return x


def first_root(L):
    return _iroot(10 ** (L.N - 1) - 1, L.e) + 1


def last_root(L):
    return _iroot(10 ** L.N - 1, L.e)


def start_str(L):
    if L.k == 1:
        return "1" * L.n
    return ("1" + "0" * L.n + "1" * (L.n - 1)
            + "".join(str(d) * L.n for d in range(2, L.k)))


def ref_root(L):
    """The line's start root: the origin of every offset in a census."""
    return _iroot(int(start_str(L)) - 1, L.e) + 1


def block_bounds(L, r):
    U = 10 ** L.u
    b = r // U
    return max(b * U, first_root(L)), min((b + 1) * U, last_root(L) + 1)


def region_T(L, lo, hi):
    """The tail length of the roots [lo, hi), from the decimal strings of the
    first and last powers (the host's check of the device planner)."""
    a = "%d" % (lo ** L.e)
    b = "%d" % ((hi - 1) ** L.e)
    return L.N - len(os.path.commonprefix([a, b]))


def region_counts(L, lo, hi):
    a = "%d" % (lo ** L.e)
    b = "%d" % ((hi - 1) ** L.e)
    P = os.path.commonprefix([a, b])
    return L.N - len(P), [P.count(c) for c in "0123456789"]


# ----------------------------------------------------- set / class tables
def _classes(e, c):
    return [x for x in range(9) if pow(x, e, 9) == c]


def _mu(R):
    """The class modulus of a class set R (a 9-bit mask): 1 for every class,
    3 for a union of classes mod 3, else 9."""
    if R == 0x1FF:
        return 1
    for c in range(9):
        if R >> c & 1:
            for t in (0, 3, 6):
                if not R >> ((c + t) % 9) & 1:
                    return 9
    return 3


def _bench_mask(R):
    """The benchmark classes: the |R| least classes outside R."""
    n = bin(R).count("1")
    out = [c for c in range(9) if not R >> c & 1][:n]
    return sum(1 << c for c in out)


class LineTables:
    """Per line: the planner's set tables (mode "set": for every present-digit
    mask, the k-sets that contain it and whose n*sum(S) is an e-th power
    residue mod 9; their class masks, benchmark masks and class moduli) or
    union tables (mode "union": per present mask, the union of the n-sets'
    digits and of their classes mod 3)."""

    def __init__(self, L):
        self.L = L
        e, n, k = L.e, L.n, L.k
        res = {pow(x, e, 9) for x in range(9)}
        if L.mode == "set":
            self.sets = []
            for S in itertools.combinations(range(10), k):
                c = (n * sum(S)) % 9
                if c not in res:
                    continue
                R = sum(1 << x for x in _classes(e, c))
                self.sets.append((sum(1 << d for d in S), R))
            off, lst, rr, rb = [0], [], [], []
            for P in range(1024):
                for i, (m, R) in enumerate(self.sets):
                    if m & P == P:
                        lst.append(i)
                        rr.append(R)
                        rb.append(_bench_mask(R))
                off.append(len(lst))
            self.csr_off = np.array(off, dtype=np.uint32)
            self.csr_s = np.array(lst or [0], dtype=np.uint16)
            self.csr_r = np.array(rr or [0], dtype=np.uint16)
            self.csr_rb = np.array(rb or [0], dtype=np.uint16)
        else:
            U = np.zeros(1024, dtype=np.uint16)
            R3 = np.zeros(1024, dtype=np.uint8)
            for P in range(1024):
                need = [d for d in range(10) if P >> d & 1]
                free = [d for d in range(10) if not P >> d & 1]
                kk = n - len(need)
                if kk < 0:
                    continue
                for ch in itertools.combinations(free, kk):
                    S = need + list(ch)
                    c = (n * sum(S)) % 9
                    if c not in res:
                        continue
                    U[P] |= sum(1 << d for d in S)
                    for x in _classes(e, c):
                        R3[P] |= 1 << (x % 3)
            self.uU = U
            self.uR3 = R3
            self.uR3b = np.where(R3 == 1, 2, R3).astype(np.uint8)

    def layout(self, bench, nsub):
        """(mu per set, base bin per set, total bins) for mode "set"; mu is 9
        for every set in a benchmark (its classes are not mod-3 unions)."""
        mus = [9 if bench else _mu(R) for _m, R in self.sets]
        base, b = [], 0
        for m in mus:
            base.append(b)
            b += nsub * m
        return mus, base, b


# ---------------------------------------------------------------- tables
_T45 = {}


def _t45_table(amask):
    """Clean bitmaps of every 4-digit chunk (313 words) and every 5-digit
    chunk (3125 words), leading zeros counted: clean = every digit in A."""
    t = _T45.get(amask)
    if t is not None:
        return t
    bad = np.array([not (amask >> d) & 1 for d in range(10)], dtype=bool)

    def bits(k):
        v = np.arange(10 ** k)
        ok = np.ones(10 ** k, dtype=bool)
        for _ in range(k):
            ok &= ~bad[v % 10]
            v //= 10
        words = np.zeros(-(-10 ** k // 32), dtype=np.uint64)
        idx = np.nonzero(ok)[0]
        np.bitwise_or.at(words, idx >> 5,
                         (np.uint64(1) << (idx & 31).astype(np.uint64)))
        return words.astype(np.uint32)
    t = np.concatenate([bits(4), bits(5)])
    assert t.size == 313 + 3125
    _T45[amask] = t
    return t


def _low_digit(amask):
    for d in range(10):
        if amask >> d & 1:
            return d
    raise ValueError("empty allowed set")


# ----------------------------------------------------------- the kernels
_SRC = r"""
typedef unsigned long long u64;
typedef unsigned int u32;
typedef unsigned short u16;
typedef unsigned char u8;
#define E      %(E)d
#define KD     %(K)d
#define P10K   %(P10K)uu
#define NR     %(NR)d
#define NP     %(NP)d
#define CHD    %(CHD)d
#define BLOCK  %(BLOCK)d
#define NPART  %(NPART)d
#define EMIT_MAX %(EMIT_MAX)d
#define DIST_TOP %(DIST_TOP)d
#define LMASK  0x3FFFFFFFull
#define KTMASK 0xFFFFFFFull           /* a key index: 28 bits (KEYCAP) */
#define QMASK  0x3FFFFFFFFFFFFFFull   /* key index << 30 | residue: 58 bits */
#define DEAD   0xFFFFFFFFu
#define B9     1000000000ull
#define R2 ((2 * NR < NP) ? 2 * NR : NP)
#define R4 ((4 * NR < NP) ? 4 * NR : NP)

__device__ __constant__ u32 P10[10] = {1u, 10u, 100u, 1000u, 10000u, 100000u,
    1000000u, 10000000u, 100000000u, 1000000000u};

// c = a * b in base 10^9, NC limbs (the value must fit: every power here is
// below 10^N); a column holds at most min(NA, NB) <= 13 products < 10^18
template <int NA, int NB, int NC>
__device__ __forceinline__ void lmul(const u32* a, const u32* b, u32* c)
{
    u64 carry = 0;
#pragma unroll
    for (int k = 0; k < NC; k++) {
        u64 s = carry;
#pragma unroll
        for (int i = 0; i < NA; i++) {
            int j = k - i;
            if (j >= 0 && j < NB) s += (u64)a[i] * b[j];
        }
        c[k] = (u32)(s %% B9);
        carry = s / B9;
    }
}

__device__ __forceinline__ void powE(const u32* r, u32* p)
{
#if E == 2
    lmul<NR, NR, NP>(r, r, p);
#elif E == 3
    u32 t[R2];
    lmul<NR, NR, R2>(r, r, t);
    lmul<R2, NR, NP>(t, r, p);
#elif E == 4
    u32 t[R2];
    lmul<NR, NR, R2>(r, r, t);
    lmul<R2, R2, NP>(t, t, p);
#else
    u32 t[R2], t2[R4];
    lmul<NR, NR, R2>(r, r, t);
    lmul<R2, R2, R4>(t, t, t2);
    lmul<R4, NR, NP>(t2, r, p);
#endif
}

// r = base + off, NR limbs (off < 1.8e19)
__device__ __forceinline__ void root_of(const u32* cb, u64 off, u32* r)
{
    u64 o0 = off %% B9, q = off / B9, o1 = q %% B9, o2 = q / B9;
    u64 c = 0;
#pragma unroll
    for (int t = 0; t < NR; t++) {
        u64 v = (u64)cb[t] + c + (t == 0 ? o0 : (t == 1 ? o1 : (t == 2 ? o2 : 0ull)));
        r[t] = (u32)(v %% B9);
        c = v / B9;
    }
}

__device__ __forceinline__ int lcmp(const u32* a, const u32* b)
{
#pragma unroll
    for (int t = NR - 1; t >= 0; t--) {
        if (a[t] != b[t]) return a[t] < b[t] ? -1 : 1;
    }
    return 0;
}

// the common prefix of two N-digit numbers: its length and digit counts
__device__ void prefix_counts(const u32* X, const u32* Y, int nn, int topd,
                              int* Pc, int* Tout)
{
    for (int d = 0; d < 10; d++) Pc[d] = 0;
    int p = 0;
    for (int i = NP - 1; i >= 0; i--) {
        int nd = (i == NP - 1) ? topd : 9;
        u32 x = X[i], y = Y[i];
        if (x == y) {
            for (int t = 0; t < nd; t++) { Pc[x %% 10u]++; x /= 10u; }
            p += nd;
            continue;
        }
        u32 dv = P10[nd - 1];
        for (int t = 0; t < nd; t++) {
            u32 dx = (x / dv) %% 10u, dy = (y / dv) %% 10u;
            if (dx != dy) break;
            Pc[dx]++;
            p++;
            dv /= 10u;
        }
        break;
    }
    *Tout = nn - p;
}

// the census block of the root (cell rel, residue l): its first root, its
// roots clipped to the line's N-digit roots, and its prefix
__device__ void block_prefix(const u32* cb, u64 rel, u32 l, int subk, u64 upow,
                             u64 cpb, const u32* dlo, const u32* dhi1,
                             int nn, int topd, int* Pc, int* T)
{
    u64 ob = subk ? rel * P10K + (u64)(l / (u32)upow) * upow
                  : (rel - rel %% cpb) * P10K;
    u64 U = subk ? upow : cpb * P10K;
    u32 b[NR], e[NR];
    root_of(cb, ob, b);
    root_of(cb, ob + U - 1ull, e);
    if (lcmp(b, dlo) < 0) {
#pragma unroll
        for (int t = 0; t < NR; t++) b[t] = dlo[t];
    }
    if (lcmp(e, dhi1) > 0) {
#pragma unroll
        for (int t = 0; t < NR; t++) e[t] = dhi1[t];
    }
    u32 X[NP], Y[NP];
    powE(b, X);
    powE(e, Y);
    prefix_counts(X, Y, nn, topd, Pc, T);
}

// a whole CELL's prefix (round 16): a sub-block's prefix extends its cell's,
// so a cell whose prefix no k-set allows holds only infeasible sub-blocks.
// Round 18: the cells that pass (and touch the window) are LISTED, and the
// classifier runs over their sub-blocks only -- on the cubes' 70-digit line
// 0.05 to 0.5 percent of cells pass, and a thread per sub-block of every cell cost
// two thirds of the sweep in threads that only read a rejection.  The
// list's order is the atomics' (a key's position never reaches the census).
extern "C" __global__ void cellok(u64 ncell, const u32* __restrict__ cb,
    const u32* __restrict__ dlo, const u32* __restrict__ dhi1, int nn,
    int topd, int ndig, int kset, const u32* __restrict__ csr_off,
    u64 wf_rel, u64 wl_rel, u32* __restrict__ clist, u32* __restrict__ nlist)
{
    u64 rel = (u64)blockIdx.x * blockDim.x + threadIdx.x;
    if (rel >= ncell || rel < wf_rel || rel > wl_rel) return;
    int Pc[10], T;
    block_prefix(cb, rel, 0u, 1, P10K, 1ull, dlo, dhi1, nn, topd, Pc, &T);
    u32 P = 0;
    int mx = 0;
    for (int d = 0; d < 10; d++)
        if (Pc[d]) { P |= 1u << d; if (Pc[d] > mx) mx = Pc[d]; }
    if (mx <= ndig && __popc(P) <= kset && csr_off[P + 1] > csr_off[P])
        clist[atomicAdd(nlist, 1u)] = (u32)rel;
}

extern "C" __global__ void classify(
    u64 nthr, u32 nsub, int subk, u64 upow, u64 cpb,
    const u32* __restrict__ cb, const u32* __restrict__ dlo,
    const u32* __restrict__ dhi1, int nn, int topd, int ndig, int kset,
    int setmode, int bench, u32 c0m9,
    u64 wf_rel, u32 wf_l, u64 wl_rel, u32 wl_l,
    const u32* __restrict__ csr_off, const u16* __restrict__ csr_s,
    const u16* __restrict__ csr_r, const u16* __restrict__ csr_rb,
    const u32* __restrict__ sbase, const u32* __restrict__ smu,
    const u16* __restrict__ uU, const u8* __restrict__ uR3,
    const u8* __restrict__ uR3b,
    int pass, u32* __restrict__ bins, u32* __restrict__ cursor,
    u32* __restrict__ keys, u64 keycap, u32* __restrict__ stats,
    int* __restrict__ dbg, const u32* __restrict__ clist,
    u16* __restrict__ codes)
{
    u64 t = (u64)blockIdx.x * blockDim.x + threadIdx.x;
    if (t >= nthr) return;
    u64 rel = t / nsub;
    u32 j = (u32)(t %% nsub);
    // round 18: with a cell list, thread t is sub-block j of the listed
    // cell t div nsub (codes[] is indexed by t in both passes)
    if (clist) rel = clist[rel];
    if (rel < wf_rel || rel > wl_rel) return;
    u64 llo = subk ? (u64)j * upow : 0ull;
    u64 lhi = subk ? llo + upow : (u64)P10K;
    if (rel == wf_rel && llo < wf_l) llo = wf_l;
    if (rel == wl_rel && lhi > wl_l) lhi = wl_l;
    if (llo >= lhi) return;
    u32 P = 0;
    if (codes && pass == 1) {
        // round 16: pass 0 left each sub-block's present-digit mask
        const u32 cd = codes[t];
        if (cd == 0xFFFFu) return;
        P = cd;
    } else {
        int Pc[10], T;
        block_prefix(cb, rel, (u32)(subk ? (u64)j * upow : 0ull), subk, upow,
                     cpb, dlo, dhi1, nn, topd, Pc, &T);
        if (dbg) {
            dbg[t * 11] = T;
            for (int d = 0; d < 10; d++) dbg[t * 11 + 1 + d] = Pc[d];
        }
        if (pass == 0) atomicMin(&stats[0], (u32)T);
        int mx = 0;
        for (int d = 0; d < 10; d++)
            if (Pc[d]) { P |= 1u << d; if (Pc[d] > mx) mx = Pc[d]; }
        if (mx > ndig || (setmode && __popc(P) > kset)) {
            if (codes) codes[t] = 0xFFFFu;
            return;
        }
        if (codes) codes[t] = (u16)P;
        if (!setmode) {
            // mode "union" (no codes): the exhausted digits need the counts
            u32 U = uU[P];
            if (!U) return;
            u32 fc = 0;
            for (int d = 0; d < 10; d++) if (Pc[d] == ndig) fc |= 1u << d;
            u32 cfg = P * 1024u + fc;
            u32 R3 = bench ? uR3b[P] : uR3[P];
            u32 gm3 = (u32)((c0m9 + rel) %% 3ull);
            for (u32 lam = 0; lam < 3; lam++) {
                if (!((R3 >> ((gm3 + lam) %% 3u)) & 1u)) continue;
                u32 bin = (cfg * nsub + j) * 3u + lam;
                if (pass == 0) atomicAdd(&bins[bin], 1u);
                else {
                    u32 pos = atomicAdd(&cursor[bin], 1u);
                    if (pos < keycap) keys[pos] = (u32)rel; else stats[1] = 1u;
                }
            }
            return;
        }
    }
    u32 gm = (u32)((c0m9 + rel) %% 9ull);
    {
        for (u32 i = csr_off[P]; i < csr_off[P + 1]; i++) {
            u32 s = csr_s[i];
            u32 R = bench ? csr_rb[i] : csr_r[i];
            u32 mu = smu[s];
            for (u32 lam = 0; lam < mu; lam++) {
                u32 hit = 0;
                for (u32 c = 0; c < 9; c++)
                    if (((R >> c) & 1u) && ((c + 27u - gm - lam) %% mu) == 0) hit = 1;
                if (!hit) continue;
                u32 bin = sbase[s] + j * mu + lam;
                if (pass == 0) atomicAdd(&bins[bin], 1u);
                else {
                    u32 pos = atomicAdd(&cursor[bin], 1u);
                    if (pos < keycap) keys[pos] = (u32)rel; else stats[1] = 1u;
                }
            }
        }
    }
}

// r^E mod 10^27 from its three lowest limbs
__device__ __forceinline__ void mul3(const u32* a, const u32* b, u32* c)
{
    u64 s = (u64)a[0] * b[0];
    c[0] = (u32)(s %% B9);
    u64 k = s / B9;
    s = (u64)a[0] * b[1] + (u64)a[1] * b[0] + k;
    c[1] = (u32)(s %% B9);
    k = s / B9;
    s = (u64)a[0] * b[2] + (u64)a[1] * b[1] + (u64)a[2] * b[0] + k;
    c[2] = (u32)(s %% B9);
}

__device__ __forceinline__ void pow3(const u32* r, u32* p)
{
    u32 t[3];
    mul3(r, r, t);
#if E == 2
    p[0] = t[0]; p[1] = t[1]; p[2] = t[2];
#elif E == 3
    mul3(t, r, p);
#elif E == 4
    mul3(t, t, p);
#else
    u32 t2[3];
    mul3(t, t, t2);
    mul3(t2, r, p);
#endif
}

// x mod 10^K for x <= (10^K)^2 + 10^K (round 17): q = umulhi(x >> BSH, BMU)
// with BMU = floor(2^(32+BSH) / 10^K) undershoots floor(x / 10^K) by less
// than 2^BSH / 10^K + 2 (< 2.3 for every K <= 9), so the 32-bit remainder
// needs at most three corrections (balanced_gpu.modk_emulate checks it)
#define BSH %(BSH)d
#define BMU %(BMU)uu
__device__ __forceinline__ u32 modk(u64 x)
{
    const u32 q = __umulhi((u32)(x >> BSH), BMU);
    u32 r = (u32)x - q * (u32)P10K;
    if (r >= P10K) r -= P10K;
    if (r >= P10K) r -= P10K;
    if (r >= P10K) r -= P10K;
    return r;
}

__device__ __forceinline__ u32 clean9(const u32* st45, u32 x)
{
    u32 h = x / 100000u, lo5 = x - h * 100000u;
    return (st45[h >> 5] >> (h & 31)) & (st45[313 + (lo5 >> 5)] >> (lo5 & 31)) & 1u;
}

// digits [a, b) of the 9-digit limb x against the table; the others padded
__device__ __forceinline__ u32 clean_part(const u32* st45, u32 x, int a, int b,
                                          u32 padall)
{
    u32 keep = (x %% P10[b == 9 ? 9 : b]) - (a ? x %% P10[a] : 0u);
    if (b == 9) keep = x - (a ? x %% P10[a] : 0u);
    u32 hi = (b == 9) ? 0u : padall - padall %% P10[b];
    u32 lo = a ? padall %% P10[a] : 0u;
    return clean9(st45, keep + hi + lo);
}

extern "C" __global__ void stage2(
    const u32* __restrict__ tab, u32 ntab, const u32* __restrict__ wgrp,
    const u32* __restrict__ boff, const u32* __restrict__ bcnt,
    const u32* __restrict__ keys, u32 nslice, u32 slice,
    u32 c0lo, u64 wf_rel, u32 wf_l, u64 wl_rel, u32 wl_l,
    const u32* __restrict__ t45, u32 wpad, const u32* __restrict__ cb,
    u32 padall, u64* __restrict__ queue, u64* __restrict__ qcount, u64 qcap,
    u32 c0hi)
{
    __shared__ u32 st45[313 + 3125];
    __shared__ u64 sbuf[BLOCK / 32][64];         // a step adds <= 32 to < 32
    const u32 lane = threadIdx.x & 31u, wid = threadIdx.x >> 5;
    const u32 below = (1u << lane) - 1u;
    const u32 i = blockIdx.x * BLOCK + threadIdx.x;
    // round 18: a block none of whose warps has keys in this slice leaves
    // before it loads the digit table (the test is warp-uniform)
    u32 ent = DEAD;
    u64 s0 = 0, s1 = 0;
    if ((i & ~31u) < ntab) {                     // not a whole warp past it
        ent = tab[i];
        const u32 g = wgrp[i >> 5];
        const u64 o = boff[g], c = bcnt[g];
        s0 = o + c * slice / nslice;
        s1 = o + c * (slice + 1) / nslice;
    }
    if (!__syncthreads_or(s0 < s1)) return;
    for (int t = threadIdx.x; t < 313 + 3125; t += BLOCK) st45[t] = t45[t];
    __syncthreads();
    if (s0 >= s1) return;                        // warp-uniform
    const u32 live = (ent != DEAD) ? 1u : 0u;
    const u32 l = live ? ent : 0u;
    // l^(E-1) mod 10^18, l^E mod 10^27 (base-10^9 limbs), l^(E-2) mod 10^9
    u64 p0 = 1, p1 = 0, p2 = 0, q0 = 1, q1 = 0, t0 = 1;
#pragma unroll
    for (int k = 0; k < E; k++) {
        if (k == E - 2) t0 = p0;
        if (k == E - 1) { q0 = p0; q1 = p1; }
        const u64 m0 = p0 * l;
        const u64 m1 = p1 * l + m0 / B9;
        p0 = m0 %% B9;
        p2 = (p2 * l + m1 / B9) %% B9;
        p1 = m1 %% B9;
    }
    const u64 pe = p0 + p1 * B9, qe = q0 + q1 * B9;
    const u32 cl = (u32)(((u64)E * (qe %% P10K)) %% P10K);
    const u32 a1 = (u32)((pe %% ((u64)P10K * P10K)) / P10K);
#if CHD && KD == 9
    // round 18: r = G 10^9 + l, so r^E mod 10^27 = l^E + E l^(E-1) G 10^9
    // + C(E,2) l^(E-2) G^2 10^18 (every later binomial term is a multiple
    // of 10^27).  Digits 18..26, all the cheap pass tests at K = 9, are then
    // (A2 + floor((B0 G0 + A1) / 10^9) + B0 G1 + B1 G0 + C G0^2) mod 10^9
    // with G = G1 10^9 + G0, from five constants of the residue: A1 and A2
    // the middle and top limbs of l^E mod 10^27, B0 = cl and B1 the limbs of
    // E l^(E-1) mod 10^18, and C = C(E,2) l^(E-2) mod 10^9 -- where the
    // general pass rebuilt the root in limbs and raised it to the power
    const u32 kA2 = (u32)p2;
    const u32 kB1 = (u32)(((u64)E * q1 + ((u64)E * q0) / B9) %% B9);
    const u32 kC = (u32)(((u64)(E * (E - 1) / 2) * t0) %% B9);
#endif
    const u32 part = blockIdx.x & (NPART - 1);
    u64* qp = queue + (u64)part * qcap;
    u32 bc = 0;
    // round 17: a 32-bit loop over this group's slice of keys; the step's
    // mod 10^K one multiply-high
    const u32* __restrict__ kp = keys + s0;
    const u32 nk = (u32)(s1 - s0);
    const u32 wfr = (u32)wf_rel, wlr = (u32)wl_rel;
    // a buffered survivor is its key index << 30 | its residue, and (round
    // 18) the lane that walked it in bits 58..62, whose constants the K = 9
    // cheap pass reads
    const u64 lanebits = (u64)lane << 58;

    // round 18: the flush of the warp's first 32 buffered survivors (or of
    // the last bc < 32), out of the walk's loop
    auto flush = [&]() {
        __syncwarp();
        const u32 valid0 = (lane < bc) ? 1u : 0u;
        const u64 v = valid0 ? sbuf[wid][lane] : 0ull;
        const u64 va = sbuf[wid][32 + lane];
        __syncwarp();
        const u32 rest = bc > 32u ? bc - 32u : 0u;
        if (lane < rest) sbuf[wid][lane] = va;
        __syncwarp();
        bc = rest;
        // round 18: the window's two edge cells are tested here, once per
        // survivor, rather than in the walk, once per point
        const u32 l2 = (u32)(v & LMASK);
        const u32 rel2 = valid0 ? keys[(v >> 30) & KTMASK] : 0u;
        const u32 valid = valid0 & (((rel2 != wfr) | (l2 >= wf_l)) ? 1u : 0u)
                                 & (((rel2 != wlr) | (l2 < wl_l)) ? 1u : 0u);
        const u64 vq = v & QMASK;                // without the lane bits
#if CHD
        u32 ok2 = 0;
#if KD == 9
        const u32 src = (u32)(v >> 58);
        const u32 sB0 = __shfl_sync(0xffffffffu, cl, src);
        const u32 sA1 = __shfl_sync(0xffffffffu, a1, src);
        const u32 sA2 = __shfl_sync(0xffffffffu, kA2, src);
        const u32 sB1 = __shfl_sync(0xffffffffu, kB1, src);
        const u32 sC = __shfl_sync(0xffffffffu, kC, src);
        if (valid) {
            u32 G0 = c0lo + rel2, G1 = c0hi;
            if (G0 >= P10K) { G0 -= P10K; G1 = (G1 + 1u == (u32)B9) ? 0u : G1 + 1u; }
            const u64 x = (u64)G0 * sB0 + sA1;
            const u64 g2 = ((u64)G0 * G0) %% B9;
            const u64 s = (u64)sA2 + x / B9 + (u64)sB0 * G1 + (u64)sB1 * G0
                          + (u64)sC * g2;
            ok2 = clean_part(st45, (u32)(s %% B9), 0, CHD - 18, padall);
        }
#else
        if (valid) {
            u32 r3[3], s3[3];
            u64 off = (u64)rel2 * P10K + l2;
            u64 o0 = off %% B9, qq = off / B9, o1 = qq %% B9, o2 = qq / B9;
            u64 cc = (u64)cb[0] + o0;
            r3[0] = (u32)(cc %% B9);
            cc = (u64)cb[1] + o1 + cc / B9;
            r3[1] = (u32)(cc %% B9);
            cc = (u64)cb[2] + o2 + cc / B9;
            r3[2] = (u32)(cc %% B9);
            pow3(r3, s3);
            ok2 = 1u;
#pragma unroll
            for (int li = 0; li < 3; li++) {
                const int a = (2 * KD > 9 * li ? 2 * KD : 9 * li) - 9 * li;
                const int b = (CHD < 9 * li + 9 ? CHD : 9 * li + 9) - 9 * li;
                if (a < b) ok2 &= clean_part(st45, s3[li], a, b, padall);
            }
        }
#endif
#else
        const u32 ok2 = valid;
#endif
        // round 18: what passes goes to the queue at once, one atomic per
        // flush (at K = 9 ~1 of 32 does), not through a second buffer -- its
        // 4 KB held the block to 4 a SM where the registers allow 5
        const u32 bal2 = __ballot_sync(0xffffffffu, ok2);
        if (bal2) {
            u64 base = 0;
            if (lane == 0) base = atomicAdd(&qcount[part], (u64)__popc(bal2));
            base = __shfl_sync(0xffffffffu, base, 0);
            const u64 pos = base + __popc(bal2 & below);
            if (ok2 && pos < qcap) qp[pos] = vq;
        }
    };

    // round 18: the keys come a warp at a time -- one coalesced load of 32,
    // then a register shuffle a step -- so no step waits on a load
    for (u32 i0 = 0; i0 < nk; i0 += 32u) {
        const u32 kb = (i0 + lane < nk) ? kp[i0 + lane] : 0u;
        const u32 nb = (nk - i0 < 32u) ? nk - i0 : 32u;
        for (u32 t = 0; t < nb; t++) {
            const u32 rel = __shfl_sync(0xffffffffu, kb, t);
#if KD >= 4
            u32 gg = c0lo + rel;             // a chunk spans < 10^K cells
            if (gg >= P10K) gg -= P10K;
#else
            const u32 gg = (c0lo + rel) %% P10K;
#endif
            const u32 w = modk((u64)gg * cl + a1);
            const u32 ok = live & clean9(st45, w + wpad);
            const u32 bal = __ballot_sync(0xffffffffu, ok);
            if (ok) sbuf[wid][bc + __popc(bal & below)] =
                ((s0 + i0 + t) << 30) | l | lanebits;
            bc += __popc(bal);
            if (bc >= 32u) flush();          // warp-uniform
        }
    }
    if (bc) flush();
}

extern "C" __global__ void stage3(const u64* __restrict__ queue,
    const u64* __restrict__ qcount, u64 qcap, const u32* __restrict__ keys,
    const u32* __restrict__ cb, const u32* __restrict__ dlo,
    const u32* __restrict__ dhi1, int nn, int topd, int ndig, int kset,
    int subk, u64 upow, u64 cpb, const u32* __restrict__ cfg_start,
    const u32* __restrict__ cfg_amask, const u64* __restrict__ cfg_smix,
    u32 ncfg, u64 base_abs, int rec_floor, u32 gid,
    u64* __restrict__ cnt_hist, u64* __restrict__ xor_hist,
    u64* __restrict__ dist_hist, u64* __restrict__ emit,
    u64* __restrict__ emit_count, u64 emit_cap, u64* __restrict__ acc)
{
    __shared__ u64 scnt[128];
    __shared__ u64 sxor[128];
    __shared__ u64 sdist[64];
    __shared__ u64 sitems;
    for (int t = threadIdx.x; t < 128; t += blockDim.x) { scnt[t] = 0; sxor[t] = 0; }
    for (int t = threadIdx.x; t < 64; t += blockDim.x) sdist[t] = 0;
    if (threadIdx.x == 0) sitems = 0;
    __syncthreads();
    u64 items = 0;
    const u64 gstride = (u64)gridDim.x * blockDim.x;
    for (int part = 0; part < NPART; part++) {
        u64 nq = qcount[part];
        if (blockIdx.x == 0 && threadIdx.x == 0 && nq > qcap) acc[1] = 1ull;
        if (nq > qcap) nq = qcap;
        const u64* qp = queue + (u64)part * qcap;
        for (u64 x = (u64)blockIdx.x * blockDim.x + threadIdx.x; x < nq; x += gstride) {
            const u64 v = qp[x];
            const u32 l = (u32)(v & LMASK);
            const u64 kt = v >> 30;
            const u64 rel = keys[kt];
            items++;
            // the configuration whose key range holds this key (the keys of
            // a chunk are laid out configuration by configuration)
            u32 lo_c = 0, hi_c = ncfg;
            while (hi_c - lo_c > 1) {
                const u32 mid = (lo_c + hi_c) >> 1;
                if ((u64)cfg_start[mid] <= kt) lo_c = mid; else hi_c = mid;
            }
            const u32 amask = cfg_amask[lo_c];
            const u64 smix = cfg_smix[lo_c];
            int Pc[10], T;
            block_prefix(cb, rel, l, subk, upow, cpb, dlo, dhi1, nn, topd, Pc, &T);
            u32 fmask = (~amask) & 0x3FFu, l1 = 0;
            for (int d = 0; d < 10; d++) {
                if (Pc[d] >= ndig) fmask |= 1u << d;
                else if (Pc[d] == ndig - 1 && ((amask >> d) & 1u)) l1 |= 1u << d;
            }
            u32 r[NR], p[NP];
            root_of(cb, rel * P10K + l, r);
            powE(r, p);
            int dep = T;
            {
                u32 seen = 0;
                int pos = 0;
                for (int k = 0; k < NP && pos < T && dep == T; k++) {
                    u32 vv = p[k];
                    for (int tt = 0; tt < 9 && pos < T; tt++, pos++) {
                        const u32 d = vv %% 10u;
                        vv /= 10u;
                        const u32 bit = 1u << d;
                        if (fmask & bit) { dep = pos; break; }
                        if (l1 & bit) {
                            if (seen & bit) { dep = pos; break; }
                            seen |= bit;
                        }
                    }
                }
            }
            if (dep < rec_floor && dep < T) continue;
            const u64 offa = base_abs + rel * P10K + l + smix;
            atomicAdd(&scnt[dep], 1ull);
            atomicXor(&sxor[dep], offa);
            if (dep == T) {
                int C[10];
                for (int d = 0; d < 10; d++) C[d] = Pc[d];
                int pos = 0;
                for (int k = 0; k < NP && pos < T; k++) {
                    u32 vv = p[k];
                    for (int tt = 0; tt < 9 && pos < T; tt++, pos++) {
                        C[vv %% 10u]++;
                        vv /= 10u;
                    }
                }
                int cost = 0;
                for (int tt = 0; tt < 10; tt++) {
                    int rank = 0;
                    for (int u = 0; u < 10; u++)
                        if (C[u] > C[tt] || (C[u] == C[tt] && u < tt)) rank++;
                    if (rank < kset) cost += (C[tt] > ndig) ? C[tt] - ndig : ndig - C[tt];
                    else cost += C[tt];
                }
                const int dist = cost / 2;
                atomicAdd(&sdist[dist < DIST_TOP ? dist : DIST_TOP], 1ull);
                if (dist <= EMIT_MAX) {
                    u64 xx = atomicAdd(emit_count, 1ull);
                    if (xx < emit_cap) {
                        emit[2 * xx] = (rel << 32) | l;
                        emit[2 * xx + 1] = ((u64)gid << 8) | (u64)dist;
                    }
                }
            }
        }
    }
    atomicAdd(&sitems, items);
    __syncthreads();
    for (int t = threadIdx.x; t < 128; t += blockDim.x)
        if (scnt[t]) { atomicAdd(&cnt_hist[t], scnt[t]); atomicXor(&xor_hist[t], sxor[t]); }
    for (int t = threadIdx.x; t < 64; t += blockDim.x)
        if (sdist[t]) atomicAdd(&dist_hist[t], sdist[t]);
    if (threadIdx.x == 0) atomicAdd(&acc[0], sitems);
}

// round 18: a wheel laid out by (j, lambda) groups with two passes of
// atomics -- count, then scatter into each group's padded run -- in place of
// an argsort and its gathers (a K = 9 wheel holds up to 7e7 residues; the
// order inside a group never reaches the census)
extern "C" __global__ void laycnt(const u32* __restrict__ W, long long n,
    u32 pu, u32 mu, int subk, u32* __restrict__ cnt)
{
    long long i = (long long)blockIdx.x * blockDim.x + threadIdx.x;
    if (i >= n) return;
    const u32 x = W[i];
    atomicAdd(&cnt[(subk ? x / pu : 0u) * mu + x %% mu], 1u);
}

extern "C" __global__ void lay(const u32* __restrict__ W, long long n,
    u32 pu, u32 mu, int subk, u32* __restrict__ cur, u32* __restrict__ tab)
{
    long long i = (long long)blockIdx.x * blockDim.x + threadIdx.x;
    if (i >= n) return;
    const u32 x = W[i];
    tab[atomicAdd(&cur[(subk ? x / pu : 0u) * mu + x %% mu], 1u)] = x;
}

// every warp of group g (its padded run starts at poff[g]) names g
extern "C" __global__ void laywarps(const u32* __restrict__ pad,
    const u32* __restrict__ poff, long long ngr, u32* __restrict__ wg)
{
    long long g = (long long)blockIdx.x * blockDim.x + threadIdx.x;
    if (g >= ngr) return;
    const u32 w0 = poff[g] >> 5, nw = pad[g] >> 5;
    for (u32 t = 0; t < nw; t++) wg[w0 + t] = (u32)g;
}

extern "C" __global__ void expand(const u32* __restrict__ src, long long nsrc,
    u32 p10j, u32 p10j1, u32 amask, u32* __restrict__ dst,
    u64* __restrict__ dcount, u64 dcap)
{
    // one wheel level: x (j digits) -> x + d * 10^j whose power's digit j is
    // allowed; digit j of (x + d 10^j)^E = (floor(x^E / 10^j) + E x^(E-1) d)
    // mod 10 (the higher binomial terms are multiples of 10^(2j))
    long long i = (long long)blockIdx.x * blockDim.x + threadIdx.x;
    if (i >= nsrc) return;
    const u32 x = src[i];
    u64 pe = 1, pm = 1;
    for (int k = 0; k < E; k++) {
        if (k == E - 1) pm = pe;
        pe = (pe * x) %% p10j1;
    }
    const u32 c = (u32)((pe / p10j) %% 10ull);
    const u32 m = (u32)(((u64)E * (pm %% 10ull)) %% 10ull);
    for (u32 d = 0; d < 10; d++) {
        const u32 dig = (c + m * d) %% 10u;
        if (!((amask >> dig) & 1u)) continue;
        u64 s = atomicAdd(dcount, 1ull);
        if (s < dcap) dst[s] = x + d * p10j;
    }
}
"""


def modk_consts(K):
    """(BSH, BMU) of the walk's x mod 10^K (round 17), for x up to
    (10^K)^2 + 10^K: x >> BSH fits 32 bits, BMU = floor(2^(32+BSH)/10^K)."""
    m = 10 ** K
    bsh = max(0, (m * m + m).bit_length() - 32)
    return bsh, (1 << (32 + bsh)) // m


def modk_emulate(x, K):
    """The device's modk in Python, asserting its bound: (remainder,
    corrections used)."""
    m = 10 ** K
    bsh, bmu = modk_consts(K)
    assert bmu < 1 << 32 and (x >> bsh) < 1 << 32
    q = ((x >> bsh) * bmu) >> 32
    assert q <= x // m
    r = x - q * m
    assert r < 1 << 32, "the remainder must fit 32 bits"
    c = 0
    while r >= m:
        r -= m
        c += 1
    assert c <= 3, f"modk needed {c} corrections at K={K}"
    return r, c


class Engine:
    """The production engine.  `sweep(L, r_lo, r_hi)` returns the census of
    the line L's pairs in [r_lo, r_hi) (balanced_search.census's format)."""

    name = f"balanced_gpu {ENGINE_VERSION}"
    max_digits = MAX_DIGITS

    def __init__(self, qcap=QCAP, k_max=K_MAX, k_max_set=K_MAX_SET,
                 rec_floor=None, q_guard=Q_GUARD, bench=False,
                 table_budget=TABLE_BUDGET, keycap=KEYCAP,
                 sub_digits=SUB_DIGITS, key_target=KEY_TARGET,
                 chunk_max=CHUNK_MAX):
        if not available():
            raise RuntimeError(f"no CUDA device ({_CUPY_ERR})")
        # None: the line's census floor; 0 (gates): every depth from 2K up,
        # and no cheap pass
        self.rec_floor = rec_floor
        # sweep a line's BENCHMARK classes (balanced_reference.bench_classes;
        # A052099: class 1 mod 3 where its terms must be 0 mod 3) -- the same
        # work as the production classes, and no term can be listed
        self.bench = bool(bench)
        self.q_guard = float(q_guard)
        self.qcap = int(qcap)
        self.k_max = int(k_max)
        self.k_max_set = int(k_max_set)
        self.keycap = int(keycap)
        # a key index fills 28 bits of a buffered survivor (KTMASK)
        assert self.keycap <= 1 << 28, "keycap past the survivor's 28 bits"
        self.table_budget = int(table_budget)
        self.sub_digits = int(sub_digits)
        self.key_target = int(key_target)
        self.chunk_max = int(chunk_max)
        # None: every chunk sized by the round-18 rule, per (line, K); an int
        # forces every chunk to that many cells (the gates' small chunks)
        self.chunk_cells = None
        self._cells = {}
        self._last_keys = 0
        # ABLATIONS FOR TIMING HARNESSES ONLY ("walk": no stage 2 or 3;
        # "stage3": no stage 3).  The census is then wrong; production and
        # every gate leave this empty.
        self._ablate = ()
        self._codes = None        # the planner's per-sub-block masks (round 16)
        self._clist = None        # the planner's listed cells (round 18)
        self._nlist = cp.zeros(1, dtype=cp.uint32)
        self._dev = OrderedDict()  # (line, bench, nsub) -> device tables
        self._t45d = {}           # allowed mask -> device digit table
        self._bins = None         # the planner's bins and prefix sums (grow
        self._cs = None           # only, shared by every line)
        self._pstats = cp.zeros(2, dtype=cp.uint32)
        self._evict_s = 0.0       # seconds of builds that displaced a wheel
        self._k9 = {}             # line -> (sweeps left at K = 8, back-off)
        self._probe = None        # a K = 9 sweep's (evict seconds, start)
        self.k9_thrash, self.k9_min_s = K9_THRASH, K9_MIN_S
        self._layouts = OrderedDict()     # (amask, K, e, mu, subk, u) -> ...
        self._layout_bytes = 0
        self._mods = {}
        self._lt = {}
        self.pcap = self.qcap // NPART
        self.queue = cp.empty(self.pcap * NPART, dtype=cp.uint64)
        self.qcount = cp.zeros(NPART, dtype=cp.uint64)
        self.keys = cp.empty(self.keycap, dtype=cp.uint32)
        self.cnt = cp.zeros(NHIST, dtype=cp.uint64)
        self.xor = cp.zeros(NHIST, dtype=cp.uint64)
        self.dist = cp.zeros(64, dtype=cp.uint64)
        self.emit = cp.zeros(2 * EMIT_CAP, dtype=cp.uint64)
        self.ecount = cp.zeros(1, dtype=cp.uint64)
        self.acc = cp.zeros(2, dtype=cp.uint64)
        self.stats = {"launches": 0, "points": 0, "stage3": 0,
                      "overflow_redo": 0, "keys": 0, "configs": 0,
                      "layout_builds": 0, "splits": 0, "chunks": 0,
                      "listed_cells": 0, "cells": 0, "k9_backoffs": 0}
        self.sm = cp.cuda.Device().attributes["MultiProcessorCount"]

    def held_bytes(self):
        return int(self.queue.nbytes) + int(self.keys.nbytes) + \
            self._layout_bytes

    # ------------------------------------------------------------ helpers
    def module(self, e, K, NR, NP, CHD):
        key = (e, K, NR, NP, CHD)
        m = self._mods.get(key)
        if m is None:
            bsh, bmu = modk_consts(K)
            src = _SRC % {"E": e, "K": K, "P10K": 10 ** K, "NR": NR, "NP": NP,
                          "CHD": CHD, "BLOCK": BLOCK, "NPART": NPART,
                          "EMIT_MAX": EMIT_MAX, "DIST_TOP": DIST_TOP,
                          "BSH": bsh, "BMU": bmu}
            mod = cp.RawModule(code=src, options=("-std=c++14",))
            m = {k: mod.get_function(k) for k in ("classify", "cellok",
                                                  "stage2", "stage3",
                                                  "expand", "laycnt", "lay",
                                                  "laywarps")}
            self._mods[key] = m
        return m

    def tables(self, L):
        t = self._lt.get(L)
        if t is None:
            t = LineTables(L)
            self._lt[L] = t
        return t

    def _devtab(self, L, lt, nsub, NR):
        """The planner's per-line tables on the device, uploaded once per
        (line, benchmark flag, sub-blocks a cell) rather than every chunk
        (round 18); the last 16 kept."""
        key = (L, self.bench, nsub)
        d = self._dev.get(key)
        if d is not None:
            self._dev.move_to_end(key)
            return d
        u32, u16, u8 = np.uint32, np.uint16, np.uint8
        d = {"dlo": cp.asarray(self._limbs(first_root(L), NR)),
             "dhi1": cp.asarray(self._limbs(last_root(L), NR))}
        if L.mode == "set":
            mus, sbase, nbins = lt.layout(self.bench, nsub)
            ends = [sbase[i] + nsub * mus[i] for i in range(len(sbase))]
            d.update(
                nbins=nbins, mus=mus, sbase_h=sbase,
                sbase=cp.asarray(np.array(sbase or [0], dtype=u32)),
                smu=cp.asarray(np.array(mus or [1], dtype=u32)),
                ends=cp.asarray(np.array(ends or [0], dtype=np.int64)),
                starts=cp.asarray(np.array(sbase or [0], dtype=np.int64)),
                dt=[cp.asarray(lt.csr_off), cp.asarray(lt.csr_s),
                    cp.asarray(lt.csr_r), cp.asarray(lt.csr_rb)],
                du=[cp.zeros(1, dtype=u16), cp.zeros(1, dtype=u8),
                    cp.zeros(1, dtype=u8)])
        else:
            d.update(
                nbins=1024 * 1024 * 3 * nsub,
                sbase=cp.zeros(1, dtype=u32), smu=cp.ones(1, dtype=u32),
                dt=[cp.zeros(1025, dtype=u32), cp.zeros(1, dtype=u16),
                    cp.zeros(1, dtype=u16), cp.zeros(1, dtype=u16)],
                du=[cp.asarray(lt.uU), cp.asarray(lt.uR3), cp.asarray(lt.uR3b)])
        self._dev[key] = d
        while len(self._dev) > 16:
            self._dev.popitem(last=False)
        return d

    def wheel(self, amask, K, e):
        """The residues mod 10^K whose e-th power's lowest K digits all lie
        in A, grown digit by digit on the device; sorted."""
        mod = self.module(e, 1, 1, 1, 0)["expand"]
        first = [x for x in range(10) if (amask >> (pow(x, e, 10))) & 1]
        cur = cp.asarray(first, dtype=cp.uint32)
        for j in range(1, K):
            cap = int(cur.size) * 10
            dst = cp.empty(max(cap, 1), dtype=cp.uint32)
            cnt = cp.zeros(1, dtype=cp.uint64)
            if cur.size:
                mod((-(-int(cur.size) // 256),), (256,),
                    (cur, np.int64(cur.size), np.uint32(10 ** j),
                     np.uint32(10 ** (j + 1)), np.uint32(amask), dst, cnt,
                     np.uint64(cap)))
            m = int(cnt.get()[0])
            cur = dst[:m]
        return cp.sort(cur)               # one sort, not one a level (round 18)

    def layout(self, amask, K, e, mu, subk, u):
        """The wheel of A laid out by (j, lambda) groups -- j = l div 10^u for
        sub-blocks, lambda = l mod mu -- each group padded to whole warps;
        (table, groups-per-warp, padded group sizes).  Cached LRU."""
        key = (amask, K, e, mu, subk, u)
        hit = self._layouts.get(key)
        if hit is not None:
            self._layouts.move_to_end(key)
            return hit
        t0 = time.perf_counter()
        out = self._build_layout(amask, K, e, mu, subk, u)
        tab, wgrp, pad32, _total = out
        nb = int(tab.nbytes) + int(wgrp.nbytes) + int(pad32.nbytes)
        self._layouts[key] = out
        self._layout_bytes += nb
        self.stats["layout_builds"] += 1
        evicted = False
        while self._layout_bytes > self.table_budget and len(self._layouts) > 1:
            _k, (t2, w2, p2, _n) = self._layouts.popitem(last=False)
            self._layout_bytes -= int(t2.nbytes) + int(w2.nbytes) + int(p2.nbytes)
            evicted = True
        # round 18: a build's temporaries go back to the device rather than
        # stay in CuPy's pool -- left cached, one engine's pool reached 20 GB
        # of a 24 GB card at the 98-digit lines with K = 9
        cp.get_default_memory_pool().free_all_blocks()
        if evicted:
            # a build that displaces another wheel: the K = 9 back-off's
            # measure of a line whose sets outgrow the table budget (sweep)
            self._evict_s += time.perf_counter() - t0
        return out

    def _build_layout(self, amask, K, e, mu, subk, u):
        W = self.wheel(amask, K, e)
        nsub = 10 ** (K - u) if subk else 1
        ngr = nsub * mu
        if W.size:
            m = self.module(e, 1, 1, 1, 0)
            n = int(W.size)
            gsz = (-(-n // 256),)
            pu = 10 ** u if subk else 1      # (u < K <= 9 with sub-blocks)
            cnt = cp.zeros(ngr, dtype=cp.uint32)
            m["laycnt"](gsz, (256,), (W, np.int64(n), np.uint32(pu),
                                      np.uint32(mu), np.int32(1 if subk else 0),
                                      cnt))
            pad = ((cnt + np.uint32(31)) // np.uint32(32)) * np.uint32(32)
            poff = (cp.cumsum(pad, dtype=cp.uint64) - pad).astype(cp.uint32)
            total = int(pad.sum(dtype=cp.uint64))
            # round 18: the kept tables come from the device directly, not
            # from CuPy's pool, so they never pin a pool chunk that the
            # temporaries shared (free_all_blocks can then return every byte
            # of a build)
            with cp.cuda.using_allocator(None):
                tab = cp.full(max(total, 32), DEAD, dtype=cp.uint32)
                wgrp = cp.zeros(max(total // 32, 1), dtype=cp.uint32)
                pad32 = cp.empty(ngr, dtype=cp.uint32)
            pad32[...] = pad
            cur = poff.copy()
            m["lay"](gsz, (256,), (W, np.int64(n), np.uint32(pu), np.uint32(mu),
                                   np.int32(1 if subk else 0), cur, tab))
            m["laywarps"]((-(-ngr // 256),), (256,),
                          (pad32, poff, np.int64(ngr), wgrp))
        else:
            with cp.cuda.using_allocator(None):
                tab = cp.full(32, DEAD, dtype=cp.uint32)
                wgrp = cp.zeros(1, dtype=cp.uint32)
                pad32 = cp.zeros(ngr, dtype=cp.uint32)
            total = 0
        return (tab, wgrp, pad32, total)

    def choose_K(self, L, lo, hi):
        """The wheel depth for a sweep: K <= the cap, 2K <= the shortest tail
        (estimated from the window's two end blocks, checked on the device),
        and in mode "set" at most sub_digits below the census block (no
        more than 10^sub_digits sub-blocks a cell); mode "union" keeps
        K <= u."""
        T = min(region_T(L, *block_bounds(L, lo)),
                region_T(L, *block_bounds(L, hi - 1)))
        if L.mode == "union":
            K = min(self.k_max, max(T, 2) // 2, L.u)
            _T, Pc = region_counts(L, *block_bounds(L, lo))
            a = 10 - sum(1 for d in range(10) if Pc[d] >= L.n)
        else:
            K = min(self.k_max_set, max(T, 2) // 2, L.u + self.sub_digits)
            a = L.k
        # no wheel past TABLE_MAX entries (estimated at twice the random
        # density: the low digits of powers favour small sets)
        while K > 1 and 2.0 * 10 ** K * (a / 10.0) ** K > TABLE_MAX:
            K -= 1
        # and no deeper than a short window needs: at least ~100 cells, or
        # building the wheel costs more than walking it (the census does not
        # depend on K: P7) -- but never below u - 3, where a census block
        # would hold more than 1000 cells and the planner, which starts at a
        # block boundary, would launch a thread for each
        K = min(K, max(1, len(str(max(hi - lo, 1))) - 3, L.u - 3))
        return max(1, K)

    # -------------------------------------------------------------- sweep
    def sweep(self, L, r_lo, r_hi, K=None):
        """Census of the line L's pairs in [r_lo, r_hi).  K forces a wheel
        depth (the alternate-wheel leg of a find's confirmation)."""
        if L.N > self.max_digits:
            raise ValueError(f"{L}: {L.N} digits is past the engine's ceiling "
                             f"of {self.max_digits} (MAX_DIGITS)")
        # round 18: THE K = 9 BACK-OFF.  Where a stretch of a line uses more
        # digit sets than the table budget holds at K = 9 (a seven-digit
        # set's wheel is ~200 MB there, against ~30 MB at K = 8), every chunk
        # rebuilds wheels it evicted, and the fifth powers' 98-digit line ran
        # 3.6x SLOWER than at K = 8 in such a stretch.  A sweep whose
        # evicting builds took over K9_THRASH of its wall clock sends the
        # line to K = 8 for the next `back` sweeps (4, doubling to 256 while
        # the retries keep failing); a clean K = 9 sweep resets it.  The
        # census does not depend on K (P7), so switching costs nothing.
        # A K = 9 sweep is a PROBE: once its evicting builds pass the
        # trigger (and a quarter second), _chunk abandons it and the sweep is
        # redone at K = 8 from its start (the census is reset per attempt).
        back = None
        if K is None and L.mode == "set":
            lo = max(r_lo, first_root(L))
            hi = min(r_hi, last_root(L) + 1)
            if lo < hi:
                K = self.choose_K(L, lo, hi)
                if K == 9:
                    off, back = self._k9.get(L, (0, K9_BACKOFF))
                    if off > 0:
                        K, back = 8, None
                        self._k9[L] = (off - 1, self._k9[L][1])
                    else:
                        self._probe = (self._evict_s, time.perf_counter())
        guard = self.q_guard
        try:
            while True:
                out = self._sweep(L, r_lo, r_hi, K, guard)
                if out == "thrash":
                    self._probe = None
                    self._k9[L] = (back, min(2 * back, K9_BACKOFF_MAX))
                    self.stats["k9_backoffs"] += 1
                    K, back = 8, None
                    continue
                if out is not None:
                    break
                # a queue partition overflowed: the answer is discarded and
                # the sweep redone with launches split twice as fine -- never
                # without end: a queue too small for one list entry's load is
                # an error
                self.stats["overflow_redo"] += 1
                guard /= 2.0
                if guard < self.q_guard / 4096:
                    raise RuntimeError("the stage-3 queue overflows at any split")
        finally:
            self._probe = None
        if back is not None:
            self._k9[L] = (0, K9_BACKOFF)        # a clean K = 9 sweep
        return out

    def _sweep(self, L, r_lo, r_hi, K, guard):
        for a in (self.cnt, self.xor, self.dist, self.ecount, self.acc):
            a.fill(0)
        lo = max(r_lo, first_root(L))
        hi = min(r_hi, last_root(L) + 1)
        if lo >= hi:
            return self._result([], None)
        if K is None:
            K = self.choose_K(L, lo, hi)
        self._gids = []
        floor = None
        rec_floor = L.floor if self.rec_floor is None else self.rec_floor
        P10K = 10 ** K
        subk = L.u < K
        cpb = 1 if subk else 10 ** (L.u - K)
        Gf, Gl = lo // P10K, (hi - 1) // P10K
        G = Gf - Gf % cpb                   # chunks start block-aligned
        ckey = (L, K)
        while G <= Gl:
            want = (self.chunk_cells if self.chunk_cells is not None
                    else self._cells.get(ckey, CHUNK_CELLS))
            ncell = min(want, Gl + 1 - G)
            if K >= 4:
                ncell = min(ncell, P10K)     # stage 2's cell mod 10^K (P6)
            if not subk and ncell < Gl + 1 - G:
                # a chunk is whole census blocks: the device finds a cell's
                # block from the chunk's block-aligned start (P6, P7)
                ncell = max(cpb, ncell - ncell % cpb)
            res = self._chunk(L, K, subk, cpb, G, ncell, lo, hi, rec_floor,
                              guard)
            if res == "split":
                self.stats["splits"] += 1
                if self.chunk_cells is not None:
                    self.chunk_cells = max(1, self.chunk_cells // 2)
                else:
                    self._cells[ckey] = max(1, ncell // 2)
                continue
            if res == "lowT":
                return self._sweep(L, r_lo, r_hi, max(1, K - 1), guard)
            if res is None or res == "thrash":
                return res
            if self.chunk_cells is None and ncell == want:
                # round 18: the next chunk's size from this one's keys
                if self._last_keys < self.key_target // 2:
                    self._cells[ckey] = min(2 * want, self.chunk_max)
                elif self._last_keys > 2 * self.key_target:
                    self._cells[ckey] = max(1, want // 2)
            f = res
            floor = f if floor is None else max(floor, f)
            G += ncell
        cp.cuda.Device().synchronize()
        acc = self.acc.get()
        if int(acc[1]):
            return None
        self.stats["stage3"] += int(acc[0])
        e1 = int(self.ecount.get()[0])
        if e1 > EMIT_CAP:
            raise RuntimeError("emit buffer overflow")
        emitted = []
        if e1:
            raw = self.emit[:2 * e1].get().tolist()
            for x in range(e1):
                a, b = raw[2 * x], raw[2 * x + 1]
                C0, Kx = self._gids[b >> 8]
                emitted.append(((C0 + (a >> 32)) * 10 ** Kx + (a & 0xFFFFFFFF),
                                b & 0xFF))
        return self._result(emitted, floor)

    def _result(self, emitted, floor):
        cnt = self.cnt.get()
        xr = self.xor.get()
        dist = self.dist.get()
        out = {"cnt": {d: int(cnt[d]) for d in range(NHIST) if cnt[d]},
               "xor": {d: int(xr[d]) for d in range(NHIST) if cnt[d]},
               "full": 0, "dist": {d: int(dist[d]) for d in range(64)
                                   if dist[d]},
               "emit": sorted(emitted), "floor": floor}
        out["full"] = sum(out["dist"].values())
        return out

    @staticmethod
    def _limbs(x, n):
        out = []
        for _ in range(n):
            x, v = divmod(x, 10 ** 9)
            out.append(v)
        assert x == 0, "value exceeds its limbs"
        return np.array(out, dtype=np.uint32)

    def _chunk(self, L, K, subk, cpb, C0, ncell, lo, hi, rec_floor, guard):
        """Plan and sweep the cells [C0, C0 + ncell) of [lo, hi): returns the
        recorded floor, "split" (too many keys), "lowT" (a tail too short for
        2K), or None (a queue overflowed)."""
        P10K = 10 ** K
        e, n, k, N = L.e, L.n, L.k, L.N
        Dr = len(str(last_root(L) + 1))
        NR = max(1, -(-Dr // 9))
        NP = -(-N // 9)
        topd = N - 9 * (NP - 1)
        T_ok = None
        nsub = 10 ** (K - L.u) if subk else 1
        upow = 10 ** L.u if subk else cpb * P10K
        lt = self.tables(L)
        setmode = 1 if L.mode == "set" else 0
        dv = self._devtab(L, lt, nsub, NR)
        nbins = dv["nbins"]
        d_sbase, d_smu, dt, du = dv["sbase"], dv["smu"], dv["dt"], dv["du"]
        d_dlo, d_dhi1 = dv["dlo"], dv["dhi1"]
        cbase = C0 * P10K
        cb = cp.asarray(self._limbs(cbase, max(NR, 3)))
        wf_rel = max(0, lo // P10K - C0)
        wf_l = lo % P10K if lo // P10K >= C0 else 0
        wl_rel = (hi - 1) // P10K - C0
        wl_l = (hi - 1) % P10K + 1
        if wl_rel >= ncell:
            wl_rel, wl_l = ncell - 1, P10K
        mod0 = self.module(e, K, NR, NP, 0)
        self.stats["cells"] += ncell
        self._last_keys = 0
        nthr = ncell * nsub
        # round 16 (mode "set" with sub-blocks): the cells' own prefixes
        # first, and each sub-block's present-digit mask kept from pass 0 for
        # pass 1, so a sub-block's powers are computed at most once; round
        # 18: the classifier runs over the LISTED cells' sub-blocks only
        if setmode and subk:
            if self._clist is None or self._clist.size < ncell:
                self._clist = cp.empty(max(ncell, CHUNK_CELLS), dtype=cp.uint32)
            self._nlist.fill(0)
            mod0["cellok"]((-(-ncell // 256),), (256,),
                           (np.uint64(ncell), cb, d_dlo, d_dhi1, np.int32(N),
                            np.int32(topd), np.int32(n), np.int32(k), dt[0],
                            np.uint64(wf_rel), np.uint64(wl_rel), self._clist,
                            self._nlist))
            nl = int(self._nlist.get()[0])
            self.stats["listed_cells"] += nl
            if nl == 0:
                return max(2 * K, rec_floor)
            nthr = nl * nsub
            if nthr > CODES_MAX:
                if ncell <= 1:
                    raise RuntimeError("one cell exceeds the planner's codes")
                return "split"
            if self._codes is None or self._codes.size < nthr:
                self._codes = cp.empty(int(nthr * 1.25) + 1024,
                                       dtype=cp.uint16)
            clist, codes = self._clist, self._codes
        else:
            clist, codes = np.uint64(0), np.uint64(0)
        # one bins buffer for every line (grows only), and the exclusive
        # prefix sums with the total in the last place
        if self._bins is None or self._bins.size < nbins:
            self._bins = cp.empty(nbins, dtype=cp.uint32)
            self._cs = cp.empty(nbins + 1, dtype=cp.uint64)
        bins, cs = self._bins[:nbins], self._cs[:nbins + 1]
        bins.fill(0)
        stats = self._pstats
        stats.set(np.array([0xFFFFFFFF, 0], dtype=np.uint32))
        args = lambda ps, cur: (
            np.uint64(nthr), np.uint32(nsub), np.int32(1 if subk else 0),
            np.uint64(upow), np.uint64(cpb), cb, d_dlo, d_dhi1, np.int32(N),
            np.int32(topd), np.int32(n), np.int32(k), np.int32(setmode),
            np.int32(1 if self.bench else 0), np.uint32(C0 % 9),
            np.uint64(wf_rel), np.uint32(wf_l), np.uint64(wl_rel),
            np.uint32(wl_l), dt[0], dt[1], dt[2], dt[3], d_sbase, d_smu,
            du[0], du[1], du[2], np.int32(ps), bins, cur, self.keys,
            np.uint64(self.keycap), stats, np.uint64(0), clist, codes)
        grid = (-(-nthr // 256),)
        mod0["classify"](grid, (256,), args(0, bins))
        cs[0] = 0
        cp.cumsum(bins, dtype=cp.uint64, out=cs[1:])
        rb = cp.concatenate([cs[-1:], stats.astype(cp.uint64)]).get()
        total, Tmin = int(rb[0]), int(rb[1])
        self._last_keys = total
        if total == 0:
            return max(2 * K, rec_floor)
        if Tmin < 2 * K:
            return "lowT"
        if total > self.keycap:
            if ncell <= 1:
                raise RuntimeError("one cell exceeds the planner's key buffer")
            return "split"
        offs32 = cs[:-1].astype(cp.uint32)
        cursor = offs32.copy()
        mod0["classify"](grid, (256,), args(1, cursor))
        self.stats["keys"] += total
        self.stats["chunks"] += 1
        if "plan" in self._ablate:                  # measurement only
            return max(2 * K, rec_floor)
        CHD = 0 if rec_floor <= 2 * K else min(rec_floor, Tmin, 27)
        if CHD <= 2 * K:
            CHD = 0
        mod = self.module(e, K, NR, NP, CHD)
        # the configurations with keys
        if setmode:
            mus, sbase = dv["mus"], dv["sbase_h"]
            tot = (cs[dv["ends"]] - cs[dv["starts"]]).get()
            cfgs = [(i, int(tot[i])) for i in range(len(sbase)) if tot[i]]
        else:
            per = bins.reshape(-1, 3 * nsub).sum(axis=1)
            nz = cp.nonzero(per)[0].get().tolist()
            cfgs = [(c, None) for c in nz]
        gid = len(self._gids)
        self._gids.append((C0, K))
        base_abs = (cbase - ref_root(L)) & MASK64
        f = max(2 * K, rec_floor)
        # every launched configuration: its allowed set, bins and layout
        plan = []
        for cfg, _t in cfgs:
            if setmode:
                amask, R = lt.sets[cfg]
                mu = mus[cfg]
                b0 = sbase[cfg]
                smix = (amask * XOR_MIX) & MASK64
            else:
                P, fc = cfg // 1024, cfg % 1024
                amask = int(lt.uU[P]) & ~fc & 0x3FF
                mu = 3
                b0 = cfg * 3 * nsub
                smix = 0
            if amask == 0:
                continue
            ngr = nsub * mu
            tab, wgrp, pad32, ntab = self.layout(amask, K, e, mu, subk, L.u)
            if ntab == 0:
                continue
            plan.append((amask, smix, b0, ngr, tab, wgrp, pad32, ntab))
        if self._probe is not None and K == 9:
            # the K = 9 back-off (sweep): a probe whose evicting builds have
            # passed the trigger is abandoned and redone at K = 8
            ev0, t0 = self._probe
            spent = self._evict_s - ev0
            if (spent > self.k9_min_s and
                    spent > self.k9_thrash * (time.perf_counter() - t0)):
                return "thrash"
        if not plan:
            return f
        # the points and first key of every configuration in one readback
        # (rounds 15, 18)
        npl = len(plan)
        rb2 = cp.concatenate([
            cp.stack([(p[6].astype(cp.uint64) *
                       bins[p[2]:p[2] + p[3]].astype(cp.uint64)).sum()
                      for p in plan]),
            offs32[cp.asarray(np.array([p[2] for p in plan],
                                       dtype=np.int64))].astype(cp.uint64)
        ]).get()
        pts, kst = rb2[:npl], rb2[npl:]
        # stage 3 finds each queue entry's configuration from its key index
        d_cst = cp.asarray(np.array(kst, dtype=np.uint32))
        d_cam = cp.asarray(np.array([p[0] for p in plan], dtype=np.uint32))
        d_csm = cp.asarray(np.array([p[1] for p in plan], dtype=np.uint64))
        ncfg = len(plan)
        depth = (CHD - K) if CHD else K
        cap = max(self.qcap * guard, 1.0)

        def stage3():
            if "stage3" in self._ablate:            # measurement only
                return
            mod["stage3"]((self.sm * 8,), (256,),
                          (self.queue, self.qcount, np.uint64(self.pcap),
                           self.keys, cb, d_dlo, d_dhi1, np.int32(N),
                           np.int32(topd), np.int32(n), np.int32(k),
                           np.int32(1 if subk else 0), np.uint64(upow),
                           np.uint64(cpb), d_cst, d_cam, d_csm,
                           np.uint32(ncfg), np.uint64(base_abs),
                           np.int32(rec_floor), np.uint32(gid), self.cnt,
                           self.xor, self.dist, self.emit, self.ecount,
                           np.uint64(EMIT_CAP), self.acc))
            self.qcount.fill(0)

        # stage 2 per configuration (in slices where one would fill the
        # queue), stage 3 ONCE per queue-full rather than per configuration:
        # each of its launches scans every partition, a fixed cost that 400
        # configurations a chunk paid 400 times (round 15)
        self.qcount.fill(0)
        pending = 0.0
        for (amask, smix, b0, ngr, tab, wgrp, pad32, ntab), points in \
                zip(plan, pts.tolist()):
            boff = offs32[b0:b0 + ngr]
            bcnt = bins[b0:b0 + ngr]
            # expected survivors of the cheap pass: points x q^(CHD - K)
            q = bin(amask).count("1") / 10.0
            expq = points * q ** depth
            nsl = max(1, int(math.ceil(expq / cap)))
            a = _low_digit(amask)
            wpad = sum(a * 10 ** i for i in range(K, 9))
            padall = a * 111111111
            t45 = self._t45d.get(amask)
            if t45 is None:                    # at most 1024, 13.75 KB each
                t45 = self._t45d[amask] = cp.asarray(_t45_table(amask))
            self.stats["configs"] += 1
            for s in range(nsl):
                if pending + expq / nsl > cap and pending > 0:
                    stage3()
                    pending = 0.0
                if "walk" in self._ablate:          # measurement only
                    continue
                mod["stage2"]((-(-ntab // BLOCK),), (BLOCK,),
                              (tab, np.uint32(ntab), wgrp, boff, bcnt,
                               self.keys, np.uint32(nsl), np.uint32(s),
                               np.uint32(C0 % P10K), np.uint64(wf_rel),
                               np.uint32(wf_l), np.uint64(wl_rel),
                               np.uint32(wl_l), t45, np.uint32(wpad), cb,
                               np.uint32(padall), self.queue, self.qcount,
                               np.uint64(self.pcap),
                               np.uint32((C0 // P10K) % 10 ** 9)))
                pending += expq / nsl
                self.stats["launches"] += 1
            self.stats["points"] += int(points)
        if pending > 0 or "walk" not in self._ablate:
            stage3()
        return f


# ------------------------------------------------------------ fingerprints
def fingerprint(e, L, lo, hi, bench=False):
    """The frozen-benchmark digest of a sweep, as a list of tagged ints: the
    count and xor of every census depth recorded (the floor up), the fully
    clean count, the distance histogram, and the listed powers as offsets
    from the line's start root.  Independent of K and of how the window is
    cut into launches (P6, P7).  `bench` sweeps the benchmark classes (P8)."""
    keep = e.bench
    e.bench = bench
    try:
        c = e.sweep(L, lo, hi)
    finally:
        e.bench = keep
    r0 = ref_root(L)
    out = []
    for d in sorted(c["cnt"]):
        out.append((1 << 200) | (d << 128) | c["cnt"][d])
        out.append((2 << 200) | (d << 128) | c["xor"][d])
    out.append((3 << 200) | c["full"])
    for d in sorted(c["dist"]):
        out.append((4 << 200) | (d << 128) | c["dist"][d])
    for r, d in c["emit"]:
        out.append((5 << 200) | (((r - r0) & MASK64) << 8) | d)
    return out


def debug_prefixes(e, L, lo, hi, K):
    """For the gate P2: run the device planner's classify over the cells of
    [lo, hi) (one chunk) with its per-thread dump on, and return
    {(first root of the block, one past its last): (T, Pc)} for every block
    (or sub-block) the window touches -- the device's own exact-limb
    prefixes."""
    P10K = 10 ** K
    subk = L.u < K
    cpb = 1 if subk else 10 ** (L.u - K)
    Gf, Gl = lo // P10K, (hi - 1) // P10K
    C0 = Gf - Gf % cpb
    ncell = Gl + 1 - C0
    nsub = 10 ** (K - L.u) if subk else 1
    upow = 10 ** L.u if subk else cpb * P10K
    Dr = len(str(last_root(L) + 1))
    NR = max(1, -(-Dr // 9))
    NP = -(-L.N // 9)
    topd = L.N - 9 * (NP - 1)
    mod = e.module(L.e, K, NR, NP, 0)
    cb = cp.asarray(Engine._limbs(C0 * P10K, max(NR, 3)))
    d_dlo = cp.asarray(Engine._limbs(first_root(L), NR))
    d_dhi1 = cp.asarray(Engine._limbs(last_root(L), NR))
    nthr = ncell * nsub
    dbg = cp.full(nthr * 11, -1, dtype=cp.int32)
    z32 = cp.zeros(2048, dtype=cp.uint32)
    z16 = cp.zeros(1, dtype=cp.uint16)
    z8 = cp.zeros(1024, dtype=cp.uint8)
    stats = cp.zeros(2, dtype=cp.uint32)
    wf_rel, wf_l = lo // P10K - C0, lo % P10K
    wl_rel, wl_l = (hi - 1) // P10K - C0, (hi - 1) % P10K + 1
    # mode "union" with every present mask infeasible (uU all zero): the
    # kernel dumps every block's prefix and emits nothing
    mod["classify"]((-(-nthr // 256),), (256,),
                    (np.uint64(nthr), np.uint32(nsub), np.int32(1 if subk else 0),
                     np.uint64(upow), np.uint64(cpb), cb, d_dlo, d_dhi1,
                     np.int32(L.N), np.int32(topd), np.int32(L.n),
                     np.int32(L.k), np.int32(0), np.int32(0),
                     np.uint32(C0 % 9), np.uint64(wf_rel), np.uint32(wf_l),
                     np.uint64(wl_rel), np.uint32(wl_l), z32, z16, z16, z16,
                     z32, z32, cp.zeros(1024, dtype=cp.uint16), z8, z8,
                     np.int32(0), z32, z32, z32, np.uint64(0), stats, dbg,
                     np.uint64(0), np.uint64(0)))
    d = dbg.get().reshape(-1, 11)
    out = {}
    for t in range(nthr):
        if d[t, 0] < 0:
            continue
        rel, j = divmod(t, nsub)
        G = C0 + rel
        if subk:
            b = G * P10K + j * 10 ** L.u
            U = 10 ** L.u
        else:
            b = (G - G % cpb) * P10K
            U = cpb * P10K
        bl, bh = max(b, first_root(L)), min(b + U, last_root(L) + 1)
        out[(bl, bh)] = (int(d[t, 0]), [int(x) for x in d[t, 1:]])
    return out


# ------------------------------------------------------------------ gates
def _cpu():
    import balanced_search
    return balanced_search


def g_tables(e):
    C = _cpu()
    import random
    rng = random.Random(17)
    # the walk's mod 10^K (round 17), emulated with its bounds asserted (the
    # quotient never over, the remainder inside 32 bits, at most three
    # corrections), at the extremes and at random, for every K
    worst = {}
    for K in range(1, 10):
        m = 10 ** K
        xs = [0, 1, m - 1, m, m * m, m * m + m, m * m + m - 1,
              (m - 1) * (m - 1) + m - 1] + \
             [rng.randrange(0, m * m + m + 1) for _ in range(20000)]
        for x in xs:
            r, c = modk_emulate(x, K)
            if r != x % m:
                return False, f"P1: modk K={K} x={x}"
            worst[K] = max(worst.get(K, 0), c)
    if max(worst.values()) < 1:
        return False, "P1: modk never needed a correction (a vacuous check)"
    n = 0
    for ee in (2, 3, 4, 5):
        for F in ([0], [0, 1], [0, 1, 2], [9], [3, 7], [], [0, 5, 8],
                  [1, 2, 3, 4], [5, 6, 7, 8, 9]):
            am = sum(1 << d for d in range(10) if d not in F)
            for k in range(1, 7):
                if e.wheel(am, k, ee).get().tolist() != C.wheel(F, k, ee):
                    return False, f"P1: wheel e={ee} F={F} k={k}"
                n += 1
    # the layout: every residue exactly once, in its (j, lambda) group
    am = sum(1 << d for d in (1, 2, 4, 5, 7, 8))
    W = e.wheel(am, 7, 4).get()
    tab, wgrp, pad, ntab = e.layout(am, 7, 4, 9, True, 4)
    t = tab.get()[:ntab]
    g = np.repeat(wgrp.get(), 32)[:ntab]
    live = t != DEAD
    if sorted(t[live].tolist()) != sorted(W.tolist()):
        return False, "P1: the layout lost or duplicated residues"
    if not np.all(((t[live] // 10 ** 4) * 9 + t[live] % 9) == g[live]):
        return False, "P1: a residue outside its (j, lambda) group"
    return True, (f"P1: the device-grown wheel equals the CPU engine's "
                  f"power-every-residue wheel for e = 2..5, nine digit sets, "
                  f"k = 1..6 ({n} tables); a laid-out wheel holds every "
                  f"residue once, in its (j, lambda) group")


def _p2_windows():
    import random
    rng = random.Random(552099)
    C = _cpu()
    W = list(C.gate_windows())[::3]
    for fam, n, k in (("A052093", 12, 6), ("A054212", 13, 7),
                      ("A052071", 11, 5), ("A052093", 12, 7),
                      ("A054212", 11, 7)):
        L = spec(fam, n, k)
        lo, hi = first_root(L), last_root(L)
        for _ in range(3):
            x = rng.randrange(lo, hi - 10 ** 8)
            W.append((L, x, x + 3 * 10 ** 7))
        W.append((L, lo, lo + 3 * 10 ** 7))
        W.append((L, hi - 3 * 10 ** 7, hi + 1))
    return W


def g_regions(e):
    """P2: the device planner's prefixes (exact limb powers of every block's
    first and last root) equal the CPU engine's integer ones, block by block,
    and the host's string tail lengths agree."""
    C = _cpu()
    nb = 0
    for L, lo, hi in _p2_windows():
        K = e.choose_K(L, lo, hi)
        got = debug_prefixes(e, L, lo, hi, K)
        for (bl, bh), (T, Pc) in got.items():
            R = C.region(L, bl, bh)
            if (T, Pc) != (R.T, R.Pc):
                return False, (f"P2: {L} block [{bl},{bh}) device "
                               f"T={T} Pc={Pc} vs CPU T={R.T} Pc={R.Pc}")
            if region_T(L, bl, bh) != R.T:
                return False, f"P2: host string T at {L} [{bl},{bh})"
            nb += 1
    return True, (f"P2: the device planner's block prefixes equal the CPU "
                  f"engine's integer ones on {nb:,} blocks and sub-blocks (the "
                  f"oracle windows, and the ends and random heights of five "
                  f"day-long lengths), and the host's string tail lengths agree")


def g_small_parity(e):
    """P3: every oracle-checked window, every depth the wheel lets through."""
    C = _cpu()
    keep = e.rec_floor
    e.rec_floor = 0
    try:
        n_w = n_full = 0
        for L, lo, hi in C.gate_windows():
            g = e.sweep(L, lo, hi)
            c = C.census(L, lo, hi)
            fl = max(g["floor"] or 0, c["floor"] or 0)
            ok, msg = C.compare(g, c, fl)
            if not ok:
                return False, f"P3: {L} [{lo},{hi}): {msg}"
            n_w += 1
            n_full += g["full"]
    finally:
        e.rec_floor = keep
    return True, (f"P3: the GPU census equals the CPU engine's (itself equal "
                  f"to the oracle's, C3) on all {n_w} oracle windows, at every "
                  f"depth from 2K up: {n_full:,} fully clean pairs, their "
                  f"distances and the listed ones")


def parity_windows():
    """Populated windows at the campaigns' heights: the starts of the
    day-long lengths (prefixes of few digits: many sets per block), random
    heights inside them, around the published terms, and A052099's windows
    below its starts, at the tops of its ranges and around a(5)..a(7)."""
    import balanced_reference as ref
    import random
    rng = random.Random(1052099)
    W = []
    for n, w in ((8, 1500000), (9, 2500000), (10, 2500000)):
        L = spec("A052099", n)
        r0 = ref_root(L)
        W.append((L, r0 - w, r0))
        hi = last_root(L) + 1
        W.append((L, hi - w, hi))
    for n, rt, w in ((5, 1000024959196, 300000),
                     (6, 316227783924457485, 300000),
                     (7, 1000000005555931616347756, 600000)):
        W.append((spec("A052099", n), rt - w, rt + 1000))
    for n, nb in ((4, 3), (5, 2)):
        L = spec("A052099", n)
        u = 10 ** L.u
        b = ref_root(L) // u + 2
        W.append((L, b * u, (b + nb) * u))
    for fam, n, k, w in (("A052093", 12, 6, 400000), ("A054212", 13, 7, 400000),
                         ("A052071", 11, 5, 400000), ("A052093", 8, 6, 400000),
                         ("A054212", 11, 7, 400000)):
        L = spec(fam, n, k)
        r0 = ref_root(L)
        W.append((L, r0, r0 + w))
        x = rng.randrange(r0, last_root(L) - 10 ** 7)
        W.append((L, x, x + 3 * 10 ** 6))
    for fam, n in (("A052093", 7), ("A054212", 10), ("A054212", 9),
                   ("A052071", 9), ("A052071", 8)):
        L, rt = ref.term_line(fam, n)
        W.append((L, rt - 1500000, rt + 1000))
    return W


def g_big_parity(e):
    """P4: the populated windows, every depth from 2K up (rec_floor 0) and
    the production census from each line's floor."""
    C = _cpu()
    tot = {"deep": 0, "full": 0}
    for L, lo, hi in parity_windows():
        c = C.census(L, lo, hi)
        keep = e.rec_floor
        e.rec_floor = 0
        try:
            g0 = e.sweep(L, lo, hi)
        finally:
            e.rec_floor = keep
        g1 = e.sweep(L, lo, hi)
        ok, msg = C.compare(g0, c, max(g0["floor"] or 0, c["floor"] or 0))
        if not ok:
            return False, f"P4: {L} [{lo},{hi}) all depths: {msg}"
        ok, msg = C.compare(g1, c, max(g1["floor"] or 0, c["floor"] or 0))
        if not ok:
            return False, f"P4: {L} [{lo},{hi}) census: {msg}"
        tot["deep"] += sum(v for d, v in g1["cnt"].items() if d >= L.floor)
        tot["full"] += g1["full"]
    ok = tot["deep"] > 10000 and tot["full"] > 1000
    return ok, (f"P4: populated parity with the CPU engine on "
                f"{len(parity_windows())} windows (A052099 below its starts, "
                f"the tops of its ranges and around a(5)..a(7); the starts and "
                f"random heights of five same-frequency day-long lengths; "
                f"around five published terms): {tot['deep']:,} pairs clean "
                f"to their line's floor, {tot['full']:,} fully clean, "
                f"identical at every depth")


def g_terms(e):
    """P5: the published terms are the least term in a window holding each,
    and the sweeps over every line of small n reach exactly a(n), with no
    term on a shorter line."""
    import balanced_reference as ref
    for n in range(4, 8):
        L = spec("A052099", n)
        rt = math.isqrt(ref.KNOWN["A052099"][n])
        c = e.sweep(L, rt - 10 ** 6, rt + 10 ** 5)
        hits = [r for r, d in c["emit"] if d == 0]
        if hits[:1] != [rt]:
            return False, f"P5: A052099 a({n}) window gave {hits[:3]}"
    for n in range(2, 7):
        L = spec("A052099", n)
        rt = math.isqrt(ref.KNOWN["A052099"][n])
        c = e.sweep(L, ref_root(L), rt + 1)
        if [r for r, d in c["emit"] if d == 0] != [rt]:
            return False, f"P5: A052099 a({n}) from the start"
    done = []
    for fam in ("A052093", "A054212", "A052071"):
        for n in sorted(ref.KNOWN[fam]):
            if n < 2:
                continue
            L, rt = ref.term_line(fam, n)
            c = e.sweep(L, rt - 10 ** 6, rt + 10 ** 5)
            hits = [r for r, d in c["emit"] if d == 0]
            if hits[:1] != [rt]:
                return False, f"P5: {fam} a({n}) window gave {hits[:3]}"
            if rt - ref_root(L) < 10 ** 8:
                for k in range(1, L.k):
                    Lk = spec(fam, n, k)
                    ck = e.sweep(Lk, ref_root(Lk), last_root(Lk) + 1)
                    if any(d == 0 for _r, d in ck["emit"]):
                        return False, f"P5: {fam} n={n} term on k={k}"
                c = e.sweep(L, ref_root(L), rt + 1)
                if [r for r, d in c["emit"] if d == 0] != [rt]:
                    return False, f"P5: {fam} a({n}) from its start"
                done.append(f"{fam} a({n})")
    return True, ("P5: every published term is the least term in a window "
                  "holding it; A052099 a(2)..a(6) and " + ", ".join(done)
                  + " are reached over every line of their n from the starts, "
                  "with no term before them")


def g_split(e):
    """P6: a window swept whole equals it cut at arbitrary points, equals it
    in host chunks of 7 cells, and equals it on an engine whose queue
    overflows (every launch then splits and is redone) and whose key buffer
    forces the planner to split its chunks -- at A052099's a(10) and at
    A054212's 91-digit length, both in their benchmark classes."""
    C = _cpu()
    out = []
    # (line, offset, width, the small engine's queue, its key buffer, the
    # share of the window it sweeps): a mode-"set" launch is one digit set's,
    # so its queue load is small and only a tiny queue overflows
    for L, a, w, sq, sk, frac in (
            (spec("A052099", 10), 2 * 10 ** 14 - 12345, 10 ** 12 + 7,
             NPART * 4096, 1 << 15, 5),
            # (a K = 9 cell is 10^4 sub-blocks: the key buffer must hold one
            # cell's keys and split a window's -- round 18)
            (spec("A054212", 13, 7), 15 * 10 ** 16, 3 * 10 ** 11,
             NPART * 4096, 1 << 17, 1)):
        r0 = ref_root(L)
        lo, hi = r0 + a, r0 + a + w
        keep = e.bench
        e.bench = True
        try:
            whole = e.sweep(L, lo, hi)
            cuts = sorted({lo, hi, lo + 1, lo + 10 ** 9 + 3,
                           lo + 3 * (hi - lo) // 7 + 99,
                           (lo // 10 ** 10 + 37) * 10 ** 10, hi - 5})
            cuts = [x for x in cuts if lo <= x <= hi]
            acc = C.new_census()
            for x, y in zip(cuts, cuts[1:]):
                C.merge(acc, e.sweep(L, x, y))
            ok1, m1 = C.compare(whole, acc, L.floor)
            keepc = e.chunk_cells
            e.chunk_cells = 7
            try:
                chunked = e.sweep(L, lo, hi)
            finally:
                e.chunk_cells = keepc
            okc, mc = C.compare(whole, chunked, L.floor)
            small = Engine(qcap=sq, q_guard=6.0, bench=True, keycap=sk,
                           table_budget=1 << 30)
            b2 = small.sweep(L, lo, lo + (hi - lo) // frac)
            a2 = e.sweep(L, lo, lo + (hi - lo) // frac)
            ok2, m2 = C.compare(a2, b2, L.floor)
            redo = small.stats["overflow_redo"]
            splits = small.stats["splits"] > 0
            del small
        finally:
            e.bench = keep
        n_c = sum(whole["cnt"].values())
        # A052099's drill overflows the queue (the redo path is the same in
        # both modes); the fifth powers' splits the planner's key buffer
        need = (redo > 0) if L.mode == "union" else splits
        if not (ok1 and okc and ok2 and need and n_c > 0):
            return False, (f"P6: {L}: cuts {m1}; chunks {mc}; small engine "
                           f"{m2}; redo {redo}; census {n_c}")
        out.append(f"{L.fam} n={L.n}: {n_c:,} census pairs, {redo} overflow "
                   f"redos{', key splits' if splits else ''}")
    return True, ("P6: windows swept whole equal them cut at arbitrary points, "
                  "swept in chunks of 7 cells, and on an engine whose queue "
                  "overflows and whose key buffer splits its chunks (" +
                  "; ".join(out) + ")")


def g_alt_wheel(e):
    """P7: the census does not depend on the wheel depth: K, K-1 and K-3
    give the identical census from the floor up -- at A052099's a(8)
    opening and in the benchmark classes at a(9), a(10) and at the
    same-frequency day-long lengths (where K - 3 falls below the census
    block's digits, so the blocks become unions of cells)."""
    C = _cpu()
    outs = []
    keep = e.bench
    try:
        for L, a, w, bc in ((spec("A052099", 8), -4 * 10 ** 10, 4 * 10 ** 10, 0),
                            (spec("A052099", 9), 45 * 10 ** 12, 4 * 10 ** 10, 1),
                            (spec("A052099", 10), 4 * 10 ** 14, 4 * 10 ** 10, 1),
                            (spec("A052093", 12, 6), 2 * 10 ** 17, 2 * 10 ** 11, 1),
                            (spec("A054212", 13, 7), 10 ** 17, 5 * 10 ** 10, 1),
                            (spec("A052071", 11, 5), 2 * 10 ** 17, 2 * 10 ** 11, 1)):
            e.bench = bool(bc)
            r0 = ref_root(L)
            lo, hi = r0 + a, r0 + a + w
            K = e.choose_K(L, lo, hi)
            base = e.sweep(L, lo, hi)
            for k2 in (K - 1, K - 3):
                alt = e.sweep(L, lo, hi, K=k2)
                ok, msg = C.compare(base, alt, L.floor)
                if not ok:
                    return False, f"P7: {L} K={K} vs {k2}: {msg}"
            outs.append(f"{L.fam} n={L.n}: K = {K}, {K - 1}, {K - 3}, "
                        f"{sum(base['cnt'].values()):,} pairs")
    finally:
        e.bench = keep
    return True, ("P7: the census from the floor is identical at three wheel "
                  "depths (" + "; ".join(outs) + ")")


def g_bench_class(e):
    """P8: the benchmark classes give the CPU engine's census exactly on
    populated windows inside the real search regions, and list no term."""
    C = _cpu()
    keep = e.bench
    tot = 0
    try:
        e.bench = True
        for L, a, w in ((spec("A052099", 10), 10 ** 14 + 12345, 8000000),
                        (spec("A052099", 9), 45 * 10 ** 12, 8000000),
                        (spec("A054212", 13, 7), 10 ** 17, 4000000),
                        (spec("A052093", 12, 6), 0, 1000000),
                        (spec("A052071", 11, 5), 0, 1000000),
                        (spec("A054212", 11, 7), 3 * 10 ** 14, 4000000)):
            r0 = ref_root(L)
            g = e.sweep(L, r0 + a, r0 + a + w)
            c = C.census(L, r0 + a, r0 + a + w, bench=True)
            ok, msg = C.compare(g, c, max(g["floor"] or 0, c["floor"] or 0))
            if not ok:
                return False, f"P8: {L} offset {a}: {msg}"
            if any(d == 0 for _r, d in g["emit"]):
                return False, "P8: a term listed in the benchmark classes"
            tot += sum(g["cnt"].values())
    finally:
        e.bench = keep
    return tot > 0, (f"P8: the benchmark classes equal the CPU engine's census "
                     f"on six populated windows inside the real searches "
                     f"(A052099 a(9), a(10); fourth, fifth powers and cubes at "
                     f"their day-long lengths; {tot:,} census pairs), and list "
                     f"no term")


def g_backoff(e):
    """P9 (round 18): the K = 9 back-off.  An engine whose table budget
    holds one wheel thrashes at K = 9; its sweep is abandoned, redone at
    K = 8 and gives the census of an ordinary sweep; the line then stays at
    K = 8 for the back-off, and a clean K = 9 sweep elsewhere resets it.
    And the cell list: a window with no listed cell sweeps empty."""
    C = _cpu()
    L = spec("A054212", 13, 7)
    r0 = ref_root(L)
    lo, hi = r0 + 15 * 10 ** 16, r0 + 15 * 10 ** 16 + 3 * 10 ** 11
    keep = e.bench
    try:
        e.bench = True
        if e.choose_K(L, lo, hi) != 9:
            return False, "P9: the drill's window does not choose K = 9"
        base = e.sweep(L, lo, hi, K=8)
        small = Engine(bench=True, table_budget=1)
        small.k9_min_s = 0.0                  # trip on the first eviction
        got = small.sweep(L, lo, hi)
        ok, msg = C.compare(base, got, L.floor)
        off, back = small._k9.get(L, (0, 0))
        tripped = small.stats["k9_backoffs"]
        small.sweep(L, lo, hi)                 # one of the back-off's K = 8 sweeps
        off2 = small._k9.get(L, (0, 0))[0]
        del small
    finally:
        e.bench = keep
    n_c = sum(base["cnt"].values())
    if not (ok and tripped == 1 and off == back // 2 and off2 == off - 1
            and n_c > 0):
        return False, (f"P9: census {msg}; back-offs {tripped}; sweeps left "
                       f"{off} then {off2} (back {back})")
    return True, (f"P9: a K = 9 sweep that thrashes (table budget of one "
                  f"wheel) is abandoned and redone at K = 8 with the census "
                  f"of an ordinary sweep ({n_c:,} pairs); the line then runs "
                  f"{off} sweeps at K = 8, counting down")


GPU_GATES = (g_tables, g_regions, g_small_parity, g_big_parity, g_terms,
             g_split, g_alt_wheel, g_bench_class, g_backoff)


def selftest(e=None, only=None):
    if not available():
        print("FAIL P0: no CUDA device -- this campaign runs on the GPU")
        return False
    e = e or Engine()
    ok = True
    for g in GPU_GATES:
        if only and g.__name__ not in only:
            continue
        t0 = time.time()
        good, msg = g(e)
        print(("PASS " if good else "FAIL ") + msg +
              f" [{time.time() - t0:.0f}s]", flush=True)
        ok = ok and good
    return ok


if __name__ == "__main__":
    from huntlib import shutdown
    sys.exit(shutdown.graceful(lambda: 0 if selftest() else 1))
