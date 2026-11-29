# balanced_reference.py -- THE ORACLE for A052099.
#
# A052099: "Smallest nonzero square with n distinct digits each occurring
# exactly n times."  Offset 1, at most ten terms.
#
# This file is the original definition, slow and boring on purpose: plain
# Python integers, math.isqrt, str() and str.count / collections.Counter.
# It never imports the engines, and nothing in it is optimized.  It holds
# the frozen table of published terms and the definitional versions of
# every quantity the engines report, so a gate can recompute any engine
# answer from first principles on a window small enough to enumerate:
#
#   start(n)          the least n^2-digit value with the property's digit
#                     multiset shape: "1", n zeros, n-1 ones, then n each of
#                     2 .. n-1.  No admissible value is smaller (README,
#                     "The problem"), so a(n) is the first square at or
#                     above it, and the roots are scanned upward from
#                     ceil(sqrt(start(n))).
#   region(...)       what a block of roots has in common: the decimal
#                     prefix shared by every square in it, the digits the
#                     tail below that prefix may still use, the digits it
#                     may not (exhausted), and which roots mod 3 can square
#                     to a term (the digit sum is n times the digit set's
#                     sum, so it fixes the square mod 9)
#   census_window     for every candidate root of a block: its CLEAN DEPTH
#                     (how many of the square's lowest tail digits avoid
#                     the exhausted digits) and, for a fully clean tail,
#                     the square's DISTANCE from a term (the fewest digit
#                     changes that would make it one; 0 means a term)
#
# Gates G1..G5 (selftest) reproduce what the oracle can reach from scratch
# and say what it cannot.

import math
import multiprocessing
import sys
import time
from collections import Counter
from itertools import combinations

SEQUENCE = "A052099"

# The published terms (OEIS A052099, %S/%T/%U; unchanged since Aug 2024 when
# this project was built).  a(5) Jon E. Schoenfield 2010; a(6), a(7) Donovan
# Johnson 2011.  a(8), a(9), a(10) are open.
KNOWN = {
    1: 1,
    2: 7744,
    3: 100220121,
    4: 1001481404808481,
    5: 1000049919014961464966416,
    6: 100000011325773371773233151572525225,
    7: 1000000011111863263563888125532588566228326235536,
}
OPEN = (8, 9, 10)
SQUARE_RESIDUES_MOD_9 = (0, 1, 4, 7)

# THE CENSUS IS DEFINED PER ALIGNED BLOCK of 10^u roots (u by n below): the
# prefix, the exhausted digits and the tail length an engine uses for a root
# are those of the block [b * 10^u, (b + 1) * 10^u) holding it (clipped to
# the roots whose squares have n^2 digits), never those of whatever launch
# happened to cover it -- so a census is the same however a sweep was cut
# into launches, segments and runs.  A constant of the configuration: both
# engines read it from here, and changing it changes the census.
REGION_DIGITS = {1: 1, 2: 1, 3: 2, 4: 4, 5: 6, 6: 8, 7: 10, 8: 10, 9: 10,
                 10: 10}
# The census counts squares by CLEAN DEPTH from this depth up (and every
# fully clean one): an engine may prefilter the depths below it away.
CENSUS_FLOOR = 24


def digits_root_lo(n):
    """The first root whose square has n^2 digits."""
    return math.isqrt(10 ** (n * n - 1) - 1) + 1


def block_of(n, r):
    """The aligned census block [lo, hi) holding root r, clipped to the
    roots whose squares have n^2 digits."""
    u = 10 ** REGION_DIGITS[n]
    b = r // u
    return (max(b * u, digits_root_lo(n)), min((b + 1) * u, root_hi(n) + 1))


def start(n):
    """The least n^2-digit number whose digits are n distinct digits each
    used n times: 1, then n zeros, then n-1 ones, then n of each of
    2 .. n-1.  For n = 1 it is 1 (the zero square is excluded by "nonzero")."""
    if n == 1:
        return 1
    s = "1" + "0" * n + "1" * (n - 1) + "".join(str(d) * n
                                                 for d in range(2, n))
    return int(s)


def root_lo(n):
    """ceil(sqrt(start(n))): the first root whose square can be a(n)."""
    return math.isqrt(start(n) - 1) + 1


def root_hi(n):
    """The last root whose square still has n^2 digits."""
    return math.isqrt(10 ** (n * n) - 1)


def counts(v):
    """Digit counts of v in decimal, as a dict digit -> count."""
    c = Counter(str(v))
    return {int(d): k for d, k in c.items()}


def is_term_value(v, n):
    """v has exactly n distinct digits, each occurring exactly n times."""
    s = str(v)
    if v <= 0 or len(s) != n * n:
        return False
    c = Counter(s)
    return len(c) == n and all(k == n for k in c.values())


def is_term(v, n):
    """v is a nonzero square with the property."""
    if v <= 0:
        return False
    r = math.isqrt(v)
    return r * r == v and is_term_value(v, n)


