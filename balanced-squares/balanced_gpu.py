# balanced_gpu.py -- THE GPU ENGINE for A052099 (the engine that hunts).
#
# A052099: smallest nonzero square with n distinct digits each occurring
# exactly n times.  The roots are scanned upward from ceil(sqrt(start(n)));
# the first root whose square is a term gives a(n).
#
# THE MATHEMATICS IT USES (README, "The mathematics of the engine"):
#
#   1. Every square in a block of roots shares the decimal prefix of the
#      block's first and last squares.  A digit the prefix already uses n
#      times is EXHAUSTED: the tail below the prefix cannot contain it.  In
#      the start regions of n = 8, 9, 10 the exhausted digits are 0 and 1
#      (and 2 at n = 9, 10), so a tail digit is allowed with probability
#      0.8 or 0.7 -- the lever.
#   2. The lowest j digits of a square depend only on the root mod 10^j.
#      So the roots are written r = G * 10^K + l, and l runs over a WHEEL:
#      the residues mod 10^K whose square's lowest K digits avoid the
#      exhausted digits (about 0.80 * 0.7^K of them when 0, 1, 2 are
#      exhausted), built digit by digit on the device.
#   3. The next K digits, positions K .. 2K-1, are those of
#      (2*G*l + floor(l^2 / 10^K)) mod 10^K -- they depend on G only mod
#      10^K, and stepping G by s adds 2*s*l mod 10^K.  Stage 2 walks G with
#      one addition and one chunk-table test of K digits per root.
#   4. At n = 9 and n = 10 the digit sum fixes the square to 0 mod 9, so
#      the root is 0 mod 3: G steps by 3 in the class G = -l mod 3.  (In
#      general the block's possible digit sets give the allowed classes.)
#   5. The roots that pass 2K clean digits are compacted into a queue and
#      stage 3 squares each one in base-10^9 limbs (only the limbs below
#      the prefix), finds its CLEAN DEPTH (the first exhausted digit from
#      the units digit, or the whole tail) and, for a fully clean tail, its
#      digit counts and its DISTANCE from a term.  Distance 0 is a term.
#
# The census it reports (the same dict as balanced_search.census): per
# clean depth from 2K up, the count and the xor of the root offsets from
# ceil(sqrt(start(n))) mod 2^64; the fully clean count; the distances; and
# the fully clean squares at distance <= 1, listed.  Each root is judged by
# the region of the aligned census block holding it (balanced_reference.
# REGION_DIGITS), so a census does not depend on how a sweep was cut up.
#
# Independence (CLAUDE.md rule 3): this file never imports the CPU engine
# or calls the oracle for a count; its region derivation, wheel and digit
# tests are its own.  The CPU engine and the oracle meet it only in gates.

import functools
import itertools
import math
import os
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))

from balanced_reference import REGION_DIGITS, CENSUS_FLOOR   # noqa: E402

try:
    import cupy as cp
    _CUPY_ERR = None
except Exception as _e:                                      # pragma: no cover
    cp = None
    _CUPY_ERR = _e

import numpy as np                                           # noqa: E402

MASK64 = (1 << 64) - 1
ENGINE_VERSION = "v2"
K_MAX = 9                 # the wheel depth cap (stage 2 keeps w in a u32)
TABLE_MAX = 1 << 27       # wheel entries a table may hold (512 MiB of u32)
QCAP = 1 << 28            # stage-3 queue entries (2 GiB of u64; round 5)
NPART = 256               # ... in this many partitions, one counter each
Q_GUARD = 0.60            # a launch's EXPECTED queue may fill this much

EMIT_MAX = 1
# stage 2.5 is on only where stage 2 lets this many roots through or more.
# Measured paired 2026-11-29 (OPTIMIZATION_LOG.md rounds 4 and 7): before
# stage 3 had its cheap pass, 2.5 cost 6% at a(10) (0, 1, 2 exhausted: 4%
# pass stage 2) and won 1.49x at a(9)'s long stretch (0, 1 exhausted: 13%);
# with the cheap pass it costs 5% there too, and still wins 1.32x on the
# a(7) canary sweep (0 exhausted: 39% pass)
C25_MIN_PASS = 0.25
EMIT_CAP = 1 << 16
CHUNK_BLOCKS = 1024         # census blocks a host chunk (round 10)
DIST_TOP = 63
NHIST = 128


def available():
    if cp is None:
        return False
    try:
        return cp.cuda.runtime.getDeviceCount() > 0
    except Exception:
        return False


# --------------------------------------------------------------- regions
def first_root(n):
    return math.isqrt(10 ** (n * n - 1) - 1) + 1


def last_root(n):
    return math.isqrt(10 ** (n * n) - 1)


def ref_root(n):
    """ceil(sqrt(start(n))), the origin of every offset in a census."""
    if n == 1:
        return 1
    s = "1" + "0" * n + "1" * (n - 1) + "".join(str(d) * n
                                                 for d in range(2, n))
    return math.isqrt(int(s) - 1) + 1


def block_bounds(n, r):
    u = 10 ** REGION_DIGITS[n]
    b = r // u
    return max(b * u, first_root(n)), min((b + 1) * u, last_root(n) + 1)


class Reg:
    """A block's facts: tail length T, prefix counts Pc, exhausted digits F
    (as a 10-bit mask), allowed root classes mod 3 (a 3-bit mask)."""
    __slots__ = ("n", "T", "Pc", "Fmask", "L1mask", "cmask", "feasible")

    def key(self):
        return (self.n, self.T, tuple(self.Pc), self.Fmask, self.L1mask,
                self.cmask)


def region(n, lo, hi):
    N = n * n
    a = "%d" % (lo * lo)
    b = "%d" % ((hi - 1) * (hi - 1))
    if len(a) != N or len(b) != N:
        raise ValueError("block leaves the n^2-digit range")
    P = os.path.commonprefix([a, b])
    Pc = tuple(P.count(c) for c in "0123456789")
    Fmask, L1mask, cmask, feasible = _derive(n, Pc)
    R = Reg()
    R.n, R.T, R.Pc = n, N - len(P), list(Pc)
    R.Fmask, R.L1mask, R.cmask, R.feasible = Fmask, L1mask, cmask, feasible
    return R


@functools.lru_cache(maxsize=65536)
def _derive(n, Pc):
    """From a prefix's digit counts: the exhausted digits (M = 0), the
    digits with one occurrence left (M = 1, a second one ends the clean
    depth: balanced_reference.clean_depth), the root classes mod 3 some
    digit set allows, and whether any digit set is possible at all.
    Cached on the counts: the host computes thousands of blocks a segment
    and their prefixes repeat a handful of count vectors."""
    need = [d for d in range(10) if Pc[d]]
    free = [d for d in range(10) if not Pc[d]]
    M = [0] * 10
    cmask = 0
    feasible = False
    k = n - len(need)
    if k >= 0 and all(Pc[d] <= n for d in need):
        for chosen in itertools.combinations(free, k):
            S = need + list(chosen)
            t = (n * sum(S)) % 9
            if t not in (0, 1, 4, 7):
                continue
            feasible = True
            for d in S:
                M[d] = max(M[d], n - Pc[d])
            for r in range(9):
                if r * r % 9 == t:
                    cmask |= 1 << (r % 3)
    Fmask = sum(1 << d for d in range(10) if M[d] == 0)
    L1mask = sum(1 << d for d in range(10) if M[d] == 1)
    return Fmask, L1mask, cmask, feasible


