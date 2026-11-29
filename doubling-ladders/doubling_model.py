"""doubling_model.py -- the odds model for the doubling ladders.

Bateman-Horn over the forms of an index:

    E(F, n; a, b) = S(F, n) * integral_a^b  dx / prod_{forms} ln(a_i x + b_i)

    S(F, n) = prod_q (1 - w(q,S)/q) / (1 - 1/q)^M,   M = nforms(F, n) = 2n

with w(q,S) the size of the SAME killed set the sieve is built from (the
CPU engine's inversion construction, which G3 pins to the oracle's walk and
to the formula |{+-2^k : k < n}|), so a wrong w would move the model and
the engine together and the validation below would catch it.  ln(2^k X +-
1) is k ln 2 + ln X plus a correction under 1/X, so index n of A069179
costs a factor of about (ln X)^2 * 2^(2n-2)... over index n - 1 only
through the two new logarithms and the series: the growth here is about
3-4 decades of X per index (a(6) = 7.4e13 to the a(10) median 1.35e28).

THE LINES.  Every ladder nests.  On the at-least families index n is
searched from a(n - 1), inclusive; on the exact one (A341217) from the
definition's floor, because a(k) may lie below a(k - 1).  Those floors are
what the validation draws use.  The intensity is the AT-LEAST one (index n
or more) on every family: on A341217 the exact intensity is that less the
intensity of index k + 1, which is under a thousandth of it at the heights
the campaign runs (one more twin pair at 5^k times the value), so the
model's quantiles stand for both.

THE OTHER BASES (2026-11-27).  A341217's forms are A069179's with 5 for 2
(written in p(1): 5^(j-1)*p(1) + 5^(j-1) -+ 1), A049500's p and p + 4^k,
A124116's a(n) + 10^k and A354456's k - 5^i; the series and the integral
are the same code over their forms, and G11 scores the four entries'
published terms with the first two's.

VALIDATION (G11), stated before any run.  E -- the expected number of hits
between the floor and the a(n) that actually occurred -- is Exp(1) if the
intensity is right.  The draws are the published terms that were searched
for: strictly above their predecessor and at or above the exception zone
(a(n) >= K_FLOOR = 10^4), the integral starting at max(predecessor, K_FLOOR)
because below 10^4 the integrand is not a density of anything (the values
are tens): a(3) to a(6) of A069179 and a(4) to a(8) of A066081, nine draws.
G11 is a test of the LAW, not of a mean within a band: the pooled sum must
not sit in either 0.1% tail of its Gamma law, the quantiles 1 - exp(-E) must
scatter across the middle, and each family's mean must be inside (0.2, 4).

AND THE MODEL IS A FLOOR ELSEWHERE IN THIS REPOSITORY, NOT A FORECAST.
Earlier ladder projects landed their first occurrences at a pooled 0.7-2.5x
of the medians (primorial-runs early, primorial-ladders late, polynomial-
runs, power-ladders and cyclotomic-ladders on time).  The honest reading is
the quantile table, not its median.

WHAT IT PREDICTS, stated before the run -- see model_results.json.  The
survey of 2026-10-26 (a generic Bateman-Horn pricer sharing nothing with
this file) put A069179's a(7) at 3.3e17, a(8) at 6.2e20, a(9) at 4.7e24 and
a(10) at 1.35e28 (P10 9.2e26, P90 7.4e28), and A066081's a(9) at 1.3e24 and
a(10) at 3.3e27 (P10 2.1e26); Wroblewski's nine-pair chain of 2008 bounds
A069179's a(9) at or below 1.125e23, under the model's P10.
"""

import json
import math
import os

import numpy as np
from sympy import primerange

from doubling_reference import (FAMILIES, KNOWN, K_FLOOR, exact, family,
                                floor_x, forms, frontier, nforms, term, x_min)

QMAX = 200_000
_PRIMES = list(primerange(2, QMAX))
_SMALL = list(primerange(2, 60))
_LS = {}

QUANTILES = ("Q1", "median", "Q3", "P90")
_Q = {"Q1": 0.25, "median": 0.5, "Q3": 0.75, "P90": 0.90}

# G11's pooled test: the sum of the E's must not sit in either tail beyond
# this probability under its Gamma(N, 1) law.
TAIL_P = 1e-3

# How many indices model_results.json states per family: past the day-long
# filter and into the infeasible one.
N_AHEAD = 5


