"""score.py -- gates x fingerprinted benchmark for doubling-ladders.

Prints a SCORE only if every correctness gate is green AND every frozen
benchmark shape reproduces its work fingerprint exactly (survivor count +
xor checksum of the surviving terms).  An engine that skips work fails the
fingerprint; an engine that breaks the mathematics fails the gates.  Either
way it scores nothing.  Optimize under the score, never around it.

THE HEADLINE SITS AT THE DAY-LONG FILTER (CLAUDE.md 3b), and there is a
shape at every opening the launcher has (5g).  Each campaign shape is the
PLANNED configuration there, named explicitly (wheel, class, depth, window,
launch decomposition) rather than asked of the planner, so that a tuning
pass cannot move a benchmark's window, and each with the DEVICE FERMAT
STAGE on (prp = the launcher's PRP_FORMS, six forms = three pairs) -- the
stream the campaign classifies:

  SCORE     A069179, n = 10  the filter whose term the model puts at a
                             month (a(10) median 1.3e28): the class 0 (mod
                             570,570), the planned wheel, at the height of
                             the a(10) line's start (the a(9) median)
  S7        A069179, n = 7   the OPENING, from a(6) = 7.4e13
  S8, S9    A069179, n = 8, 9  the promotions (minutes)
  S11       A069179, n = 11  the filter after a(10) (years), class 0 (mod
                             13,123,110)
  B9        A066081, n = 9   the OPENING, from a(8) = 6.5e19, class 285,285
                             (mod 570,570)
  B10       A066081, n = 10  the day-long filter of A066081 (a(10) median
                             3.3e27, about a week)
  B11       A066081, n = 11  the filter after a(10), class 6,561,555 (mod
                             13,123,110)
  C7, C10   A341217, k = 7 and 10: the OPENING (at a(6) = 5.8e13; the
                             line itself starts at p(1) = 3) and the
                             day-long filter (a(10) median 6.3e27, 38 days
                             at 1.9e21 p(1)/s), the classes 461 (mod 462)
                             and 149,225 (mod 149,226)
  E16, E21  A049500, n = 16 and 21 (a(21) median 1.5e23, 7 days), 1 mod 6
                             at n = 16 and, on planner p3's split, the first
                             of the classes 7 and 13 (mod 30) at n = 21
                             (E21_P2 keeps p2's wheel to 61 in the class 1
                             mod 6 beside it)
  D17, D21  A124116, n = 17 and 21 (a(21) median 5.0e25, 4.5 days), 119
                             (mod 238) and 2261 (mod 4522)
  F15, F21  A354456, n = 15 and 21 (a(21) median 1.4e25, 4.6 days), 0 (mod
                             42) and 0 (mod 714)

            Denominated in LAUNCHES of one SEGMENT, the segment that holds
            the shape's height (so the Fermat stage runs at the limb counts
            the campaign does), at a PINNED launch decomposition: the
            engine sieves a segment of `pb` wheel periods at once, in
            launches of a first-level chunk (`tchunk`) x `nu` third-level
            residues x every second-level residue x the segment's periods,
            and with tchunk and nu pinned per shape (SHAPE_TCHUNK, frozen
            with the fingerprint) the first SHAPE_LAUNCHES launches are a
            FIXED set of candidates that no later planner or guard can
            move.

and three anchors that belong to no campaign (the sieve stream, no Fermat
stage):

  SCORE2L   A069179 n = 4 in the class 0 (mod 210): the TWO-level wheel
            (13],(23] over 24 of ITS periods (W = 2.2e8), and
  SCORE1L   the ONE-level wheel (primes to 13) over the IDENTICAL absolute
            window, sweeping 24 x (17*19*23 = 7429) periods.  It must return
            the IDENTICAL fingerprint: two wheels enumerating the same
            candidates by different arithmetic, so a bug in the CRT lift
            shows up here as a mismatch inside the benchmark itself.
  SCORE6    A066081, n = 3, class 105 (mod 210), one-level wheel to 13 (so
            a wheel of 11 and 13), sieve 4096 -- a filter with far more
            survivors per unit of line, so it weighs candidate throughput
            and the survivor path where the others weigh line.

The reported rate is END-TO-END line of the term per second (X/s on
A069179, m/s on A066081, p(1)/s, p/s, a(n)/s and k/s on the others), the
quantity the hunt is paid in, divided by 1e6 for the SCORE.  The SCORE
headline stays A069179's n = 10; the other bases' shapes are printed and
fingerprinted beside it.

A FIND MOVES A CAMPAIGN SHAPE'S REASON TO EXIST, NOT ITS FINGERPRINT: the
shapes name their index, and an index's form list never changes.

Frozen 2026-10-26 on engine v1 and planner p1 (OPTIMIZATION_LOG.md round 0):
every fingerprint is the first run's survivor count and xor, taken after G9
pinned the engine's stream to the CPU engine's.
"""

