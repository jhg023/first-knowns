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
A069179, m/s on A066081), the quantity the hunt is paid in, divided by 1e6
for the SCORE.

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
    # is 4.7e24 from a(8)'s, so the shape stands there
    ("SCORE",   FA, 10, None, None, None, None, None, None, None,
     None, None, _U10, None, None, PRP_FORMS, SHAPE_LAUNCHES),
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
     None, None, _U10, None, None, PRP_FORMS, SHAPE_LAUNCHES),
    ("B11",     FB, 11, None, None, None, None, None, None, None,
     None, None, _U11, None, None, PRP_FORMS, SHAPE_LAUNCHES),
    ("SCORE2L", FA, 4, 13, 23, None, 65536, 600, 24, None,
     36, 994435974, 210, None, 224, 0, None),
    ("SCORE1L", FA, 4, 13, None, None, 65536, 600 * 7429,
     24 * 7429, None, 36, 994435974, 210, None, 224, 0, None),
    ("SCORE6",  FB, 3, 13, None, None, 4096, 3330003, 40000,
     None, 1987, 101002586847, 210, None, 224, 0, None),
]

# The heights the campaign shapes stand at: the frontier term itself at the
# openings, the model's median of the index's floor above them.
_HEIGHTS = {"S7": KNOWN[FA][6], "B9": KNOWN[FB][8]}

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
    "SCORE": (345, 34203502705331371041381684),
    "S7": (307, 58072616752114952),
    "S8": (6168, 58534840753757726916),
    "S9": (867, 70762655534301185137030),
    "S11": (58, 1951256539566823294781573820),
    "B9": (955, 368063891990068322771389),
    "B10": (360, 2874909674844683525124040),
    "B11": (72, 1158304067289433317357561680),
}
# THE SHAPES THAT NAME A PAST PLAN'S WHEEL, kept beside the live shape of the
# same index so its fingerprint survives a plan that moved (OPTIMIZATION.md
# Rule 4).  None yet: planner p1 is the first.
PAST_PLAN_SHAPES = {}
# ... and the WINDOW AND LAUNCH DECOMPOSITION each campaign shape was frozen
# at, (tchunk, nu, pb): the planned engine's at the time.  A shape with no
# entry takes the plan's and prints it; a planner or guard that later moves
# the width or the decomposition does not move a frozen shape's window (a
# plan that moves is a new shape, frozen beside the old one with the paired
# ratio in BENCHMARKS.md -- OPTIMIZATION.md Rule 4).
SHAPE_TCHUNK = {
    # the wide shapes (SCORE, S11, B10, B11) re-frozen 2026-10-27 at round
    # 1's 2^38 launch (OPTIMIZATION_LOG.md round 1): their windows doubled,
    # so their fingerprints changed with them; the narrow shapes keep 2^37
    "SCORE": (41472, 1, 256),
    "S7": (127616, 27, 160),      # one launch is the whole segment here
    "S8": (1083648, 1, 160),
    "S9": (27648, 1, 256),
    "S11": (37376, 1, 256),
    "B9": (44288, 1, 160),
    "B10": (41472, 1, 256),
    "B11": (37376, 1, 256),
}


def _campaign_row(row):
    """Resolve a campaign shape's None fields to the PLAN at its opening:
    the planned wheel, depth and window, and its height."""
    (label, fam, n, p1, p2, p3, q2, j0, blocks, residues, count, xor,
     unit, nu, pb, prp, launches) = row
    import launch as _launch
    want_unit, pp1, pp2, pp3, pq2, ppb = _launch.plan_for(fam, n)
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


def work_for(eng, j0, blocks, residues, launches=None):
    """The benchmark's work function for one shape: a callable returning the
    sorted survivors, plus the line it covers and the units it is counted in."""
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
    line = units * per_unit / eng.density()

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
    return GpuEngine(n, fam, p1=p1, p2=p2, p3=p3, q2=q2, unit=unit, nu=nu,
                     pb=pb, prp=prp, seg_cap=pb if prp else None,
                     tchunk=tchunk)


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
        if j0 is None:
            eng = engine_for(row)
            j0 = _height(label, fam, n) // eng.W
            # the decomposition the shape stands at: frozen, or the plan's
            # (printed with the fingerprint, to be frozen beside it)
            if label not in SHAPE_TCHUNK:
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

    ok_all = True
    for row in resolved_shapes():
        (label, fam, n, p1, p2, p3, q2, j0, blocks, residues,
         count, xor, unit, nu, pb, prp, launches) = row
        eng = engine_for(row)
        work, line, units, per_unit = work_for(eng, j0, blocks, residues,
                                               launches)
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
        t = dref.letter(fam)
        print(f"benchmark {label}: {rate_k:.3e} {t}/s over "
              f"[{j0 * eng.W:.4e}, +{line:.4e}) "
              f"({rate_k * eng.density():.3e} candidates/s, {fam}, "
              f"filter n={n}, wheel {wheel} W={eng.W}, sieve {q2}, "
              f"Fermat stage {prp} forms, fingerprint {count}/{xor})")
        print(f"{label} {rate_k / 1e6:,.0f}")
    return 0 if ok_all else 1


# Ctrl+C is a normal exit everywhere in this repo (CONVENTIONS.md
# "Stopping a run"): one path out, no traceback, exit 130.
if __name__ == "__main__":
    _sys.exit(_shutdown.graceful(main))