def _w(q, n, fam):
    from doubling_search import w_fast
    return w_fast(q, n, fam)


def log_singular(fam, n):
    """log S(F, n)."""
    fam, n = family(fam), int(n)
    key = (fam, n)
    if key in _LS:
        return _LS[key]
    m, acc = nforms(fam, n), 0.0
    for q in _PRIMES:
        w = _w(q, n, fam)
        if w >= q:
            acc = -math.inf
            break
        acc += math.log(1 - w / q) - m * math.log(1 - 1.0 / q)
    _LS[key] = acc
    return acc


def _ln_form(form, lv):
    """ln(a x + b) at ln x = lv (an array): ln a + ln x + ln(1 + b/(a x))."""
    a, b = form
    return math.log(a) + lv + np.log1p((b / a) * np.exp(-lv))


def _density_curve(fam, n, v):
    """S / prod ln(a_i x + b_i) at the points x = v."""
    dens = np.full_like(v, math.exp(log_singular(fam, n)))
    lv = np.log(np.maximum(v, 3.0))
    for f in forms(fam, n):
        dens = dens / np.maximum(_ln_form(f, lv), 0.6931)
    return dens


def expected(fam, n, a, c, points=3000):
    """Expected number of x in [a, c] satisfying index n."""
    fam = family(fam)
    va, vc = float(max(int(a), x_min(fam, n))), float(int(c))
    if vc <= va:
        return 0.0
    v = np.logspace(math.log10(va), math.log10(vc), points)
    return float(np.trapezoid(_density_curve(fam, n, v), v))


def p_by(fam, n, floor_k, x):
    """P(a(n) has appeared by x), given it is at or above `floor_k`."""
    e = expected(fam, n, floor_k, x)
    return 1.0 - math.exp(-e) if e > 0 else 0.0


def quantile(fam, n, floor_k, p, hi=None):
    """The x at which P(a(n) found) reaches p, searching from `floor_k`."""
    if hi is None:
        from doubling_search import K_CEIL
        hi = K_CEIL
    fam = family(fam)
    target = -math.log(1.0 - p)
    lo, c = float(max(int(floor_k), x_min(fam, n))), float(int(hi))
    if c <= lo or expected(fam, n, lo, c) < target:
        return None                        # not reachable below `hi`
    for _ in range(90):
        mid = math.sqrt(lo * c)
        if expected(fam, n, max(int(floor_k), x_min(fam, n)), mid) < target:
            lo = mid
        else:
            c = mid
    return math.sqrt(lo * c)


_SWEEP = {}


def _survival_table(fam, n, floor_k, hi, points=6000):
    """(ln x grid, cumulative E(floor, x), integral of exp(-E)): the model's
    survival curve for a(n) above `floor_k`, tabulated ONCE per (family,
    index, floor) -- the planner asks for it at dozens of segment widths,
    and an `expected` per question would be the 2.14 trap."""
    key = (fam, n, int(floor_k), float(hi))
    if key not in _SWEEP:
        a = float(max(int(floor_k), x_min(fam, n)))
        v = np.logspace(math.log10(a), math.log10(float(hi)), points)
        dens = _density_curve(fam, n, v)
        cum = np.concatenate(
            [[0.0], np.cumsum(0.5 * (dens[1:] + dens[:-1]) * np.diff(v))])
        surv = np.exp(-cum)
        _SWEEP[key] = (np.log(v), cum, float(np.trapezoid(surv, v)))
    return _SWEEP[key]


def expected_sweep(fam, n, floor_k, start_x, seg, hi=None):
    """E[line swept before a(n) is CONFIRMED], when the sweep runs in whole
    segments of `seg` from `start_x` (<= floor_k: the segment boundary
    under the floor) and a find is only known to be the least once ITS
    segment closes -- so the segment holding a(n) is swept to its end.

        sum over segments k of  seg * P(a(n) >= start of segment k)

    For segments far shorter than the search the sum is the integral of
    the survival curve plus half a segment, which is what it returns past
    2e6 terms.
    """
    fam = family(fam)
    if hi is None:
        from doubling_search import K_CEIL
        hi = K_CEIL
    floor_k, start_x, seg = int(floor_k), int(start_x), float(seg)
    lnv, cum, mean_excess = _survival_table(fam, int(n), floor_k, hi)
    count = (float(hi) - start_x) / seg
    if count > 2e6:
        return (floor_k - start_x) + mean_excess + seg / 2.0
    x = float(start_x) + seg * np.arange(0, int(count) + 1, dtype=np.float64)
    e = np.interp(np.log(np.maximum(x, max(floor_k, x_min(fam, n)))), lnv, cum)
    return float(seg * np.exp(-e).sum())


