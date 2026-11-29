# balanced_search.py -- THE CPU ENGINE for A052099 (an independent exact
# implementation; in this GPU project it appears only in gates and in a
# find's confirmations, never as the hunting engine).
#
# It answers the same questions as the GPU engine on any window of roots --
# the census of clean depths, the distances of the fully clean squares, the
# terms -- by different machinery, so that agreement means something:
#
#   region      integer arithmetic only (floor division against powers of
#               ten for the common prefix, divmod for its digit counts, the
#               digit sets enumerated as 10-bit masks); the oracle uses
#               str() and itertools.combinations, the GPU engine's host
#               code compares decimal strings
#   wheel       the roots mod 10^k whose square's lowest k digits avoid the
#               exhausted digits, by squaring EVERY residue (numpy, k <= 6);
#               the GPU engine grows its table digit by digit on the device
#   depth       the square's digits taken one divmod at a time from the
#               first unchecked position; the GPU engine compares chunk
#               tables over base-10^9 limbs, the oracle reads str()
#   distance    the counts sorted, the n largest taken; the oracle tries
#               every n-subset of the digits
#
# Nothing here imports the GPU engine or calls the oracle for a count; the
# only thing read from balanced_reference.py is the census DEFINITION (the
# block size per n and the census floor), which both engines must share.

import math
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))

from balanced_reference import REGION_DIGITS, CENSUS_FLOOR   # noqa: E402

MASK64 = (1 << 64) - 1
WHEEL_DIGITS = 6
EMIT_MAX = 1           # fully clean squares at distance <= this are listed
DIST_TOP = 63          # distances above this share one bucket


def first_root(n):
    """The first root whose square has n^2 digits."""
    return math.isqrt(10 ** (n * n - 1) - 1) + 1


def last_root(n):
    return math.isqrt(10 ** (n * n) - 1)


def start_root(n):
    """ceil(sqrt(start(n))), from the start value built by arithmetic:
    1 * 10^(n^2 - 1), plus n - 1 ones after the n zeros, plus n of each
    digit 2 .. n - 1 below them."""
    if n == 1:
        return 1
    N = n * n
    v = 10 ** (N - 1)
    pos = N - 1 - n                     # below the 1 and the n zeros
    digs = [1] * (n - 1) + [d for d in range(2, n) for _ in range(n)]
    for d in digs:
        pos -= 1
        v += d * 10 ** pos
    return math.isqrt(v - 1) + 1


def block(n, r):
    u = 10 ** REGION_DIGITS[n]
    b = r // u
    return max(b * u, first_root(n)), min((b + 1) * u, last_root(n) + 1)


class Region:
    __slots__ = ("n", "T", "Pc", "F", "L1", "M", "classes", "feasible", "p")

    def __repr__(self):
        return (f"Region(n={self.n}, T={self.T}, Pc={self.Pc}, F={sorted(self.F)}, "
                f"M={self.M}, classes={self.classes}, feasible={self.feasible})")


def region(n, lo, hi):
    """The common facts of the roots [lo, hi): see balanced_reference.region
    for the definition; computed here with integers only."""
    N = n * n
    a, b = lo * lo, (hi - 1) * (hi - 1)
    if a < 10 ** (N - 1) or b >= 10 ** N:
        raise ValueError("block leaves the n^2-digit range")
    p = 0
    while p < N:
        sh = 10 ** (N - p - 1)
        if a // sh != b // sh:
            break
        p += 1
    T = N - p
    pv = a // 10 ** T
    Pc = [0] * 10
    for _ in range(p):
        pv, d = divmod(pv, 10)
        Pc[d] += 1
    usedmask = sum(1 << d for d in range(10) if Pc[d])
    sets = []
    for mask in range(1 << 10):
        if bin(mask).count("1") != n or (mask & usedmask) != usedmask:
            continue
        digs = [d for d in range(10) if mask >> d & 1]
        if max(Pc[d] for d in digs) > n:
            continue
        if (n * sum(digs)) % 9 not in (0, 1, 4, 7):
            continue
        sets.append(digs)
    M = [0] * 10
    for digs in sets:
        for d in digs:
            M[d] = max(M[d], n - Pc[d])
    classes = set()
    for digs in sets:
        want = (n * sum(digs)) % 9
        for c in range(3):
            # the residues c, c + 3, c + 6 mod 9 square to these
            if any(((c + 3 * t) ** 2) % 9 == want for t in range(3)):
                classes.add(c)
    R = Region()
    R.n, R.T, R.Pc, R.p = n, T, Pc, p
    R.M = M
    R.F = frozenset(d for d in range(10) if M[d] == 0)
    R.L1 = frozenset(d for d in range(10) if M[d] == 1)
    R.classes = tuple(sorted(classes))
    R.feasible = bool(sets)
    return R


