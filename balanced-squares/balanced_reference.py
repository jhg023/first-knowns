# balanced_reference.py -- THE ORACLE for the balanced-power entries.
#
#   A052099  "Smallest nonzero square with n distinct digits each occurring
#            exactly n times."  (complete: a(8), a(9), a(10) found here)
#   A052093  "a(n)^4 is the smallest fourth power whose decimal expansion
#            digits occur with same frequency n."      (a(n) is the ROOT)
#   A052094  "Smallest fourth powers whose decimal expansion digits occur
#            with same frequency n."                   (a(n) is the POWER)
#   A054212  "a(n)^5 is the smallest fifth power whose decimal digits occur
#            with same frequency n."                   (the root)
#   A054213  "Smallest fifth powers whose decimal expansion digits occur
#            with same frequency n."                   (the power)
#   A052071  "a(n)^3 is the smallest cube whose digits occur with the same
#            frequency n."                             (the root)
#   A052072  "Smallest cubes whose digits occur with the same frequency n."
#                                                      (the power)
#
# This file is the original definitions, slow and boring on purpose: plain
# Python integers, an integer e-th root, str() and str.count / Counter, and
# itertools.combinations.  It never imports the engines, and nothing in it is
# optimized.  It holds the frozen tables of published terms and the
# definitional versions of every quantity the engines report.
#
# THE LINES.  A power whose digits all occur n times uses some number k of
# distinct digits, each exactly n times, so it has N = k*n digits.  For a
# "same frequency" entry a(n) is therefore the first hit of the first LENGTH
# k = 1, 2, ..., 10 that has one (a shorter power is a smaller one); A052099
# asks for k = n only.  A LINE is one (family, n, k): the roots whose e-th
# powers have N digits, scanned upward from the root of start(N), the least
# N-digit value with the line's digit shape (README, "Where the search
# starts").
#
# THE CENSUS of a line (the quantity the engines report and the frozen
# benchmarks pin) is defined here, in spec() and region():
#
#   * every root is judged by its CENSUS BLOCK, the aligned 10^u roots
#     holding it (clipped to the line's N-digit roots), whose powers share
#     the decimal PREFIX of the block's first and last powers;
#   * mode "union" (A052099, frozen 2026-11-29): one judgement per root, by
#     the union of the digit sets the prefix allows; classes mod 3;
#   * mode "set" (the same-frequency entries): one judgement per (root,
#     digit set S) PAIR, for every k-set S the prefix allows whose residue
#     class mod 9 the root's e-th power can take; classes mod 9;
#   * the CLEAN DEPTH of a pair: the tail digits read from the units digit
#     up to the first one the pair forbids -- a digit outside S, a digit the
#     prefix already uses n times, or the second of a digit it uses n - 1
#     times; a pair clean to the FLOOR or over its whole tail is recorded,
#     and a fully clean one gets its DISTANCE from a term.
#
# Gates G1..G7 (selftest) reproduce what the oracle can reach from scratch
# and say what it cannot.

import math
import multiprocessing
import sys
import time
from collections import Counter
from itertools import combinations

# ----------------------------------------------------------------- families
# Each family is named by the entry whose a(n) is the ROOT (A052099 names
# its only entry, whose a(n) is the square).
FAMILIES = {
    "A052099": {"e": 2, "mode": "union", "root_seq": None,
                "power_seq": "A052099", "what": "squares"},
    "A052093": {"e": 4, "mode": "set", "root_seq": "A052093",
                "power_seq": "A052094", "what": "fourth powers"},
    "A054212": {"e": 5, "mode": "set", "root_seq": "A054212",
                "power_seq": "A054213", "what": "fifth powers"},
    "A052071": {"e": 3, "mode": "set", "root_seq": "A052071",
                "power_seq": "A052072", "what": "cubes"},
}
NAMES = {
    "A052099": ("Smallest nonzero square with n distinct digits each "
                "occurring exactly n times."),
    "A052093": ("a(n)^4 is the smallest fourth power whose decimal expansion "
                "digits occur with same frequency n."),
    "A052094": ("Smallest fourth powers whose decimal expansion digits occur "
                "with same frequency n."),
    "A054212": ("a(n)^5 is the smallest fifth power whose decimal digits "
                "occur with same frequency n."),
    "A054213": ("Smallest fifth powers whose decimal expansion digits occur "
                "with same frequency n."),
    "A052071": ("a(n)^3 is the smallest cube whose digits occur with the same "
                "frequency n."),
    "A052072": "Smallest cubes whose digits occur with the same frequency n.",
    "A052069": ("a(n)^2 is the smallest square whose digits occur with the "
                "same frequency n."),
    "A052070": ("Smallest square all of whose digits occur with the same "
                "frequency n."),
}