def floor_for(fam, n, frontier_x):
    """Where the search for a(n) starts: the frontier term, inclusive (the
    ladders nest), never below the definition's own floor -- and on an
    exact family the definition's floor itself."""
    fam, n = family(fam), int(n)
    if exact(fam):
        return x_min(fam, n)
    return max(int(frontier_x), x_min(fam, n))


def plan_floor(fam, n):
    """The floor a PLAN prices filter n from: a(n - 1) where it is known,
    else the model's median of it, chained up from the frontier (a filter
    the campaign will only reach after finds is priced where those finds
    are expected, not from the bottom of the line)."""
    fam, n = family(fam), int(n)
    top = frontier(fam)
    if n - 1 <= top:
        return floor_x(fam, n)
    # THE CHAIN IS KEPT, step by step: the median of a(m) from the chain's
    # value at m - 1 is the same number whichever filter asks, and a fresh
    # chain per question re-ran its 90-step bisections (4 s of the battery
    # in the planner, OPTIMIZATION_LOG.md round 9).  Keyed on the frontier
    # and its term, so a chain is never read across a different frontier.
    x = term(fam, top)
    for m in range(top + 1, n):
        key = (fam, top, x, m)
        if key not in _CHAIN:
            med = quantile(fam, m, x, 0.5)
            _CHAIN[key] = int(med) if med is not None else x
        x = _CHAIN[key]
    return max(x, x_min(fam, n))


_CHAIN = {}


def density(fam, n, upto=60):
    """The fraction of x the primes under `upto` let through at index n --
    the forced primes included (each keeps 1/q), so this is the density of
    the class-space wheel to 59 over the WHOLE line."""
    d = 1.0
    for q in _SMALL:
        if q < upto:
            d *= 1 - _w(q, n, fam) / q
    return d


def predictions(fam, frontier_n, frontier_x, n_ahead=3, ceiling=None):
    """{n: {quantile: x depth}} for the next `n_ahead` indices, each from
    the frontier term (a later index's line starts where the earlier one's
    term will be, at the earliest at the frontier).  Derived from the live
    frontier on every call; the launcher caches it with
    huntlib.rungs.LiveLadder (OPTIMIZATION.md 2.14)."""
    fam = family(fam)
    out = {}
    for n in range(frontier_n + 1, frontier_n + 1 + n_ahead):
        qs = {}
        base = floor_for(fam, n, frontier_x)
        if ceiling is not None and base >= ceiling:
            break
        for name in QUANTILES:
            d = quantile(fam, n, base, _Q[name], hi=ceiling)
            if d is not None and (ceiling is None or d < ceiling):
                qs[name] = d
        if qs:
            out[n] = qs
    return out


def independent_knowns(fam):
    """[(n, floor, a(n))] for the published terms the model is scored on:
    searched for, strictly above the predecessor and at or above the
    exception zone, from max(predecessor, K_FLOOR) -- or, on an exact
    family, every term at or above the zone, from K_FLOOR (its line starts
    at the definition's floor)."""
    fam = family(fam)
    out = []
    for n in sorted(KNOWN[fam]):
        x = KNOWN[fam][n]
        if x < K_FLOOR or n == 1:
            continue
        if exact(fam):
            out.append((n, max(x_min(fam, n), K_FLOOR), x))
            continue
        if x <= KNOWN[fam][n - 1]:
            continue
        out.append((n, max(KNOWN[fam][n - 1], K_FLOOR), x))
    return out


def gamma_cdf(s, k):
    """P(Gamma(k, 1) <= s) for an integer shape k: 1 - e^-s sum s^j/j!."""
    t, acc = 1.0, 1.0
    for j in range(1, k):
        t *= s / j
        acc += t
    return 1.0 - math.exp(-s) * acc


# --------------------------------- gates -----------------------------------

