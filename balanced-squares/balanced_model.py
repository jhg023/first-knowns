# balanced_model.py -- THE ODDS MODEL for the balanced-power entries.
#
# Where should a(n) be?  On a line (family, n, k) a term is an e-th power
# whose N = k*n digits are k distinct digits each used n times.  The model
# counts EXACTLY how many admissible N-digit numbers lie below any bound, per
# digit set S (a digit DP: for every position of the bound and every smaller
# digit there, the ways to finish the remaining positions with the remaining
# counts, a multinomial), and treats the powers as falling among them at
# random, with two corrections that are not random at all:
#
#   * mod 9.  The digit sum of an admissible number with set S is n*sum(S),
#     which fixes it mod 9, and the root's residue mod 9 fixes its power's:
#     a share f_e(c) of the roots have e-th powers = c mod 9 (squares and
#     fourth powers: f(0) = 1/3, f(1) = f(4) = f(7) = 2/9; cubes 1/3 each of
#     0, 1, 8; fifth powers 1/3 for 0 and 1/9 for each unit residue), so a
#     power is 9 f_e(c) times as likely as a random number to land on S;
#   * the low digits.  A power's lowest digits are not random: rho(S) is the
#     share of residues mod 10^K whose power's lowest K digits all lie in S,
#     over (k/10)^K (README, "The model": it varies from 0 to ~4 by set at
#     e = 4).  Mode "union" (A052099) has no such factor: its model was stated
#     before its campaign and is kept as it was.
#
#   E = sum over S of 9 f_e(n sum(S) mod 9) rho(S) * (expected admissible
#       values of S met by the powers of the roots [r1, r2))
#
# where a stretch of roots meets (r2 - r1) / (r2^e - r1^e) of the values
# between its powers (A052099: 1 / (2 r1), its stated model).  The first
# term on a line is the first event of a Poisson process, and the lines of
# one n are searched in order of length, so P(a(n) on line k within x roots)
# = P(none on the shorter lines) * (1 - exp(-E_k(x))).  Validated on the
# published terms, which the model did not help find: their quantiles must
# scatter (README, "The model").
#
# Every depth here is an OFFSET of the root past the line's start root.

import json
import math
import pathlib
import sys
from functools import lru_cache
from itertools import combinations

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
MODEL_FILE = HERE / "model_results.json"

import balanced_reference as ref                              # noqa: E402

QUANTILES = {"Q1": 0.25, "median": 0.5, "Q3": 0.75, "P90": 0.9}
# The low-digit factor's depth; 0 = not applied.  Measured 2026-11-29: rho
# is material (0 to 4.6 by set at e = 4, k = 6) and does not converge with K
# (roots of high 5-adic valuation end in fixed digit patterns), and folding
# it in at K = 6 moved the 23 published terms' mean quantile from 0.51 to
# 0.64 (a model running late): it is not applied (README, "The model").
RHO_K = 0

# ------------------------------------------------ A052099 (frozen, union)
# The model of A052099 exactly as stated before its campaign (2026-11-29).
KNOWN_A = {n: v for n, v in ref.KNOWN["A052099"].items() if n >= 2}
OPEN_A = ref.A052099_OPEN
_F9 = {0: 3 / 9, 1: 2 / 9, 4: 2 / 9, 7: 2 / 9}


@lru_cache(maxsize=None)
def _fact(k):
    return math.factorial(k)


def start(n):
    return ref.start(ref.spec("A052099", n))


def r0_of(n):
    return math.isqrt(start(n) - 1) + 1


def r_end(n):
    """One past the last root whose square has n^2 digits."""
    return math.isqrt(10 ** (n * n) - 1) + 1


def _sets(n):
    return [frozenset(S) for S in combinations(range(10), n)]


def admissible_below(n, X):
    """{S: the number of admissible n^2-digit values v < X with digit set
    S}, exactly (A052099: k = n)."""
    N = n * n
    sets = _sets(n)
    out = {S: 0 for S in sets}
    if X >= 10 ** N:
        for S in sets:
            tot = _fact(N) // (_fact(n) ** n)
            if 0 in S:
                tot -= tot * n // N
            out[S] = tot
        return out
    xs = str(X)
    if len(xs) < N:
        return out
    cnt = [0] * 10
    for i, ch in enumerate(xs):
        x = ord(ch) - 48
        R = N - i - 1
        for d in range(1 if i == 0 else 0, x):
            cnt[d] += 1
            used = [e for e in range(10) if cnt[e]]
            for S in sets:
                if any(e not in S for e in used):
                    continue
                if any(cnt[e] > n for e in S):
                    continue
                w = _fact(R)
                for e in S:
                    w //= _fact(n - cnt[e])
                out[S] += w
            cnt[d] -= 1
        cnt[x] += 1
    return out


def expected(n, r1, r2):
    """Expected number of A052099 terms among the roots [r1, r2)."""
    if r2 <= r1:
        return 0.0
    a = admissible_below(n, r1 * r1)
    b = admissible_below(n, r2 * r2)
    e = 0.0
    for S in a:
        d = b[S] - a[S]
        if d:
            e += 9 * _F9.get((n * sum(S)) % 9, 0.0) * d / (2.0 * r1)
    return e


def expected_offset(n, x):
    r0 = r0_of(n)
    return expected(n, r0, min(r0 + int(x), r_end(n)))