import pathlib as _pathlib
import sys as _sys

_sys.path.insert(0, str(_pathlib.Path(__file__).resolve().parents[1]))
from huntlib import ceiling, certificate                        # noqa: E402
from huntlib import scoring                                     # noqa: E402
from huntlib import shutdown as _shutdown                       # noqa: E402
import doubling_gpu as dgpu                                     # noqa: E402
import doubling_model as dmodel                                 # noqa: E402
import doubling_reference as dref                               # noqa: E402
import doubling_search as dsearch                               # noqa: E402
from doubling_gpu import GpuEngine                              # noqa: E402

KNOWN = dref.KNOWN
FA, FB = "A069179", "A066081"
FC, FE, FD, FF = "A341217", "A049500", "A124116", "A354456"

# label, family, n, p1, p2, p3, q2, j0, blocks, residues, expected count,
# xor, unit, nu, pb, prp, launches
#
# `pb`, `nu` and (SHAPE_TCHUNK) `tchunk` are PINNED per shape, deliberately
# (pb on a campaign shape is the width the planner derives at that opening,
# tchunk and nu the launch decomposition it derives there, recorded when the
# shape is frozen): leaving any of them free would let a launch-size sweep or
# a guard move the benchmark's own window.  `blocks` sweeps whole wheel
# periods from period j0.  `launches` is the first `launches` launches of the
# segment that starts at period j0 at the pinned decomposition -- the
# campaign shapes' denomination.  An expected count of None is a shape not
# yet frozen: score.py prints what it got and scores 0.
_U7 = 2 * 3 * 5 * 7 * 11 * 13
_U10 = _U7 * 19
_U11 = _U10 * 23
# The launches a campaign shape takes per run: 16 launches is a second or
# two at every campaign filter, and the whole battery has to fit CLAUDE.md
# rule 0's five minutes.  The first launch of a sweep is unpipelined (the
# engine enqueues one launch ahead), so a shape's rate reads a few percent
# under a steady-state A/B's; the paired ratio is the record (OPTIMIZATION.md
# Rule 4).
SHAPE_LAUNCHES = 16
PRP_FORMS = 6
SHAPES = [
    # the day-long filter: the a(10) line opens at a(9), whose model median
    # is 4.7e24 from a(8)'s, so the shape stands there.  Under planner p2
    # (2026-10-27) the campaign's unit at n = 10 is 13,123,110 (23 keeps
    # three classes there and joined the unit; the wheel took 67), and the
    # shape is the first launches of the FIRST class's window: one class's
    # kernel is every class's, and the line a launch covers is divided by
    # the three classes the campaign sweeps (work_for)
    ("SCORE",   FA, 10, None, None, None, None, None, None, None,
     None, None, _U11, None, None, PRP_FORMS, SHAPE_LAUNCHES),
    # THE PAST PLAN'S SHAPES at n = 10 (PAST_PLAN_SHAPES): planner p1's
    # wheel to 61 in the forced class, frozen 2026-10-27 (round 1), kept
    # beside the live shapes so their fingerprints survive the plan that
    # moved (OPTIMIZATION.md Rule 4)
    ("SCORE_P1", FA, 10, (17, 23, 29, 31, 37, 41), (43, 47, 53), (59, 61),
     8192, None, None, None, 345, 34203502705331371041381684, _U10, 1, 256,
     PRP_FORMS, SHAPE_LAUNCHES),
    ("B10_P1", FB, 10, (17, 23, 29, 31, 37, 41), (43, 47, 53), (59, 61),
     8192, None, None, None, 360, 2874909674844683525124040, _U10, 1, 256,
     PRP_FORMS, SHAPE_LAUNCHES),
    ("S7",      FA, 7, None, None, None, None, None, None, None,
     None, None, _U7, None, None, PRP_FORMS, SHAPE_LAUNCHES),
    ("S8",      FA, 8, None, None, None, None, None, None, None,
     None, None, _U7, None, None, PRP_FORMS, SHAPE_LAUNCHES),
    ("S9",      FA, 9, None, None, None, None, None, None, None,
     None, None, _U10, None, None, PRP_FORMS, SHAPE_LAUNCHES),
    ("S11",     FA, 11, None, None, None, None, None, None, None,
     None, None, _U11, None, None, PRP_FORMS, SHAPE_LAUNCHES),
    ("B9",      FB, 9, None, None, None, None, None, None, None,
     None, None, _U10, None, None, PRP_FORMS, SHAPE_LAUNCHES),
    ("B10",     FB, 10, None, None, None, None, None, None, None,
     None, None, _U11, None, None, PRP_FORMS, SHAPE_LAUNCHES),
    ("B11",     FB, 11, None, None, None, None, None, None, None,
     None, None, _U11, None, None, PRP_FORMS, SHAPE_LAUNCHES),
    # THE OTHER BASES (2026-11-27): each family's OPENING, at its frontier
    # term, and its DAY-LONG filter (CLAUDE.md 3b; launch.DAY_LONG), at the
    # model's median of the index's floor -- A341217 k = 7 and k = 10 (the
    # classes 461 mod 462 and 149,225 mod 149,226), A049500 n = 16 and 21
    # (1 mod 6), A124116 n = 17 and 21 (119 mod 238, 2261 mod 4522), A354456
    # n = 15 and 21 (0 mod 42, 0 mod 714)
    ("C7",      FC, 7, None, None, None, None, None, None, None,
     None, None, 462, None, None, PRP_FORMS, SHAPE_LAUNCHES),
    ("C10",     FC, 10, None, None, None, None, None, None, None,
     None, None, 149226, None, None, PRP_FORMS, SHAPE_LAUNCHES),
    ("E16",     FE, 16, None, None, None, None, None, None, None,
     None, None, 6, None, None, PRP_FORMS, SHAPE_LAUNCHES),
    # A049500's day-long filter on planner p3's split (2026-11-27, round 9):
    # 5 in the unit (30), the classes 7 and 13, the wheel with 67 -- the
    # first class's launches, the line divided by the two classes
    ("E21",     FE, 21, None, None, None, None, None, None, None,
     None, None, 30, None, None, PRP_FORMS, SHAPE_LAUNCHES),
    # ... and planner p2's wheel to 61 in the class 1 (mod 6) there, frozen
    # 2026-11-27 (round 8), kept beside it (PAST_PLAN_SHAPES)
    ("E21_P2",  FE, 21, (5, 7, 11, 19, 23, 37, 61), (13, 17, 29, 47), (53, 59),
     8192, None, None, None, 164, 9298353779841582636738, 6, 1, 256,
     PRP_FORMS, SHAPE_LAUNCHES),
    ("D17",     FD, 17, None, None, None, None, None, None, None,
     None, None, 238, None, None, PRP_FORMS, SHAPE_LAUNCHES),
    ("D21",     FD, 21, None, None, None, None, None, None, None,
     None, None, 4522, None, None, PRP_FORMS, SHAPE_LAUNCHES),
    ("F15",     FF, 15, None, None, None, None, None, None, None,
     None, None, 42, None, None, PRP_FORMS, SHAPE_LAUNCHES),
    ("F21",     FF, 21, None, None, None, None, None, None, None,
     None, None, 714, None, None, PRP_FORMS, SHAPE_LAUNCHES),
    ("SCORE2L", FA, 4, 13, 23, None, 65536, 600, 24, None,
     36, 994435974, 210, None, 224, 0, None),
    ("SCORE1L", FA, 4, 13, None, None, 65536, 600 * 7429,
     24 * 7429, None, 36, 994435974, 210, None, 224, 0, None),
    ("SCORE6",  FB, 3, 13, None, None, 4096, 3330003, 40000,
     None, 1987, 101002586847, 210, None, 224, 0, None),
]

