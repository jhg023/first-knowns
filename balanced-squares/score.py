# score.py -- gates x throughput for the balanced-power entries
# (un-gameable; the contract is ../huntlib/scoring.py):
#
#   SCORE = roots covered per second (in units of 10^9 roots/s) on a FROZEN
#   benchmark shape, printed only if every gate is green AND every shape
#   reproduces its frozen work fingerprint exactly.  Skipping work scores 0.
#
#   python score.py              full battery + every benchmark
#   python score.py --bench-only
#   python score.py --freeze     gates, then print every fingerprint
#
# NO BENCHMARK CAN BE A HUNT (CLAUDE.md 0a).  Every shape sweeps roots that
# provably cannot give a term, by one of two theorems:
#
#   * the BENCHMARK CLASSES (every same-frequency shape, and A052099's a(9),
#     a(10)).  A pass (census block, digit set S) can list a term only if its
#     digits are exactly S, each n times, so its digit sum is n*sum(S) and
#     its root lies in the classes mod 9 that S allows (A052099: 0 mod 3).
#     The benchmark sweeps, in every pass, as many OTHER classes mod 9 -- the
#     same work, no term possible (balanced_reference.bench_classes; gates G7,
#     P8 hold it to the definition and the CPU engine).
#   * BELOW THE START (A052099's a(8): every class mod 9 is some digit set's
#     there, so its shape stays below its start, a check of the opening).
#
# THE SHAPES (offsets are roots from the line's start root):
#
#   SCORE       A052093 a(14), the 84-digit length: the largest clock of any
#               campaign the owner runs (CLAUDE.md 3b; P(the term on it) 0.50,
#               so the length is swept whole half the time: 215 h at engine
#               v3's rates, 131 h at round 18's first form; OPTIMIZATION_LOG
#               round 18).  The headline since round 18.
#   SCORE_4L    A052093 a(14), the 98-digit length: where the term lies if
#               not on the 84-digit one (Q3 9.2e17, P90 2.45e18).
#   SCORE_5L    A054212 a(14), the 98-digit length: the fifth powers' longest
#               filter, around its model median 2.2e18.
#   SCORE_3X    A052071 a(14), the 70-digit length, at its model median
#               9.4e21: the cubes' next term (241 h to the median at v3).
#   SCORE_4P    A052093 a(13), the 78-digit length: the headline of rounds
#               14-17 (a(13) is found; kept as a regression shape).
#   SCORE_5M    A054212 a(13), the 91-digit length (median 1.5e17).
#   SCORE_4M    A052093 a(12), the 72-digit length.
#   SCORE_3L    A052071 a(12), the 60-digit length (median 7.6e18).
#   SCORE_4O    A052093 a(8), the 48-digit length: the fourth powers' opening.
#   SCORE_5O    A054212 a(11), the 77-digit length: the fifth powers' opening.
#   SCORE_3O    A052071 a(10), the 50-digit length: the cubes' opening.
#   SCORE_A10, SCORE_A9, SCORE_A9B, SCORE_A8: A052099's four shapes, frozen
#               2026-11-29 on engine v2 and reproduced bit for bit by v3.
#
# The fingerprint of a shape (balanced_gpu.fingerprint) is the census of the
# window: for every clean depth from the floor up, how many pairs and the xor
# of (offset + mask(S) * XOR_MIX); the fully clean count; the distance
# histogram; and the pairs at distance <= 1, listed.  It is independent of the
# wheel depth and of how the window is cut (gates P6, P7).  BENCHMARKS.md
# records the freezes.

import argparse
import gc
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))

from huntlib import scoring, shutdown                         # noqa: E402