def quantile(n, q):
    target = -math.log(1.0 - q)
    lo, hi = 0, 1
    top = r_end(n) - r0_of(n)
    while hi < top and expected_offset(n, hi) < target:
        lo, hi = hi, min(hi * 4, top)
    if expected_offset(n, hi) < target:
        return None
    while hi - lo > max(1, lo // 2000):
        mid = (lo + hi) // 2
        if expected_offset(n, mid) < target:
            lo = mid
        else:
            hi = mid
    return hi


def predictions_a052099(terms=OPEN_A):
    return {n: {k: quantile(n, q) for k, q in QUANTILES.items()}
            for n in terms}


def validation_a052099():
    out = {}
    for n, v in KNOWN_A.items():
        off = math.isqrt(v) - r0_of(n)
        E = expected_offset(n, off)
        out[n] = (off, E, 1.0 - math.exp(-E))
    return out


def odds_table_a052099(n, points=96):
    hi = quantile(n, 0.999) or (r_end(n) - r0_of(n))
    lo = 1000
    grid = [0]
    for i in range(points):
        grid.append(int(lo * (hi / lo) ** (i / (points - 1))))
    return [(x, expected_offset(n, x)) for x in grid]


# ------------------------------------------ the same-frequency entries
def f_e(e):
    """{c: the share of roots whose e-th power is c mod 9}."""
    out = {}
    for x in range(9):
        c = pow(x, e, 9)
        out[c] = out.get(c, 0.0) + 1.0 / 9
    return out


@lru_cache(maxsize=None)
def _setlist(k):
    return tuple(tuple(S) for S in combinations(range(10), k))


@lru_cache(maxsize=None)
def _setmatrix(k):
    S = _setlist(k)
    M = np.zeros((len(S), 10), dtype=np.float64)
    for i, s in enumerate(S):
        M[i, list(s)] = 1.0
    return M


@lru_cache(maxsize=None)
def rho_table(e, k, K=RHO_K):
    """rho(S) for every k-set S (in _setlist order): the share of residues
    mod 10^K whose e-th power's lowest K digits all lie in S, over
    (k/10)^K."""
    mod = 10 ** K
    x = np.arange(mod, dtype=np.int64)
    p = np.ones(mod, dtype=np.int64)
    for _ in range(e):
        p = (p * x) % mod
    m = np.zeros(mod, dtype=np.int64)
    for i in range(K):
        m |= np.left_shift(1, (p // 10 ** i) % 10)
    h = np.bincount(m, minlength=1024).astype(np.float64)
    idx = np.arange(1024)
    for b in range(10):
        sel = (idx >> b) & 1 == 1
        h[sel] += h[idx[sel] ^ (1 << b)]
    return tuple(h[sum(1 << d for d in S)] / mod / (k / 10.0) ** K
                 for S in _setlist(k))


@lru_cache(maxsize=None)
def weights(e, n, k, K=None):
    """9 f_e(n sum(S) mod 9) rho(S), per k-set S."""
    K = RHO_K if K is None else K
    f = f_e(e)
    rho = rho_table(e, k, K) if K else (1.0,) * len(_setlist(k))
    return np.array([9.0 * f.get((n * sum(S)) % 9, 0.0) * r
                     for S, r in zip(_setlist(k), rho)])


_LF = [math.lgamma(i + 1) for i in range(200)]


def admissible_below_f(L, X):
    """The number of admissible N-digit values v < X per k-set (in
    _setlist order), in floating point."""
    n, k, N = L.n, L.k, L.N
    M = _setmatrix(k)
    nsets = M.shape[0]
    out = np.zeros(nsets)
    if X >= 10 ** N:
        # every arrangement, less those that lead with a 0
        tot = math.factorial(N) / math.factorial(n) ** k
        return tot * (1.0 - M[:, 0] * n / N)
    xs = str(X)
    if len(xs) < N:
        return out
    cnt = np.zeros(10)
    lf = np.array(_LF)
    notM = 1.0 - M
    for i, ch in enumerate(xs):
        x = ord(ch) - 48
        R = N - i - 1
        for d in range(1 if i == 0 else 0, x):
            cnt[d] += 1
            if cnt.max() <= n:
                used = (cnt > 0).astype(np.float64)
                ok = (notM @ used) == 0
                if ok.any():
                    # log ways = lgamma(R+1) - sum over s in S lgamma(n - c_s + 1)
                    lg = lf[(n - cnt).astype(np.int64)]
                    out += np.where(ok, np.exp(lf[R] - M @ lg), 0.0)
            cnt[d] -= 1
        cnt[x] += 1
        if cnt.max() > n or (cnt > 0).sum() > k:
            break
    return out


def root_span_density(L, r1, r2):
    """The share of the values between r1^e and r2^e that the powers of the
    roots [r1, r2) are: (r2 - r1) / (r2^e - r1^e)."""
    return (r2 - r1) / float(r2 ** L.e - r1 ** L.e)


def expected_line(L, r1, r2, pieces=None):
    """Expected terms of line L among the roots [r1, r2): the stretch cut
    into pieces whose roots grow by at most 0.2% each."""
    if r2 <= r1:
        return 0.0
    if L.mode == "union":
        return expected(L.n, r1, r2)
    w = weights(L.e, L.n, L.k)
    if pieces is None:
        pieces = max(1, int(math.ceil(math.log(r2 / r1) / 0.002)))
    bounds = sorted({r1, r2} | {int(r1 * (r2 / r1) ** (i / pieces))
                                for i in range(1, pieces)})
    bounds = [b for b in bounds if r1 <= b <= r2]
    E = 0.0
    prev = admissible_below_f(L, bounds[0] ** L.e)
    for a, b in zip(bounds, bounds[1:]):
        cur = admissible_below_f(L, b ** L.e)
        E += float(w @ (cur - prev)) * root_span_density(L, a, b)
        prev = cur
    return E


GRID_PER_DECADE = 16


def line_grid(L, top=None):
    """The table's offsets: 0, then 100 * 10^(j/16) for j = 0, 1, ... below
    the line's end (or top), and the end -- the same points whatever the top,
    so any prefix of a table can be rebuilt exactly."""
    end = ref.root_hi(L) + 1 - ref.root_lo(L)
    hi = end if top is None else min(end, top)
    g, j = [0], 0
    while True:
        x = int(100 * 10 ** (j / GRID_PER_DECADE))
        if x >= hi:
            break
        if x > g[-1]:
            g.append(x)
        j += 1
    if hi > g[-1]:
        g.append(hi)
    return g


def line_table_point(L, x):
    """E at the table offset x, rebuilt from the start of the line."""
    return line_table(L, top=x)[-1][1]


def line_table(L, top=None):
    """[(offset, E)] for line L on line_grid, with every piece's roots within
    0.2%: the cumulative expected count, built once and interpolated."""
    r0 = ref.root_lo(L)
    grid = line_grid(L, top)
    # refine: no piece wider than 0.2% of its root
    fine = [grid[0]]
    for g in grid[1:]:
        a = fine[-1]
        while (r0 + g) / (r0 + a) > 1.002:
            a = max(a + 1, int((r0 + a) * 1.002) - r0)
            fine.append(a)
        fine.append(g)
    w = weights(L.e, L.n, L.k)
    out = [(0, 0.0)]
    prev = admissible_below_f(L, r0 ** L.e)
    E = 0.0
    keep = set(grid)
    for a, b in zip(fine, fine[1:]):
        if b <= a:
            continue
        cur = admissible_below_f(L, (r0 + b) ** L.e)
        E += float(w @ (cur - prev)) * root_span_density(L, r0 + a, r0 + b)
        prev = cur
        if b in keep:
            out.append((b, E))
    return out


def table_E(table, x):
    """E at offset x, interpolated in log offset (linear below the first
    nonzero point)."""
    if x <= 0 or not table:
        return 0.0
    if x >= table[-1][0]:
        return table[-1][1]
    for (x0, e0), (x1, e1) in zip(table, table[1:]):
        if x0 <= x <= x1:
            if x0 <= 0:
                return e1 * x / x1
            t = (math.log(x) - math.log(x0)) / (math.log(x1) - math.log(x0))
            return e0 + t * (e1 - e0)
    return table[-1][1]


def table_quantile(table, E_target):
    """The offset at which the line's E reaches E_target, or None."""
    if not table or table[-1][1] < E_target:
        return None
    for (x0, e0), (x1, e1) in zip(table, table[1:]):
        if e0 <= E_target <= e1:
            if e1 == e0:
                return x1
            if x0 <= 0:
                return int(x1 * E_target / e1)
            t = (E_target - e0) / (e1 - e0)
            return int(math.exp(math.log(x0) + t * (math.log(x1) -
                                                    math.log(x0))))
    return None


# ---------------------------------------------------------- per term
def term_lines(fam, n):
    return [ref.spec(fam, n, k) for k in ref.lengths(fam, n)]


def prediction(fam, n, tables):
    """The term's law over its lines: P(no term on the shorter lines), the
    line it most likely lands on, and its quantiles there (offsets on that
    line).  `tables` is {k: line_table}."""
    out = {"lines": {}}
    p_none = 1.0
    for k in sorted(tables):
        t = tables[k]
        Etot = t[-1][1]
        p_here = p_none * (1.0 - math.exp(-Etot))
        out["lines"][str(k)] = {"E_whole_line": Etot, "P_term_here": p_here,
                                "P_none_before": p_none}
        p_none *= math.exp(-Etot)
    out["P_beyond"] = p_none
    return out


def line_quantiles(table, p_none_before):
    """Offsets x on a line where P(a(n) found by x) = q, counting the
    probability that the term lay on a shorter line; None where the line
    cannot reach q."""
    res = {}
    for name, q in QUANTILES.items():
        # P(found by x) = 1 - p_none_before * exp(-E(x))
        if q <= 1.0 - p_none_before:
            res[name] = 0
            continue
        Et = -math.log((1.0 - q) / p_none_before)
        res[name] = table_quantile(table, Et)
    return res


def odds_at(table, x, p_none_before=1.0):
    """P(the term within the first x roots of this line, or on a shorter
    one)."""
    return 1.0 - p_none_before * math.exp(-table_E(table, x))


# compatibility for the A052099 table format
def load_odds_table(n, path=MODEL_FILE):
    try:
        with open(path) as f:
            t = json.load(f)["odds_tables"][str(n)]
        return [(int(x), float(E)) for x, E in t]
    except Exception:
        return None


def load_model(path=MODEL_FILE):
    with open(path) as f:
        return json.load(f)


def load_predictions(path=MODEL_FILE):
    d = load_model(path)
    return {int(n): v for n, v in d["predictions"].items()}


# ------------------------------------------------------- what is built
# The lines whose tables the file holds: every line of the terms from the
# first open one through TABLE_THROUGH (below: a cache, not a stop), up to
# the one past which the term is less than 1e-4 likely, and the published
# terms' lines for validation.
def validation_sf(fam, tables=None):
    """{n: (line k, offset, E before it on its line, P(no term on shorter
    lines), its quantile)} for the published terms of a same-frequency
    family."""
    out = {}
    e = ref.FAMILIES[fam]["e"]
    for n, r in sorted(ref.KNOWN[fam].items()):
        if n < 2:
            continue
        L, rt = ref.term_line(fam, n)
        off = rt - ref.root_lo(L)
        p_none = 1.0
        for k in range(1, L.k):
            Lk = ref.spec(fam, n, k)
            r0 = ref.root_lo(Lk)
            p_none *= math.exp(-expected_line(Lk, r0, ref.root_hi(Lk) + 1))
        E = expected_line(L, ref.root_lo(L), rt)
        q = 1.0 - p_none * math.exp(-E)
        out[n] = (L.k, off, E, p_none, q)
    return out


# ------------------------------------------------------------------ gates
def g_dp():
    """M1: the digit DPs equal a direct count of admissible values for small
    (n, k): A052099's exact DP for n = 2, 3; the floating DP for (n, k) =
    (2, 2..4), (3, 2), (3, 3), (4, 2) at seven bounds each."""
    from itertools import permutations

    def allvals(n, k):
        out = []
        for S in combinations(range(10), k):
            ms = "".join(str(d) * n for d in S)
            for p in set(permutations(ms)):
                if p[0] != "0":
                    out.append((int("".join(p)), tuple(S)))
        out.sort()
        return out
    for n in (2, 3):
        allv = allvals(n, n)
        N = n * n
        for X in (10 ** (N - 1), start(n), start(n) + 1, 10 ** (N - 1) * 5 + 37,
                  allv[len(allv) // 2][0], 10 ** N - 1, 10 ** N):
            got = admissible_below(n, X)
            want = {}
            for v, S in allv:
                if v < X:
                    want[frozenset(S)] = want.get(frozenset(S), 0) + 1
            if any(got[S] != want.get(S, 0) for S in got):
                return False, f"M1: DP at n={n} X={X}"
    for n in range(2, 11):
        if sum(admissible_below(n, start(n)).values()) != 0:
            return False, f"M1: admissible values below start({n})"
    for n, k in ((2, 2), (2, 3), (2, 4), (3, 2), (3, 3), (4, 2)):
        L = ref.spec("A052093", n, k)
        allv = allvals(n, k)
        N = n * k
        sl = _setlist(k)
        for X in (10 ** (N - 1), ref.start(L), ref.start(L) + 1,
                  10 ** (N - 1) * 5 + 37, allv[len(allv) // 2][0],
                  10 ** N - 1, 10 ** N):
            got = admissible_below_f(L, X)
            want = np.zeros(len(sl))
            for v, S in allv:
                if v < X:
                    want[sl.index(S)] += 1
            if np.max(np.abs(got - want)) > 1e-6 * max(1.0, want.max()):
                return False, f"M1: float DP at n={n} k={k} X={X}"
        if admissible_below_f(L, ref.start(L)).sum() != 0:
            return False, f"M1: admissible below start at n={n} k={k}"
    return True, ("M1: A052099's exact digit DP and the same-frequency floating "
                  "DP equal a direct count of every admissible value at seven "
                  "bounds each (n = 2, 3; (n, k) = (2, 2..4), (3, 2..3), "
                  "(4, 2)); nothing admissible lies below any start")


def g_scatter():
    """M2: the published terms' model quantiles scatter -- A052099's six as
    stated before its campaign, and the same-frequency entries' 23."""
    v = validation_a052099()
    qs = [q for (_o, _e, q) in v.values()]
    lo = sum(1 for q in qs if q < 0.05)
    hi = sum(1 for q in qs if q > 0.95)
    ok = lo < len(qs) // 2 and hi < len(qs) // 2 and 0.2 < sum(qs) / len(qs) < 0.8
    parts = ["A052099 " + ", ".join(f"a({n}) {q:.2f}" for n, (_o, _e, q) in
                                    sorted(v.items()))]
    try:
        m = load_model()
        val = m["validation_sf"]
    except Exception:
        return False, "M2: model_results.json lacks the same-frequency validation"
    allq = []
    for fam in ("A052093", "A054212", "A052071"):
        qf = [d["quantile"] for _n, d in sorted(val[fam].items(),
                                                 key=lambda t: int(t[0]))]
        allq += qf
        parts.append(f"{fam} " + " ".join(f"{q:.2f}" for q in qf))
    lo = sum(1 for q in allq if q < 0.05)
    hi = sum(1 for q in allq if q > 0.95)
    mean = sum(allq) / len(allq)
    ok = ok and lo <= len(allq) // 4 and hi <= len(allq) // 4 and \
        0.25 < mean < 0.75
    return ok, ("M2: the published terms' model quantiles scatter -- "
                + "; ".join(parts) + f" (same-frequency mean {mean:.2f})")


def g_odds_file():
    """M3: model_results.json holds the model's own numbers: A052099's
    predictions and odds tables recomputed in full; the same-frequency
    tables spot-checked at four grid points each and the validation of two
    published terms recomputed."""
    for n in OPEN_A:
        t = load_odds_table(n)
        if t is None:
            return False, f"M3: no odds table for A052099 a({n})"
        want = odds_table_a052099(n)
        if len(t) != len(want) or any(x != y or abs(a - b) > 1e-12 * max(1.0, abs(b))
                                      for (x, a), (y, b) in zip(t, want)):
            return False, f"M3: the stored odds table of A052099 a({n}) is stale"
    if load_predictions() != predictions_a052099():
        return False, "M3: the stored A052099 predictions are stale"
    m = load_model()
    nchk = 0
    for key, t in sorted(m["line_tables"].items()):
        fam, n, k = key.split(":")
        L = ref.spec(fam, int(n), int(k))
        r0 = ref.root_lo(L)
        # an early point of every table (a few pieces from the start: any
        # change to the weights, rho or the DP moves it)
        i = next((j for j, (x, E) in enumerate(t) if E > 0), len(t) - 1)
        i = min(i + 3, len(t) - 1)
        x, E = t[i]
        want = line_table_point(L, int(x))
        if abs(want - E) > 1e-6 * max(abs(E), 1e-30):
            return False, f"M3: line table {key} stale at x={x}: {E} vs {want}"
        nchk += 1
    for fam, n in (("A052093", 5), ("A054212", 6)):
        d = m["validation_sf"][fam][str(n)]
        L, rt = ref.term_line(fam, n)
        E = expected_line(L, ref.root_lo(L), rt)
        if abs(E - d["E_before"]) > 1e-9 * max(E, 1e-12):
            return False, f"M3: validation of {fam} a({n}) stale"
    return True, (f"M3: model_results.json holds the model's own numbers "
                  f"(A052099 recomputed in full; {nchk} points of "
                  f"{len(m['line_tables'])} same-frequency line tables and two "
                  f"validations recomputed): rerun balanced_model.py after any "
                  f"change to the model")


def survey_E(L, r1, r2):
    """The 2026-11-29 design survey's form: the density of the powers at r1
    for the whole stretch, 1 / (e r1^(e-1)) -- right for a stretch short
    against r1, about three times high over a whole length (the density
    falls as r^-(e-1))."""
    w = weights(L.e, L.n, L.k, 0)
    a = admissible_below_f(L, r1 ** L.e)
    b = admissible_below_f(L, r2 ** L.e)
    return float(w @ (b - a)) / (L.e * float(r1) ** (L.e - 1))


def g_survey():
    """M4: the model reproduces the design survey's calibration in the
    survey's own form (quantiles 0.27, 0.91, 0.34 on their lines for A052093
    a(7), A052071 a(9), A054212 a(10); whole-length E 1.39 at A052093's
    72-digit length and 8.04 at A054212's 91-digit one), and the integrated
    form agrees with it on a stretch short against its roots while falling
    below it over a whole length."""
    want = {("A052093", 7): 0.27, ("A052071", 9): 0.91, ("A054212", 10): 0.34}
    got = []
    for (fam, n), q in want.items():
        L, rt = ref.term_line(fam, n)
        qs = 1.0 - math.exp(-survey_E(L, ref.root_lo(L), rt))
        if round(qs, 2) != q:
            return False, f"M4: survey form at {fam} a({n}): {qs:.3f} vs {q}"
        got.append(qs)
    for fam, n, k, E0 in (("A052093", 12, 6, 1.39), ("A054212", 13, 7, 8.04)):
        L = ref.spec(fam, n, k)
        Es = survey_E(L, ref.root_lo(L), ref.root_hi(L) + 1)
        Ei = expected_line(L, ref.root_lo(L), ref.root_hi(L) + 1)
        if round(Es, 2) != E0 or not 0.2 < Ei / Es < 0.5:
            return False, f"M4: whole-length E at {fam} n={n}: {Es} / {Ei}"
    L, rt = ref.term_line("A052093", 7)
    a, b = survey_E(L, ref.root_lo(L), rt), expected_line(L, ref.root_lo(L), rt)
    if abs(a / b - 1) > 0.01:
        return False, f"M4: short-stretch agreement {a} vs {b}"
    return True, ("M4: the survey form reproduces the design survey "
                  f"(quantiles {got[0]:.2f}, {got[1]:.2f}, {got[2]:.2f}; "
                  "whole-length E 1.39 and 8.04); integrated over the falling "
                  "density the whole-length E are a third of those, and on a "
                  "short stretch the two agree to 1%")


# ---------------------------------------------------- the work profile
# Round 18.8 (2026-12-01): WHERE THE ENGINE SPENDS ITS TIME ALONG A LINE,
# from the digits alone -- for the [STATUS] line's ETA, nothing else.  The
# engine's rate swings 25x and more along a line, and the start of every
# line is its slowest stretch (OPTIMIZATION_LOG 18.7): the line starts at
# the smallest balanced power, so for a long way the powers lead with 0s and
# 1s and few prefixes are ruled out.  An ETA that divides the distance by
# the current rate read 4.4 days to the cubes' Q1 there, against ~12 h.
#
# What the engine does per census block (10^u roots): the planner reads the
# leading digits the block's powers share -- its PREFIX -- and the walk then
# visits, for every valid k-set S holding the prefix's digits (none more
# than n times), the block's roots in S's classes whose low digits are
# clean; and every block of a cell (10^K roots) whose shorter prefix some
# valid set allows costs a classifier thread, dead or alive.  So
#
#   walk    = sum over blocks of: sum over those S of |R_S| rho6(S)
#             (rho6(S): the share of residues mod 10^6 whose power's lowest
#              six digits lie in S -- weights() times (k/10)^6)
#   threads = (cells whose prefix some valid set allows) x 10^(K-u)
#   cost    = walk + WORK_THREAD * threads
#
# both counted EXACTLY over a stretch by digit DPs over the prefixes: the
# blocks per prefix from the stretch's root density, a block's prefix
# length from its powers' span (one digit shorter, and so on, in the share
# of blocks that straddle a boundary).  Fitted to 28 engine-v4 windows and
# strata on A052071's 70-digit and A052093's 84-digit lengths, the two
# constants jointly: seconds per root = WORK_PRIOR_S x cost within 0.89-1.19
# everywhere, where the walk alone missed by up to 1.3x and the rate itself
# varies 25x (OPTIMIZATION_LOG 18.8; fitted per line, the threads' weight
# came out 0.0097 and 0.0099 against the walk's own scale).  The launcher scales the profile by the seconds per unit of cost
# its own sweep of the line has taken in this run, and uses WORK_PRIOR_S
# only until it has that: the ETA follows the GPU it runs on and any engine
# change.  The model never runs inside the segment loop (the heartbeat's
# thread asks for it, every 30 s; whole pieces are memoized per line).
WORK_K = 6                 # the low-digit depth of the walk's weight
WORK_STEP = 0.01           # a piece: roots grow by at most 1%
WORK_THREAD = 0.0081       # a classifier thread, in units of the walk
WORK_PRIOR_S = 9.0e-9      # seconds a unit of cost (engine v4, the RTX 4090)
_LFACT = [math.factorial(i) for i in range(160)]


@lru_cache(maxsize=None)
def walk_weights(e, n, k):
    """|R_S| rho6(S) per k-set S (_setlist order); 0 for a set no power can
    have (n sum(S) not an e-th power residue mod 9)."""
    return weights(e, n, k, WORK_K) * (k / 10.0) ** WORK_K


def _digits_or_all(P, D):
    """The bound as a D-digit string and whether it is past every D-digit
    string (then the string is all 9s and counted inclusive)."""
    if P >= 10 ** D:
        return "9" * D, True
    if P < 10 ** (D - 1):
        return None, False
    return str(P), False


def prefix_below(L, P, D):
    """Per k-set S (_setlist order): the D-digit strings p < P (leading digit
    nonzero) whose digits all lie in S, none more than n times."""
    n, k = L.n, L.k
    Mx = _setmatrix(k)
    notM = 1.0 - Mx
    out = np.zeros(Mx.shape[0])
    ps, incl = _digits_or_all(P, D)
    if ps is None:
        return out
    sets = _setlist(k)
    cnt = np.zeros(10)
    for i, ch in enumerate(ps):
        x = ord(ch) - 48
        R = D - i - 1
        top = x + 1 if (incl and i == D - 1) else x
        for d in range(1 if i == 0 else 0, top):
            cnt[d] += 1
            mx = cnt.max()
            if mx <= n:
                ok = (notM @ (cnt > 0).astype(np.float64)) == 0
                if ok.any():
                    if R <= n - mx:
                        out += np.where(ok, float(k) ** R, 0.0)
                    else:
                        # a cap can bind: R! [t^R] prod over S of the
                        # truncated exponential series
                        for si in np.nonzero(ok)[0]:
                            poly = np.array([1.0])
                            for s in sets[si]:
                                m = int(min(n - cnt[s], R))
                                poly = np.convolve(
                                    poly, [1.0 / _LFACT[j]
                                           for j in range(m + 1)])[:R + 1]
                            if len(poly) > R:
                                out[si] += _LFACT[R] * poly[R]
            cnt[d] -= 1
        cnt[x] += 1
        if cnt.max() > n or (cnt > 0).sum() > k:
            break
    return out


@lru_cache(maxsize=None)
def _alive_masks(e, n, k):
    """alive[B]: some valid k-set contains the digit set B."""
    res = {pow(x, e, 9) for x in range(9)}
    good = [sum(1 << d for d in S) for S in _setlist(k)
            if (n * sum(S)) % 9 in res]
    return tuple(any(B & S == B for S in good) for B in range(1024))


@lru_cache(maxsize=None)
def _alive_h(e, n, k, R):
    """h[A]: the strings t of length R with A | digits(t) alive -- for every
    digit set A, the count over its alive supersets B of the strings whose
    digits cover B \\ A and lie in B."""
    alive = _alive_masks(e, n, k)

    def surj(t):
        return sum((-1) ** j * math.comb(t, j) * (t - j) ** R
                   for j in range(t + 1))
    sj = [surj(t) for t in range(11)]
    g = [[sum(math.comb(a, j) * sj[b + j] for j in range(a + 1))
          if a + b <= 10 else 0 for b in range(11)] for a in range(11)]
    pc = [bin(B).count("1") for B in range(1024)]
    h = [0] * 1024
    for B in range(1024):
        if pc[B] > k or not alive[B]:
            continue
        A = B
        while True:                      # every subset A of B
            h[A] += g[pc[A]][pc[B] - pc[A]]
            if A == 0:
                break
            A = (A - 1) & B
    return tuple(float(v) for v in h)


def alive_below(L, P, D):
    """D-digit strings p < P (leading digit nonzero) whose digit set some
    valid k-set contains.  Counts are not capped at n: a cell's prefix is
    about n digits, and n + 1 equal digits in it are a negligible share."""
    ps, incl = _digits_or_all(P, D)
    if ps is None:
        return 0.0
    out, A = 0.0, 0
    for i, ch in enumerate(ps):
        x = ord(ch) - 48
        h = _alive_h(L.e, L.n, L.k, D - i - 1)
        top = x + 1 if (incl and i == D - 1) else x
        for d in range(1 if i == 0 else 0, top):
            out += h[A | 1 << d]
        A |= 1 << x
        if bin(A).count("1") > L.k:
            break
    return out


def _prefix_parts(L, span):
    """[(prefix length, share)] of a run of roots whose powers span `span`:
    the digits above the span are shared, one fewer in the share of runs
    that straddle a boundary there, and so on."""
    t = math.ceil(math.log10(span))
    q = span / 10.0 ** t
    D = L.N - t
    parts = [(D, 1.0 - q), (D - 1, q * 0.9), (D - 2, q * 0.09),
             (D - 3, q * 0.01)]
    return [(d, p) for d, p in parts if p > 0 and d >= 1]


def _piece_cost(L, ra, rb, K):
    """(walk, threads) over the roots [ra, rb), one piece: the root density
    and the prefix lengths taken at its middle."""
    if rb <= ra:
        return 0.0, 0.0
    e, U, C = L.e, 10 ** L.u, 10 ** K
    xa, xb = ra ** e, rb ** e
    dpow = e * float((ra + rb) // 2) ** (e - 1)    # d(power) / d(root)
    w = walk_weights(L.e, L.n, L.k)
    walk = threads = 0.0
    for D, p in _prefix_parts(L, dpow * U):
        sh = 10 ** (L.N - D)
        Pa, Pb = xa // sh, max(xb // sh, xa // sh + 1)
        c = prefix_below(L, Pb, D) - prefix_below(L, Pa, D)
        walk += p * float(w @ c) / (Pb - Pa)
    for D, p in _prefix_parts(L, dpow * C):
        sh = 10 ** (L.N - D)
        Pa, Pb = xa // sh, max(xb // sh, xa // sh + 1)
        threads += p * (alive_below(L, Pb, D) - alive_below(L, Pa, D)) / (Pb - Pa)
    return walk * (rb - ra) / U, threads * (rb - ra) / C * 10 ** (K - L.u)


_WORK_MEMO = {}


def _work_grid(L, i):
    """The pieces' fixed ends: the line's start root grown by WORK_STEP i
    times (the same points whatever the stretch asked for)."""
    r0 = ref.root_lo(L)
    return r0 if i <= 0 else int(r0 * (1.0 + WORK_STEP) ** i)


def _work_index(L, r):
    r0 = ref.root_lo(L)
    i = max(0, int(math.log(max(r, r0) / r0) / math.log1p(WORK_STEP)))
    while i > 0 and _work_grid(L, i) > r:
        i -= 1
    while _work_grid(L, i + 1) <= r:
        i += 1
    return i


def work_cost(L, ra, rb, K=9):
    """The engine's work over the roots [ra, rb) of line L in units of
    WORK_PRIOR_S seconds: walk + WORK_THREAD x threads, the ends counted
    exactly and the whole pieces between them memoized."""
    # (exact integers: a rung's depth can arrive as a float, and a float's
    # digits are not its value's)
    lo = max(int(ra), ref.root_lo(L))
    hi = min(int(rb), ref.root_hi(L) + 1)
    if hi <= lo:
        return 0.0

    def cost(a, b):
        w, t = _piece_cost(L, a, b, K)
        return w + WORK_THREAD * t
    i, j = _work_index(L, lo), _work_index(L, hi)
    if i == j:
        return cost(lo, hi)
    tot = cost(lo, _work_grid(L, i + 1)) + cost(_work_grid(L, j), hi)
    for m in range(i + 1, j):
        key = (L, K, m)
        v = _WORK_MEMO.get(key)
        if v is None:
            v = _WORK_MEMO[key] = cost(_work_grid(L, m), _work_grid(L, m + 1))
        tot += v
    return tot


# Engine v4's measured rates (2026-12-01, OPTIMIZATION_LOG 18.7-18.8;
# benchmark classes, 1/3 of the classes as the campaigns sweep): (entry, n,
# k, offsets from the line's start, roots/s).  M5 holds the profile to them.
WORK_CHECKS = (
    ("A052071", 14, 5, 3725833721718441562, 10 ** 19, 2.6e16),
    ("A052071", 14, 5, 10 ** 19, 10 ** 20, 5.5e16),
    ("A052071", 14, 5, 10 ** 20, 10 ** 21, 8.74e16),
    ("A052071", 14, 5, 10 ** 21, 403 * 10 ** 19, 9.85e16),
    ("A052071", 14, 5, 403 * 10 ** 19, 944 * 10 ** 19, 1.25e17),
    ("A052071", 14, 5, 3640 * 10 ** 15, 3700 * 10 ** 15, 7.14e15),
    ("A052071", 14, 5, 10 ** 23 + 2 * 10 ** 16, 10 ** 23 + 8 * 10 ** 16, 6.91e15),
    ("A052093", 14, 6, 87240976275656378, 10 ** 18, 5.74e14),
    ("A052093", 14, 6, 10 ** 18, 10 ** 19, 1.18e15),
    ("A052093", 14, 6, 10 ** 19, 10 ** 20, 1.25e15),
    ("A052093", 14, 6, 10 ** 20, 438 * 10 ** 18, 1.15e15),
    ("A052093", 14, 6, 2 * 10 ** 20, 2 * 10 ** 20 + 632 * 10 ** 14, 1.04e15),
    ("A052093", 14, 6, 10 ** 18 + 15 * 10 ** 14, 10 ** 18 + 6 * 10 ** 15, 6.15e14),
)


def g_work():
    """M5: the work profile's digit DPs equal a direct count of every
    5-digit string (caps binding at n = 2), its cost is additive across the
    memoized pieces, and it predicts engine v4's measured rates on both
    day-long lengths within 35% (they vary 25x)."""
    D = 5
    vals = np.arange(10 ** (D - 1), 10 ** D, dtype=np.int64)
    digs = [(vals // 10 ** i) % 10 for i in range(D)]
    mask = np.zeros(len(vals), dtype=np.int64)
    for dg in digs:
        mask |= np.left_shift(1, dg)
    most = np.max(np.stack([sum((dg == d).astype(np.int64) for dg in digs)
                            for d in range(10)]), axis=0)
    for fam, n, k in (("A052093", 2, 3), ("A052071", 2, 4)):
        L = ref.spec(fam, n, k)
        alive = np.array(_alive_masks(L.e, L.n, L.k), dtype=np.int64)
        al_cum = np.concatenate([[0], np.cumsum(alive[mask])])
        set_cum = [np.concatenate([[0], np.cumsum(
            (most <= n) & ((mask & ~sum(1 << d for d in S)) == 0))])
            for S in _setlist(k)]
        for P in (10 ** (D - 1) - 5, 10 ** (D - 1), 12345, 50607, 90000,
                  99999, 10 ** D, 10 ** D + 77):
            i = int(min(max(P - 10 ** (D - 1), 0), len(vals)))
            want = np.array([sc[i] for sc in set_cum], dtype=np.float64)
            if np.max(np.abs(prefix_below(L, P, D) - want)) > 1e-6:
                return False, f"M5: prefix DP at {fam} n={n} k={k} P={P}"
            if abs(alive_below(L, P, D) - al_cum[i]) > 1e-6:
                return False, f"M5: alive DP at {fam} n={n} k={k} P={P}"
    L = ref.spec("A052071", 14, 5)
    r0 = ref.root_lo(L)
    # three points in three different pieces (a piece is 1% of the root)
    a, b, c = r0 + 10 ** 19, r0 + 137 * 10 ** 19, r0 + 39 * 10 ** 20
    whole, parts = work_cost(L, a, c), work_cost(L, a, b) + work_cost(L, b, c)
    # (a split moves a piece's middle, where its density is read: 1e-5)
    if not whole > 0 or abs(whole - parts) > 1e-3 * whole:
        return False, f"M5: cost not additive: {whole} vs {parts}"
    ratios = []
    for fam, n, k, oa, ob, rate in WORK_CHECKS:
        L = ref.spec(fam, n, k)
        r0 = ref.root_lo(L)
        pred = WORK_PRIOR_S * work_cost(L, r0 + oa, r0 + ob) / (ob - oa)
        ratios.append((1.0 / rate) / pred)
    lo, hi = min(ratios), max(ratios)
    return (0.65 < lo and hi < 1.35,
            f"M5: the work profile's DPs equal a direct count of every 5-digit "
            f"string (caps binding), its cost is additive over the memoized "
            f"pieces, and it predicts engine v4's measured rates at "
            f"{len(ratios)} stretches of A052071's 70-digit and A052093's "
            f"84-digit lengths within {lo:.2f}-{hi:.2f} (the rates vary 25x)")


GATES = [g_dp, g_scatter, g_odds_file, g_survey, g_work]


# ----------------------------------------------------------------- write
# The terms whose tables the file holds AHEAD of a campaign: from the first
# open term through TABLE_THROUGH.  This is NOT where a campaign stops -- a
# campaign has no last term (CLAUDE.md 5b; balanced_reference.open_terms):
# for any later line the launcher builds the same table, and the same
# P(no term on the shorter lines), on demand with the functions below, once
# per line.  Each term's lines are written up to the one past which the term
# is less than 1e-4 likely to lie.
TABLE_THROUGH = {"A052093": 14, "A054212": 15, "A052071": 13}


def table_terms(fam):
    return range(ref.FIRST_OPEN[fam], TABLE_THROUGH[fam] + 1)


def p_none_before(fam, n, k):
    """P(no term of n on its lines shorter than k): what a line's odds count
    before its own roots (the file's P_none_before, for any line)."""
    p = 1.0
    for kk in ref.lengths(fam, n):
        if kk >= k:
            break
        L = ref.spec(fam, n, kk)
        p *= math.exp(-expected_line(L, ref.root_lo(L), ref.root_hi(L) + 1))
    return p


def write(path=MODEL_FILE, fams=("A052093", "A054212", "A052071"),
          say=lambda s: print(s, flush=True)):
    preds = predictions_a052099()
    val = validation_a052099()
    out = {
        "sequence": "A052099 A052093 A052094 A054212 A054213 A052071 A052072",
        "about": ("Odds model: an exact digit-DP count of admissible values "
                  "between consecutive powers, the mod-9 correction of the "
                  "digit sum, the low-digit factor rho(S) (same-frequency "
                  "entries), and a Poisson first event per line in order of "
                  "length. Depths are OFFSETS: roots past the line's start "
                  "root. A052099's numbers are as stated before its campaign."),
        "rho_K": RHO_K,
        "predictions": {str(n): q for n, q in preds.items()},
        "validation": {str(n): {"offset": o, "E_before": e, "quantile": q}
                       for n, (o, e, q) in val.items()},
        "odds_tables": {str(n): [[x, E] for x, E in odds_table_a052099(n)]
                        for n in OPEN_A},
        "validation_sf": {}, "line_tables": {}, "terms": {},
    }
    for fam in fams:
        vs = validation_sf(fam)
        out["validation_sf"][fam] = {
            str(n): {"k": k, "offset": o, "E_before": E, "P_none_shorter": p,
                     "quantile": q} for n, (k, o, E, p, q) in vs.items()}
        say(f"{fam} validation: " + " ".join(f"a({n}) {d[4]:.2f}"
                                            for n, d in sorted(vs.items())))
        for n in table_terms(fam):
            p_none = 1.0
            tinfo = {"lines": {}}
            for k in ref.lengths(fam, n):
                L = ref.spec(fam, n, k)
                t = line_table(L)
                Etot = t[-1][1]
                out["line_tables"][f"{fam}:{n}:{k}"] = [[x, E] for x, E in t]
                qs = line_quantiles(t, p_none)
                tinfo["lines"][str(k)] = {
                    "N": L.N, "roots": ref.root_hi(L) + 1 - ref.root_lo(L),
                    "E_whole_line": Etot, "P_none_before": p_none,
                    "P_term_on_line": p_none * (1 - math.exp(-Etot)),
                    "quantiles": qs}
                say(f"  {fam} a({n}) k={k} N={L.N}: E {Etot:.3g} over "
                    f"{ref.root_hi(L) + 1 - ref.root_lo(L):.3g} roots; "
                    f"P(none before) {p_none:.3f}; " +
                    " ".join(f"{a} {v:.3g}" if v is not None else f"{a} -"
                             for a, v in qs.items()))
                p_none *= math.exp(-Etot)
                if p_none < 1e-4:
                    break
            tinfo["P_beyond"] = p_none
            out["terms"][f"{fam}:{n}"] = tinfo
    with open(path, "w", newline="\n") as f:
        json.dump(out, f, indent=1)
    return out


if __name__ == "__main__":
    from huntlib import shutdown

    def main():
        out = write()
        for g in GATES:
            ok, msg = g()
            print(("PASS " if ok else "FAIL ") + msg)
        return 0
    sys.exit(shutdown.graceful(main))