def g11_model_validates_on_knowns():
    """E at each published term searched above the exception zone is a draw
    of Exp(1) under a correct model: the pooled sum must not sit in either
    TAIL_P tail of its Gamma law, the quantiles 1 - exp(-E) must scatter
    across the middle, and each family's mean must be inside (0.2, 4)."""
    es, detail = [], []
    for fam in FAMILIES:
        fam_es = [expected(fam, n, lo, t) for n, lo, t in independent_knowns(fam)]
        if len(fam_es) < 3:
            return False, f"G11 FAIL: {fam} has only {len(fam_es)} validation draws"
        es += fam_es
        mean = sum(fam_es) / len(fam_es)
        detail.append("%s %.2f over %d" % (fam, mean, len(fam_es)))
        if not 0.2 < mean < 4.0:
            return False, (f"G11 FAIL: {fam}'s mean E at its knowns is "
                           f"{mean:.2f} over {len(fam_es)} draws; under a "
                           f"correct model it is Exp(1) with mean 1")
    tot, k = sum(es), len(es)
    lo_tail = gamma_cdf(tot, k)
    if lo_tail < TAIL_P or 1.0 - lo_tail < TAIL_P:
        return False, (f"G11 FAIL: the {k} E's sum to {tot:.2f}, at "
                       f"P = {min(lo_tail, 1 - lo_tail):.2g} in a tail of "
                       f"Gamma({k}, 1) ({'; '.join(detail)})")
    us = [1.0 - math.exp(-e) for e in es]
    if min(us) > 0.5 or max(us) < 0.5:
        return False, (f"G11 FAIL: every quantile sits on one side of the "
                       f"median ({min(us):.2f}-{max(us):.2f}) -- biased")
    return True, ("G11 ok: E at the %d published terms searched above the "
                  "exception zone sums to %.2f against a Gamma(%d, 1) law "
                  "(P(sum <= it) = %.3f, inside both %.0e tails), quantiles "
                  "%.2f-%.2f -- per family %s"
                  % (k, tot, k, lo_tail, TAIL_P, min(us), max(us),
                     "; ".join(detail)))


def g12_monotone_and_sane():
    """Deeper terms are predicted deeper and finite on both families; one
    new index adds at most two killed residues per prime and moves the
    series by a sane factor; the wheel's density is in the strong regime;
    the two families share their singular series (their kill sets have the
    same size at every odd prime) but not their lines."""
    rows = []
    for fam in FAMILIES:
        top = frontier(fam)
        prev_med = float(term(fam, top))
        base = term(fam, top)
        for n in range(top + 1, top + 4):
            med = quantile(fam, n, base, 0.5)
            if med is None or med <= prev_med:
                return False, (f"G12 FAIL: {fam} a({n}) median {med} is not "
                               f"above {prev_med:.4g}")
            if not 0 < math.exp(log_singular(fam, n)) < math.inf:
                return False, f"G12 FAIL: S({fam}, {n}) is not finite and positive"
            prev_med = med
        for n in range(2, top + 3):
            ratio = math.exp(log_singular(fam, n + 1) - log_singular(fam, n))
            if not 1.0 < ratio < 100:
                return False, (f"G12 FAIL: S({fam}) moves x{ratio:.2f} from "
                               f"index {n} to {n + 1}")
            for q in primerange(2, 400):
                a, b = _w(q, n, fam), _w(q, n + 1, fam)
                if not 0 <= b - a <= 2:
                    return False, (f"G12 FAIL: {fam} q = {q} gained {b - a} "
                                   f"killed residues from index {n + 1}")
        # the strong regime: the pair families keep 1e-9 to 1e-6 of the line
        # to 59; A049500, which only 2 and 3 force, keeps 3.7e-5 at n = 16
        d = density(fam, top + 1)
        if not 1e-11 < d < 1e-4:
            return False, f"G12 FAIL: {fam} keeps {d:.3g} of x to 59"
        rows.append("%s S(%d) = %.3g, %.2g of the line to 59, a(%d) median %.3g"
                    % (fam, top + 1, math.exp(log_singular(fam, top + 1)), d,
                       top + 1, quantile(fam, top + 1, base, 0.5)))
    for n in (7, 10, 11):
        if abs(log_singular("A069179", n) - log_singular("A066081", n)) > 1e-9:
            return False, f"G12 FAIL: the two ladders' singular series differ at n = {n}"
    # the same series, but A069179's values are the larger (2^k*X against
    # m +- 2^j), so from one floor its median lies further out: between 1
    # and 10 times at n = 10 (the logarithms of its values average 2^9
    # larger over the twenty forms)
    ratio = quantile("A069179", 10, 10 ** 24, 0.5) / quantile("A066081", 10, 10 ** 24, 0.5)
    if not 1.0 < ratio < 10.0:
        return False, (f"G12 FAIL: from one floor A069179's a(10) median is "
                       f"{ratio:.2f}x A066081's; the forms' sizes say 1-10x")
    return True, ("G12 ok: predicted medians increase over the next three "
                  "indices of both families, one new index adds at most two "
                  "killed residues per prime and moves the series by 1-100x, "
                  "the wheel to 59 is in the strong regime, the two families "
                  "share their series (equal kill-set sizes at every odd "
                  "prime) and A069179's median from a common floor is %.2fx "
                  "A066081's (its values are the larger) -- " % ratio
                  + "; ".join(rows))