# (name, family, n, k, first offset, end offset, bench, count, checksum):
# the same-frequency shapes frozen 2026-11-29 on engine v3 (census blocks
# of 10^5 roots, floor 27), each reproduced at wheel depths 8, 7 and 6; the
# a(14) shapes frozen 2026-11-30 on engine v3 before round 18 changed it
# (SCORE and SCORE_4L reproduced at K = 8, 7, 6; SCORE_3X at K = 8, 7)
SHAPES = [
    ("SCORE", "A052093", 14, 6, 2 * 10 ** 20, 2 * 10 ** 20 + 3 * 10 ** 15,
     True, 71, 8004666921341762781),
    ("SCORE_4L", "A052093", 14, 7, 9 * 10 ** 17, 9 * 10 ** 17 + 3 * 10 ** 13,
     True, 113,
     4820814132776970826627587688858092499883935150729009897744823),
    ("SCORE_3X", "A052071", 14, 5, 94 * 10 ** 20,
     94 * 10 ** 20 + 3 * 10 ** 16, True, 35, 68988392042324978),
    ("SCORE_4P", "A052093", 13, 6, 6 * 10 ** 18, 6 * 10 ** 18 + 2 * 10 ** 14,
     True, 69,
     4820814132776970826625886277023487807566615896158170507345334),
    ("SCORE_5L", "A054212", 14, 7, 2 * 10 ** 18, 2 * 10 ** 18 + 3 * 10 ** 13,
     True, 111, 15404243962984169099),
    ("SCORE_5M", "A054212", 13, 7, 15 * 10 ** 16, 15 * 10 ** 16 + 2 * 10 ** 13,
     True, 114,
     11248566309812931928802581987928082617705474123550885231794548),
    ("SCORE_4M", "A052093", 12, 6, 2 * 10 ** 17, 2 * 10 ** 17 + 10 ** 14,
     True, 64,
     6427752177035961102172272040134622610113841304766120146796648),
    ("SCORE_3L", "A052071", 12, 5, 7 * 10 ** 18, 7 * 10 ** 18 + 10 ** 15,
     True, 33,
     4820814132776970826625886277023487807566619140705732233625315),
    ("SCORE_4O", "A052093", 8, 6, 10 ** 11, 3 * 10 ** 11, True, 68,
     6427752177035961102174994299069990117821544165555050212937915),
    ("SCORE_5O", "A054212", 11, 7, 3 * 10 ** 14, 3 * 10 ** 14 + 10 ** 13,
     True, 119, 3062541302288446171179085139148814921989),
    ("SCORE_3O", "A052071", 10, 5, 2 * 10 ** 15, 2 * 10 ** 15 + 5 * 10 ** 14,
     True, 46,
     9641628265553941653256876789550789692085184143475659172175553),
    # A052099 (frozen 2026-11-29, engine v2; census blocks of 10^10)
    ("SCORE_A10", "A052099", 10, 10, 2 * 10 ** 14, 4 * 10 ** 14, True, 104,
     8034690221294951377716616109044231781880282554222019250190873),
    ("SCORE_A9", "A052099", 9, 9, 10 ** 12, 21 * 10 ** 12, True, 79,
     26991962614339),
    ("SCORE_A9B", "A052099", 9, 9, 4 * 10 ** 13, 6 * 10 ** 13, True, 83,
     6465364971497830805804118683971146181359),
    ("SCORE_A8", "A052099", 8, 8, -3 * 10 ** 12, 0, False, 56,
     6427752177035961102173973451969227302431171164806914832399558),
]


def _line(fam, n, k):
    import balanced_reference as ref
    return ref.spec(fam, n, None if fam == "A052099" else k)


def _bench(e, fam, n, k, a, b, bench, count, checksum, runs):
    import cupy as cp
    import balanced_gpu
    sync = cp.cuda.Device().synchronize
    L = _line(fam, n, k)
    r0 = balanced_gpu.ref_root(L)
    lo, hi = r0 + a, r0 + b
    balanced_gpu.fingerprint(e, L, lo, lo + (hi - lo) // 20, bench=bench)  # warm
    sync()
    if count is None:                                     # --freeze
        fp = balanced_gpu.fingerprint(e, L, lo, hi, bench=bench)
        x = 0
        for v in fp:
            x ^= v
        return 0.0, len(fp), x, True
    rate, ok = scoring.fingerprint_benchmark(
        lambda: balanced_gpu.fingerprint(e, L, lo, hi, bench=bench),
        hi - lo, count, checksum, runs=runs, sync=sync)
    return rate, count, checksum, ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bench-only", action="store_true")
    ap.add_argument("--freeze", action="store_true")
    ap.add_argument("--only", nargs="*", default=None)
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
    shapes = [s for s in SHAPES if not args.only or s[0] in args.only]
    if args.freeze:
        for name, fam, n, k, a, b, bc, _c, _x in shapes:
            _, c, x, _ = _bench(e, fam, n, k, a, b, bc, None, None, 1)
            print(f'    ("{name}", "{fam}", {n}, {k}, {a}, {b}, {bc}, {c},\n'
                  f'     {x}),')
        return 0
    if any(c is None for *_r, c, _x in shapes):
        print("SCORE 0 (no frozen fingerprint: run --freeze on a green tree)")
        return 1
    rates = []
    for name, fam, n, k, a, b, bc, c, x in shapes:
        rate, _, _, ok = _bench(e, fam, n, k, a, b, bc, c, x, 3)
        if not ok:
            return 1
        rates.append((name, fam, n, k, a, b, bc, rate))
    for name, fam, n, k, a, b, bc, rate in rates:
        cls = "benchmark classes" if bc else "below the start"
        print(f"benchmark {name}: {rate:.4g} roots/s over offsets "
              f"[{a:.3g}, {b:.3g}) of {fam} a({n}), the {n * k}-digit line "
              f"({cls})")
        if name == "SCORE":
            scoring.emit_score(rate, unit=1e9)
        else:
            print(f"{name} {rate / 1e9:,.0f}")
    return 0


if __name__ == "__main__":
    sys.exit(shutdown.graceful(main) or 0)