# The published terms (the OEIS data, re-read from a clone of oeisdata on
# 2026-11-29): each entry exactly as published, under its own index.
KNOWN = {
    "A052099": {1: 1, 2: 7744, 3: 100220121, 4: 1001481404808481,
                5: 1000049919014961464966416,
                6: 100000011325773371773233151572525225,
                7: 1000000011111863263563888125532588566228326235536},
    "A052093": {1: 0, 2: 207, 3: 130398, 4: 5694207, 5: 426424828,
                6: 18304641024, 7: 1002719491659},
    "A052094": {1: 0, 2: 1836036801, 3: 289123718973983667216,
                4: 1051315345334684056886604801,
                5: 33065106952901022329359695121613056,
                6: 112265125207703310302573655130362165067776,
                7: 1010922420949465152104650155209626996061445542961},
    "A054212": {1: 0, 2: 2955, 3: 49995, 4: 10365589, 5: 75418384,
                6: 2592877410, 7: 100661113419, 8: 3989342709778,
                9: 2826734132736, 10: 78074715540102},
    "A054213": {1: 0, 2: 225313610074846875,
                3: 312343781246875156246875,
                4: 119665765800843104737370354851986949,
                5: 2439979134100773706931016420916722663424,
                6: 117195225794292252449115584887987847895470100000,
                7: 10334956410016814668660393585195309584134568401459883099,
                8: int("101043116491890976333970379848649871847386668030177"
                       "6494470190368")},
    "A052071": {1: 0, 2: 11, 3: 888, 4: 2830479, 5: 120023142,
                6: 6351783105, 7: 267745815817, 8: 13280759167047,
                9: 590468464050360},
    "A052072": {1: 0, 2: 1331, 3: 700227072, 4: 22676697737363992239,
                5: 1728999927211172788179288,
                6: 256263633328535368685258882625,
                7: 19194114355415391344355399945943513,
                8: 2342441231418833141828248411332348812823,
                9: 205868605552262066002288552888058522686656000},
    "A052069": {1: 0, 2: 88, 3: 10011, 4: 31646191, 5: 16431563,
                6: 667567716, 7: 10715008859, 8: 652246443112,
                9: 15647628653832, 10: 781035313645040,
                11: 23527926717739784, 12: 331680389653656009,
                13: 25107103902348156000, 14: 636399642171128584620},
}
# A052099's terms found by this project's campaign (2026-11-29; evidence/).
FOUND_HERE = {
    "A052099": {
        8: int("1000000001111111222788494845584579929858297484797725598257475249"),
        9: int("1000000000111111112222222276975958377379538568988673855369398376"
               "36956376752596889"),
        10: int("10000000000111111111222222222233334856469487563759548853976959"
                "78948674456796453664378784739878939556")},
}
# Where a fresh campaign opens: the first n past the published data.  A
# campaign hunts EVERY n from here upward, WITH NO LAST TERM (CLAUDE.md 5b):
# there is no list of open terms to run out of.  It stops on its own only
# at a finite entry's last possible term (LAST_N) or at the engine's
# ceiling, a line longer than balanced_gpu.MAX_DIGITS, which lies far past
# anything a campaign can reach (README, "The ceiling").
FIRST_OPEN = {"A052099": 8, "A052093": 8, "A054212": 11, "A052071": 10}
# Entries that END: A052099 asks for n DISTINCT digits, so n <= 10 and it has
# at most ten terms.  The same-frequency entries have no last term.
LAST_N = {"A052099": 10}
# A052099's historical tuple (the campaign that completed it)
A052099_OPEN = (8, 9, 10)


