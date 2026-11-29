# score.py -- gates x throughput for A052099 (un-gameable; the contract is
# ../huntlib/scoring.py):
#
#   SCORE = roots examined per second (in units of 10^9 roots/s) on a FROZEN
#   benchmark shape, printed only if every gate is green AND the run
#   reproduces the frozen work fingerprint exactly.  Skipping work scores 0.
#
#   python score.py              full battery + the four benchmarks
#   python score.py --bench-only
#   python score.py --freeze     gates, then print every fingerprint
#
# NO BENCHMARK CAN BE A HUNT (CLAUDE.md 0a).  Every shape sweeps roots that
# provably cannot square to a term, by one of two theorems:
#
#   * the BENCHMARK CLASS (a(9), a(10)).  A term at n = 9 or 10 has a digit
#     sum of n times its digit set's sum, which is 0 mod 9, so its root is 0
#     mod 3 -- the only roots the hunt examines there.  The benchmark sweeps
#     the roots = 1 mod 3 of a window INSIDE the term's real search region:
#     the same census blocks, exhausted digits, tails, wheel and kernels as
#     the hunt, the same work, and no term (balanced_gpu bench_class, gate P8
#     against the CPU engine).
#   * BELOW THE START (a(8)).  Every square below start(n) is below the least
#     admissible value.  At n = 8 every residue mod 9 is reachable by some
#     digit set, so there is no term-free class; the a(8) shape sits below
#     its start, where (with census blocks of 10^10 roots) most blocks are
#     infeasible -- it CHECKS a(8)'s opening configuration rather than
#     pricing it, and a(8)'s search is under a second at any rate here.
#
# FOUR frozen shapes, one production engine (balanced_gpu.Engine, its
# defaults); offsets are roots from ceil(sqrt(start(n))):
#
#   SCORE      a(10), benchmark class, offsets [2*10^14, 4*10^14): inside
#              a(10)'s search (its model Q1 is 2.5*10^14, its median
#              5.5*10^14).  a(10) carries the campaign's clock, so this is the
#              headline and the shape optimization rounds are measured on
#              (CLAUDE.md 3b).
#   SCORE_A9   a(9), benchmark class, offsets [10^12, 2.1*10^13): its first
#              stretch (0, 1, 2 exhausted, the first 3.3*10^13 roots).
#   SCORE_A9B  a(9), benchmark class, offsets [4*10^13, 6*10^13): its long
#              stretch (the prefix 1, nine 0s, eight 1s, eight 2s and a 3, so
#              0 and 1 exhausted, at most one more 2), around its median
#              7.3*10^13.
#   SCORE_A8   a(8), the production class, offsets [-3*10^12, 0): below its
#              start (a check of the opening, see above).
#
# The fingerprint of a shape (balanced_gpu.fingerprint) is the census of the
# window: for every clean depth from 24 up, how many squares and the xor of
# their root offsets; the fully clean count; the distance histogram; and the
# squares at distance <= 1, listed.  It is independent of the wheel depth
# and of how the window is cut into launches (gates P6, P7; and on these
# shapes themselves at wheel depths 9, 8 and 7 before each freeze), so an
# engine change that reproduces it covers the identical line with the
# identical census.  The expectations were established independently of the
# engine being scored as far as is possible at these heights: the CPU engine
# equals the GPU engine depth for depth on populated windows in the same
# classes and regions (gates P4, P8) and the oracle equals the CPU engine
# root by root on the small windows (C3).  BENCHMARKS.md records the freezes.

import argparse
import gc
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))

from huntlib import scoring, shutdown                         # noqa: E402

# (name, n, first offset, end offset, class, count, checksum), offsets from
# ceil(sqrt(start(n))): frozen 2026-11-29, engine v2 (census blocks of 10^10;
# the depth ends at an exhausted digit or a second one-left digit)
SHAPES = [
    ("SCORE", 10, 2 * 10 ** 14, 4 * 10 ** 14, 1, 104,
     8034690221294951377716616109044231781880282554222019250190873),
    ("SCORE_A9", 9, 10 ** 12, 21 * 10 ** 12, 1, 79, 26991962614339),
    ("SCORE_A9B", 9, 4 * 10 ** 13, 6 * 10 ** 13, 1, 83,
     6465364971497830805804118683971146181359),
    ("SCORE_A8", 8, -3 * 10 ** 12, 0, 0, 56,
     6427752177035961102173973451969227302431171164806914832399558),
]


def _bench(e, n, a, b, bc, count, checksum, runs):
    import cupy as cp
    import balanced_gpu
    sync = cp.cuda.Device().synchronize
    r0 = balanced_gpu.ref_root(n)
    lo, hi = r0 + a, r0 + b
    balanced_gpu.fingerprint(e, n, lo, lo + 10 ** 11, bench_class=bc)  # warm
    sync()
    if count is None:                                     # --freeze
        fp = balanced_gpu.fingerprint(e, n, lo, hi, bench_class=bc)
        x = 0
        for v in fp:
            x ^= v
        return 0.0, len(fp), x, True
    rate, ok = scoring.fingerprint_benchmark(
        lambda: balanced_gpu.fingerprint(e, n, lo, hi, bench_class=bc),
        hi - lo, count, checksum, runs=runs, sync=sync)
    return rate, count, checksum, ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bench-only", action="store_true")
    ap.add_argument("--freeze", action="store_true")
    args = ap.parse_args()
    import balanced_gpu
    if not args.bench_only:
        import balanced_reference
        import balanced_search
        import balanced_model
        ok = balanced_reference.selftest()
        ok = balanced_search.selftest() and ok
        ok = scoring.run_gates(balanced_model.GATES) and ok
        ok = balanced_gpu.selftest() and ok
        if not ok:
            print("SCORE 0 (gates failed)")
            return 1
    gc.collect()
    gc.freeze()          # the gates' heap would otherwise slow every sweep
    e = balanced_gpu.Engine()
    if args.freeze:
        for name, n, a, b, bc, _c, _x in SHAPES:
            _, c, x, _ = _bench(e, n, a, b, bc, None, None, 1)
            print(f'    ("{name}", {n}, {a}, {b}, {bc}, {c},\n     {x}),')
        return 0
    if any(c is None for *_r, c, _x in SHAPES):
        print("SCORE 0 (no frozen fingerprint: run --freeze on a green tree)")
        return 1
    rates = []
    for name, n, a, b, bc, c, x in SHAPES:
        rate, _, _, ok = _bench(e, n, a, b, bc, c, x, 3)
        if not ok:
            return 1
        rates.append((name, n, a, b, bc, rate))
    for name, n, a, b, bc, rate in rates:
        cls = "benchmark class" if bc else "below the start"
        print(f"benchmark {name}: {rate:.4g} roots/s over offsets "
              f"[{a:.3g}, {b:.3g}) of a({n}) ({cls})")
        if name == "SCORE":
            scoring.emit_score(rate, unit=1e9)
        else:
            print(f"{name} {rate / 1e9:,.0f}")
    return 0


if __name__ == "__main__":
    sys.exit(shutdown.graceful(main) or 0)