# The heights the campaign shapes stand at: the frontier term itself at the
# openings, the model's median of the index's floor above them.
_HEIGHTS = {"S7": KNOWN[FA][6], "B9": KNOWN[FB][8], "C7": KNOWN[FC][6],
            "E16": KNOWN[FE][15], "D17": KNOWN[FD][16], "F15": KNOWN[FF][14]}

# THE FROZEN FINGERPRINTS of the campaign shapes: (count, xor), frozen
# 2026-10-26 on engine v1 / planner p1 (OPTIMIZATION_LOG.md round 0) after
# G9 pinned the stream to the CPU engine's and every shape returned the
# identical stream on a repeat.  A shape without an entry prints its
# fingerprint and scores 0.  The anchors' fingerprints live in SHAPES.
FROZEN = {
    # SCORE, S11, B10 and B11 re-frozen 2026-10-27 (round 1): the wide
    # launch doubled (CAND_PER_LAUNCH_WIDE 2^38), so sixteen launches cover
    # twice the window they did -- the stream itself is unchanged (G9, and
    # every round-1 A/B read it identical).  Round 0's were 181 /
    # 27747170701173724912051184, 26 / 136888665541513469590760560, 188 /
    # 22237799403139773564558604 and 38 / 7862662423752103129176622482.
    # SCORE and B10 moved to planner p2's three-class wheel on 2026-10-27
    # (round 3) and were frozen anew there -- the first 16 launches of the
    # first class at period 0 (the 7.86e24 period's first window holds the
    # a(9) median the line opens at), identical on a repeat; round 1's
    # SCORE / B10 live on as SCORE_P1 / B10_P1 (their rows carry the
    # fingerprints, reproduced the same day).
    "SCORE": (344, 537424016206200304031536082),
    "B10": (390, 841066706610815229427651516),
    "S7": (307, 58072616752114952),
    "S8": (6168, 58534840753757726916),
    "S9": (867, 70762655534301185137030),
    "S11": (58, 1951256539566823294781573820),
    "B9": (955, 368063891990068322771389),
    "B11": (72, 1158304067289433317357561680),
    # the other bases' openings and day-long filters, frozen 2026-11-27 on
    # engine v1 / planner p2 (OPTIMIZATION_LOG.md round 8) after G9 pinned
    # each family's stream to the CPU engine's; identical on a repeat
    "C7": (269, 4117191171619767),
    "C10": (393, 28916971154426383867442693),
    "E16": (1446, 1632584558380272),
    # E21 on planner p3's split, frozen 2026-11-27 (round 9) after G9 and
    # G24 pinned both classes' streams, identical on a repeat; p2's lives on
    # as E21_P2 (its row carries round 8's fingerprint, reproduced that day)
    "E21": (198, 11728899997094236527970),
    "D17": (5105, 3186052603224361305),
    "D21": (496, 1945249033851934011089330),
    "F15": (60, 45597939831588),
    "F21": (281, 159641413885078991076702),
}
# THE SHAPES THAT NAME A PAST PLAN'S WHEEL, kept beside the live shape of the
# same index so its fingerprint survives a plan that moved (OPTIMIZATION.md
# Rule 4): planner p1's n = 10 shapes, beside p2's (2026-10-27); planner
# p2's A049500 n = 21, beside p3's split (2026-11-27).
PAST_PLAN_SHAPES = {"SCORE_P1": "SCORE", "B10_P1": "B10", "E21_P2": "E21"}
# The classes the campaign sweeps at each campaign shape's filter (filled by
# _campaign_row from the plan): one, or a split plan's several -- a shape
# then runs the FIRST class and its line is divided by their number.
SHAPE_CLASSES = {}
# ... and the WINDOW AND LAUNCH DECOMPOSITION each campaign shape was frozen
# at, (tchunk, nu, pb): the planned engine's at the time.  A shape with no
# entry takes the plan's and prints it; a planner or guard that later moves
# the width or the decomposition does not move a frozen shape's window (a
# plan that moves is a new shape, frozen beside the old one with the paired
# ratio in BENCHMARKS.md -- OPTIMIZATION.md Rule 4).
SHAPE_TCHUNK = {
    # the wide shapes (SCORE, S11, B10, B11) re-frozen 2026-10-27 at round
    # 1's 2^38 launch (OPTIMIZATION_LOG.md round 1): their windows doubled,
    # so their fingerprints changed with them; the narrow shapes keep 2^37.
    # SCORE and B10 on planner p2's three-class wheel (round 3): 223,872
    # first-level residues a launch of the 4,347,189, a 224-period window
    "SCORE": (223872, 1, 224),
    "SCORE_P1": (41472, 1, 256),
    "S7": (127616, 27, 160),      # one launch is the whole segment here
    "S8": (1083648, 1, 160),
    "S9": (27648, 1, 256),
    "S11": (37376, 1, 256),
    "B9": (44288, 1, 160),
    "B10": (223872, 1, 224),
    "B10_P1": (41472, 1, 256),
    "B11": (37376, 1, 256),
    # the other bases (2026-11-27): the plan's decomposition at each
    "C7": (1257600, 1, 256),
    "C10": (30848, 1, 256),
    "E16": (213888, 14, 160),
    # E21 on p3's split: 366,464 of the 6,237,000 first-level residues a
    # launch, a 224-period window; p2's decomposition as E21_P2
    "E21": (366464, 1, 224),
    "E21_P2": (42496, 1, 256),
    "D17": (1101184, 1, 160),
    "D21": (19968, 1, 256),
    "F15": (518400, 1, 256),
    "F21": (305792, 1, 256),
}