def open_terms(fam, first=None):
    """The terms a campaign of `fam` hunts, in order: n = first, first + 1,
    ... -- without end unless the entry itself ends (LAST_N)."""
    n = FIRST_OPEN[fam] if first is None else first
    last = LAST_N.get(fam)
    while last is None or n <= last:
        yield n
        n += 1

# --------------------------------------------------- the census definition
# A052099 (frozen 2026-11-29): census blocks of 10^REGION_DIGITS[n] roots,
# the census counted from CENSUS_FLOOR.
REGION_DIGITS = {1: 1, 2: 1, 3: 2, 4: 4, 5: 6, 6: 8, 7: 10, 8: 10, 9: 10,
                 10: 10}
CENSUS_FLOOR = 24
# The same-frequency entries: census blocks of 10^SET_U roots on every line
# (OPTIMIZATION_LOG.md round 14: at the day-long lengths, where roots have
# 18 to 21 digits, 10^5 beat 10^6 by 1.11-1.29x and 10^7 by 1.4-1.8x, and
# 10^4 lost 2-4x, the wheel then being held to 7 digits); the census counted
# from SET_FLOOR (three base-10^9 limbs).
SET_U = 5
SET_FLOOR = 27
# A census pair (root, S) enters the xor of its depth as (offset + mask(S) *
# XOR_MIX) mod 2^64; mask(S) = 0 in union mode, so A052099's census is
# unchanged.
XOR_MIX = 0x9E3779B97F4A7C15


def eres9(e):
    """The residues mod 9 of e-th powers."""
    return sorted({pow(x, e, 9) for x in range(9)})


def classes9(e, c):
    """The residues x mod 9 with x^e = c (mod 9)."""
    return [x for x in range(9) if pow(x, e, 9) == c]