_WHEELS = {}


def wheel(F, k):
    """Sorted residues w mod 10^k with no digit of F among the lowest k
    digits of w^2 -- every residue squared and tested (k <= 6)."""
    key = (frozenset(F), k)
    if key in _WHEELS:
        return _WHEELS[key]
    mod = 10 ** k
    x = np.arange(mod, dtype=np.int64)
    sq = (x * x) % mod
    ok = np.ones(mod, dtype=bool)
    for i in range(k):
        dig = (sq // 10 ** i) % 10
        for f in F:
            ok &= dig != f
    w = [int(v) for v in x[ok]]
    _WHEELS[key] = w
    return w


def distance_of_counts(C, n):
    """The fewest digit changes to a term, from the digit counts C (a list
    of ten): keep the n most frequent digits, pay |count - n| on each and
    the whole count on the rest; half of that."""
    order = sorted(C, reverse=True)
    cost = sum(abs(c - n) for c in order[:n]) + sum(order[n:])
    return cost // 2


def digit_counts(v):
    """Ten digit counts of v > 0, one divmod by 10 at a time."""
    C = [0] * 10
    while v:
        v, d = divmod(v, 10)
        C[d] += 1
    return C


def is_term(v, n):
    """Independent check: n^2 digits, every count 0 or n, n of them n."""
    if v <= 0:
        return False
    r = math.isqrt(v)
    if r * r != v:
        return False
    C = digit_counts(v)
    return sum(C) == n * n and all(c in (0, n) for c in C) and \
        sum(1 for c in C if c == n) == n


def new_census():
    return {"cnt": {}, "xor": {}, "full": 0, "dist": {}, "emit": [],
            "floor": None}


def merge(acc, part):
    for d, c in part["cnt"].items():
        acc["cnt"][d] = acc["cnt"].get(d, 0) + c
    for d, x in part["xor"].items():
        acc["xor"][d] = acc["xor"].get(d, 0) ^ x
    acc["full"] += part["full"]
    for d, c in part["dist"].items():
        acc["dist"][d] = acc["dist"].get(d, 0) + c
    acc["emit"].extend(part["emit"])
    if part["floor"] is not None:
        acc["floor"] = (part["floor"] if acc["floor"] is None
                        else max(acc["floor"], part["floor"]))
    return acc


def census(n, r_lo, r_hi, emit_max=EMIT_MAX, bench_class=0):
    """The census of the candidate roots in [r_lo, r_hi), each judged by
    the region of the aligned block holding it:

      cnt[depth], xor[depth]   for every candidate whose clean depth is at
                               least this engine's wheel depth in its block
                               (recorded as `floor`, the largest over the
                               blocks): how many, and the xor of their
                               offsets (r - start_root(n)) mod 2^64
      full                     candidates whose whole tail is clean
      dist[d]                  ... of those, how many at each distance
                               (DIST_TOP and above share a bucket)
      emit                     [(r, distance)] for the fully clean ones at
                               distance <= emit_max, r ascending
    """
    acc = new_census()
    ref = start_root(n)
    r = max(r_lo, first_root(n))         # only n^2-digit squares belong to n
    r_hi = min(r_hi, last_root(n) + 1)
    while r < r_hi:
        b_lo, b_hi = block(n, r)
        e = min(r_hi, b_hi)
        reg = region(n, b_lo, b_hi)
        if reg.feasible:
            merge(acc, _census_block(n, reg, r, e, ref, emit_max,
                                     bench_class))
        r = e
    acc["emit"].sort()
    return acc


def _census_block(n, reg, lo, hi, ref, emit_max, bench_class=0):
    out = new_census()
    T = reg.T
    k = min(WHEEL_DIGITS, T)
    out["floor"] = k
    W = wheel(reg.F, k)
    mod = 10 ** k
    tmod = 10 ** T
    F, L1 = reg.F, reg.L1
    cls = set(reg.classes)
    if bench_class and cls == {0}:
        # a benchmark class: the roots of a class mod 3 that no term of
        # this block can be in (the GPU engine's bench_class, gated P8)
        cls = {bench_class}
    Pc = reg.Pc
    period = lo - lo % mod
    while period < hi:
        for w in W:
            r = period + w
            if r < lo:
                continue
            if r >= hi:
                break
            if r % 3 not in cls:
                continue
            # the depth from the units digit: an exhausted digit, or the
            # second of a digit with one occurrence left, ends it (the
            # wheel guarantees only the first; the rest is read here)
            x = (r * r) % tmod
            pos = 0
            seen = 0
            while pos < T:
                x, d = divmod(x, 10)
                if d in F:
                    break
                if d in L1:
                    if seen >> d & 1:
                        break
                    seen |= 1 << d
                pos += 1
            off = (r - ref) & MASK64
            out["cnt"][pos] = out["cnt"].get(pos, 0) + 1
            out["xor"][pos] = out["xor"].get(pos, 0) ^ off
            if pos == T:
                out["full"] += 1
                C = digit_counts((r * r) % tmod)
                # leading zeros of the tail are tail digits too
                C[0] += T - sum(C)
                C = [C[d] + Pc[d] for d in range(10)]
                dist = distance_of_counts(C, n)
                b = min(dist, DIST_TOP)
                out["dist"][b] = out["dist"].get(b, 0) + 1
                if dist <= emit_max:
                    out["emit"].append((r, dist))
        period += mod
    return out


def first_hit(n, r_from, r_to):
    """The least root in [r_from, r_to) whose square is a term, swept block
    by block through the census; None if there is none."""
    r = r_from
    while r < r_to:
        e = min(r_to, block(n, r)[1])
        c = census(n, r, e)
        hits = [x for x, d in c["emit"] if d == 0]
        if hits:
            return min(hits)
        r = e
    return None


def compare(a, b, floor):
    """(ok, msg): two censuses agree on every depth >= floor, on the fully
    clean count, the distance histogram and the listed squares."""
    for key in ("cnt", "xor"):
        da = {d: v for d, v in a[key].items() if d >= floor and v}
        db = {d: v for d, v in b[key].items() if d >= floor and v}
        if da != db:
            diff = sorted(set(da.items()) ^ set(db.items()))[:4]
            return False, f"{key} differs at depth >= {floor}: {diff}"
    if a["full"] != b["full"]:
        return False, f"full {a['full']} != {b['full']}"
    if {d: v for d, v in a["dist"].items() if v} != \
            {d: v for d, v in b["dist"].items() if v}:
        return False, f"dist {a['dist']} != {b['dist']}"
    if sorted(a["emit"]) != sorted(b["emit"]):
        return False, f"emit {a['emit'][:3]} != {b['emit'][:3]}"
    return True, "agree"


# ------------------------------------------------------------------ gates
def _oracle_census(n, lo, hi):
    import balanced_reference as ref
    out = new_census()
    r0 = start_root(n)
    for r, dep, dist in ref.census_window(n, lo, hi):
        off = (r - r0) & MASK64
        out["cnt"][dep] = out["cnt"].get(dep, 0) + 1
        out["xor"][dep] = out["xor"].get(dep, 0) ^ off
        if dist is not None:
            out["full"] += 1
            b = min(dist, DIST_TOP)
            out["dist"][b] = out["dist"].get(b, 0) + 1
            if dist <= EMIT_MAX:
                out["emit"].append((r, dist))
    return out


def gate_windows():
    """Small windows the oracle can enumerate, at the places that matter:
    the start of every n, around every published term, the census block
    boundaries, the ends of the n^2-digit range."""
    import balanced_reference as ref
    import random
    rng = random.Random(52099)
    W = []
    for n in range(2, 11):
        r0 = start_root(n)
        lo, hi = first_root(n), last_root(n) + 1
        W.append((n, r0, r0 + 3000))
        W.append((n, r0 - 2000, r0 + 1000))
        W.append((n, lo, lo + 2000))
        W.append((n, hi - 2000, hi))
        for _ in range(2):
            if hi - lo > 6000:
                x = rng.randrange(lo, hi - 3000)
                W.append((n, x, x + 2500))
        u = 10 ** REGION_DIGITS[n]
        bnd = (r0 // u + 1) * u
        W.append((n, bnd - 1500, bnd + 1500))
    for n, v in ref.KNOWN.items():
        if n < 2:
            continue
        rt = math.isqrt(v)
        W.append((n, rt - 2500, rt + 500))
    out = []
    for n, a, b in W:
        a, b = max(a, first_root(n)), min(b, last_root(n) + 1)
        if a < b:
            out.append((n, a, b))
    return out


def g_region():
    import balanced_reference as ref
    n_ok = 0
    for n, lo, hi in gate_windows():
        r = lo
        while r < hi:
            b_lo, b_hi = block(n, r)
            if (b_lo, b_hi) != ref.block_of(n, r):
                return False, f"C1: block of {r} at n={n}"
            mine = region(n, b_lo, b_hi)
            o = ref.region(n, b_lo, b_hi)
            if (mine.T, mine.Pc, sorted(mine.F), mine.M, list(mine.classes),
                    mine.feasible) != (o["T"], o["Pc"], o["F"], o["M"],
                                       o["classes"], o["feasible"]):
                return False, f"C1: region n={n} [{b_lo},{b_hi}): {mine} vs {o}"
            n_ok += 1
            r = min(hi, b_hi)
        # and sub-blocks of every size, which the census never uses but the
        # derivation must get right
        for span in (1, 7, 100, 999):
            if lo + span <= hi:
                mine = region(n, lo, lo + span)
                o = ref.region(n, lo, lo + span)
                if (mine.T, mine.Pc, sorted(mine.F), mine.M) != \
                        (o["T"], o["Pc"], o["F"], o["M"]):
                    return False, f"C1: sub-block n={n} {lo}+{span}"
                n_ok += 1
    return True, (f"C1: the integer-arithmetic region equals the oracle's "
                  f"string one on {n_ok} blocks (n = 2..10: starts, published "
                  f"terms, block boundaries, both ends of the n^2-digit range)")


def g_wheel():
    import balanced_reference as ref
    for F in ([0], [0, 1], [0, 1, 2], [9], [3, 7], [], [0, 5, 8]):
        for k in range(1, 5):
            mine = wheel(F, k)
            want = [w for w in range(10 ** k)
                    if all(int(c) not in F for c in
                           str((w * w) % 10 ** k).zfill(k))]
            if mine != want:
                return False, f"C2: wheel F={F} k={k}"
    return True, ("C2: the brute-force wheel equals the definition (str of "
                  "every square, zero-filled) for seven digit sets, k = 1..4")


def g_census():
    n_win = n_cand = n_full = 0
    for n, lo, hi in gate_windows():
        mine = census(n, lo, hi)
        want = _oracle_census(n, lo, hi)
        ok, msg = compare(mine, want, mine["floor"] or 0)
        if not ok:
            return False, f"C3: census n={n} [{lo},{hi}): {msg}"
        n_win += 1
        n_cand += sum(want["cnt"].values())
        n_full += want["full"]
    return True, (f"C3: the census equals the oracle's root by root on "
                  f"{n_win} windows ({n_cand:,} candidates the oracle judged, "
                  f"{n_full:,} fully clean): every depth above the wheel, the "
                  f"distances and the listed squares")


def g_terms():
    import balanced_reference as ref
    for n in range(1, 5):
        r = first_hit(n, start_root(n), last_root(n) + 1)
        if r is None or r * r != ref.KNOWN[n]:
            return False, f"C4: a({n}) end to end gave {r}"
    for n in (5, 6, 7):
        rt = math.isqrt(ref.KNOWN[n])
        r = first_hit(n, rt - 200000, rt + 1000)
        if r != rt:
            return False, f"C4: a({n}) window gave {r}"
    for n, v in ref.KNOWN.items():
        if not is_term(v, n):
            return False, f"C4: is_term(a({n}))"
    return True, ("C4: a(1)..a(4) re-derived end to end from the start; "
                  "a(5), a(6), a(7) are the least term in the 200,000 roots "
                  "below each (the oracle's G2 and the GPU canaries carry the "
                  "rest of the line)")


def g_planted():
    n = 8
    r0 = start_root(n)
    a = census(n, r0 - 50000, r0)
    b = {k: (dict(v) if isinstance(v, dict) else
             (list(v) if isinstance(v, list) else v)) for k, v in a.items()}
    d = max(b["cnt"])
    b["cnt"][d] += 1
    c = {k: (dict(v) if isinstance(v, dict) else
             (list(v) if isinstance(v, list) else v)) for k, v in a.items()}
    c["xor"][d] ^= 1
    e = dict(a, emit=a["emit"] + [(r0, 1)])
    caught = sum(1 for z in (b, c, e) if not compare(a, z, 0)[0])
    return caught == 3 and compare(a, a, 0)[0], (
        "C5: the census comparator catches a planted count, a planted xor "
        "and a planted listed square, and passes the census against itself")


GATES = [g_region, g_wheel, g_census, g_terms, g_planted]


def selftest():
    ok = True
    for g in GATES:
        good, msg = g()
        print(("PASS " if good else "FAIL ") + msg, flush=True)
        ok = ok and good
    return ok


if __name__ == "__main__":
    from huntlib import shutdown
    sys.exit(shutdown.graceful(lambda: 0 if selftest() else 1))