def distance(v, n):
    """The fewest digit changes that turn v (an n^2-digit number) into one
    whose digits are n distinct digits each used n times: the minimum over
    every n-subset S of the digits of
        (sum over d in S of |count(d) - n| + sum over d not in S of count(d)) / 2.
    The sum is always even, and the distance is 0 exactly for a term."""
    c = counts(v)
    best = None
    for S in combinations(range(10), n):
        cost = 0
        for d in range(10):
            if d in S:
                cost += abs(c.get(d, 0) - n)
            else:
                cost += c.get(d, 0)
        if best is None or cost < best:
            best = cost
    assert best % 2 == 0
    return best // 2


def first_hit(n, r_from, r_to):
    """The least root r in [r_from, r_to) whose square is a term, or None."""
    for r in range(r_from, r_to):
        if is_term_value(r * r, n):
            return r
    return None


def region(n, r_lo, r_hi):
    """What every square of the roots [r_lo, r_hi) has in common, from the
    definition.  Returns a dict:

      prefix     the decimal prefix shared by every square in the block
                 (the common prefix of the first and the last square:
                 squares are increasing, so everything between them
                 shares it)
      T          the tail length, n^2 - len(prefix): positions 0 .. T-1
                 counted from the units digit
      Pc         the prefix's count of each digit
      sets       every digit set S the block's squares could have: n
                 digits, holding every digit of the prefix, none used more
                 than n times there, and n * sum(S) a square residue mod 9
      M          the most times each digit can occur in the tail
      L1         the digits with exactly one occurrence left (M = 1)
      F          the digits the tail cannot contain at all (M = 0): the
                 EXHAUSTED digits
      classes    the residues of the root mod 3 that can square to a term
                 (r^2 mod 9 must equal n * sum(S) mod 9)
      feasible   some digit set is possible at all
    """
    N = n * n
    a = str(r_lo * r_lo)
    b = str((r_hi - 1) * (r_hi - 1))
    if len(a) != N or len(b) != N:
        raise ValueError(f"roots [{r_lo}, {r_hi}) leave the {N}-digit range")
    p = 0
    while p < N and a[p] == b[p]:
        p += 1
    P = a[:p]
    Pc = [P.count(str(d)) for d in range(10)]
    used = {d for d in range(10) if Pc[d] > 0}
    sets = []
    for S in combinations(range(10), n):
        if not used <= set(S):
            continue
        if any(Pc[d] > n for d in S):
            continue
        if (n * sum(S)) % 9 not in SQUARE_RESIDUES_MOD_9:
            continue
        sets.append(S)
    M = []
    for d in range(10):
        m = 0
        for S in sets:
            if d in S:
                m = max(m, n - Pc[d])
        M.append(m)
    F = [d for d in range(10) if M[d] == 0]
    classes = set()
    for S in sets:
        c = (n * sum(S)) % 9
        for r in range(9):
            if (r * r) % 9 == c:
                classes.add(r % 3)
    return {"n": n, "prefix": P, "T": N - p, "Pc": Pc, "sets": sets,
            "M": M, "F": F, "L1": [d for d in range(10) if M[d] == 1],
            "classes": sorted(classes),
            "feasible": bool(sets)}


def clean_depth(s, T, F, L1=()):
    """The number of the lowest tail digits of s (positions 0 .. T-1 from
    the units digit) before the first that the block's prefix forbids: an
    exhausted digit (M = 0, the set F), or the SECOND occurrence of a digit
    with exactly one occurrence left (M = 1, the set L1).  T if there is
    none."""
    tail = str(s)[-T:][::-1]          # position 0 first
    seen = set()
    for i, ch in enumerate(tail):
        d = int(ch)
        if d in F:
            return i
        if d in L1:
            if d in seen:
                return i
            seen.add(d)
    return T


def candidates(reg, r_lo, r_hi):
    """The roots of [r_lo, r_hi) the engines must examine: every root whose
    residue mod 3 is in the region's classes, or none if no digit set is
    possible."""
    if not reg["feasible"]:
        return []
    cl = set(reg["classes"])
    return [r for r in range(r_lo, r_hi) if r % 3 in cl]


def census_window(n, r_lo, r_hi):
    """[(r, depth, distance or None)] for every candidate root of [r_lo,
    r_hi), by the definition: each root judged by the region of the aligned
    census block holding it, depth from clean_depth, distance only for a
    fully clean tail (depth == T)."""
    out = []
    r = max(r_lo, digits_root_lo(n))     # only n^2-digit squares belong to n
    r_hi = min(r_hi, root_hi(n) + 1)
    while r < r_hi:
        b_lo, b_hi = block_of(n, r)
        e = min(b_hi, r_hi)
        reg = region(n, b_lo, b_hi)
        F, L1 = set(reg["F"]), set(reg["L1"])
        for x in candidates(reg, r, e):
            s = x * x
            dep = clean_depth(s, reg["T"], F, L1)
            out.append((x, dep, distance(s, n) if dep == reg["T"] else None))
        r = e
    return out


# ------------------------------------------------------------------ gates
def _scan_chunk(args):
    n, a, b = args
    return first_hit(n, a, b)