def iroot(v, e):
    """floor(v^(1/e)) for an integer v >= 0, by integer Newton iteration."""
    if v < 0:
        raise ValueError("negative")
    if v < 2:
        return v
    x = 1 << ((v.bit_length() + e - 1) // e)       # >= the root
    while True:
        y = ((e - 1) * x + v // x ** (e - 1)) // e
        if y >= x:
            break
        x = y
    while x ** e > v:
        x -= 1
    while (x + 1) ** e <= v:
        x += 1
    return x


class Spec:
    """One line: (family, n, k) and its census definition."""
    __slots__ = ("fam", "e", "n", "k", "N", "mode", "u", "floor")

    def __init__(self, fam, e, n, k, N, mode, u, floor):
        self.fam, self.e, self.n, self.k, self.N = fam, e, n, k, N
        self.mode, self.u, self.floor = mode, u, floor

    def key(self):
        return (self.fam, self.e, self.n, self.k, self.N, self.mode, self.u,
                self.floor)

    def __eq__(self, o):
        return isinstance(o, Spec) and self.key() == o.key()

    def __hash__(self):
        return hash(self.key())

    def __repr__(self):
        return (f"Spec({self.fam} e={self.e} n={self.n} k={self.k} "
                f"N={self.N} {self.mode} u={self.u} floor={self.floor})")


def census_u(e, N):
    """The census block digits u of a same-frequency line: SET_U on every
    line (a block's prefix is then roughly the root's digits less six)."""
    return SET_U


def spec(fam, n, k=None):
    """The line (fam, n, k): A052099 has k = n only."""
    F = FAMILIES[fam]
    e = F["e"]
    if F["mode"] == "union":
        if k is not None and k != n:
            raise ValueError("A052099 has only k = n")
        return Spec(fam, e, n, n, n * n, "union", REGION_DIGITS[n],
                    CENSUS_FLOOR)
    if not 1 <= k <= 10:
        raise ValueError("k is 1..10")
    N = n * k
    return Spec(fam, e, n, k, N, "set", census_u(e, N), SET_FLOOR)


def lengths(fam, n):
    """The k of each line of term n, in the order they are searched."""
    if FAMILIES[fam]["mode"] == "union":
        return [n]
    return list(range(1, 11))


def start(L):
    """The least N-digit number whose digits are k distinct digits each used
    n times: n ones for k = 1; else "1", n zeros, n - 1 ones, then n of each
    of 2 .. k - 1."""
    n, k = L.n, L.k
    if k == 1:
        return int("1" * n)
    s = "1" + "0" * n + "1" * (n - 1) + "".join(str(d) * n
                                                 for d in range(2, k))
    return int(s)


def root_lo(L):
    """ceil(start ^ (1/e)): the first root whose power can be a term."""
    return iroot(start(L) - 1, L.e) + 1


def digits_root_lo(L):
    """The first root whose power has N digits."""
    return iroot(10 ** (L.N - 1) - 1, L.e) + 1


def root_hi(L):
    """The last root whose power has N digits."""
    return iroot(10 ** L.N - 1, L.e)


def block_of(L, r):
    """The aligned census block [lo, hi) holding root r, clipped to the roots
    whose powers have N digits."""
    U = 10 ** L.u
    b = r // U
    return max(b * U, digits_root_lo(L)), min((b + 1) * U, root_hi(L) + 1)


def counts(v):
    """Digit counts of v in decimal, as a dict digit -> count."""
    return {int(d): c for d, c in Counter(str(v)).items()}


def is_term_value(v, L):
    """v has N digits: exactly k distinct digits, each exactly n times."""
    s = str(v)
    if v <= 0 or len(s) != L.N:
        return False
    c = Counter(s)
    return len(c) == L.k and all(x == L.n for x in c.values())


def same_frequency(v, n):
    """Every decimal digit of v >= 0 occurs exactly n times."""
    return all(x == n for x in Counter(str(v)).values())


def is_term(v, fam, n):
    """v is an e-th power with the family's property for n (A052099: nonzero,
    n distinct digits each n times; the others: every digit n times, 0 for
    n = 1 included)."""
    e = FAMILIES[fam]["e"]
    if v < 0:
        return False
    r = iroot(v, e)
    if r ** e != v:
        return False
    if fam == "A052099":
        return v > 0 and is_term_value(v, spec(fam, n))
    return same_frequency(v, n)


def distance(v, L):
    """The fewest digit changes that turn v (an N-digit number) into one
    whose digits are k distinct digits each used n times: the minimum over
    every k-subset S of the digits of
        (sum over d in S of |count(d) - n| + sum over d not in S of count(d)) / 2.
    The sum is always even, and the distance is 0 exactly for a term."""
    c = counts(v)
    best = None
    for S in combinations(range(10), L.k):
        cost = 0
        for d in range(10):
            if d in S:
                cost += abs(c.get(d, 0) - L.n)
            else:
                cost += c.get(d, 0)
        if best is None or cost < best:
            best = cost
    assert best % 2 == 0
    return best // 2


def first_hit(L, r_from, r_to):
    """The least root r in [r_from, r_to) whose power is a term of the line."""
    for r in range(r_from, r_to):
        if is_term_value(r ** L.e, L):
            return r
    return None


def region(L, r_lo, r_hi):
    """What every power of the roots [r_lo, r_hi) has in common, from the
    definition.  Returns a dict:

      prefix   the decimal prefix shared by every power in the block (the
               common prefix of the first and the last: powers increase)
      T        the tail length N - len(prefix)
      Pc       the prefix's count of each digit
      sets     every digit set S the block's powers could have: k digits,
               holding every digit of the prefix, none of them used more than
               n times there, and n * sum(S) an e-th power residue mod 9
      setinfo  [(S, F_S, L1_S, R_S)] per set: the digits its tail may not
               hold (outside S, or used n times), the digits with one left,
               and the root classes mod 9 whose e-th power is n*sum(S)
      M, F, L1, classes   the union over the sets (mode "union": classes
               are mod 3, A052099's frozen definition)
      feasible some digit set is possible at all
    """
    e, n, k, N = L.e, L.n, L.k, L.N
    a = str(r_lo ** e)
    b = str((r_hi - 1) ** e)
    if len(a) != N or len(b) != N:
        raise ValueError(f"roots [{r_lo}, {r_hi}) leave the {N}-digit range")
    p = 0
    while p < N and a[p] == b[p]:
        p += 1
    P = a[:p]
    Pc = [P.count(str(d)) for d in range(10)]
    used = {d for d in range(10) if Pc[d] > 0}
    res = eres9(e)
    sets = []
    for S in combinations(range(10), k):
        if not used <= set(S):
            continue
        if any(Pc[d] > n for d in S):
            continue
        if (n * sum(S)) % 9 not in res:
            continue
        sets.append(S)
    setinfo = []
    for S in sets:
        FS = [d for d in range(10) if d not in S or Pc[d] >= n]
        L1S = [d for d in S if Pc[d] == n - 1]
        RS = classes9(e, (n * sum(S)) % 9)
        setinfo.append((S, FS, L1S, RS))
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
        for r in classes9(e, (n * sum(S)) % 9):
            classes.add(r % 3 if L.mode == "union" else r)
    return {"n": n, "k": k, "prefix": P, "T": N - p, "Pc": Pc, "sets": sets,
            "setinfo": setinfo, "M": M, "F": F,
            "L1": [d for d in range(10) if M[d] == 1],
            "classes": sorted(classes), "feasible": bool(sets)}


def bench_classes(e, RS):
    """The BENCHMARK classes of a pass (block, S) whose production classes
    are RS (mod 9): the |RS| least classes mod 9 outside RS.  The same number
    of classes is the same work (a thread walks |RS| / 9 of the cells either
    way).  And the pass can list no term: a power fully clean under S has
    every digit in S, so if it is a term its digits are exactly S, each n
    times, its digit sum n*sum(S), and its root in RS -- which the benchmark
    classes avoid.  (A term with another set S' is not fully clean under S:
    a digit of S' outside S sits in its tail.)  Mode "set" only; part of the
    census definition of a benchmark."""
    return [c for c in range(9) if c not in set(RS)][:len(RS)]


def clean_depth(s, T, F, L1=()):
    """The number of the lowest tail digits of s (positions 0 .. T-1 from
    the units digit) before the first that is forbidden: a digit of F, or
    the SECOND occurrence of a digit of L1.  T if there is none."""
    tail = str(s)[-T:][::-1] if T else ""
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


def census_window(L, r_lo, r_hi, bench=False):
    """[(r, S, depth, distance or None)] for every census pair of [r_lo,
    r_hi), by the definition: each root judged by the region of the census
    block holding it.  Mode "union": one pair per candidate root (S = None),
    classes mod 3.  Mode "set": one pair per (root, S) with r mod 9 in R_S
    (or, with bench, in bench_classes)."""
    out = []
    r = max(r_lo, digits_root_lo(L))
    r_hi = min(r_hi, root_hi(L) + 1)
    while r < r_hi:
        b_lo, b_hi = block_of(L, r)
        e_ = min(b_hi, r_hi)
        reg = region(L, b_lo, b_hi)
        T = reg["T"]
        if L.mode == "union":
            F, L1 = set(reg["F"]), set(reg["L1"])
            cl = set(reg["classes"])
            if bench and cl == {0}:
                cl = {1}
            if reg["feasible"]:
                for x in range(r, e_):
                    if x % 3 not in cl:
                        continue
                    s = x ** L.e
                    dep = clean_depth(s, T, F, L1)
                    out.append((x, None, dep,
                                distance(s, L) if dep == T else None))
        else:
            for S, FS, L1S, RS in reg["setinfo"]:
                cl = set(bench_classes(L.e, RS) if bench else RS)
                for x in range(r, e_):
                    if x % 9 not in cl:
                        continue
                    s = x ** L.e
                    dep = clean_depth(s, T, set(FS), set(L1S))
                    out.append((x, S, dep,
                                distance(s, L) if dep == T else None))
        r = e_
    return out


def set_mask(S):
    return 0 if S is None else sum(1 << d for d in S)


# ------------------------------------------------------------------ gates
def _scan_chunk(args):
    L, a, b = args
    return first_hit(L, a, b)


def g1_small_terms():
    """G1: A052099 a(1)..a(4) from scratch -- every root from the start
    upward until the first term."""
    for n in range(1, 5):
        L = spec("A052099", n)
        r0 = root_lo(L)
        r = first_hit(L, r0, root_hi(L) + 1)
        if r is None or r * r != KNOWN["A052099"][n]:
            return False, f"G1: a({n}) from scratch gave {r}"
    return True, ("G1: A052099 a(1)..a(4) reproduced from scratch (every root "
                  "from the start upward; a(4) is the 23,239th root examined)")


def _freq_scan(args):
    e, n, a, b = args
    for r in range(a, b):
        if same_frequency(r ** e, n):
            return r
    return None


G1X_TERMS = {"A052093": (2, 3, 4), "A054212": (2, 3, 4), "A052071": (2, 3, 4, 5)}


def g1x_small_terms(workers=None):
    """G1x: the same-frequency entries from the bare definition, with no
    lengths and no starts: for each n, the roots r = 0, 1, 2, ... in order
    until every digit of r^e occurs exactly n times."""
    w = workers or max(1, min(16, (multiprocessing.cpu_count() or 2) // 2))
    ctx = multiprocessing.get_context("spawn")
    done = []
    t0 = time.time()
    with ctx.Pool(w) as pool:
        for fam, ns in G1X_TERMS.items():
            e = FAMILIES[fam]["e"]
            if not same_frequency(0, 1) or KNOWN[fam][1] != 0:
                return False, f"G1x: {fam} a(1) = 0"
            for n in ns:
                want = KNOWN[fam][n]
                step = max(1, -(-(want + 1) // (8 * w)))
                chunks = [(e, n, a, min(a + step, want + 1))
                          for a in range(1, want + 1, step)]
                hits = [h for h in pool.map(_freq_scan, chunks) if h is not None]
                if not hits or min(hits) != want:
                    return False, f"G1x: {fam} a({n}) from scratch gave {hits[:2]}"
                done.append(f"{fam} a({n})")
    return True, ("G1x: from the bare definition (every root from 0 upward, "
                  "every digit of the power counted): " + ", ".join(done)
                  + f" ({w} processes, {time.time() - t0:.0f} s); a(1) = 0 in "
                  "each")


def g2_a5(workers=None):
    """G2: A052099 a(5) from scratch, the 24.4 million roots from the start
    split over processes (the oracle itself is untouched)."""
    L = spec("A052099", 5)
    r0, r5 = root_lo(L), math.isqrt(KNOWN["A052099"][5])
    w = workers or max(1, min(16, (multiprocessing.cpu_count() or 2) // 2))
    step = -(-(r5 + 1 - r0) // (8 * w))
    chunks = [(L, a, min(a + step, r5 + 1)) for a in range(r0, r5 + 1, step)]
    t0 = time.time()
    ctx = multiprocessing.get_context("spawn")
    with ctx.Pool(w) as pool:
        hits = pool.map(_scan_chunk, chunks)
    found = [h for h in hits if h is not None]
    ok = bool(found) and min(found) == r5
    return ok, (f"G2: A052099 a(5) reproduced from scratch: the first term "
                f"among the {r5 + 1 - r0:,} roots from the start is the "
                f"published one ({w} processes, {time.time() - t0:.0f} s)"
                if ok else f"G2: a(5) from scratch gave {found}")


def term_line(fam, n, v=None):
    """The line (spec) holding a published or found term of family fam, and
    its root."""
    e = FAMILIES[fam]["e"]
    if fam == "A052099":
        v = KNOWN[fam].get(n) or FOUND_HERE[fam][n] if v is None else v
        return spec(fam, n), iroot(v, e)
    r = KNOWN[fam][n] if v is None else v
    N = len(str(r ** e))
    return spec(fam, n, N // n), r


def g3_known_terms():
    """G3: every published term is a term at or above its line's start, the
    power entries are the root entries' powers, and the terms the oracle
    cannot reach from scratch are named."""
    for n, v in list(KNOWN["A052099"].items()) + list(
            FOUND_HERE["A052099"].items()):
        L = spec("A052099", n)
        if not is_term(v, "A052099", n) or v < start(L):
            return False, f"G3: A052099 a({n}) = {v} is not a term above start"
        if distance(v, L) != 0:
            return False, f"G3: distance(A052099 a({n})) != 0"
    out = []
    for fam, F in FAMILIES.items():
        if F["mode"] != "set":
            continue
        pw = KNOWN[F["power_seq"]]
        for n, r in KNOWN[fam].items():
            v = r ** F["e"]
            if not is_term(v, fam, n):
                return False, f"G3: {fam} a({n})^{F['e']} lacks the property"
            if n in pw and pw[n] != v:
                return False, f"G3: {F['power_seq']} a({n}) != {fam} a({n})^e"
            if n == 1:
                continue
            L, _ = term_line(fam, n)
            if L.N % n or not is_term_value(v, L) or r < root_lo(L):
                return False, f"G3: {fam} a({n}) is not on its line"
            if distance(v, L) != 0:
                return False, f"G3: distance({fam} a({n})) != 0"
        out.append(f"{fam}/{F['power_seq']} a(1)..a({max(KNOWN[fam])})")
    if KNOWN["A052069"][14] ** 2 != int(
            "405004504555540504005554404554044500544400"):
        return False, "G3: A052069 a(14)^2"
    if not same_frequency(KNOWN["A052069"][14] ** 2, 14):
        return False, "G3: A052069 a(14)^2 lacks the property"
    return True, ("G3: every published term is a term on its line, at or above "
                  "its start (" + "; ".join(out) + "; A052099 a(1)..a(10)), "
                  "each power entry is its root entry's power; the oracle "
                  "cannot reach the later terms from scratch -- the engines' "
                  "canaries carry those")


def _admissible_all(n, k):
    best = None
    for S in combinations(range(10), k):
        ms = "".join(str(d) * n for d in S)
        from itertools import permutations
        for p in set(permutations(ms)):
            if p[0] == "0":
                continue
            v = int("".join(p))
            if best is None or v < best:
                best = v
    return best


def g4_start_minimal():
    """G4: start(L) is admissible on every line, and the least admissible
    N-digit value by enumerating every one where that is small enough."""
    for fam, F in FAMILIES.items():
        for n in range(1, 11):
            for k in (lengths(fam, n) if F["mode"] == "set" else [n]):
                L = spec(fam, n, k if F["mode"] == "set" else None)
                if not is_term_value(start(L), L):
                    return False, f"G4: start{L} is not admissible"
    tried = []
    for n, k in ((2, 1), (2, 2), (2, 3), (2, 4), (3, 1), (3, 2), (3, 3),
                 (4, 2), (5, 1)):
        L = spec("A052093", n, k)
        if _admissible_all(n, k) != start(L):
            return False, f"G4: least admissible n={n} k={k}"
        tried.append(f"({n},{k})")
    return True, ("G4: start is admissible on every line (all four families, "
                  "n = 1..10, every k), and the least admissible value by "
                  "enumerating every one for (n, k) = " + ", ".join(tried))


def g5_mod9():
    """G5: the residue classes mod 9.  A value's digit sum is n * sum(S) for
    digit set S, so its e-th root's class mod 9 is fixed by S: squares and
    fourth powers 0 -> a third of the classes (0 mod 3), 1, 4, 7 -> two;
    cubes one class mod 3; fifth powers ONE class mod 9 for a unit residue
    (x -> x^5 is a bijection on the units mod 9) and none for 3, 6."""
    for v in range(1, 3000):
        if sum(int(c) for c in str(v ** 5)) % 9 != (v ** 5) % 9:
            return False, "G5: digit sum mod 9"
    if eres9(2) != [0, 1, 4, 7] or eres9(4) != [0, 1, 4, 7]:
        return False, "G5: square / fourth-power residues"
    if eres9(3) != [0, 1, 8] or eres9(5) != [0, 1, 2, 4, 5, 7, 8]:
        return False, "G5: cube / fifth-power residues"
    for c in (1, 2, 4, 5, 7, 8):
        if len(classes9(5, c)) != 1:
            return False, "G5: fifth powers not a bijection on the units"
    for c in (1, 4, 7):
        if len(classes9(4, c)) != 2 or len(classes9(2, c)) != 2:
            return False, "G5: two classes at e = 2, 4"
    for c in (1, 8):
        if sorted({x % 3 for x in classes9(3, c)}) != [c % 3 if c == 1 else 2]:
            return False, "G5: cubes"
    for n in (9, 10):
        for S in combinations(range(10), n):
            if (n * sum(S)) % 9 != 0:
                return False, f"G5: n={n} S={S}"
        L = spec("A052099", n)
        r0 = root_lo(L)
        if region(L, r0, r0 + 1000)["classes"] != [0]:
            return False, f"G5: A052099 region at n={n} allows roots not 0 mod 3"
    # every published root sits in a class its own digit set allows
    for fam, F in FAMILIES.items():
        if F["mode"] != "set":
            continue
        for n, r in KNOWN[fam].items():
            if n == 1:
                continue
            S = sorted(counts(r ** F["e"]))
            if r % 9 not in classes9(F["e"], (n * sum(S)) % 9):
                return False, f"G5: {fam} a({n}) outside its class"
    return True, ("G5: residues mod 9 of e-th powers (squares, fourth: 0,1,4,7; "
                  "cubes 0,1,8; fifth powers all but 3, 6, ONE class per unit "
                  "residue); A052099 n = 9, 10 forces roots 0 mod 3; every "
                  "published root lies in a class its digit set allows")


def g6_distance():
    """G6: the distance is 0 exactly on terms, 1 on a planted one-digit
    change."""
    L = spec("A052099", 5)
    v = KNOWN["A052099"][5]
    s = str(v)
    i = s.index("4")
    bad = int(s[:i] + "7" + s[i + 1:])
    if distance(v, L) != 0 or distance(bad, L) != 1:
        return False, "G6: distance on a(5) and a planted change"
    if distance(KNOWN["A052099"][4] + 1, spec("A052099", 4)) == 0:
        return False, "G6: distance 0 on a non-term"
    L7, r7 = term_line("A052093", 7)
    v7 = r7 ** 4
    s7 = str(v7)
    j = 5
    alt = "0" if s7[j] != "0" else "1"
    bad7 = int(s7[:j] + alt + s7[j + 1:])
    if distance(v7, L7) != 0 or distance(bad7, L7) not in (1,):
        return False, "G6: set-mode distance"
    return True, ("G6: distance is 0 on every published term and 1 on a "
                  "planted one-digit change (A052099 a(5), A052093 a(7))")


def g7_bench():
    """G7: the benchmark classes cannot list a term.  For every digit set S
    of every family at every n to 13: the bench classes have RS's size and
    no e-th power of a root in them is n*sum(S) mod 9 (so no power with
    digits exactly S, n times each, has such a root); and a planted term in
    the window -- the published A052093 a(7) and A054212 a(10) -- is not
    fully clean under any OTHER set its block allows (so no other pass can
    list it either)."""
    n_sets = 0
    for fam, F in FAMILIES.items():
        if F["mode"] != "set":
            continue
        e = F["e"]
        for n in range(2, 14):
            for k in range(1, 11):
                for S in combinations(range(10), k):
                    c = (n * sum(S)) % 9
                    RS = classes9(e, c)
                    if not RS:
                        continue
                    B = bench_classes(e, RS)
                    if len(B) != len(RS) or set(B) & set(RS):
                        return False, f"G7: bench classes of {S} ({fam})"
                    if any(pow(x, e, 9) == c for x in B):
                        return False, f"G7: a bench class reaches {S} ({fam})"
                    n_sets += 1
    for fam, n in (("A052093", 7), ("A054212", 10)):
        L, r = term_line(fam, n)
        reg = region(L, *block_of(L, r))
        Sterm = tuple(sorted(counts(r ** L.e)))
        for S, FS, L1S, RS in reg["setinfo"]:
            if tuple(S) == Sterm:
                if r % 9 not in RS or r % 9 in bench_classes(L.e, RS):
                    return False, f"G7: {fam} a({n})'s class"
                continue
            if clean_depth(r ** L.e, reg["T"], set(FS), set(L1S)) == reg["T"]:
                return False, f"G7: {fam} a({n}) fully clean under {S}"
    return True, (f"G7: the benchmark classes of all {n_sets:,} (family, n, "
                  f"set) cases are |R_S| classes outside R_S, none reaching "
                  f"n*sum(S) mod 9; A052093 a(7) and A054212 a(10) are fully "
                  f"clean only under their own set, in its production class")


GATES = [g1_small_terms, g3_known_terms, g4_start_minimal, g5_mod9,
         g6_distance, g7_bench]


def selftest(with_slow=True):
    ok = True
    gates = list(GATES) + ([g2_a5, g1x_small_terms] if with_slow else [])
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