def write_model_results(path=None):
    """model_results.json -- the predictions, stated BEFORE the run."""
    from doubling_search import k_ceil, k_proof
    path = path or os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "model_results.json")
    out = {"model": "Bateman-Horn over the forms of an index: 2^k*X - 1 and "
                    "2^k*X + 1, k = 0..n-1 (A069179); m + 2^j and m - 2^j, "
                    "0 < j <= n (A066081); p(j) and p(j)+2 for j = 1..k, "
                    "p(j) = 5^(j-1)*(p(1)+1) - 1 (A341217); p and p + 4^k, "
                    "k = 1..n (A049500); a(n) + 10^k, 1 <= k <= n (A124116); "
                    "k - 5^i, i = 1..n (A354456). w(q,S) is the size of the "
                    "sieve's own killed set, a set of signed powers of the "
                    "base.",
           "qmax": QMAX,
           "units": "every depth is a candidate for a(n), the published term "
                    "itself: X on A069179, m on A066081, p(1) on A341217, p "
                    "on A049500, a(n) on A124116, k on A354456",
           "floors": "a(n) is searched from a(n-1), inclusive, on the at-least "
                     "ladders; a(k) of A341217 (exact runs) from its "
                     "definition's floor",
           "caveat": "the validation draws cannot pin a bias either way; "
                     "elsewhere in this repository first occurrences ran "
                     "0.7-2.5x of the medians. Read the whole quantile table.",
           "families": {}}
    for fam in FAMILIES:
        top = frontier(fam)
        preds = predictions(fam, top, term(fam, top), n_ahead=N_AHEAD,
                            ceiling=k_ceil(top + 1, fam))
        es = {str(n): expected(fam, n, lo, t) for n, lo, t in independent_knowns(fam)}
        out["families"][fam] = {
            "forms": FAMILIES[fam]["forms"],
            "frontier": {"n": top, FAMILIES[fam]["term"]: term(fam, top),
                         "by": FAMILIES[fam]["frontier_by"]},
            "singular_series": {str(n): math.exp(log_singular(fam, n)) for n in preds},
            "density_to_59": {str(n): density(fam, n) for n in preds},
            "validation": {"E_at_known": es, "mean_E": sum(es.values()) / len(es),
                           "draws": len(es)},
            "predictions": {str(n): {q: float(v) for q, v in qs.items()}
                            for n, qs in preds.items()},
            "proof_crossing": {str(n): float(k_proof(n, fam)) for n in preds},
            "ceiling": float(k_ceil(top + 1, fam)),
            "also_settles": list(FAMILIES[fam]["also"])}
    with open(path, "w", newline="\n") as fh:
        json.dump(out, fh, indent=1)
    return out


GATES = [g11_model_validates_on_knowns, g12_monotone_and_sane]

if __name__ == "__main__":
    import pathlib as _pl
    import sys as _s
    _s.path.insert(0, str(_pl.Path(__file__).resolve().parents[1]))
    from huntlib import shutdown as _shutdown

    def _main():
        for g in GATES:
            ok, msg = g()
            print(("PASS " if ok else "FAIL ") + msg)
        out = write_model_results()
        for fam, d in out["families"].items():
            print("  %s; validation mean E %.2f over %d:"
                  % (fam, d["validation"]["mean_E"], d["validation"]["draws"]))
            for n, e in sorted(d["validation"]["E_at_known"].items(), key=lambda z: int(z[0])):
                print("     E a(%s) = %.2f" % (n, e))
            for n, qs in sorted(d["predictions"].items(), key=lambda z: int(z[0])):
                print("     a(%s): %s   (to 59: %.3g)" % (
                    n, "  ".join("%s %.4g" % (q, qs[q]) for q in QUANTILES if q in qs),
                    d["density_to_59"][n]))

    _shutdown.graceful(_main)