# ---------------------------------------------------------------- tables
def _chunk_tables(Fmask):
    """For every 3-digit chunk 000..999 (leading zeros are digits): a
    1000-bit 'clean' bitmap (32 words) and the position (0, 1, 2) of its
    lowest exhausted digit, 3 if clean."""
    bits = np.zeros(32, dtype=np.uint32)
    fpos = np.full(1024, 3, dtype=np.uint8)
    for c in range(1000):
        ds = (c % 10, c // 10 % 10, c // 100)
        f = 3
        for i, d in enumerate(ds):
            if Fmask >> d & 1:
                f = i
                break
        fpos[c] = f
        if f == 3:
            bits[c >> 5] |= np.uint32(1 << (c & 31))
    return bits, fpos


_T45 = {}


def _t45_table(Fmask):
    """Clean bitmaps of every 4-digit chunk (313 words) and every 5-digit
    chunk (3125 words), leading zeros counted, for the CH45 test."""
    t = _T45.get(Fmask)
    if t is not None:
        return t
    bad = np.array([(Fmask >> d) & 1 for d in range(10)], dtype=bool)

    def bits(k):
        v = np.arange(10 ** k)
        ok = np.ones(10 ** k, dtype=bool)
        for _ in range(k):
            ok &= ~bad[v % 10]
            v //= 10
        words = np.zeros(-(-10 ** k // 32), dtype=np.uint64)
        idx = np.nonzero(ok)[0]
        np.bitwise_or.at(words, idx >> 5, (np.uint64(1) << (idx & 31).astype(np.uint64)))
        return words.astype(np.uint32)
    t = np.concatenate([bits(4), bits(5)])
    assert t.size == 313 + 3125
    _T45[Fmask] = t
    return t


def _l1_table(l1a, l1b):
    """For every 3-digit chunk: how many times it holds the one-left digit
    l1a (bits 0-3) and l1b (bits 4-7); 10 means none."""
    t = np.zeros(1024, dtype=np.uint8)
    for c in range(1000):
        ds = (c % 10, c // 10 % 10, c // 100)
        t[c] = sum(1 for d in ds if d == l1a) | (sum(1 for d in ds
                                                      if d == l1b) << 4)
    return t


def _allowed_digit(Fmask):
    for d in range(10):
        if not Fmask >> d & 1:
            return d
    return None


# ----------------------------------------------------------- the kernels
# Engine v2.  A launch is a LIST OF RUNS -- maximal stretches of consecutive
# feasible census blocks with the same exhausted digits -- and every thread
# (one wheel residue l) walks all of them.  A run is a stretch of cells of
# 10^K roots; a queue entry is (cell index from the sweep's base cell) << 30
# | l, and stage 3 reads the block of each entry (its tail length and prefix
# counts) from a per-block table.
_SRC = r"""
#define P10K   %(P10K)uu
#define KD     %(K)d
#define NR     %(NR)d
#define NLS    %(NLS)d
#define STRIDE %(STRIDE)d
#define CMASK  %(CMASK)d
#define EMIT_MAX %(EMIT_MAX)d
#define DIST_TOP %(DIST_TOP)d
#define NN     %(N)d
#define WPAD   %(WPAD)uu
#define C25    %(C25)d
#define C25MOD %(C25MOD)uu
#define C25PAD %(C25PAD)uu
#define SCAN0  %(SCAN0)d
#define BCLASS %(BCLASS)d
#define NPART  %(NPART)d
#define BLOCK  %(BLOCK)d
#define NL1    %(NL1)d
#define L1MASK %(L1MASK)d
#define FMASK  %(FMASK)d
#define CH45   %(CH45)d
#define CHD    %(CHD)d
#define CHL    %(CHL)d
#define CHK0   %(CHK0)d
#define CP2    %(CP2)d
typedef unsigned long long u64;
typedef unsigned int u32;
#define LMASK 0x3FFFFFFFull

__device__ __forceinline__ u32 clean9(const u32* sft, u32 x)
{
    // all nine digits of x (leading zeros are digits) avoid the exhausted
    // ones: three 3-digit chunks against a 1000-bit table in shared memory
    u32 c0 = x %% 1000u, q = x / 1000u, c1 = q %% 1000u, c2 = q / 1000u;
    return (sft[c0 >> 5] >> (c0 & 31)) & (sft[c1 >> 5] >> (c1 & 31))
         & (sft[c2 >> 5] >> (c2 & 31)) & 1u;
}

__device__ __forceinline__ u32 clean9c(const u32* sft,
    const unsigned char* sl1, u32 x, u32* cnt)
{
    // clean9, and the occurrences of the (up to two) digits with one left,
    // added into *cnt as two 4-bit fields (a chunk holds at most 3 of each)
    u32 c0 = x %% 1000u, q = x / 1000u, c1 = q %% 1000u, c2 = q / 1000u;
    *cnt += (u32)sl1[c0] + (u32)sl1[c1] + (u32)sl1[c2];
    return (sft[c0 >> 5] >> (c0 & 31)) & (sft[c1 >> 5] >> (c1 & 31))
         & (sft[c2 >> 5] >> (c2 & 31)) & 1u;
}

extern "C" __global__ void stage2(const u32* __restrict__ tab, u32 ntab,
    const u64* __restrict__ rg, const u32* __restrict__ rg3,
    const u32* __restrict__ rcnt, const u32* __restrict__ rlo,
    const u32* __restrict__ rhi, const u32* __restrict__ rrel, u32 nruns,
    const u32* __restrict__ ftab, const unsigned char* __restrict__ l1tab,
    const u32* __restrict__ t45,
    u64* __restrict__ queue, u64* __restrict__ qcount, u64 qcap,
    u32 ra1, u32 ra2)
{
    __shared__ u32 sft[32];
    // a survivor buffer per warp, flushed to the queue 32 entries at a time:
    // reserving queue slots once per passing iteration made every warp wait
    // a global atomic's round trip at almost every step
    __shared__ u64 sbuf[BLOCK / 32][96];
#if CP2
    __shared__ u64 sbuf2[BLOCK / 32][64];
#endif
#if NL1
    __shared__ unsigned char sl1[1024];
    for (int t = threadIdx.x; t < 1024; t += BLOCK) sl1[t] = l1tab[t];
#endif
    if (threadIdx.x < 32) sft[threadIdx.x] = ftab[threadIdx.x];
#if CH45
    // the nine digits as a 4-digit and a 5-digit chunk: one division, two
    // lookups (a variant measured in OPTIMIZATION_LOG.md round 6)
    __shared__ u32 st45[313 + 3125];
    for (int t = threadIdx.x; t < 313 + 3125; t += BLOCK) st45[t] = t45[t];
#endif
    __syncthreads();
    const u32 lane = threadIdx.x & 31u, wid = threadIdx.x >> 5;
    const u32 below = (1u << lane) - 1u;
    const u32 i = blockIdx.x * BLOCK + threadIdx.x;
    // no early return: every lane runs the warp's longest walk (predicated),
    // so the buffer is filled and flushed by the whole warp
    const u32 live = (i < ntab) ? 1u : 0u;
    const u32 ent = live ? tab[i] : 0u;
    const u32 l = ent & (u32)LMASK;      // the residue; bits 30, 31: the
#if NL1                                  // one-left digits its low K show
    const u32 tcnt = ((ent >> 30) & 1u) | ((ent >> 31) << 4);
#endif
    const u32 part = blockIdx.x & (NPART - 1);
    u64* qp = queue + (u64)part * qcap;
    const u32 a1 = (u32)(((u64)l * l) / P10K);          // floor(l^2 / 10^K)
    const u64 twosl = (u64)(2 * STRIDE) * l;
    const u32 dw = (u32)(twosl %% P10K);
#if C25
    const u32 qs = (u32)(twosl / P10K);
#endif
    u32 bc = 0;                          // warp-uniform: entries buffered
    u32 bc2 = 0;                         // ... and past the cheap pass
    for (u32 run = 0; run < nruns; run++) {
        // this lane's first and last cell of the run (offsets in the run):
        // the run's first cell holds only l >= rlo, its last only l < rhi
        const u32 rc = rcnt[run];
        u32 gmin = (l >= rlo[run]) ? 0u : 1u;
        int gmaxs = (l < rhi[run]) ? (int)rc - 1 : (int)rc - 2;
#if STRIDE == 3
        {   // r = G 10^K + l = 0 mod 3 and 10^K = 1 mod 3: G = -l mod 3
            // BCLASS 0 in production; a benchmark sweeps a class no term
            // can be in (r = 1 mod 3 at n = 9, 10) with the same work
            u32 want = (BCLASS + 3u - l %% 3u) %% 3u;
            u32 cur = (rg3[run] + gmin) %% 3u;
            gmin += (want + 3u - cur) %% 3u;
        }
#endif
        u32 cnt = (live && (int)gmin <= gmaxs)
                ? ((u32)gmaxs - gmin) / STRIDE + 1u : 0u;
        u32 cmax = __reduce_max_sync(0xffffffffu, cnt);
        if (cmax == 0) continue;         // warp-uniform
        // the state at the first cell G: w = (2 G l + a1) mod 10^K (digits
        // K .. 2K-1 of r^2), and for stage 2.5 hi = floor((2 G l + a1) /
        // 10^K) mod 10^K and g2 = G^2 mod 10^K, whose sum mod 10^K is
        // digits 2K .. 3K-1
        u64 G = rg[run] + gmin;          // G mod 10^18
        if (G >= 1000000000000000000ull) G -= 1000000000000000000ull;
        const u32 g = (u32)(G %% P10K);
        const u64 t = 2ull * g * l + a1;
        u32 w = (u32)(t %% P10K);
#if C25
        const u32 gh = (u32)((G / P10K) %% P10K);
        u32 hi = (u32)((2ull * gh * l + t / P10K) %% P10K);
        u32 g2 = (u32)(((u64)g * g) %% P10K);
        u32 dg = (u32)((2ull * STRIDE * g + STRIDE * STRIDE) %% P10K);
#endif
#if STRIDE == 1 && CMASK != 7
        u32 m3 = (rg3[run] + gmin + l %% 3u) %% 3u;
#endif
        const u32 crel0 = rrel[run] + gmin;
        // the walk: pairs of steps with no bound test while every lane has
        // two left, the flush checked after each pair (the buffer holds 96),
        // then a predicated tail (OPTIMIZATION_LOG.md round 6)
        const u32 cmin = __reduce_min_sync(0xffffffffu, cnt);
        u32 j = 0;
        for (; j + 1u < cmin; j += 2u) {
            {
#if NL1
            u32 cnt1 = tcnt;
            u32 ok = clean9c(sft, sl1, w + WPAD, &cnt1);
#else
#if CH45
            u32 ok;
            {
                u32 x = w + WPAD, h = x / 100000u, lo5 = x - h * 100000u;
                ok = (st45[h >> 5] >> (h & 31)) & (st45[313 + (lo5 >> 5)] >> (lo5 & 31)) & 1u;
            }
#else
            u32 ok = clean9(sft, w + WPAD);
#endif
#endif
#if C25
            {
                u32 u = g2 + hi;
                if (u >= P10K) u -= P10K;
#if NL1
                ok &= clean9c(sft, sl1, u %% C25MOD + C25PAD, &cnt1);
#else
                ok &= clean9(sft, u %% C25MOD + C25PAD);
#endif
            }
#endif
#if NL1
            // each digit with one occurrence left: at most one so far
            ok &= ((cnt1 & 15u) <= 1u && (cnt1 >> 4) <= 1u) ? 1u : 0u;
#endif
#if STRIDE == 1 && CMASK != 7
            ok &= (CMASK >> m3) & 1u;
            m3 = (m3 == 2u) ? 0u : m3 + 1u;
#endif
            u32 bal = __ballot_sync(0xffffffffu, ok);
            if (ok)
                sbuf[wid][bc + __popc(bal & below)] =
                    ((u64)(crel0 + (j) * STRIDE) << 30) | l;
            bc += __popc(bal);
            w += dw;
            u32 c = (w >= P10K) ? 1u : 0u;
            if (c) w -= P10K;
#if C25
            hi += qs + c;
            if (hi >= P10K) hi -= P10K;
            g2 += dg;
            if (g2 >= P10K) g2 -= P10K;
            dg += 2 * STRIDE * STRIDE;
            if (dg >= P10K) dg -= P10K;
#endif
            }
            {
#if NL1
            u32 cnt1 = tcnt;
            u32 ok = clean9c(sft, sl1, w + WPAD, &cnt1);
#else
#if CH45
            u32 ok;
            {
                u32 x = w + WPAD, h = x / 100000u, lo5 = x - h * 100000u;
                ok = (st45[h >> 5] >> (h & 31)) & (st45[313 + (lo5 >> 5)] >> (lo5 & 31)) & 1u;
            }
#else
            u32 ok = clean9(sft, w + WPAD);
#endif
#endif
#if C25
            {
                u32 u = g2 + hi;
                if (u >= P10K) u -= P10K;
#if NL1
                ok &= clean9c(sft, sl1, u %% C25MOD + C25PAD, &cnt1);
#else
                ok &= clean9(sft, u %% C25MOD + C25PAD);
#endif
            }
#endif
#if NL1
            // each digit with one occurrence left: at most one so far
            ok &= ((cnt1 & 15u) <= 1u && (cnt1 >> 4) <= 1u) ? 1u : 0u;
#endif
#if STRIDE == 1 && CMASK != 7
            ok &= (CMASK >> m3) & 1u;
            m3 = (m3 == 2u) ? 0u : m3 + 1u;
#endif
            u32 bal = __ballot_sync(0xffffffffu, ok);
            if (ok)
                sbuf[wid][bc + __popc(bal & below)] =
                    ((u64)(crel0 + (j + 1u) * STRIDE) << 30) | l;
            bc += __popc(bal);
            w += dw;
            u32 c = (w >= P10K) ? 1u : 0u;
            if (c) w -= P10K;
#if C25
            hi += qs + c;
            if (hi >= P10K) hi -= P10K;
            g2 += dg;
            if (g2 >= P10K) g2 -= P10K;
            dg += 2 * STRIDE * STRIDE;
            if (dg >= P10K) dg -= P10K;
#endif
            }
            while (bc >= 32u) {
                __syncwarp();
                const u64 v = sbuf[wid][lane];
                u64 va = sbuf[wid][32 + lane];
                u64 vb = sbuf[wid][64 + lane];
                __syncwarp();
                if (lane < bc - 32u) sbuf[wid][lane] = va;
                if (32u + lane < bc - 32u) sbuf[wid][32 + lane] = vb;
                __syncwarp();
                bc -= 32u;
                const u32 valid = 1u;
#if CP2
            {
                // the cheap pass, here on a full warp of survivors (OPTIMIZ-
                // ATION_LOG.md round 11): digits 18..23 from the low three
                // limbs; only what passes goes through DRAM to stage 3
                u32 ok2 = 0;
                if (valid) {
                    const u32 l2 = (u32)(v & LMASK);
                    u32 r1 = ra1 + (u32)(v >> 30), cy = 0;
                    if (r1 >= 1000000000u) { r1 -= 1000000000u; cy = 1u; }
                    const u32 r2 = ra2 + cy;
                    u64 sq = (u64)l2 * l2;
                    sq = 2ull * l2 * r1 + sq / 1000000000ull;
                    sq = 2ull * l2 * r2 + (u64)r1 * r1 + sq / 1000000000ull;
                    const u32 x6 = (u32)(sq %% 1000000000ull) %% 1000000u;
                    const u32 d0 = x6 %% 1000u, d1 = x6 / 1000u;
                    ok2 = (sft[d0 >> 5] >> (d0 & 31)) & (sft[d1 >> 5] >> (d1 & 31)) & 1u;
                }
                u32 bal2 = __ballot_sync(0xffffffffu, ok2);
                if (ok2) sbuf2[wid][bc2 + __popc(bal2 & below)] = v;
                bc2 += __popc(bal2);
                if (bc2 >= 32u) {
                    __syncwarp();
                    u64 base = 0;
                    if (lane == 0) base = atomicAdd(&qcount[part], 32ull);
                    base = __shfl_sync(0xffffffffu, base, 0);
                    u64 w1 = sbuf2[wid][lane];
                    u64 w2 = sbuf2[wid][32 + lane];
                    if (base + lane < qcap) qp[base + lane] = w1;
                    __syncwarp();
                    if (lane < bc2 - 32u) sbuf2[wid][lane] = w2;
                    __syncwarp();
                    bc2 -= 32u;
                }
            }
#else
            {
                u32 bal2 = __ballot_sync(0xffffffffu, valid);
                u64 base = 0;
                if (lane == 0) base = atomicAdd(&qcount[part], (u64)__popc(bal2));
                base = __shfl_sync(0xffffffffu, base, 0);
                if (valid && base + lane < qcap) qp[base + lane] = v;
            }
#endif
            }
        }
        for (; j < cmax; j++) {
            {
#if NL1
            u32 cnt1 = tcnt;
            u32 ok = clean9c(sft, sl1, w + WPAD, &cnt1);
#else
#if CH45
            u32 ok;
            {
                u32 x = w + WPAD, h = x / 100000u, lo5 = x - h * 100000u;
                ok = (st45[h >> 5] >> (h & 31)) & (st45[313 + (lo5 >> 5)] >> (lo5 & 31)) & 1u;
            }
#else
            u32 ok = clean9(sft, w + WPAD);
#endif
#endif
#if C25
            {
                u32 u = g2 + hi;
                if (u >= P10K) u -= P10K;
#if NL1
                ok &= clean9c(sft, sl1, u %% C25MOD + C25PAD, &cnt1);
#else
                ok &= clean9(sft, u %% C25MOD + C25PAD);
#endif
            }
#endif
#if NL1
            // each digit with one occurrence left: at most one so far
            ok &= ((cnt1 & 15u) <= 1u && (cnt1 >> 4) <= 1u) ? 1u : 0u;
#endif
#if STRIDE == 1 && CMASK != 7
            ok &= (CMASK >> m3) & 1u;
            m3 = (m3 == 2u) ? 0u : m3 + 1u;
#endif
            ok &= (j < cnt) ? 1u : 0u;
            u32 bal = __ballot_sync(0xffffffffu, ok);
            if (ok)
                sbuf[wid][bc + __popc(bal & below)] =
                    ((u64)(crel0 + (j) * STRIDE) << 30) | l;
            bc += __popc(bal);
            w += dw;
            u32 c = (w >= P10K) ? 1u : 0u;
            if (c) w -= P10K;
#if C25
            hi += qs + c;
            if (hi >= P10K) hi -= P10K;
            g2 += dg;
            if (g2 >= P10K) g2 -= P10K;
            dg += 2 * STRIDE * STRIDE;
            if (dg >= P10K) dg -= P10K;
#endif
            }
            while (bc >= 32u) {
                __syncwarp();
                const u64 v = sbuf[wid][lane];
                u64 va = sbuf[wid][32 + lane];
                u64 vb = sbuf[wid][64 + lane];
                __syncwarp();
                if (lane < bc - 32u) sbuf[wid][lane] = va;
                if (32u + lane < bc - 32u) sbuf[wid][32 + lane] = vb;
                __syncwarp();
                bc -= 32u;
                const u32 valid = 1u;
#if CP2
            {
                // the cheap pass, here on a full warp of survivors (OPTIMIZ-
                // ATION_LOG.md round 11): digits 18..23 from the low three
                // limbs; only what passes goes through DRAM to stage 3
                u32 ok2 = 0;
                if (valid) {
                    const u32 l2 = (u32)(v & LMASK);
                    u32 r1 = ra1 + (u32)(v >> 30), cy = 0;
                    if (r1 >= 1000000000u) { r1 -= 1000000000u; cy = 1u; }
                    const u32 r2 = ra2 + cy;
                    u64 sq = (u64)l2 * l2;
                    sq = 2ull * l2 * r1 + sq / 1000000000ull;
                    sq = 2ull * l2 * r2 + (u64)r1 * r1 + sq / 1000000000ull;
                    const u32 x6 = (u32)(sq %% 1000000000ull) %% 1000000u;
                    const u32 d0 = x6 %% 1000u, d1 = x6 / 1000u;
                    ok2 = (sft[d0 >> 5] >> (d0 & 31)) & (sft[d1 >> 5] >> (d1 & 31)) & 1u;
                }
                u32 bal2 = __ballot_sync(0xffffffffu, ok2);
                if (ok2) sbuf2[wid][bc2 + __popc(bal2 & below)] = v;
                bc2 += __popc(bal2);
                if (bc2 >= 32u) {
                    __syncwarp();
                    u64 base = 0;
                    if (lane == 0) base = atomicAdd(&qcount[part], 32ull);
                    base = __shfl_sync(0xffffffffu, base, 0);
                    u64 w1 = sbuf2[wid][lane];
                    u64 w2 = sbuf2[wid][32 + lane];
                    if (base + lane < qcap) qp[base + lane] = w1;
                    __syncwarp();
                    if (lane < bc2 - 32u) sbuf2[wid][lane] = w2;
                    __syncwarp();
                    bc2 -= 32u;
                }
            }
#else
            {
                u32 bal2 = __ballot_sync(0xffffffffu, valid);
                u64 base = 0;
                if (lane == 0) base = atomicAdd(&qcount[part], (u64)__popc(bal2));
                base = __shfl_sync(0xffffffffu, base, 0);
                if (valid && base + lane < qcap) qp[base + lane] = v;
            }
#endif
            }
        }
    }
    if (bc) {
        __syncwarp();
        const u32 valid = (lane < bc) ? 1u : 0u;
        const u64 v = valid ? sbuf[wid][lane] : 0ull;
#if CP2
        {
            // the cheap pass, here on a full warp of survivors (OPTIMIZ-
            // ATION_LOG.md round 11): digits 18..23 from the low three
            // limbs; only what passes goes through DRAM to stage 3
            u32 ok2 = 0;
            if (valid) {
                const u32 l2 = (u32)(v & LMASK);
                u32 r1 = ra1 + (u32)(v >> 30), cy = 0;
                if (r1 >= 1000000000u) { r1 -= 1000000000u; cy = 1u; }
                const u32 r2 = ra2 + cy;
                u64 sq = (u64)l2 * l2;
                sq = 2ull * l2 * r1 + sq / 1000000000ull;
                sq = 2ull * l2 * r2 + (u64)r1 * r1 + sq / 1000000000ull;
                const u32 x6 = (u32)(sq %% 1000000000ull) %% 1000000u;
                const u32 d0 = x6 %% 1000u, d1 = x6 / 1000u;
                ok2 = (sft[d0 >> 5] >> (d0 & 31)) & (sft[d1 >> 5] >> (d1 & 31)) & 1u;
            }
            u32 bal2 = __ballot_sync(0xffffffffu, ok2);
            if (ok2) sbuf2[wid][bc2 + __popc(bal2 & below)] = v;
            bc2 += __popc(bal2);
            if (bc2 >= 32u) {
                __syncwarp();
                u64 base = 0;
                if (lane == 0) base = atomicAdd(&qcount[part], 32ull);
                base = __shfl_sync(0xffffffffu, base, 0);
                u64 w1 = sbuf2[wid][lane];
                u64 w2 = sbuf2[wid][32 + lane];
                if (base + lane < qcap) qp[base + lane] = w1;
                __syncwarp();
                if (lane < bc2 - 32u) sbuf2[wid][lane] = w2;
                __syncwarp();
                bc2 -= 32u;
            }
        }
#else
        {
            u32 bal2 = __ballot_sync(0xffffffffu, valid);
            u64 base = 0;
            if (lane == 0) base = atomicAdd(&qcount[part], (u64)__popc(bal2));
            base = __shfl_sync(0xffffffffu, base, 0);
            if (valid && base + lane < qcap) qp[base + lane] = v;
        }
#endif
    }
#if CP2
    if (bc2) {
        __syncwarp();
        u64 base = 0;
        if (lane == 0) base = atomicAdd(&qcount[part], (u64)bc2);
        base = __shfl_sync(0xffffffffu, base, 0);
        if (lane < bc2 && base + lane < qcap) qp[base + lane] = sbuf2[wid][lane];
    }
#endif
}

extern "C" __global__ void stage3(const u64* __restrict__ queue,
    const u64* __restrict__ qcount, u64 qcap,
    const u32* __restrict__ ra, u64 base_abs, u32 cpb,
    const unsigned char* __restrict__ bT, const unsigned char* __restrict__ bPc,
    const unsigned char* __restrict__ fpos, const u32* __restrict__ padtab,
    u64* __restrict__ cnt_hist, u64* __restrict__ xor_hist,
    u64* __restrict__ dist_hist, u64* __restrict__ emit,
    u64* __restrict__ emit_count, u64 emit_cap, int rec_floor,
    u32 gid,
    u64* __restrict__ acc)
{
    __shared__ u64 scnt[128];
    __shared__ u64 sxor[128];
    __shared__ u64 sdist[64];
    __shared__ unsigned char sfp[1024];
    __shared__ u32 spad[10];
    __shared__ u64 sitems;
    for (int t = threadIdx.x; t < 128; t += blockDim.x) { scnt[t] = 0; sxor[t] = 0; }
    for (int t = threadIdx.x; t < 64; t += blockDim.x) sdist[t] = 0;
    for (int t = threadIdx.x; t < 1024; t += blockDim.x) sfp[t] = fpos[t];
    if (threadIdx.x < 10) spad[threadIdx.x] = padtab[threadIdx.x];
    if (threadIdx.x == 0) sitems = 0;
    __syncthreads();
    const u32 pow10[10] = {1u, 10u, 100u, 1000u, 10000u, 100000u, 1000000u,
                           10000000u, 100000000u, 1000000000u};
    u64 items = 0;
    // the full treatment of one root, run on full warps of survivors
    auto full = [&](const u64 e) {
        const u32 l = (u32)(e & LMASK);
        const u32 crel = (u32)(e >> 30);
        const u32 b = crel / cpb;
        const int T = bT[b];
        const u64 off = (u64)crel * P10K + l;       // r - G0 * 10^K
        u32 r[NR];
#if KD == 9
        {
            // the residue is the lowest limb, the base limb plus the cell the
            // next (one carry at most: asserted on the host), no division
            u32 c = 0;
            r[0] = l;
#pragma unroll
            for (int t = 1; t < NR; t++) {
                u32 v = ra[t] + c + (t == 1 ? crel : 0u);
                c = (v >= 1000000000u) ? 1u : 0u;
                r[t] = c ? v - 1000000000u : v;
            }
        }
#else
        {
            u64 o0 = off %% 1000000000ull, o1 = (off / 1000000000ull) %% 1000000000ull;
            u64 o2 = off / 1000000000000000000ull;
            u64 c = 0;
#pragma unroll
            for (int t = 0; t < NR; t++) {
                u64 v = (u64)ra[t] + c + (t == 0 ? o0 : (t == 1 ? o1 : (t == 2 ? o2 : 0)));
                r[t] = (u32)(v %% 1000000000ull);
                c = v / 1000000000ull;
            }
        }
#endif
        u32 s[NLS];
        {
            u64 carry = 0;
#pragma unroll
            for (int k = 0; k < NLS; k++) {
                u64 a = carry;
#pragma unroll
                for (int x = 0; x < NR; x++) {
                    int y = k - x;
                    if (y < x || y >= NR) continue;
                    u64 p = (u64)r[x] * r[y];
                    a += (x == y) ? p : 2ull * p;
                }
                s[k] = (u32)(a %% 1000000000ull);
                carry = a / 1000000000ull;
            }
        }
        int dep = T;
#if L1MASK
        {
            // digits with one occurrence left: the depth ends at an exhausted
            // digit or at the second of such a digit, so read every digit
            // from the units digit with a seen-mask
            u32 seen = 0;
            int pos = 0;
            for (int k = 0; k < NLS && pos < T; k++) {
                u32 v = s[k];
                for (int t = 0; t < 9 && pos < T; t++, pos++) {
                    u32 d = v %% 10u;
                    v /= 10u;
                    u32 bit = 1u << d;
                    if (FMASK & bit) { dep = pos; break; }
                    if (L1MASK & bit) {
                        if (seen & bit) { dep = pos; break; }
                        seen |= bit;
                    }
                }
                if (dep < T) break;
            }
        }
#else
#pragma unroll
        for (int k = SCAN0; k < NLS; k++) {
            int valid = T - 9 * k;
            if (valid <= 0) break;
            u32 v = s[k];
            if (valid < 9) v = v %% pow10[valid] + spad[valid];
            u32 c0 = v %% 1000u, q = v / 1000u, c1 = q %% 1000u, c2 = q / 1000u;
            u32 f0 = sfp[c0], f1 = sfp[c1], f2 = sfp[c2];
            int d = (f0 < 3) ? (int)f0 : ((f1 < 3) ? 3 + (int)f1 : ((f2 < 3) ? 6 + (int)f2 : 9));
            if (d < 9) { int pos = 9 * k + d; if (pos < dep) dep = pos; break; }
        }
#endif
        if (dep > T) dep = T;
        // below the census floor and not fully clean: not recorded (a tail
        // shorter than the floor records its fully clean squares)
        if (dep < rec_floor && dep < T) return;
        u64 offa = base_abs + off;
        atomicAdd(&scnt[dep], 1ull);
        atomicXor(&sxor[dep], offa);
        if (dep == T) {
            int C[10];
            for (int d = 0; d < 10; d++) C[d] = bPc[b * 10 + d];
            int pos = 0;
            for (int k = 0; k < NLS; k++) {
                u32 v = s[k];
                for (int t = 0; t < 9 && pos < T; t++, pos++) {
                    C[v %% 10u]++;
                    v /= 10u;
                }
            }
            // the n most frequent digits pay |count - n|, the rest pay count
            int cost = 0;
            for (int t = 0; t < 10; t++) {
                int rank = 0;
                for (int u = 0; u < 10; u++)
                    if (C[u] > C[t] || (C[u] == C[t] && u < t)) rank++;
                if (rank < NN) cost += (C[t] > NN) ? C[t] - NN : NN - C[t];
                else cost += C[t];
            }
            int dist = cost / 2;
            atomicAdd(&sdist[dist < DIST_TOP ? dist : DIST_TOP], 1ull);
            if (dist <= EMIT_MAX) {
                u64 x = atomicAdd(emit_count, 1ull);
                if (x < emit_cap) { emit[2 * x] = (e << 1) | (u64)dist;
                                    emit[2 * x + 1] = gid; }
            }
        }
    };
    // the cheap first pass: the low limbs of the square only, and the
    // digits from the first one stage 2 left unchecked up to the census
    // floor; a root that fails there is below the floor and is dropped
    // uncounted.  Passing roots are buffered per warp (OPTIMIZATION_LOG.md
    // round 7): most roots fail here, and a warp that squared every root in
    // full ran its long path for almost every root's sake.
    __shared__ u64 wbuf[BLOCK / 32][64];
    const u32 lane = threadIdx.x & 31u, wid = threadIdx.x >> 5;
    const u32 below = (1u << lane) - 1u;
    u32 bc = 0;
    const u64 wstride = (u64)gridDim.x * BLOCK;
    for (int part = 0; part < NPART; part++) {
    u64 nq = qcount[part];
    if (blockIdx.x == 0 && threadIdx.x == 0 && nq > qcap) acc[1] = 1ull;
    if (nq > qcap) nq = qcap;
    const u64* qp = queue + (u64)part * qcap;
    for (u64 base = ((u64)blockIdx.x * (BLOCK / 32) + wid) * 32; base < nq;
         base += wstride) {
        const u64 i = base + lane;
        const u32 have = (i < nq) ? 1u : 0u;
        const u64 e = have ? qp[i] : 0ull;
        items += have;
        u32 ok = have;
#if CP2
        // stage 2 ran the cheap pass (round 11)
#elif CHD && KD == 9 && CHD == 24 && CHK0 == 2
        if (have) {
            // the production case: the root's lowest base-10^9 limb IS the
            // wheel residue and the next is the sweep's base limb plus the
            // cell (the base cell is limb-aligned), so no division rebuilds
            // them; three columns of the square give digits 18..23
            const u32 l = (u32)(e & LMASK);
            u32 r1 = ra[1] + (u32)(e >> 30), cy = 0;
            if (r1 >= 1000000000u) { r1 -= 1000000000u; cy = 1; }
            const u32 r2 = ra[2] + cy;
            u64 s = (u64)l * l;
            s = 2ull * l * r1 + s / 1000000000ull;
            s = 2ull * l * r2 + (u64)r1 * r1 + s / 1000000000ull;
            const u32 x = (u32)(s %% 1000000000ull) %% 1000000u;
            const u32 c0 = x %% 1000u, c1 = x / 1000u;
            if (sfp[c0] < 3 || sfp[c1] < 3) ok = 0u;
        }
#elif CHD
        if (have) {
            const u32 l = (u32)(e & LMASK);
            const u64 off = (u64)(u32)(e >> 30) * P10K + l;
            u64 o[3] = {off %% 1000000000ull, (off / 1000000000ull) %% 1000000000ull,
                        off / 1000000000000000000ull};
            u32 r[CHL];
            u64 c = 0;
#pragma unroll
            for (int t = 0; t < CHL; t++) {
                u64 v = (t < NR ? (u64)ra[t] : 0ull) + c + (t < 3 ? o[t] : 0ull);
                r[t] = (u32)(v %% 1000000000ull);
                c = v / 1000000000ull;
            }
            u64 carry = 0;
#pragma unroll
            for (int k = 0; k < CHL; k++) {
                u64 s = carry;
#pragma unroll
                for (int x = 0; x <= k; x++) {
                    int y = k - x;
                    if (y < x) continue;
                    u64 p = (u64)r[x] * r[y];
                    s += (x == y) ? p : 2ull * p;
                }
                u32 v = (u32)(s %% 1000000000ull);
                carry = s / 1000000000ull;
                if (k >= CHK0) {
                    if (9 * k + 9 > CHD) v = v %% pow10[CHD - 9 * k] + spad[CHD - 9 * k];
                    u32 c0 = v %% 1000u, q = v / 1000u, c1 = q %% 1000u, c2 = q / 1000u;
                    if (sfp[c0] < 3 || sfp[c1] < 3 || sfp[c2] < 3) ok = 0u;
                }
            }
        }
#endif
        u32 bal = __ballot_sync(0xffffffffu, ok);
        if (ok) wbuf[wid][bc + __popc(bal & below)] = e;
        bc += __popc(bal);
        if (bc >= 32u) {
            __syncwarp();
            u64 x1 = wbuf[wid][lane];
            u64 x2 = wbuf[wid][32 + lane];
            __syncwarp();
            if (lane < bc - 32u) wbuf[wid][lane] = x2;
            __syncwarp();
            bc -= 32u;
            full(x1);
        }
    }
    }                                   // partitions
    __syncwarp();
    if (lane < bc) full(wbuf[wid][lane]);
    atomicAdd(&sitems, items);
    __syncthreads();
    for (int t = threadIdx.x; t < 128; t += blockDim.x) {
        if (scnt[t]) { atomicAdd(&cnt_hist[t], scnt[t]); atomicXor(&xor_hist[t], sxor[t]); }
    }
    for (int t = threadIdx.x; t < 64; t += blockDim.x)
        if (sdist[t]) atomicAdd(&dist_hist[t], sdist[t]);
    if (threadIdx.x == 0) atomicAdd(&acc[0], sitems);
}

extern "C" __global__ void expand(const u32* __restrict__ src, long long nsrc,
    u32 p10k, u32 fmask, u32 l1a, u32 l1b, u32* __restrict__ dst,
    u64* __restrict__ dcount, u64 dcap)
{
    // one wheel level: x (k digits) -> x + d * 10^k whose square's digit k
    // is not exhausted; digit k of (x + d 10^k)^2 = (floor(x^2/10^k) + 2 d x)
    // mod 10.  Bits 30 and 31 of an entry record that its low digits already
    // hold the one-left digit l1a or l1b (10: none), which may not recur.
    long long i = (long long)blockIdx.x * blockDim.x + threadIdx.x;
    if (i >= nsrc) return;
    u32 e = src[i];
    u32 x = e & (u32)LMASK, hb = e & ~(u32)LMASK;
    u64 x2 = (u64)x * x;
    u32 c = (u32)((x2 / p10k) %% 10ull);
    u32 x1 = x %% 10u;
    for (u32 d = 0; d < 10; d++) {
        u32 dig = (c + 2u * d * x1) %% 10u;
        if ((fmask >> dig) & 1u) continue;
        u32 nb = hb;
        if (dig == l1a) { if (nb & 0x40000000u) continue; nb |= 0x40000000u; }
        if (dig == l1b) { if (nb & 0x80000000u) continue; nb |= 0x80000000u; }
        u64 s = atomicAdd(dcount, 1ull);
        if (s < dcap) dst[s] = (x + d * p10k) | nb;
    }
}
"""

E18 = 10 ** 18


class Engine:
    """The production engine.  `sweep(n, r_lo, r_hi)` returns the census of
    the candidate roots in [r_lo, r_hi) (balanced_search.census's format)."""

    name = f"balanced_gpu {ENGINE_VERSION}"

    def __init__(self, qcap=QCAP, k_max=K_MAX, table_max=TABLE_MAX,
                 rec_floor=CENSUS_FLOOR, q_guard=Q_GUARD, bench_class=0):
        if not available():
            raise RuntimeError(f"no CUDA device ({_CUPY_ERR})")
        # depths below rec_floor are prefiltered away uncounted (the census
        # starts at CENSUS_FLOOR; a gate passes 0 to record every depth the
        # wheel lets through, from 2K up, and stage 2.5 is then off)
        self.rec_floor = int(rec_floor)
        # 0 in production.  1 or 2: sweep the roots of THAT class mod 3 in
        # blocks whose terms must have roots = 0 mod 3 (n = 9, 10) -- a
        # benchmark class: identical work, and provably no term in it
        self.bench_class = int(bench_class)
        # stage 2.5 (digits 2K .. the census floor tested in stage 2); a
        # switch for A/B measurement only -- the census is the same either way
        self.stage25 = True
        self.ch45 = True        # round 6: the 4+5-digit chunk test, 1.106x
        self.cp2 = True         # round 11: the cheap pass inside stage 2
        self.cheap3 = True      # round 7: stage 3's cheap pass + compaction
        self.block = 256        # threads a block (round 9)
        self.q_guard = float(q_guard)
        self.qcap = int(qcap)
        self.k_max = int(k_max)
        self.table_max = int(table_max)
        self._tables = {}       # (Fmask, K) -> device u32 array
        self._sizes = {}
        self._mods = {}
        self.pcap = self.qcap // NPART          # entries per partition
        self.queue = cp.empty(self.pcap * NPART, dtype=cp.uint64)
        self.qcount = cp.zeros(NPART, dtype=cp.uint64)
        self.cnt = cp.zeros(NHIST, dtype=cp.uint64)
        self.xor = cp.zeros(NHIST, dtype=cp.uint64)
        self.dist = cp.zeros(64, dtype=cp.uint64)
        self.emit = cp.zeros(2 * EMIT_CAP, dtype=cp.uint64)
        self.ecount = cp.zeros(1, dtype=cp.uint64)
        self.acc = cp.zeros(2, dtype=cp.uint64)  # stage-3 items, overflow
        self.stats = {"launches": 0, "points": 0, "stage3": 0,
                      "overflow_redo": 0}
        self._expand = cp.RawModule(code=_SRC % self._consts(
            1, 1, 1, 7, 0, 0, 0, 0, 0)).get_function("expand")
        self.sm = cp.cuda.Device().attributes["MultiProcessorCount"]

    def held_bytes(self):
        tot = sum(int(t.nbytes) for t in self._tables.values())
        return tot + int(self.queue.nbytes)

    # ------------------------------------------------------------ helpers
    @staticmethod
    def _consts(K, NR, stride, cmask, N, wpad, c25, c25pad, scan0, NLS=1,
                bclass=0, nl1=0, l1mask=0, fmask=0, ch45=0, chd=0, chl=1,
                chk0=0, block=256, cp2=0):
        return {"P10K": 10 ** K, "K": K, "NR": NR, "NLS": NLS,
                "STRIDE": stride, "CMASK": cmask, "EMIT_MAX": EMIT_MAX,
                "DIST_TOP": DIST_TOP, "N": N, "WPAD": wpad, "C25": c25,
                "C25MOD": 10 ** c25, "C25PAD": c25pad, "SCAN0": scan0,
                "NPART": NPART, "BLOCK": block, "BCLASS": bclass,
                "NL1": nl1, "L1MASK": l1mask, "FMASK": fmask, "CH45": ch45,
                "CHD": chd, "CHL": chl, "CHK0": chk0, "CP2": cp2}

    def region(self, n, b_lo, b_hi):
        return region(n, b_lo, b_hi)

    @staticmethod
    def prefilter_l1(Fmask, L1mask):
        """The one-left digits the wheel, stage 2 and stage 2.5 filter on: up
        to two of them, and only when a digit with two or more left exists to
        pad the stage-2 words with (stage 3 applies the whole L1 set
        exactly either way).  (a, b), 10 for none."""
        ds = [d for d in range(10) if L1mask >> d & 1]
        if not ds or _allowed_digit(Fmask | L1mask) is None:
            return 10, 10
        return ds[0], (ds[1] if len(ds) > 1 else 10)

    def table(self, Fmask, K, l1a=10, l1b=10):
        key = (Fmask, K, l1a, l1b)
        t = self._tables.get(key)
        if t is not None:
            return t
        first = []
        for x in range(10):
            d = x * x % 10
            if Fmask >> d & 1:
                continue
            first.append(x | ((1 << 30) if d == l1a else 0)
                         | ((1 << 31) if d == l1b else 0))
        cur = cp.asarray(first, dtype=cp.uint32)
        for k in range(1, K):
            cap = int(cur.size) * 10
            dst = cp.empty(max(cap, 1), dtype=cp.uint32)
            cnt = cp.zeros(1, dtype=cp.uint64)
            if cur.size:
                self._expand((-(-int(cur.size) // 256),), (256,),
                             (cur, np.int64(cur.size), np.uint32(10 ** k),
                              np.uint32(Fmask), np.uint32(l1a),
                              np.uint32(l1b), dst, cnt, np.uint64(cap)))
            m = int(cnt.get()[0])
            cur = cp.sort(dst[:m])
        self._tables[key] = cur
        return cur

    def table_size(self, Fmask, k):
        key = (Fmask, k)
        if key not in self._sizes:
            self._sizes[key] = int(self.table(Fmask, k).size)
        return self._sizes[key]

    def choose_K(self, n, R):
        """The deepest wheel that fits: K <= k_max, 2K <= T, 10^K <= the
        census block, and a table of at most table_max entries."""
        K = min(self.k_max, R.T // 2, REGION_DIGITS[n])
        while K > 1 and self._est_size(R.Fmask, K) > self.table_max:
            K -= 1
        return max(K, 1)

    def _est_size(self, Fmask, K):
        if K <= 6:
            return self.table_size(Fmask, K)
        a, b = self.table_size(Fmask, 5), self.table_size(Fmask, 6)
        return b * (b / max(a, 1)) ** (K - 6)

    def _c25(self, K, Tmin, Fmask=0):
        """Digits of the stage-2.5 test: positions 2K .. up to the census
        floor (and inside every tail); none when every depth is recorded,
        and none where stage 2 already passes fewer than C25_MIN_PASS of its
        roots (stage 3 is then cheaper than the test: OPTIMIZATION_LOG.md
        round 4)."""
        if not self.stage25:
            return 0
        nF = bin(Fmask).count("1")
        if ((10 - nF) / 10.0) ** K < C25_MIN_PASS:
            return 0
        return max(0, min(K, self.rec_floor - 2 * K, Tmin - 2 * K))

    def module(self, n, K, stride, cmask, Fmask, L1mask, c25, NLS, Tmin=0):
        N = n * n
        NR = -(-((N + 1) // 2 + 1) // 9)            # root limbs, generous
        l1a, l1b = self.prefilter_l1(Fmask, L1mask)
        nl1 = 1 if l1a != 10 else 0
        a = _allowed_digit(Fmask | (L1mask if nl1 else 0))
        wpad = sum(a * 10 ** i for i in range(K, 9))
        c25pad = sum(a * 10 ** i for i in range(c25, 9)) if c25 else 0
        scan0 = (2 * K + c25) // 9
        # stage 3's cheap pass: the digits from the first one stage 2 left
        # unchecked up to the census floor (or the group's shortest tail)
        p0 = 2 * K + c25
        chd = min(self.rec_floor, Tmin) if self.cheap3 else 0
        chd = chd if chd > p0 else 0
        chl = max(1, -(-chd // 9))
        chk0 = p0 // 9
        ch45 = 1 if (self.ch45 and not nl1) else 0
        # the production cheap pass runs inside stage 2's flushes (round 11)
        cp2 = 1 if (self.cp2 and K == 9 and chd == 24 and chk0 == 2) else 0
        key = (K, NR, stride, cmask, N, wpad, c25, c25pad, scan0, NLS,
               self.bench_class, nl1, L1mask, Fmask, ch45, chd, chl, chk0,
               self.block, cp2)
        m = self._mods.get(key)
        if m is None:
            src = _SRC % self._consts(K, NR, stride, cmask, n, wpad, c25,
                                      c25pad, scan0, NLS, self.bench_class,
                                      nl1, L1mask, Fmask, ch45, chd, chl,
                                      chk0, self.block, cp2)
            mod = cp.RawModule(code=src, options=("-std=c++14",))
            m = (mod.get_function("stage2"), mod.get_function("stage3"), NR,
                 cp2)
            self._mods[key] = m
        return m

    # -------------------------------------------------------------- sweep
    def sweep(self, n, r_lo, r_hi, K=None):
        """Census of [r_lo, r_hi).  K forces a wheel depth (the alternate-
        wheel leg of a find's confirmation); default: choose_K per block."""
        guard = self.q_guard
        while True:
            out = self._sweep(n, r_lo, r_hi, K, guard)
            if out is not None:
                return out
            # a queue partition overflowed somewhere: nothing was lost from
            # the answer because the answer is discarded -- redo the whole
            # sweep with launches half as long
            self.stats["overflow_redo"] += 1
            guard /= 2.0

    def _sweep(self, n, r_lo, r_hi, K, guard):
        for a in (self.cnt, self.xor, self.dist, self.ecount, self.acc):
            a.fill(0)
        ref = ref_root(n)
        lo = max(r_lo, first_root(n))       # only n^2-digit squares
        hi = min(r_hi, last_root(n) + 1)
        U = 10 ** REGION_DIGITS[n]
        if lo >= hi:
            return self._result(n, [], None)
        b0, b1 = lo // U, (hi - 1) // U
        floor = None
        self._gids = []                      # gid -> (G0, P)
        # in chunks of CHUNK_BLOCKS census blocks: the host derives the next
        # chunk's block configurations while the device runs this one (the
        # chunk's first upload then waits for the stream: the hand-off)
        cb = b0
        while cb <= b1:
            ce = min(b1, cb + CHUNK_BLOCKS - 1)
            nb = ce - cb + 1
            bT = np.zeros(nb, dtype=np.uint8)
            bPc = np.zeros(nb * 10, dtype=np.uint8)
            groups = {}        # (Fmask, L1mask, K, cmask) -> [block idx]
            for j in range(nb):
                blo, bhi = block_bounds(n, max(lo, (cb + j) * U))
                R = region(n, blo, bhi)
                if not R.feasible:
                    continue
                bT[j] = R.T
                bPc[j * 10:(j + 1) * 10] = R.Pc
                KK = K if K is not None else self.choose_K(n, R)
                KK = max(1, min(KK, R.T // 2, REGION_DIGITS[n]))
                groups.setdefault((R.Fmask, R.L1mask, KK, R.cmask),
                                  []).append(j)
            if groups:
                d_bT = cp.asarray(bT)
                d_bPc = cp.asarray(bPc)
                for (Fmask, L1mask, KK, cmask), blocks in groups.items():
                    # recorded: every depth from here up, and (below it,
                    # where a tail is shorter than the census floor) the
                    # fully clean squares
                    f = max(2 * KK, self.rec_floor)
                    floor = f if floor is None else max(floor, f)
                    self._sweep_group(n, Fmask, L1mask, KK, cmask, blocks,
                                      cb, U, lo, hi, d_bT, d_bPc, bT, ref,
                                      guard)
            cb = ce + 1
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
                v, gid = raw[2 * x], raw[2 * x + 1]
                G0, P = self._gids[gid]
                e = v >> 1
                emitted.append(((G0 + (e >> 30)) * P + (e & 0x3FFFFFFF), v & 1))
        return self._result(n, emitted, floor)

    def _result(self, n, emitted, floor):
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

    def _sweep_group(self, n, Fmask, L1mask, K, cmask, blocks, b0, U, lo, hi,
                     d_bT,
                     d_bPc, bT, ref, guard):
        P = 10 ** K
        cpb = U // P                          # cells per census block
        stride = 3 if cmask == 1 else 1
        Tmin = int(min(bT[j] for j in blocks))
        Tmax = int(max(bT[j] for j in blocks))
        c25 = self._c25(K, Tmin, Fmask)
        NLS = -(-Tmax // 9)
        stage2, stage3, NR, cp2 = self.module(n, K, stride, cmask, Fmask,
                                              L1mask,
                                         c25, NLS, Tmin)
        l1a, l1b = self.prefilter_l1(Fmask, L1mask)
        tab = self.table(Fmask, K, l1a, l1b)
        ntab = int(tab.size)
        if ntab == 0:
            return []
        G0 = b0 * U // P                      # the sweep's base cell
        gid = len(self._gids)
        self._gids.append((G0, P))
        # runs of consecutive blocks, as cell ranges clipped to [lo, hi)
        runs = []                             # (first cell, cells, lo_l, hi_l)
        j = 0
        while j < len(blocks):
            k = j
            while k + 1 < len(blocks) and blocks[k + 1] == blocks[k] + 1:
                k += 1
            ra_ = max(lo, (b0 + blocks[j]) * U)
            rb_ = min(hi, (b0 + blocks[k] + 1) * U)
            c_first = ra_ // P
            c_last = (rb_ - 1) // P
            runs.append([c_first, c_last - c_first + 1, ra_ % P,
                         (rb_ - 1) % P + 1])
            j = k + 1
        bits, fpos = _chunk_tables(Fmask)
        a = _allowed_digit(Fmask)
        padtab = np.array([sum(a * 10 ** i for i in range(v, 9))
                           for v in range(10)], dtype=np.uint32)
        d_bits, d_fpos = cp.asarray(bits), cp.asarray(fpos)
        d_pad = cp.asarray(padtab)
        d_l1 = cp.asarray(_l1_table(l1a, l1b))
        d_t45 = cp.asarray(_t45_table(Fmask))
        nF = bin(Fmask).count("1")
        p_pass = ((10 - nF) / 10.0) ** (K + c25 + (6 if cp2 else 0))
        per_cell = ntab / stride * p_pass
        cells_cap = max(1, int(self.qcap * guard / max(per_cell, 1e-9)))
        limbs = []
        x = G0 * P
        # at least three limbs: stage 3's cheap pass reads three whatever the
        # root's size (a two-limb array was read past its end at n <= 6)
        for _ in range(max(NR, 3)):
            x, v = divmod(x, 10 ** 9)
            limbs.append(v)
        d_ra = cp.asarray(np.array(limbs, dtype=np.uint32))
        # stage 3's production cheap pass reads the root's low limbs as
        # (residue, base limb + cell): the base must be limb-aligned and a
        # sweep must span under 10^9 cells (one carry)
        assert K != 9 or (limbs[0] == 0 and (hi - lo) // P < 10 ** 9)
        base_abs = (G0 * P - ref) & MASK64
        # pack runs into launches of at most cells_cap cells, splitting a run
        # at a cell boundary where it crosses the cap
        launches, cur, used = [], [], 0
        for c_first, ncell, lo_l, hi_l in runs:
            while ncell:
                take = min(ncell, cells_cap - used)
                last = take == ncell
                cur.append((c_first, take, lo_l, hi_l if last else P))
                used += take
                c_first += take
                ncell -= take
                lo_l = 0
                if used >= cells_cap:
                    launches.append(cur)
                    cur, used = [], 0
        if cur:
            launches.append(cur)
        # every launch's run arrays in one upload per group: a small
        # host-to-device copy waits for the stream, so six per launch kept
        # launches from queueing back to back (OPTIMIZATION_LOG.md round 8)
        flat = [x for L in launches for x in L]
        offs = [0]
        for L in launches:
            offs.append(offs[-1] + len(L))
        d_rg = cp.asarray(np.array([c % E18 for c, _, _, _ in flat], dtype=np.uint64))
        d_rg3 = cp.asarray(np.array([c % 3 for c, _, _, _ in flat], dtype=np.uint32))
        d_rcnt = cp.asarray(np.array([m for _, m, _, _ in flat], dtype=np.uint32))
        d_rlo = cp.asarray(np.array([x for _, _, x, _ in flat], dtype=np.uint32))
        d_rhi = cp.asarray(np.array([x for _, _, _, x in flat], dtype=np.uint32))
        d_rrel = cp.asarray(np.array([c - G0 for c, _, _, _ in flat], dtype=np.uint32))
        for i, L in enumerate(launches):
            o0, o1 = offs[i], offs[i + 1]
            self.qcount.fill(0)
            stage2((-(-ntab // self.block),), (self.block,),
                   (tab, np.uint32(ntab), d_rg[o0:o1], d_rg3[o0:o1],
                    d_rcnt[o0:o1], d_rlo[o0:o1], d_rhi[o0:o1], d_rrel[o0:o1],
                    np.uint32(o1 - o0), d_bits, d_l1, d_t45, self.queue,
                    self.qcount, np.uint64(self.pcap), np.uint32(limbs[1]),
                    np.uint32(limbs[2])))
            stage3((self.sm * 16 * 256 // self.block,), (self.block,),
                   (self.queue, self.qcount, np.uint64(self.pcap), d_ra,
                    np.uint64(base_abs), np.uint32(cpb), d_bT, d_bPc, d_fpos,
                    d_pad, self.cnt, self.xor, self.dist, self.emit,
                    self.ecount, np.uint64(EMIT_CAP),
                    np.int32(self.rec_floor), np.uint32(gid), self.acc))
            self.stats["launches"] += 1
            self.stats["points"] += int(ntab / stride * sum(m for _, m, _, _ in L))
        return []

# ------------------------------------------------------------ fingerprints
def fingerprint(e, n, lo, hi, bench_class=0):
    """The frozen-benchmark digest of a sweep, as a list of tagged ints: the
    count and xor of every census depth recorded (CENSUS_FLOOR up), the
    fully clean count, the distance histogram, and the listed squares as
    offsets from ceil(sqrt(start(n))).  Independent of K and of how the
    window is cut into launches (P6, P7).  `bench_class` sweeps a residue
    class no term can be in (P8)."""
    keep = e.bench_class
    e.bench_class = bench_class
    try:
        c = e.sweep(n, lo, hi)
    finally:
        e.bench_class = keep
    ref = ref_root(n)
    out = []
    for d in sorted(c["cnt"]):
        out.append((1 << 200) | (d << 128) | c["cnt"][d])
        out.append((2 << 200) | (d << 128) | c["xor"][d])
    out.append((3 << 200) | c["full"])
    for d in sorted(c["dist"]):
        out.append((4 << 200) | (d << 128) | c["dist"][d])
    for r, d in c["emit"]:
        out.append((5 << 200) | (((r - ref) & MASK64) << 8) | d)
    return out


# ------------------------------------------------------------------ gates
def _cpu():
    import balanced_search
    return balanced_search


def g_tables(e):
    C = _cpu()
    for F in ([0], [0, 1], [0, 1, 2], [9], [3, 7], [], [0, 5, 8], [1, 2]):
        Fm = sum(1 << d for d in F)
        for k in range(1, 7):
            if e.table(Fm, k).get().tolist() != C.wheel(F, k):
                return False, f"P1: wheel F={F} k={k}"
    # with digits that have one occurrence left: the CPU wheel, less every
    # residue whose low digits hold such a digit twice, each entry carrying
    # bit 30 / 31 when its low digits hold l1a / l1b once
    for F, a, b in (([0], 1, 10), ([0, 1], 2, 10), ([0, 1, 2], 3, 7),
                    ([0, 1], 2, 5)):
        Fm = sum(1 << d for d in F)
        for k in range(1, 7):
            want = []
            for w in C.wheel(F, k):
                ds = [int(c) for c in str((w * w) % 10 ** k).zfill(k)]
                if ds.count(a) > 1 or (b != 10 and ds.count(b) > 1):
                    continue
                want.append(w | ((1 << 30) if a in ds else 0)
                            | ((1 << 31) if b in ds else 0))
            if sorted(e.table(Fm, k, a, b).get().tolist()) != sorted(want):
                return False, f"P1: wheel F={F} one-left {a},{b} k={k}"
    return True, ("P1: the device-grown wheel equals the CPU engine's "
                  "square-every-residue wheel for eight digit sets, k = 1..6, "
                  "and for four with one-left digits (each at most once, its "
                  "presence carried in the entry)")


def g_regions():
    C = _cpu()
    n_ok = 0
    for n, lo, hi in C.gate_windows():
        r = lo
        while r < hi:
            b_lo, b_hi = block_bounds(n, r)
            mine = region(n, b_lo, b_hi)
            o = C.region(n, b_lo, b_hi)
            Fm = sum(1 << d for d in o.F)
            cm = sum(1 << c for c in o.classes)
            if (mine.T, mine.Pc, mine.Fmask, mine.cmask, mine.feasible) != \
                    (o.T, o.Pc, Fm, cm, o.feasible):
                return False, f"P2: region n={n} [{b_lo},{b_hi})"
            n_ok += 1
            r = min(hi, b_hi)
    return True, (f"P2: the GPU host's string region equals the CPU engine's "
                  f"integer one on {n_ok} census blocks")


def g_small_parity(e):
    """P3: every oracle-checked window, every depth the wheel lets through."""
    C = _cpu()
    keep = e.rec_floor
    e.rec_floor = 0
    try:
        n_w = n_full = 0
        for n, lo, hi in C.gate_windows():
            g = e.sweep(n, lo, hi)
            c = C.census(n, lo, hi)
            fl = max(g["floor"] or 0, c["floor"] or 0)
            ok, msg = C.compare(g, c, fl)
            if not ok:
                return False, f"P3: n={n} [{lo},{hi}): {msg}"
            n_w += 1
            n_full += g["full"]
    finally:
        e.rec_floor = keep
    return True, (f"P3: the GPU census equals the CPU engine's (itself equal "
                  f"to the oracle's, C3) on all {n_w} oracle windows, at every "
                  f"depth from 2K up: {n_full:,} fully clean squares, their "
                  f"distances and the listed ones")


def parity_windows():
    """Populated windows at the campaign's heights and elsewhere: below the
    starts of n = 8, 9, 10 (where no term can be: every square there is
    below start(n)), the middle and the top of the ranges, and around the
    published a(5), a(6), a(7)."""
    import random
    rng = random.Random(1052099)
    W = []
    for n, w in ((8, 1500000), (9, 2500000), (10, 2500000)):
        r0 = ref_root(n)
        W.append((n, r0 - w, r0))
        hi = last_root(n) + 1
        W.append((n, hi - w, hi))
        lo = first_root(n)
        x = rng.randrange(lo, hi - w)
        W.append((n, x, x + w))
    for n, rt, w in ((5, 1000024959196, 300000),
                     (6, 316227783924457485, 300000),
                     (7, 1000000005555931616347756, 600000)):
        W.append((n, rt - w, rt + 1000))
    # WHOLE census blocks where the root has fewer than three base-10^9
    # limbs (n <= 6): every window above straddles or sits inside a block,
    # and a read past the end of the root's limb array in stage 3's cheap
    # pass went unseen by all of them (OPTIMIZATION_LOG.md, bugs caught)
    for n, nb in ((4, 3), (5, 2)):
        u = 10 ** REGION_DIGITS[n]
        b = ref_root(n) // u + 2
        W.append((n, b * u, (b + nb) * u))
    return W


def g_big_parity(e):
    """P4: the populated windows, every depth from 2K up (rec_floor 0) and
    the production census from CENSUS_FLOOR up."""
    C = _cpu()
    tot = {"deep": 0, "full": 0}
    for n, lo, hi in parity_windows():
        c = C.census(n, lo, hi)
        keep = e.rec_floor
        e.rec_floor = 0
        try:
            g0 = e.sweep(n, lo, hi)
        finally:
            e.rec_floor = keep
        g1 = e.sweep(n, lo, hi)
        ok, msg = C.compare(g0, c, max(g0["floor"] or 0, c["floor"] or 0))
        if not ok:
            return False, f"P4: n={n} [{lo},{hi}) all depths: {msg}"
        ok, msg = C.compare(g1, c, max(g1["floor"] or 0, c["floor"] or 0))
        if not ok:
            return False, f"P4: n={n} [{lo},{hi}) census: {msg}"
        tot["deep"] += sum(v for d, v in g1["cnt"].items()
                           if d >= CENSUS_FLOOR)
        tot["full"] += g1["full"]
    return True, (f"P4: populated parity with the CPU engine on "
                  f"{len(parity_windows())} windows (below the starts of "
                  f"n = 8, 9, 10, the middles and tops of their ranges, around "
                  f"a(5)..a(7)): {tot['deep']:,} squares clean to depth >= "
                  f"{CENSUS_FLOOR}, {tot['full']:,} fully clean, identical at "
                  f"every depth")


def g_terms(e):
    """P5: the published a(4)..a(7) are the least term in a window holding
    each, and the sweeps from the start of n = 2..6 reach exactly a(n)
    (a(7)'s sweep from its start runs in the launcher's canary prelude)."""
    import balanced_reference as ref
    for n in range(4, 8):
        rt = math.isqrt(ref.KNOWN[n])
        c = e.sweep(n, rt - 10 ** 6, rt + 10 ** 5)
        hits = [r for r, d in c["emit"] if d == 0]
        if hits[:1] != [rt]:
            return False, f"P5: a({n}) window gave {hits[:3]}"
    for n in range(2, 7):
        rt = math.isqrt(ref.KNOWN[n])
        c = e.sweep(n, ref_root(n), rt + 1)
        hits = [r for r, d in c["emit"] if d == 0]
        if hits != [rt]:
            return False, f"P5: a({n}) from the start gave {hits}"
    return True, ("P5: a(4)..a(7) are the least term in windows holding them; "
                  "a(2)..a(6) are reached from their starts with no term "
                  "before them")


def g_split(e):
    """P6: a window swept whole equals the same window cut at arbitrary
    points, and equals it again on an engine whose queue overflows (every
    launch then splits and is redone).  In the benchmark class inside
    a(10)'s search region: representative blocks, and no term can be there."""
    C = _cpu()
    n = 10
    r0 = ref_root(n)
    keep = e.bench_class
    e.bench_class = 1
    small = Engine(qcap=NPART * 4096, rec_floor=e.rec_floor, q_guard=6.0,
                   bench_class=1)
    small._tables = e._tables              # share the wheels
    try:
        lo, hi = r0 + 2 * 10 ** 14 - 12345, r0 + 2 * 10 ** 14 + 10 ** 12 + 7
        whole = e.sweep(n, lo, hi)
        cuts = sorted({lo, hi, lo + 1, lo + 10 ** 9 + 3, lo + 3 * 10 ** 11 + 99,
                       (lo // 10 ** 10 + 37) * 10 ** 10, hi - 5})
        acc = C.new_census()
        for a, b in zip(cuts, cuts[1:]):
            C.merge(acc, e.sweep(n, a, b))
        ok1, m1 = C.compare(whole, acc, CENSUS_FLOOR)
        # and in host chunks of 7 census blocks instead of CHUNK_BLOCKS: the
        # chunk boundaries split runs and groups, never the census
        global CHUNK_BLOCKS
        keep_chunk, CHUNK_BLOCKS = CHUNK_BLOCKS, 7
        try:
            chunked = e.sweep(n, lo, hi)
        finally:
            CHUNK_BLOCKS = keep_chunk
        okc, mc = C.compare(whole, chunked, CENSUS_FLOOR)
        ok1, m1 = ok1 and okc, m1 + "; chunks: " + mc
        lo2, hi2 = r0 + 4 * 10 ** 14, r0 + 4 * 10 ** 14 + 2 * 10 ** 11
        a2 = e.sweep(n, lo2, hi2)
        b2 = small.sweep(n, lo2, hi2)
        ok2, m2 = C.compare(a2, b2, CENSUS_FLOOR)
        redo = small.stats["overflow_redo"]
    finally:
        e.bench_class = keep
        del small
    ok = ok1 and ok2 and redo > 0 and sum(whole["cnt"].values()) > 0
    return ok, (f"P6: a 1e12-root window inside a(10)'s search (benchmark "
                f"class) swept whole equals it cut at six arbitrary points "
                f"and swept in host chunks of 7 census blocks "
                f"({sum(whole['cnt'].values()):,} census squares); a tiny "
                f"queue forces {redo} overflow redos and the census is "
                f"unchanged" + ("" if ok else f" [{m1}; {m2}]"))


def g_alt_wheel(e):
    """P7: the census does not depend on the wheel depth: K, K-1 and K-3
    give the identical census from CENSUS_FLOOR up (the find's
    alternate-wheel leg) -- at a(8)'s opening, and in the benchmark class
    inside a(9)'s and a(10)'s searches."""
    C = _cpu()
    outs = []
    keep = e.bench_class
    try:
        for n, a, bc in ((8, -4 * 10 ** 10, 0), (9, 45 * 10 ** 12, 1),
                         (10, 4 * 10 ** 14, 1)):
            e.bench_class = bc
            r0 = ref_root(n)
            lo, hi = r0 + a, r0 + a + 4 * 10 ** 10
            R = region(n, *block_bounds(n, lo))
            K = e.choose_K(n, R)
            base = e.sweep(n, lo, hi)
            for k2 in (K - 1, K - 3):
                alt = e.sweep(n, lo, hi, K=k2)
                ok, msg = C.compare(base, alt, CENSUS_FLOOR)
                if not ok:
                    return False, f"P7: n={n} K={K} vs {k2}: {msg}"
            outs.append(f"n = {n}: K = {K}, {K - 1}, {K - 3}, "
                        f"{sum(base['cnt'].values()):,} squares")
    finally:
        e.bench_class = keep
    return True, ("P7: the census from depth " + str(CENSUS_FLOOR) +
                  " is identical at three wheel depths (" + "; ".join(outs)
                  + ")")

def g_bench_class(e):
    """P8: the benchmark class -- roots = 1 mod 3 in the very blocks a(9) and
    a(10) are hunted in, where no term can be (a term's root is 0 mod 3
    there) -- gives the CPU engine's census exactly, on populated windows
    above the starts.  score.py's shapes for a(9) and a(10) are swept in it."""
    C = _cpu()
    keep = e.bench_class
    tot = 0
    try:
        e.bench_class = 1
        for n, a, w in ((10, 10 ** 14 + 12345, 8000000),
                        (10, 5 * 10 ** 14, 8000000),
                        (9, 10 ** 13, 8000000), (9, 45 * 10 ** 12, 8000000)):
            r0 = ref_root(n)
            g = e.sweep(n, r0 + a, r0 + a + w)
            c = C.census(n, r0 + a, r0 + a + w, bench_class=1)
            ok, msg = C.compare(g, c, max(g["floor"] or 0, c["floor"] or 0))
            if not ok:
                return False, f"P8: n={n} offset {a}: {msg}"
            if any(d == 0 for _r, d in g["emit"]):
                return False, "P8: a term listed in the benchmark class"
            tot += sum(g["cnt"].values())
    finally:
        e.bench_class = keep
    return tot > 0, (f"P8: the benchmark class (roots = 1 mod 3 above the "
                     f"starts of a(9) and a(10), where no term can be) equals "
                     f"the CPU engine's census on four populated windows "
                     f"({tot:,} census squares), and lists no term")


def selftest(e=None):

    if not available():
        print("FAIL P0: no CUDA device -- this campaign runs on the GPU")
        return False
    e = e or Engine()
    ok = True
    for g in (lambda: g_tables(e), g_regions, lambda: g_small_parity(e),
              lambda: g_big_parity(e), lambda: g_terms(e),
              lambda: g_split(e), lambda: g_alt_wheel(e),
              lambda: g_bench_class(e)):
        good, msg = g()
        print(("PASS " if good else "FAIL ") + msg, flush=True)
        ok = ok and good
    return ok


if __name__ == "__main__":
    from huntlib import shutdown
    sys.exit(shutdown.graceful(lambda: 0 if selftest() else 1))