def _campaign_row(row):
    """Resolve a campaign shape's None fields to the PLAN at its opening:
    the planned wheel, depth and window, and its height."""
    (label, fam, n, p1, p2, p3, q2, j0, blocks, residues, count, xor,
     unit, nu, pb, prp, launches) = row
    import launch as _launch
    want_unit, classes, pp1, pp2, pp3, pq2, ppb = _launch.plan_for(fam, n)
    SHAPE_CLASSES[label] = tuple(classes)
    if unit != want_unit:
        raise ValueError(f"{label}: the shape names unit {unit} and the plan "
                         f"{want_unit} at {fam} n = {n}")
    p1, p2, p3 = pp1, pp2, pp3
    q2 = pq2 if q2 is None else q2
    if label in SHAPE_TCHUNK:
        _t, fnu, fpb = SHAPE_TCHUNK[label]
        nu = fnu if nu is None else nu
        pb = fpb if pb is None else pb
    pb = ppb if pb is None else pb
    if count is None and label in FROZEN:
        count, xor = FROZEN[label]
    return (label, fam, n, p1, p2, p3, q2, j0, blocks, residues, count, xor,
            unit, nu, pb, prp, launches)


def _height(label, fam, n):
    """Where a campaign shape's segment starts, in the term."""
    if label in _HEIGHTS and _HEIGHTS[label] is not None:
        return int(_HEIGHTS[label])
    return int(dmodel.plan_floor(fam, n))


