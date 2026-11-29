# balanced_model.py -- THE ODDS MODEL for A052099.
#
# Where should a(n) be?  A square is a term when its n^2 digits are n
# distinct digits each used n times.  The model counts EXACTLY how many
# admissible n^2-digit numbers lie in an interval of values (a digit DP: for
# every position of the bound and every smaller digit there, the number of
# ways to finish the remaining positions with the remaining counts, a
# multinomial, summed over the digit sets still possible), and treats the
# squares as falling among them at random, with one correction that is not
# random at all: the digit sum of an admissible number with digit set S is
# n * sum(S), which fixes it mod 9, and a square is 0 mod 9 for a third of
# the roots and 1, 4 or 7 for two ninths each.  So a square hits a value
# whose digit sum is c mod 9 with 9 * f(c) times the uniform chance, f(0) =
# 1/3, f(1) = f(4) = f(7) = 2/9, f(else) = 0.  The squares between r1^2 and
# r2^2 are r2 - r1 in number over a stretch of r2^2 - r1^2 values, so
#
#   E(r1, r2) = sum over S of 9 f(n sum(S) mod 9) * (#admissible_S in
#               [r1^2, r2^2)) / (2 r1)
#
# expected terms among the roots [r1, r2), and the first term is the first
# event of a Poisson process: P(a(n) is below the root x) = 1 -
# exp(-E(r0, x)), r0 = ceil(sqrt(start(n))).  The quantiles of that law are
# the rungs.  Validated on a(2)..a(7), which the model did not help find:
# their quantiles must scatter (README, "The model").
#
# Every depth here is an OFFSET of the root past r0 -- the number of roots
# examined from the start -- because the roots themselves (up to 50 digits)
# do not fit a float's precision while the offsets do.

import json
import math
import pathlib
import sys
from functools import lru_cache
from itertools import combinations

HERE = pathlib.Path(__file__).resolve().parent
MODEL_FILE = HERE / "model_results.json"

KNOWN = {2: 7744, 3: 100220121, 4: 1001481404808481,
         5: 1000049919014961464966416,
         6: 100000011325773371773233151572525225,
         7: 1000000011111863263563888125532588566228326235536}
OPEN = (8, 9, 10)
QUANTILES = {"Q1": 0.25, "median": 0.5, "Q3": 0.75, "P90": 0.9}
_F9 = {0: 3 / 9, 1: 2 / 9, 4: 2 / 9, 7: 2 / 9}


@lru_cache(maxsize=None)
def _fact(k):
    return math.factorial(k)


def start(n):
    if n == 1:
        return 1
    return int("1" + "0" * n + "1" * (n - 1)
               + "".join(str(d) * n for d in range(2, n)))


def r0_of(n):
    return math.isqrt(start(n) - 1) + 1


def r_end(n):
    """One past the last root whose square has n^2 digits."""
    return math.isqrt(10 ** (n * n) - 1) + 1


def _sets(n):
    return [frozenset(S) for S in combinations(range(10), n)]


def admissible_below(n, X):
    """{S: the number of admissible n^2-digit values v < X with digit set
    S}, exactly.  X may be anything from 10^(n^2 - 1) to 10^(n^2)."""
    N = n * n
    sets = _sets(n)
    out = {S: 0 for S in sets}
    if X >= 10 ** N:
        for S in sets:
            tot = _fact(N) // (_fact(n) ** n)
            if 0 in S:
                tot -= tot * n // N          # the ones that lead with a 0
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
    """Expected number of terms among the roots [r1, r2)."""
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
    """E over the first x roots from r0."""
    r0 = r0_of(n)
    return expected(n, r0, min(r0 + int(x), r_end(n)))