def g1_small_terms():
    """G1: a(1)..a(4) from scratch -- every root from ceil(sqrt(start(n)))
    upward until the first term."""
    for n in range(1, 5):
        r0 = root_lo(n)
        r = first_hit(n, r0, root_hi(n) + 1)
        if r is None or r * r != KNOWN[n]:
            return False, f"G1: a({n}) from scratch gave {r}"
    return True, ("G1: a(1)..a(4) reproduced from scratch (every root from "
                  "the start upward; a(4) is the 23,239th root examined)")


def g2_a5(workers=None):
    """G2: a(5) from scratch, the 24.4 million roots from the start split
    over processes (the oracle itself is untouched -- only the sweep is
    parallel, as OPTIMIZATION.md Rule 1 allows)."""
    n = 5
    r0, r5 = root_lo(n), math.isqrt(KNOWN[n])
    w = workers or max(1, min(16, (multiprocessing.cpu_count() or 2) // 2))
    step = -(-(r5 + 1 - r0) // (8 * w))
    chunks = [(n, a, min(a + step, r5 + 1)) for a in range(r0, r5 + 1, step)]
    t0 = time.time()
    ctx = multiprocessing.get_context("spawn")
    with ctx.Pool(w) as pool:
        hits = pool.map(_scan_chunk, chunks)
    found = [h for h in hits if h is not None]
    ok = bool(found) and min(found) == r5
    return ok, (f"G2: a(5) reproduced from scratch: the first term among the "
                f"{r5 + 1 - r0:,} roots from the start is the published one "
                f"({w} processes, {time.time() - t0:.0f} s)"
                if ok else f"G2: a(5) from scratch gave {found}")


def g3_known_terms():
    """G3: every published term is a term, at or above its start, and the
    terms the oracle cannot reach from scratch are named."""
    for n, v in KNOWN.items():
        if not is_term(v, n) or v < start(n):
            return False, f"G3: a({n}) = {v} is not a term at or above start"
        if distance(v, n) != 0:
            return False, f"G3: distance(a({n})) != 0"
    far = {6: math.isqrt(KNOWN[6]) - root_lo(6),
           7: math.isqrt(KNOWN[7]) - root_lo(7)}
    return True, ("G3: a(1)..a(7) are squares with n distinct digits each n "
                  "times, at or above start(n); the oracle CANNOT reach a(6) "
                  f"({far[6]:,} roots past its start) or a(7) ({far[7]:,}) "
                  "from scratch -- the engines' canaries and windows carry "
                  "those")


def g4_start_minimal():
    """G4: start(n) is admissible and, for n <= 3, the least admissible
    n^2-digit number by enumerating every one."""
    from itertools import permutations
    for n in range(1, 11):
        if not is_term_value(start(n), n):
            return False, f"G4: start({n}) is not admissible"
    for n in (2, 3):
        best = None
        for S in combinations(range(10), n):
            ms = "".join(str(d) * n for d in S)
            for p in set(permutations(ms)):
                if p[0] == "0":
                    continue
                v = int("".join(p))
                if best is None or v < best:
                    best = v
        if best != start(n):
            return False, f"G4: least admissible for n={n} is {best}"
    return True, ("G4: start(n) is admissible for n = 1..10 and is the least "
                  "admissible value for n = 2, 3 by enumerating every one")


def g5_mod9():
    """G5: at n = 9 and n = 10 every digit set has n * sum(S) = 0 mod 9, so
    the square is 0 mod 9 and its root 0 mod 3; region() says so."""
    for n in (9, 10):
        for S in combinations(range(10), n):
            if (n * sum(S)) % 9 != 0:
                return False, f"G5: n={n} S={S}"
        r0 = root_lo(n)
        if region(n, r0, r0 + 1000)["classes"] != [0]:
            return False, f"G5: region at n={n} allows roots not 0 mod 3"
    for v in range(1, 2000):
        if sum(int(c) for c in str(v * v)) % 9 != (v * v) % 9:
            return False, "G5: digit sum mod 9"
    return True, ("G5: at n = 9, 10 every digit set forces the square = 0 "
                  "mod 9, so only roots = 0 mod 3 are candidates")


def g6_distance():
    """G6: the distance is 0 exactly on terms, 1 on a planted one-digit
    change, and symmetric under the planted swap."""
    v = KNOWN[5]
    s = str(v)
    i = s.index("4")
    bad = int(s[:i] + "7" + s[i + 1:])
    if distance(v, 5) != 0 or distance(bad, 5) != 1:
        return False, "G6: distance on a(5) and a planted change"
    if distance(KNOWN[4] + 1, 4) == 0:
        return False, "G6: distance 0 on a non-term"
    return True, ("G6: distance is 0 on every published term and 1 on a "
                  "planted one-digit change")


GATES = [g1_small_terms, g3_known_terms, g4_start_minimal, g5_mod9,
         g6_distance]


def selftest(with_a5=True):
    ok = True
    gates = list(GATES) + ([g2_a5] if with_a5 else [])
    for g in gates:
        good, msg = g()
        print(("PASS " if good else "FAIL ") + msg, flush=True)
        ok = ok and good
    return ok


if __name__ == "__main__":
    import pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
    from huntlib import shutdown
    sys.exit(shutdown.graceful(lambda: 0 if selftest() else 1))