def launch_candidates(eng, li):
    """The candidates of launch `li` (1-based) of a segment, in the
    engine's own order (GpuEngine._sweep: third-level chunks outer,
    first-level chunks inner), the partial last chunks counted as what
    they hold."""
    ui, ti = divmod(li - 1, eng.n_tchunks)
    u0, t_lo = ui * eng.nu, ti * eng.tchunk
    nu_l = min(eng.nu, eng.R3 - u0)
    nt = min(eng.tchunk, eng.R1 - t_lo)
    return nt * eng.R2 * nu_l * eng.pv


def work_for(eng, j0, blocks, residues, launches=None, nclasses=1):
    """The benchmark's work function for one shape: a callable returning the
    sorted survivors, plus the line it covers and the units it is counted in.
    `nclasses` is how many classes the campaign sweeps at the shape's filter:
    a split plan's shape runs ONE of them, and a unit of line needs all."""
    if residues is None and launches is None:
        line = blocks * eng.W

        def work():
            return eng.survivors_j(j0, j0 + blocks)
        return work, line, blocks, eng.R
    if launches is not None:
        # a segment of fewer launches than the shape asks for (the opening
        # filters' short wheels fit a whole segment in one launch) is taken
        # whole: the pinned decomposition makes the count deterministic
        # the EXACT candidates of those launches, not launches x
        # cand_per_launch: the last first-level chunk of every third-level
        # residue is partial, and a full launch's worth charged to it
        # overstates a shape's rate (the trap decimal-ladders found)
        nl, per_unit = min(int(launches), int(eng.launches_per_segment)), 1
        units = sum(launch_candidates(eng, li) for li in range(1, nl + 1))
    else:
        if residues > eng.R3 or residues % eng.nu:
            raise ValueError(f"{residues} third-level residues: a segment "
                             f"holds {eng.R3} and a launch {eng.nu}, so the "
                             f"count must be a multiple of {eng.nu} up to "
                             f"{eng.R3}")
        per_unit = eng.R1 * eng.R2 * eng.seg_periods
        nl = (residues // eng.nu) * eng.n_tchunks    # launches to take
        units = residues
    line = units * per_unit / (eng.density() * max(int(nclasses), 1))

    def work():
        out = []
        k_min = dsearch.k_floor(eng.q2, eng.n, eng.fam) + 1
        it = eng.sweep(j0, j0 + eng.seg_periods,
                       k_min=k_min if j0 * eng.W <= k_min else None)
        for i, (_, _, sv) in enumerate(it):
            out.extend(sv)
            if i + 1 >= nl:
                break
        it.close()
        return sorted(out)
    return work, line, units, per_unit


def engine_for(row):
    """The engine a shape names, exactly as it names it -- the launch
    decomposition it was frozen at included (SHAPE_TCHUNK)."""
    (label, fam, n, p1, p2, p3, q2, _j0, _b, _r, _c, _x, unit, nu, pb,
     prp, _launches) = row
    tchunk = SHAPE_TCHUNK[label][0] if label in SHAPE_TCHUNK else None
    # a split plan's shape: its FIRST class, as an explicit class (the
    # forced-class shapes go through the strict guard, r0 None)
    cls = SHAPE_CLASSES.get(label)
    r0 = cls[0] if cls and len(cls) > 1 else None
    return GpuEngine(n, fam, p1=p1, p2=p2, p3=p3, q2=q2, unit=unit, nu=nu,
                     pb=pb, prp=prp, seg_cap=pb if prp else None,
                     tchunk=tchunk, r0=r0)


def resolved_shapes():
    """Every shape with its plan, height and launch decomposition resolved:
    a campaign shape sweeps the first launches of the segment at its
    height."""
    out = []
    for row in SHAPES:
        row = _campaign_row(row) if row[3] is None else row
        (label, fam, n, p1, p2, p3, q2, j0, blocks, residues, count, xor,
         unit, nu, pb, prp, launches) = row
        if count is None and label in FROZEN:
            count, xor = FROZEN[label]       # an explicit shape's fingerprint
        if j0 is None and label in SHAPE_TCHUNK:
            # a frozen shape's period is the plan's unit times its wheel, and
            # its nu is frozen: no engine is built to read them (the gates
            # resolve every shape, and sixteen engine builds were 35 s of the
            # battery; 2026-11-27)
            W = int(unit)
            for q in dgpu._wheel_primes(p1, p2, p3):
                W *= int(q)
            j0 = _height(label, fam, n) // W
            nu = SHAPE_TCHUNK[label][1]
        elif j0 is None:
            eng = engine_for(row)
            j0 = _height(label, fam, n) // eng.W
            # the decomposition the shape stands at: the plan's, printed with
            # the fingerprint, to be frozen beside it
            print(f"  ({label}: decomposition NOT FROZEN -- the plan's is "
                  f"tchunk={eng.tchunk}, nu={eng.nu}, pb={eng.pb}; freeze "
                  f"it in SHAPE_TCHUNK)")
            nu = eng.nu
            del eng
        out.append((label, fam, n, p1, p2, p3, q2, j0, blocks, residues,
                    count, xor, unit, nu, pb, prp, launches))
    return out


def main():
    gates = (dref.GATES + dsearch.GATES + dgpu.GATES + dmodel.GATES
             + certificate.GATES + ceiling.GATES)
    if not scoring.run_gates(gates):
        print("SCORE 0 (gates are not green)")
        return 1

    try:
        import cupy as cp
        sync = cp.cuda.Stream.null.synchronize
    except Exception:
        print("SCORE 0 (no GPU)")
        return 1
    # THE GATES' HEAP IS NOT THE BENCHMARK'S (difference-ladders, 2026-11-23):
    # the battery leaves kill-set caches, survivor lists and host tables
    # behind, and the cyclic collector walking them between launches read
    # shapes 1.1-5x slow there.  Freeze what is left and hand the device
    # pools back, so a shape is timed as it would be in a fresh process
    # (added 2026-11-27, when the other bases' gates grew the heap)
    import gc
    gc.collect()
    gc.freeze()
    cp.get_default_memory_pool().free_all_blocks()
    cp.get_default_pinned_memory_pool().free_all_blocks()

    ok_all = True
    for row in resolved_shapes():
        (label, fam, n, p1, p2, p3, q2, j0, blocks, residues,
         count, xor, unit, nu, pb, prp, launches) = row
        eng = engine_for(row)
        ncls = len(SHAPE_CLASSES.get(label, (0,)))
        work, line, units, per_unit = work_for(eng, j0, blocks, residues,
                                               launches, nclasses=ncls)
        got = work()                                    # warm on the window
        g = 0
        for v in got:
            g ^= int(v)
        if count is None:
            print(f"  ({label}: NOT FROZEN -- first run gives count={len(got)} "
                  f"xor={g}; freeze it in FROZEN and log it)")
            ok_all = False
            continue
        runs = 3 if units * per_unit > 10 ** 10 else 5
        rate_units, ok = scoring.fingerprint_benchmark(
            work, units, count, xor, runs=runs, sync=sync)
        if not ok:
            print(f"  ({label}: got count={len(got)} xor={g})")
            ok_all = False
            continue
        rate_k = rate_units * line / units
        if not isinstance(p1, int):
            wheel = "{" + ",".join(str(q) for q in
                                   dgpu._wheel_primes(p1, p2, p3)) + "}"
        else:
            wheel = (f"<={p1}" if not p2 else
                     f"({p1}],({p2}],({p3}]" if p3 else f"({p1}],({p2}]")
        if unit > 1:
            wheel += f" in the class {eng.r0} (mod {unit})"
            if ncls > 1:
                wheel += (f", the first of the {ncls} classes the campaign "
                          f"sweeps (the line is theirs together)")
        t = dref.letter(fam)
        print(f"benchmark {label}: {rate_k:.3e} {t}/s over "
              f"[{j0 * eng.W:.4e}, +{line:.4e}) "
              f"({rate_k * eng.density() * ncls:.3e} candidates/s, {fam}, "
              f"filter n={n}, wheel {wheel} W={eng.W}, sieve {q2}, "
              f"Fermat stage {prp} forms, fingerprint {count}/{xor})")
        print(f"{label} {rate_k / 1e6:,.0f}")
    return 0 if ok_all else 1


# Ctrl+C is a normal exit everywhere in this repo (CONVENTIONS.md
# "Stopping a run"): one path out, no traceback, exit 130.
if __name__ == "__main__":
    _sys.exit(_shutdown.graceful(main))