def quantile(n, q):
    """The offset x with P(a(n) within the first x roots) = q."""
    target = -math.log(1.0 - q)
    lo, hi = 0, 1
    top = r_end(n) - r0_of(n)
    while hi < top and expected_offset(n, hi) < target:
        lo, hi = hi, min(hi * 4, top)
    if expected_offset(n, hi) < target:
        return None                     # not reached inside the n^2 digits
    while hi - lo > max(1, lo // 2000):
        mid = (lo + hi) // 2
        if expected_offset(n, mid) < target:
            lo = mid
        else:
            hi = mid
    return hi


def predictions(terms=OPEN):
    return {n: {k: quantile(n, q) for k, q in QUANTILES.items()}
            for n in terms}


def validation():
    """{n: (offset of a(n)'s root, E before it, its quantile)} for the
    published terms the model did not help find."""
    out = {}
    for n, v in KNOWN.items():
        off = math.isqrt(v) - r0_of(n)
        E = expected_offset(n, off)
        out[n] = (off, E, 1.0 - math.exp(-E))
    return out


def odds_table(n, points=96):
    """[(offset, E)] on a log grid from 10^3 to the P99.9 depth, for the
    launcher's [STATUS] odds -- built once per term (never in the segment
    loop) and interpolated."""
    hi = quantile(n, 0.999) or (r_end(n) - r0_of(n))
    lo = 1000
    grid = [0]
    for i in range(points):
        grid.append(int(lo * (hi / lo) ** (i / (points - 1))))
    return [(x, expected_offset(n, x)) for x in grid]


def odds_at(table, x):
    """P(the term within the first x roots), interpolated in log offset."""
    if not table or x <= 0:
        return 0.0
    if x >= table[-1][0]:
        E = table[-1][1] * (x / table[-1][0])
    else:
        for (x0, e0), (x1, e1) in zip(table, table[1:]):
            if x0 <= x <= x1:
                if x0 <= 0:
                    E = e1 * x / x1
                else:
                    t = (math.log(x) - math.log(x0)) / (math.log(x1) -
                                                         math.log(x0))
                    E = e0 + t * (e1 - e0)
                break
    return 1.0 - math.exp(-E)


def load_odds_table(n, path=MODEL_FILE):
    """The precomputed odds table of term n, or None if the file has none
    (the launcher then builds it: odds_table)."""
    try:
        with open(path) as f:
            t = json.load(f)["odds_tables"][str(n)]
        return [(int(x), float(E)) for x, E in t]
    except Exception:
        return None


def load_predictions(path=MODEL_FILE):
    with open(path) as f:
        d = json.load(f)
    return {int(n): v for n, v in d["predictions"].items()}


# ------------------------------------------------------------------ gates
def g_dp():
    """The digit DP equals a direct count of admissible values for n = 2, 3
    (every admissible number listed and compared with bounds)."""
    from itertools import permutations
    for n in (2, 3):
        allv = []
        for S in combinations(range(10), n):
            ms = "".join(str(d) * n for d in S)
            for p in set(permutations(ms)):
                if p[0] != "0":
                    allv.append((int("".join(p)), frozenset(S)))
        allv.sort()
        N = n * n
        for X in (10 ** (N - 1), start(n), start(n) + 1, 10 ** (N - 1) * 5 + 37,
                  allv[len(allv) // 2][0], 10 ** N - 1, 10 ** N):
            got = admissible_below(n, X)
            want = {}
            for v, S in allv:
                if v < X:
                    want[S] = want.get(S, 0) + 1
            if any(got[S] != want.get(S, 0) for S in got):
                return False, f"M1: DP at n={n} X={X}"
    for n in range(2, 11):
        if sum(admissible_below(n, start(n)).values()) != 0:
            return False, f"M1: admissible values below start({n})"
    return True, ("M1: the digit DP equals a direct count of every admissible "
                  "value for n = 2, 3 at seven bounds; nothing admissible lies "
                  "below start(n) for any n")


def g_scatter():
    """The published terms' quantiles scatter: not all near 0 or near 1."""
    v = validation()
    qs = [q for (_o, _e, q) in v.values()]
    lo = sum(1 for q in qs if q < 0.05)
    hi = sum(1 for q in qs if q > 0.95)
    ok = lo < len(qs) // 2 and hi < len(qs) // 2 and 0.2 < sum(qs) / len(qs) < 0.8
    return ok, ("M2: the published terms' model quantiles scatter -- "
                + ", ".join(f"a({n}) {q:.2f}" for n, (_o, _e, q) in
                            sorted(v.items()))
                + f" (mean {sum(qs) / len(qs):.2f})")


def g_odds_file():
    """The odds tables stored in model_results.json are the model's: equal
    to odds_table(n) for every open term (so a stale file cannot feed the
    launcher's [STATUS] odds), and the predictions likewise."""
    for n in OPEN:
        t = load_odds_table(n)
        if t is None:
            return False, f"M3: no odds table for a({n}) in model_results.json"
        want = odds_table(n)
        if len(t) != len(want) or any(x != y or abs(a - b) > 1e-12 * max(1.0, abs(b))
                                      for (x, a), (y, b) in zip(t, want)):
            return False, f"M3: the stored odds table of a({n}) is stale"
    if load_predictions() != predictions():
        return False, "M3: the stored predictions are stale"
    return True, ("M3: model_results.json holds the model's own predictions and "
                  "odds tables for a(8), a(9), a(10) (rerun balanced_model.py "
                  "after any change to the model)")


GATES = [g_dp, g_scatter, g_odds_file]


def write(path=MODEL_FILE):
    preds = predictions()
    val = validation()
    out = {
        "sequence": "A052099",
        "about": ("Odds model for a(8), a(9), a(10): an exact digit-DP count "
                  "of admissible values between consecutive squares, the "
                  "mod-9 correction of the digit sum, and a Poisson first "
                  "event. Depths are OFFSETS: roots examined past "
                  "ceil(sqrt(start(n)))."),
        "predictions": {str(n): q for n, q in preds.items()},
        "validation": {str(n): {"offset": o, "E_before": e, "quantile": q}
                       for n, (o, e, q) in val.items()},
        # the launcher's [STATUS] odds, precomputed: [offset, E] pairs
        "odds_tables": {str(n): [[x, E] for x, E in odds_table(n)]
                        for n in OPEN},
    }
    with open(path, "w", newline="\n") as f:
        json.dump(out, f, indent=1)
    return out


if __name__ == "__main__":
    sys.path.insert(0, str(HERE.parent))
    from huntlib import shutdown

    def main():
        for g in GATES:
            ok, msg = g()
            print(("PASS " if ok else "FAIL ") + msg)
        out = write()
        for n, q in out["predictions"].items():
            print(n, {k: f"{v:.3e}" for k, v in q.items()})
        return 0
    sys.exit(shutdown.graceful(main))
