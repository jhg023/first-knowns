"""The campaign for the doubling ladders -- A069179: least X with 2^k*X-1 and 2^k*X+1 prime for k = 0..n-1; A066081: smallest m with m+2^j and m-2^j prime for 0 < j <= n; A341217: the first twin chain of exactly k pairs with p(j+1) = 5*p(j)+4; A049500: smallest prime p with p + 4^k prime for k = 1..n; A124116: smallest a(n) with a(n)+10^k prime for 1 <= k <= n; A354456: least k with k - 5^i prime for i = 1..n.

    python launch.py                       the hunt: A069179, indefinite, resumable
    python launch.py --family A066081      another ladder (any of the six)
    python launch.py --status              where the cursor is; reads, never writes
    python launch.py --selftest            the full gate battery; must end ALL GREEN

SIX FAMILIES, ONE SHAPE OF LINE, ONE ENGINE, ONE CAMPAIGN AT A TIME.
`--family` names the entry (doubling_reference.FAMILIES).  All are LADDERS:
every condition of index n is one of index n + 1.  On the five AT-LEAST
entries a(n+1) >= a(n) and the sweep for a(n) starts AT a(n - 1)
inclusive; on the EXACT one (A341217: a(k)'s chain has k pairs and not
k + 1) the line of every index starts at the definition's floor, and a run
settles the one index it reaches exactly, if that is open (ref.settles).
Either way a find PROMOTES the filter and CARRIES the line -- the
classification reads runs to the filter plus RUN_AHEAD indices, so
everything the old filter swept past a find was already classified against
the next filter's conditions; the new filter resumes at the old segment's
end, re-denominated by floor into its own period with the clip at the old
boundary (_promotion_drill).  One checkpoint and one ledger per family.
Every A069179 find at index n also settles A068635(n) = X - 1
(`also_settles`; the entry's own %Y line).

A RUN is counted in FORMS, in run order (X - 1, X + 1, 2X - 1, 2X + 1, ...;
m - 2, m + 2, m - 4, m + 4, ...; p(1), p(1)+2, p(2), p(2)+2, ...; p, p + 4,
p + 16, ...; a(n) + 10, a(n) + 100, ...; k - 5, k - 25, ...), and the OEIS
index a run reaches is ref.index_of: its complete PAIRS on the pair
families, the run less one on A049500, the run on A124116 and A354456.  A
run that settles an open index is a DISCOVERY (every index up to its own,
on an at-least ladder); a run whose index is the frontier's (one short of
the open term) is NEAR; an index of census_floor(F) or more is counted;
less is nothing.

EVERY FORM IS KNOWN AT EVERY INDEX, so the campaign can be planned, priced
and benchmarked at every filter it will run, in advance (CLAUDE.md 5g):
`plan_for` is the one place a configuration is derived, score.py has a
shape at every family's opening and day-long filter, and G18 compiles every
opening.  The openings (5g's test plan): A069179 n = 7 fresh and resumed
and the filters it promotes itself into, n = 8, 9, 10 and 11; A066081 n =
9, 10 and 11; A341217 k = 7 to 11; A049500 n = 16 to 22, A124116 n = 17 to
22 and A354456 n = 15 to 22 (doubling_gpu.LAST_OPENING).

THE DEVICE FERMAT STAGE (doubling_gpu; power-ladders' own, kept).  The
device Fermat-tests every sieve survivor's leading prp_forms(F) forms (six
on every family: three pairs, p and five shifts, six shifts) and only the
values that pass reach the host.  A failed Fermat test
is a proof of compositeness, so nothing with a run at the census floor or
above is dropped; the host re-reads every run.

THE EXCEPTION ZONE IS COVERED AT EVERY FILTER START.  A kill by a sieve
prime needs the value to exceed it, so the device starts above the engine
floor (X = q2 + 1; m = q2 + 2^n: the smallest value is X - 1 or m - 2^n,
and likewise p(1), p, a(n) + 10 and k - 5^n); the integers between the
sweep's floor and the engine's are classified one at a time on the host
(doubling_search.prefix_hits).  The at-least frontiers are far above it;
A341217's line starts at its floor, so its first filter covers the zone.

INDEFINITE BY DEFAULT (CONVENTIONS.md).  With no arguments this runs until
the engine ceiling, huntlib's K_CEIL = 1e40 on the term, both families.
The proof crossing -- where classification stops being a proof -- is where
the largest value of the filter passes 3.317e24 (X = 6.5e21 at n = 10 of
A069179, m = 3.3e24 on A066081): the A069179 campaign passes it inside the
a(10) filter and it is a [MILESTONE], never a stop.  A discovery's values
are proved by certificate: on A069179 every value 2^k*X +- 1 has its value
-+ 1 equal to 2^k*X, completely factored by one factorization of X (BLS75
Theorem 1 on the plus forms, Theorem 15 -- a Lucas sequence per prime -- on
the minus forms: certify_run), and on A341217 every value p(j) or p(j)+2
has its value plus or less one equal to 5^(j-1)*(p(1)+1), factored by one
factorization of p(1) + 1; on A066081, A049500, A124116 and A354456 the
values are structureless and huntlib's bounded search on the value less
and plus one proves them (28 digits at the day-long filter; _certificate_drill
measures the route at the ceiling and the evidence says UNPROVED where it
falls short).

TWO CURSORS, BECAUSE COVERAGE IS COARSER THAN WORK (CONVENTIONS.md).  The
candidates of a segment come out in wheel order, so nothing in a segment is
known to be the LEAST until it closes: 'swept to' is the term below which
every value has been tested; (period, launch) is the work cursor inside it.
A PROVED find caps its window there (cap_eligible): the rest of the window
needs only the periods below it, and runs on an engine compiled that narrow.

THE HOST POOL IS SIZED FROM A MEASUREMENT AT THE CAMPAIGN'S OWN FILTER, at
start and at every promotion (CLAUDE.md 5f, 5g); back-pressure bounds the
device's lead over the host and the waited fraction is in every [STATUS].

Ctrl+C is a normal exit: a checkpoint at the last segment boundary, one
[STAGE] line, exit code 130, no traceback (huntlib.shutdown).
"""

import argparse
import collections
import concurrent.futures as _cf
import functools
import math
import os
import pathlib
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from huntlib import ceiling, certificate, checkpoint, drills, evidence  # noqa: E402
from huntlib import pool as _pool                               # noqa: E402
from huntlib import shutdown                                    # noqa: E402
from huntlib.gpu import device_report                           # noqa: E402
from huntlib.hlog import Heartbeat, banner, census_str, log, fmt_odds, odds_in  # noqa: E402
from huntlib.primes import (MR_VALID_BELOW, factor_witness,     # noqa: E402
                            mr_is_prime, sprp_base2)
from huntlib.rungs import Ladder, LiveLadder, eta_str           # noqa: E402
from sympy import isprime                                       # noqa: E402

import doubling_gpu as gpu                                      # noqa: E402
import doubling_model as model                                  # noqa: E402
import doubling_reference as ref                                # noqa: E402
import doubling_search as cpu                                   # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
EVID = str(HERE / "evidence")
FA, FB = "A069179", "A066081"


def TERM(fam):
    """The letter the OEIS name gives the term: X on A069179, m on A066081
    (rule 5i); every surface a person reads carries the integer under it."""
    return ref.letter(fam)


PLAN_VERSION = "p3"               # bump when plan_for's answer changes
#   p1 (2026-10-26): cyclotomic-ladders' planner p2 taken whole -- the wheel
#   and the window chosen together by expected clock to a confirmed find
#   (doubling_gpu.plan) over every greedy wheel subset the kernel admits --
#   with the sieve depth a DEVICE decision (doubling_gpu.PRP_Q2: the Fermat
#   stage makes the host's load independent of it) and the floor it prices
#   from the index's own (a(n-1), or the model's median of it).  The
#   constants are re-measured on this project's day-long filters in
#   OPTIMIZATION_LOG.md's rounds; a plan that moves becomes p2 and the p1
#   cursor is ACCEPTED where the wheel did not move and ADOPTED where it did.
#   p2 (2026-10-27): the SPLIT plan at n = 10 of both families
#   (doubling_gpu.SPLIT_PLANS, the Codex review's DBL-002, OPTIMIZATION_LOG.md
#   rounds 2 and 3): 23, which keeps three classes there, leaves the wheel
#   for the unit (13,123,110) and the campaign sweeps its three classes one
#   after another (doubling_gpu.ClassEngine) on the wheel with 67 --
#   1.29x on the line at 224 periods, a 59x longer coverage unit.  Every
#   other filter is planned as under p1.  No p1 campaign ever ran, so no
#   cursor is adopted in practice; the adopt drill exercises the path.
#   p3 (2026-11-27): the SPLIT plan at A049500 n = 21 (OPTIMIZATION_LOG.md
#   round 9): 5, which keeps two classes there, leaves the wheel for the
#   unit (30) and 67 takes its room -- 1.335x on the line at 224 periods,
#   net +87.6 h on the mean search to a(21).  Nothing else moved: the p2
#   cursors of A069179 and A066081 (both live) and of the other three
#   entries are ACCEPTED, A049500's are ADOPTED (PLAN_MOVES, plan_moved).
#   (The window depth at A354456 n = 21 moved in the same round -- one prime
#   deeper, doubling_gpu.BIT_SURV_BY_FILTER -- which changes no wheel, no
#   period, no launch and no survivor, so it is not a plan move.)
PREVIOUS_PLANS = ("p1", "p2")
# WHAT EACH PLAN VERSION MOVED, filter by filter: a cursor written under plan
# p is the live line wherever no filter of its family moved after p
# (ACCEPTED), and counts periods of another W where one did (ADOPTED).
# Every filter of SPLIT_PLANS and MEASURED_WHEELS is listed under the version
# that moved it (the adopt drill checks the two agree).
PLAN_MOVES = {"p2": ((FA, 10), (FB, 10)), "p3": (("A049500", 21),)}


@functools.lru_cache(maxsize=None)
def plan_for(fam, n):
    """(unit, classes, p1, p2, p3, q2, pb) for filter n of family F -- the
    configuration the campaign runs there: the unit, EVERY class of it the
    campaign sweeps (one, the forced class, except where a split plan puts
    a prime that keeps several classes into the unit), the wheel, the depth
    and the window.  Pure and cached: a function of (family, n) alone, so a
    resumed campaign derives the identical plan and the launcher still
    asserts W and the segment on load (OPTIMIZATION.md 2.9).  Cached because
    `x_start` and `state` call it every launch (2.14's trap)."""
    fam = ref.family(fam)
    unit, classes, p1, p2, p3, q2, pb = gpu.campaign_plan(n, fam)
    return unit, tuple(classes), p1, p2, p3, q2, pb


def _class_str(eng):
    """The class or classes an engine sweeps, for a line a person reads:
    '0 (mod 570,570)', or 'the 3 classes 0, 5,705,700, 7,417,410 (mod
    13,123,110)'."""
    rs = ", ".join(f"{int(r):,}" for r in eng.classes)
    if len(eng.classes) == 1:
        return f"{rs} (mod {int(eng.unit):,})"
    return f"the {len(eng.classes)} classes {rs} (mod {int(eng.unit):,})"


# THE WINDOW CAP (the Codex review's DBL-010, OPTIMIZATION_LOG.md round 5).
# A find is the least only when its window closes in every class, so the
# campaign used to sweep on for the rest of the window -- 22 h of expected
# over-sweep at A066081 n = 10.  Once EVERY value a(n) asks of a witness is
# PROVED (a probable prime caps nothing), no center above it can be a(n), so
# the window's unfinished launches need only the periods up to the one
# holding it: the window is CAPPED there, and the rest of it runs on an
# engine COMPILED that narrow (the smallest multiple of 32 periods that
# covers the cap: 0.31-0.88 of a full window's cost, against 0.71-0.95
# masked on the running engine).  Classes already closed covered every
# period; the active class resumes at its first unfinished third-level
# residue (its partial residue is swept again: up to n_tchunks - 1 launches,
# their census counted twice); later classes run whole.  A smaller witness
# found after the cap tightens it, masked.  The coverage claim at the
# window's close is the cap, and a value seen above it is NOT settled there:
# the line above the cap was swept only in part, and the next filter
# re-sweeps it from the cap.
CAP_WIDTH_STEP = 32


def _free_device_pool():
    """Return a released engine's device memory to the driver."""
    try:
        import cupy as _cp
        _cp.get_default_memory_pool().free_all_blocks()
    except Exception:
        pass


def cap_eligible(eng):
    """Whether the window of `eng` can be capped: the wide record with one
    third-level residue a launch and one window a segment, which is what
    makes a launch cursor a (class, residue, chunk) position the narrow
    engine can resume (every campaign filter at n = 10)."""
    return bool(getattr(eng, "wide", False) and int(getattr(eng, "nu", 0)) == 1
                and int(eng.seg_periods) == int(eng.pv))


def narrow_engine(eng, periods):
    """`eng` (a GpuEngine or a ClassEngine) recompiled for a window of
    `periods` periods: the same family, filter, unit, classes, wheel, sieve
    depth, Fermat stage and record, one third-level residue a launch, the
    launch decomposition its own -- so its survivors over any rows and any
    periods below the width are exactly what `eng` would report there."""
    kw = dict(p1=eng.p1, p2=eng.p2, p3=eng.p3, q2=int(eng.q2),
              unit=int(eng.unit), pb=int(periods), seg_cap=int(periods),
              prp=int(eng.prp), nu=1, wide=bool(eng.wide))
    if len(eng.classes) > 1:
        return gpu.ClassEngine(eng.n, eng.fam, eng.classes, **kw)
    return gpu.GpuEngine(eng.n, eng.fam, r0=getattr(eng, "_r0", None), **kw)


def cap_cursor(full, narrow, u):
    """The narrow engine's launch cursor that resumes the unfinished work of
    a window `full` has swept to launch cursor `u`: the classes before the
    active one closed the window (every period), the active class restarts
    at the first third-level residue it has not finished, the later classes
    at their start.  Both engines take one third-level residue a launch, so
    a residue is n_tchunks consecutive launches of either."""
    if not (cap_eligible(full) and cap_eligible(narrow)):
        raise ValueError("cap_cursor needs one third-level residue a launch "
                         "and one window a segment on both engines")
    lf = int(getattr(full, "per_class", full.launches_per_segment))
    ln = int(getattr(narrow, "per_class", narrow.launches_per_segment))
    c, uc = divmod(int(u), lf)
    rows = uc // -(-int(full.R1) // int(full.tchunk))
    out = c * ln + rows * -(-int(narrow.R1) // int(narrow.tchunk))
    if not 0 <= out < len(narrow.classes) * ln:
        raise ValueError(f"cap cursor {out} outside the narrow window's "
                         f"{len(narrow.classes) * ln} launches (u = {u})")
    return out


def x_floor(fam, n, frontier_x):
    """Where the sweep for a(n) starts: the frontier term ITSELF (the ladder
    nests, and the frontier term is a(n) too when its run reaches index n),
    never below the definition's own floor -- and on an exact family the
    definition's floor itself (a(k) may lie below a(k - 1))."""
    fam = ref.family(fam)
    if ref.exact(fam):
        return ref.x_min(fam, n)
    return max(int(frontier_x), ref.x_min(fam, n))


def open_n(fam):
    """The filter a FRESH campaign of this family opens at: the frontier + 1
    (7 on A069179, 9 on A066081)."""
    fam = ref.family(fam)
    return max(ref.KNOWN[fam]) + 1


# HOW OFTEN THE CHECKPOINT MOVES, in kernel launches, inside a segment.
CKPT_LAUNCHES = 32
# Runs shorter than this INDEX are not even counted -- and the device Fermat
# stage tests exactly the forms of that index (prp_forms), so nothing at the
# floor or above is ever dropped before the host reads it.  Three pairs on
# the pair families; on the others the index whose forms are six too (p and
# five shifts on A049500, six shifts on A124116 and A354456), so the stage
# tests six forms on every family and a family's census starts where its
# device screen does.
CENSUS_FLOOR = 3
_CENSUS_FLOOR = {"A049500": 5, "A124116": 6, "A354456": 6}
PRP_FORMS = 2 * CENSUS_FLOOR


def census_floor(fam):
    """The census floor of a family, as an OEIS index."""
    return _CENSUS_FLOOR.get(ref.family(fam), CENSUS_FLOOR)


def prp_forms(fam):
    """How many leading forms the device Fermat stage tests: six."""
    return ref.nforms(fam, census_floor(fam))


# How far past the filter the classification reads a run, in indices: a find
# of index r settles a(n)..a(r) (or a(r), exact), and the line a filter swept
# is carried to the next filter only because every value on it was read this
# far past n.  A run that reaches the cap is re-read with no cap at
# verification.
RUN_AHEAD = 6
# WHAT A PLAN MAY WASTE: a plan whose expected sweep to a confirmed find
# exceeds the unavoidable one by more than this factor is a decision for a
# human (_families_stay_apart).
PLAN_WASTE_MAX = 1.5

ENGINE_VERSION = "v1"
#   v1 (2026-10-26): cyclotomic-ladders' engine v2 -- polynomial-runs' window
#   sieve with power-ladders' device Fermat stage, the halved window pattern
#   on the pairs layout, the packed x0/ne and the per-launch offset table,
#   the last tail round generated -- with the kill sets one residue per
#   linear form (x == -b * a^-1 mod q), the Fermat stage's values formed as
#   a*x + b, and the classes X even / m odd mod the forced unit.  Every
#   constant inherited from that project's day-long filters; re-swept here
#   in OPTIMIZATION_LOG.md's rounds.
PREVIOUS_ENGINES = ()
WORKERS_DEFAULT = 2
POOL_MARGIN = 2.0
CAL_MIN_SURVIVORS = 300
CAL_MIN_S = 1.0
CAL_MAX_S = 4.0
CAL_SEGMENTS = 256
CAL_SAMPLE = 600
BACKLOG_LAUNCHES = 64
CKPT_MIN_S = 2.0
CKPT_COST_FRACTION = 0.02
PERIOD_LOG_S = 60.0
WORKER_RAMP_S = _pool.RAMP_S
CHUNK = 64                        # survivors per pool task


def config_key(fam, engine=None, plan=None):
    fam = ref.family(fam)
    return (f"{fam.lower()}-{engine or ENGINE_VERSION}-{plan or PLAN_VERSION}"
            f"-seg{CKPT_LAUNCHES}"
            f"-pbd{gpu.PB_DEFAULT}"
            f"-cpl{gpu.CAND_PER_LAUNCH4.bit_length() - 1}"
            f"w{gpu.CAND_PER_LAUNCH_WIDE.bit_length() - 1}"
            f"-f{census_floor(fam)}")


def ckpt_path(fam):
    return str(HERE / f"campaign_checkpoint_{ref.family(fam).lower()}.json")


def ledger_path(fam):
    return str(HERE / "evidence" / f"{ref.family(fam).lower()}_discoveries.json")


# EVERY reader of a checkpoint goes through one of these objects and none
# of them takes a key list of its own (CONVENTIONS.md "Reading an existing
# cursor").  One per family.
_POLICIES = {}


def plan_moved(fam, since=None):
    """True where the live plan's wheel at some filter of this family
    differs from plan `since`'s (by default the oldest of PREVIOUS_PLANS):
    a cursor written under that plan counts periods of a different W, so it
    is ADOPTED (Campaign.adopt_cursor: only the swept boundary carries over,
    re-denominated with flooring), never accepted.  p2 moved n = 10 of
    A069179 and A066081, p3 n = 21 of A049500 (PLAN_MOVES)."""
    fam = ref.family(fam)
    since = PREVIOUS_PLANS[0] if since is None else since
    versions = tuple(PREVIOUS_PLANS) + (PLAN_VERSION,)
    later = versions[versions.index(since) + 1:]
    return any(f == fam for v in later for f, _n in PLAN_MOVES.get(v, ()))


def policy(fam):
    fam = ref.family(fam)
    if fam not in _POLICIES:
        # an older ENGINE gated to the identical stream, or an older PLAN
        # under which no filter of this family has moved since: the same
        # line (accepted); an older plan after which one did: adopted
        same = [config_key(fam, engine=e) for e in PREVIOUS_ENGINES]
        acc = [config_key(fam, plan=p) for p in PREVIOUS_PLANS
               if not plan_moved(fam, p)]
        ado = [config_key(fam, plan=p) for p in PREVIOUS_PLANS
               if plan_moved(fam, p)]
        _POLICIES[fam] = checkpoint.CursorPolicy(
            ckpt_path(fam), config_key(fam),
            accept=tuple(same + acc), adopt=tuple(ado))
    return _POLICIES[fam]


# ------------------------------- the taxonomy -------------------------------

def event_kind(fam, run, frontier, known=()):
    """DISCOVERY / NEAR / CENSUS / None -- the repo-wide rule, this
    project's mathematics.  `run` is in FORMS; `frontier` is the largest
    index with every index up to it settled, `known` any settled index past
    it (an exact family's finds need not be contiguous): a run that settles
    an index (ref.settles: every index above the frontier up to its own on
    an at-least ladder, its own if open on an exact one) is a DISCOVERY;
    exactly the frontier's index (one short of the open term) is NEAR; an
    index of census_floor(F) or more is counted."""
    fam = ref.family(fam)
    p, frontier = ref.index_of(fam, run), int(frontier)
    kn = set(range(ref.offset(fam), frontier + 1)) | {int(m) for m in known}
    if ref.settles(fam, run, kn):
        return "DISCOVERY"
    if p == frontier:
        return "NEAR"
    if p >= census_floor(fam):
        return "CENSUS"
    return None


def read_index(fam, n):
    """The index whose forms the classification reads at filter n: n +
    RUN_AHEAD (to see past the filter)."""
    ref.family(fam)
    return int(n) + RUN_AHEAD


def stopper_of(fam, x, run, n):
    """The value at the form after the run and why it stops the run."""
    fam = ref.family(fam)
    fs = ref.forms(fam, max(read_index(fam, n), ref.index_of(fam, run) + 1))
    i = int(run)
    v = ref.value(fs[i], int(x))
    return {"i": i, "exp": ref.form_exp(fam, i), "sign": ref.form_sign(fam, i),
            "value": int(v), "why": "composite" if v >= 4 else "not prime"}


def verify(x, run, fam, n, witness=True):
    """The three independent confirmations plus the bounding witness.

    1. huntlib's Miller-Rabin over every value of the run, a strong
       probable-prime chain past the proof crossing -- every value of a
       DISCOVERY is then PROVED by certificate;
    2. sympy's BPSW, an independent implementation, which must agree on the
       run LENGTH, not merely on primality;
    3. a from-scratch re-derivation by different machinery -- the CPU
       engine, which marks the dense line and uses no wheel at all, must
       agree that x survives a sieve at a DIFFERENT depth from the
       campaign's, at the filter of the run's complete pairs.

    plus a factor witness for the composite that STOPS the run, which is
    what bounds the claim to exactly `run` forms.  witness=False is the
    [NEAR] path: verified, not evidenced, no factoring.
    """
    fam = ref.family(fam)
    x, run, n = int(x), int(run), int(n)
    rn = max(ref.index_of(fam, run), 1)
    fs = ref.forms(fam, rn + 1)[:run]
    vals = [ref.value(f, x) for f in fs]
    # the re-sieve is only a proof where every value exceeds the depth; it
    # sieves the run's complete index (the engine's filter is an index)
    q2 = min(4096, min(vals) - 1) if vals else 1
    legs = {"mr_chain": all(v >= 2 and mr_is_prime(v) for v in vals),
            "sympy_bpsw": ref.run_length(fam, x, rn + 1) == run,
            "resieve_other_wheel": (q2 < 2 or
                                    cpu.CpuEngine(rn, fam, q2=q2).survives(x))}
    stop = stopper_of(fam, x, run, n)
    legs["stopper_composite"] = (stop["why"] == "not prime"
                                 or not mr_is_prime(stop["value"]))
    ok = all(legs.values())
    wit = None
    if witness and stop["why"] == "composite" and legs["stopper_composite"]:
        wit = stopper_witness(stop["value"])
    stop = dict(stop, factor=wit)
    return ok, legs, stop


WITNESS_FULL_BELOW = 10 ** 30


def stopper_witness(stop):
    """A nontrivial prime factor of the composite stopper, or None if the
    bounded effort (trial division, rho, ECM curves) found none -- in which
    case the failed Miller-Rabin base is the witness, and the evidence says
    so."""
    fac, _R = certificate.factor_partial(int(stop), ecm_curves=40)
    if fac:
        return int(min(fac))
    if stop < WITNESS_FULL_BELOW:
        w = factor_witness(int(stop))
        return int(w) if w and w > 1 else None
    return None


# THE CERTIFICATE ROUTES.  A069179: N = 2^k*X + 1 has N - 1 = 2^k*X and
# N = 2^k*X - 1 has N + 1 = 2^k*X, so ONE factorization of X proves every
# value of a run -- BLS75 Theorem 1 on the plus forms and Theorem 15 (a
# Lucas sequence per prime of F) on the minus forms, a prime factor of X
# past the deterministic bound admitted with a subproof of its own (huntlib
# prove's recursion).  A341217 the same with 5 for 2: p(j) + 2 has its value
# less one, and p(j) its value plus one, equal to 5^(j-1)*(p(1)+1), so ONE
# factorization of p(1) + 1 proves the run.  A066081, A049500, A124116 and
# A354456: the values have no such structure, so each goes to huntlib's
# bounded search on N - 1 and N + 1 (prove with neither factorization
# given), retried with more curves; a value whose search falls short is
# left UNPROVED in the evidence and the find stands on the three legs.
CERT_RETRY_CURVES = 200
CERT_RETRY_SPLITS = 16
# (the prime whose power is a form's multiplier, the shift from the term to
# the integer B whose factorization the route needs: B = x + shift, every
# value N = a*B -+ 1)
_CERT_ROUTE = {FA: (2, 0), "A341217": (5, 1)}


def cert_base(fam, x):
    """The integer B one factorization of which proves a run (N -+ 1 = a*B
    at every value): X on A069179, p(1) + 1 on A341217; None on a family
    whose values are structureless."""
    route = _CERT_ROUTE.get(ref.family(fam))
    return None if route is None else int(x) + route[1]


def _verified(proof):
    return proof is not None and certificate.verify(proof)[0]


def term_factors(x):
    """{p: e} of the term, every p proved (or subproved by the certificate
    that admits it): huntlib's bounded chain, then sympy's factorint on
    what is left -- the one factorization a discovery costs."""
    return {int(p): int(e) for p, e in certificate.factor_full(int(x)).items()}


def certify_value(N, fam, form, fx):
    """A RE-VERIFIED primality certificate for the value N of `form`, or
    None: deterministic Miller-Rabin under the bound; on A069179 and A341217
    the a*B route, `fx` the factorization of B = cert_base (Theorem 1 when
    N - 1 = a*B, Theorem 15 when N + 1 = a*B); elsewhere the bounded
    search."""
    N = int(N)
    if N < MR_VALID_BELOW:
        p = certificate.prove(N)
        return p if _verified(p) else None
    a, b = (int(v) for v in form)
    route = _CERT_ROUTE.get(ref.family(fam))
    if route is not None:
        prime, shift = route
        fac = dict(fx)
        k, rest = 0, a
        while rest % prime == 0:
            rest //= prime
            k += 1
        if rest != 1:
            raise ValueError(f"form {form}'s multiplier is not a power of {prime}")
        if k:
            fac[prime] = fac.get(prime, 0) + k
        # N = a*x + b = a*B + (b - a*shift), and b - a*shift is +1 or -1
        if b - a * shift > 0:
            proof = certificate.prove(N, fac=fac)
        else:
            proof = certificate.prove(N, fac_plus=fac)
        if _verified(proof):
            return proof
    proof = certificate.prove(N)
    if not _verified(proof):
        proof = certificate.prove(N, ecm_curves=CERT_RETRY_CURVES,
                                  budget=CERT_RETRY_SPLITS)
    return proof if _verified(proof) else None


def certify_run(x, run, fam, n):
    """A re-verified certificate for every value of a run, in form order:
    ({str(i): proof}, [the form numbers left UNPROVED])."""
    fam = ref.family(fam)
    x, run, n = int(x), int(run), int(n)
    fs = list(ref.forms(fam, max(ref.index_of(fam, run), 1) + 1))[:run]
    B = cert_base(fam, x)
    fx = term_factors(B) if B is not None else {}
    certs, unproved = {}, []
    for i, f in enumerate(fs):
        proof = certify_value(ref.value(f, x), fam, f, fx)
        certs[str(i)] = proof
        if proof is None:
            unproved.append(str(i))
    return certs, unproved


def also_settles(fam, x, run, settles, terms=None):
    """What a find settles in DERIVED entries, under the letter that entry's
    own lines give the term: A068635(n) = A069179(n) - 1 at every index the
    find settles (the entry's %Y line; G1d checks it on the data).  Its name
    gives the term no letter, so the record carries the integer under a(n)
    (CONVENTIONS.md).  `terms` is accepted for the signature's sake: the
    rule here needs no chain."""
    fam = ref.family(fam)
    x = int(x)
    out = []
    for seq in ref.FAMILIES[fam]["also"]:
        d = ref.DERIVED[seq]
        for m in sorted(int(s) for s in settles):
            if m < d["from_n"]:
                continue
            out.append({"sequence": seq, "n": m, d["term"]: ref.rider_value(seq, x)})
    return out


# ----------------------------- classification -------------------------------

def filter_forms(fam, n):
    """The (a, b) forms a pool worker reads at filter n, in run order -- the
    forms of index n + RUN_AHEAD.  A worker is another process; it is
    handed what it needs and nothing of the engines."""
    fam = ref.family(fam)
    return tuple((int(a), int(b)) for a, b in ref.forms(fam, read_index(fam, n)))


def sprp_run(x, forms):
    """The run of x in FORMS, read with a base-2 strong probable-prime test
    on each value a*x + b.

    A failed base-2 test is a PROOF of compositeness (huntlib.primes), so
    the screen can only overstate a run, never understate it.  The census
    is counted on this chain -- it is a count, not a claim -- and every
    value that is narrated (a NEAR) or recorded (a DISCOVERY) is verified
    three ways first (verify).
    """
    x = int(x)
    r = 0
    for a, b in forms:
        v = a * x + b
        if v < 2 or not sprp_base2(v):
            break
        r += 1
    return r


def _classify_chunk(task):
    """Pool worker: runs of a chunk of survivors, in order."""
    forms, ks = task
    return [sprp_run(int(k), forms) for k in ks]


def _worker_init():
    _pool.worker_init("numpy", "sympy")


def _pool_factory(workers):
    return _cf.ProcessPoolExecutor(max_workers=workers,
                                   initializer=_worker_init)


class _Done:
    def __init__(self, value):
        self._v = value

    def done(self):
        return True

    def result(self):
        return self._v


def _submit(pool, forms, ks):
    ks = [int(k) for k in ks]
    out = []
    for i in range(0, len(ks), CHUNK):
        chunk = ks[i:i + CHUNK]
        if pool is None:
            out.append((chunk, _Done(_classify_chunk((forms, chunk)))))
        else:
            out.append((chunk, pool.submit(_classify_chunk, (forms, chunk))))
    return out


def condition(fam, i):
    """The condition of form number i in the entry's own letters."""
    return ref.form_text(fam, i) + " prime"


def headline(fam, settles, x):
    fam = ref.family(fam)
    if len(settles) == 1:
        return f"{fam} a({settles[0]}) = {int(x):,}"
    return f"{fam} a({settles[0]})..a({settles[-1]}) = {int(x):,}"


def evidence_name(fam, n, x):
    return f"{ref.family(fam)}_a{int(n)}_{int(x)}.json"


def unit_word(fam):
    """What one index adds, for a line a person reads: a pair or a
    condition."""
    return "pair" if ref.shape(fam) == "pairs" else "condition"


def run_words(fam, run):
    """'14 forms = 7 pairs' or '17 forms = index 16', for a line a person
    reads."""
    p = ref.index_of(fam, run)
    if ref.shape(fam) == "pairs":
        return f"{int(run)} forms = {p} pairs"
    return f"{int(run)} forms = index {p}"


# --------------------------------- campaign ---------------------------------

class Campaign:
    def __init__(self, args, ckpt=None, cursor=None, pool=None, evid=None):
        self.args = args
        self.fam = ref.family(args.family)
        self.oeis = self.fam
        self.term = TERM(self.fam)
        self.nl = ref.index_letter(self.fam)     # n, or k on A341217
        self.exp = ref.exp_letter(self.fam)
        # DRILLS ONLY: open below the published frontier so that a drill's
        # "find" is a real published term; and stop before the filter of
        # `stop_n`, so a drill never sweeps an open index (CLAUDE.md 0a).
        self._known_top = (int(args.start_n) - 1 if getattr(args, "start_n", None)
                           else max(ref.KNOWN[self.fam]))
        self._stop_n = (int(args.stop_n) if getattr(args, "stop_n", None)
                        else None)
        self.key = config_key(self.fam)
        self.ckpt = ckpt or ckpt_path(self.fam)
        self.cursor = cursor or policy(self.fam)
        self.pool = pool
        self.evid = evid or EVID
        self.ledger = (str(pathlib.Path(evid) / "ledger.json") if evid
                       else ledger_path(self.fam))
        self.found = {}                # str(n) -> x found by THIS campaign
        self.census = {}               # pairs -> count
        self.passed = []
        self.elapsed = 0.0
        self.discoveries = 0
        self.near = 0
        self.survivors = 0
        self._stored_n = None
        self.j = None
        self.u = 0
        self.pending = []
        self._stored_w = 0
        self.hb = Heartbeat(interval=args.heartbeat)
        self._lad = LiveLadder(self._build_ladder)
        self._t0 = time.time()
        self.workers = None
        self._sizing = None
        self._hostwait = 0.0
        # the x below which the line is covered by an EARLIER filter's
        # classified sweep (the carried line); the sweep of the current
        # filter starts at max(its floor, this)
        self.cover_x = 0
        # the filter whose exception zone has been covered by brute force
        self.zone_n = 0
        self.start_x = 0               # where this campaign first started
        self._hw_ref = (0.0, time.time())
        self._hostbound_logged = False
        self._ckpt_t = 0.0
        self._ckpt_every_s = CKPT_MIN_S
        self._plog_t = 0.0
        self._plog_n = 0
        self._snapshot = None
        self._proof_logged = None
        self._load_kind = None
        self._stored_units = (0, 0)
        self._stored = None
        # THE WINDOW CAP (cap_eligible): {"n", "x", "j1", "pb"} -- a(n)'s
        # proved witness x, the period the window now ends at (exclusive)
        # and the width the rest of it runs at -- or None
        self.cap = None
        self.caps = 0                  # caps applied by THIS run
        self._cap_tried = set()        # witnesses whose proof fell short
        self.loaded = self.load()
        self.eng = self._build_engine(self.filter_n())
        if self._stored_n is not None and self._stored_n != self.filter_n():
            raise ValueError(
                f"{self.ckpt} holds a cursor for filter n = {self._stored_n} "
                f"but this campaign's filter is n = {self.filter_n()}: "
                f"the stored `found` and the stored filter disagree, so the "
                f"cursor cannot be read")
        if self.cap is not None:
            if self._load_kind == "adopted":
                log("STAGE", f"window cap {self.cap} dropped with the adopted "
                             f"cursor: the window is swept again from its "
                             f"start, and the witness caps it again")
                self.cap = None
            else:
                self._restore_cap()
        if self.loaded and self._load_kind == "adopted":
            self.adopt_cursor()
        if self._stored_w and self._stored_w != int(self.eng.W):
            raise ValueError(
                f"{self.ckpt} counts periods of W = {self._stored_w:,} but "
                f"this engine's period at n = {self.filter_n()} is "
                f"{int(self.eng.W):,}: the cursor means something else and "
                f"has to be re-denominated, not read")
        if self.loaded and self.u:
            units = (int(self.eng.seg_periods),
                     int(self.eng.launches_per_segment))
            if self._stored_units != units:
                log("STAGE",
                    f"work cursor not carried: launch {self.u:,} was counted "
                    f"in segments of {self._stored_units[0]} periods and "
                    f"{self._stored_units[1]:,} launches, this engine's are "
                    f"{units[0]} and {units[1]:,}; the segment at period "
                    f"{self.j} is re-swept from its start")
                self.u = 0
        if self.j is None:
            self.j, self.u = self.floor_period(), 0
            self.start_x = self.x_start()
        self.boundary = self.j
        self._discoveries_at_start = self.discoveries
        self.mark_boundary()

    def adopt_cursor(self):
        """A cursor written under an older PLAN whose wheel at this filter
        has moved (policy: adopt): the one claim that carries over is the
        swept boundary `k` -- the x below which every value at or above the
        sweep's floor was swept -- and it is re-denominated onto THIS
        engine's periods with flooring, so no gap opens: j = k // W, and the
        line between j*W and k (under one period) is swept again.  The work
        cursor inside the old segment (u) counted launches of a different
        wheel and is dropped: the segment at j is swept from its start, and
        the census it had counted is counted once more (counts, not
        claims).  Finds, pending values, rungs passed, census, near and
        survivor counts are carried as they are.  CONVENTIONS.md "Reading
        an existing cursor".  Dormant while PREVIOUS_PLANS is empty; the
        adopt drill arms itself the moment a plan moves."""
        st = self._stored
        k_old = int(st.get("k", 0))
        W = int(self.eng.W)
        j_new = max(k_old // W, self.floor_period())
        if j_new * W > k_old and k_old > 0:
            raise ValueError(f"adoption would claim x < {j_new * W} from a "
                             f"cursor swept to {k_old}")
        units = (int(self.eng.seg_periods), int(self.eng.launches_per_segment))
        log("STAGE",
            f"cursor ADOPTED from plan {st.get('plan', '?')} (key "
            f"{st.get('key')}): it counted periods of W = {self._stored_w:,} "
            f"and this plan's wheel at n = {self.filter_n()} has W = {W:,}; "
            f"swept to {self.term} = {k_old:,} carries over as period "
            f"{j_new} (x >= {j_new * W:,} is swept again, "
            f"{k_old - j_new * W:,} of line given back); the old work cursor "
            f"(period {self.j}, launch {self.u:,} of "
            f"{self._stored_units[1]:,}) is dropped and the segment at "
            f"{j_new} is swept from its start in launches of this plan's "
            f"({units[1]:,} a segment of {units[0]} periods); its census is "
            f"counted again")
        self.j, self.u = j_new, 0
        self._stored_w = W
        self._stored_units = units
        self._adopted_from = (st.get("key"), k_old)

    def _build_engine(self, n):
        ok, q = ref.admissible(self.fam, n)
        if not ok:                     # a theorem says never; checked anyway
            banner("MILESTONE", [
                f"{self.oeis} IS FINITE: at index {n} the conditions kill "
                f"EVERY residue class mod {q}"])
            raise SystemExit(0)
        # the one derivation (plan_for, cached) is what campaign_engine
        # builds: a GpuEngine in the forced class, or a ClassEngine over
        # every class of a split plan, both behind one interface
        plan_for(self.fam, n)
        return gpu.campaign_engine(n, self.fam, prp=prp_forms(self.fam))

    # ------------------------------------------------------------- frontier
    def frontier(self):
        """The largest index with every index up to it settled (the
        literature and this campaign's finds; an exact family's finds may
        lie past an open index, and do not move it)."""
        top = self._known_top
        while str(top + 1) in self.found:
            top += 1
        return top

    def known(self):
        """Every index settled: the literature up to the frontier this
        campaign opened at, and its own finds."""
        return (set(range(ref.offset(self.fam), self._known_top + 1))
                | {int(n) for n in self.found})

    def frontier_k(self):
        n = self.frontier()
        return int(self.found.get(str(n), ref.KNOWN[self.fam].get(n, 0)))

    def filter_n(self):
        return self.frontier() + 1

    def x_start(self):
        """The floor of THIS filter's sweep: the frontier term (inclusive),
        or the carried coverage of the previous filter, whichever is
        higher."""
        return max(x_floor(self.fam, self.filter_n(), self.frontier_k()),
                   int(self.cover_x))

    def floor_period(self):
        return self.x_start() // int(self.eng.W)

    def k_min(self):
        """The clip for the segment being worked: the first x the device
        may report while the sweep is inside the segment that holds the
        floor (above the engine floor, whose zone is the host's), none
        after."""
        st = max(self.x_start(), cpu.k_floor(self.eng.q2, self.filter_n(), self.fam) + 1)
        return st if self.j * int(self.eng.W) <= st else None

    def run_cap(self):
        """The index (in pairs) whose forms the classification reads: the
        filter plus RUN_AHEAD, or in a drill no further than the index it
        was opened to find (a drill never settles an index it was not
        opened for; CLAUDE.md 0a)."""
        cap = self.filter_n() + RUN_AHEAD
        if self._stop_n is not None:
            cap = min(cap, self._stop_n - 1)
        return cap

    def zone(self):
        """(lo, hi) of this filter's exception zone above the sweep's floor,
        or None."""
        lo = self.x_start()
        hi = cpu.k_floor(self.eng.q2, self.filter_n(), self.fam)
        return (lo, hi) if lo <= hi else None

    # ----------------------------------------------------------------- rungs
    def _build_ladder(self, frontier, frontier_k, n):
        ceil = cpu.k_ceil(n, self.fam)
        preds = model.predictions(self.fam, frontier, frontier_k,
                                  n_ahead=3, ceiling=ceil)
        return Ladder.from_predictions(preds, ceiling=ceil,
                                       ceiling_label="engine ceiling")

    def ladder(self):
        return self._lad.get(self.frontier(), self.frontier_k(),
                             self.filter_n())

    def next_rung(self, k):
        return self.ladder().next_rung(k, self.frontier())

    def check_rungs(self, k):
        lad = self.ladder()
        for lab in lad.newly_passed(k, self.frontier(), self.passed):
            self.passed.append(lab)
            nxt = lad.next_rung(k, self.frontier())
            log("RUNG", f"passed {lab}" +
                (f" -- next: {nxt[0]} at {nxt[1]:.4g}" if nxt else ""))

    # ------------------------------------------------------ proof crossing
    def proof_crossing(self):
        return cpu.k_proof(self.filter_n(), self.fam)

    def check_proof_crossing(self, k):
        if self._proof_logged == self.filter_n():
            return
        pc = self.proof_crossing()
        if k >= pc:
            self._proof_logged = self.filter_n()
            route = (f"BLS75 on the value less or plus one, which is 2^{self.exp} "
                     f"times {self.term}" if self.fam == FA else
                     "BLS75 on the value less or plus one, which is "
                     "5^(j-1) times p(1)+1" if self.fam == "A341217" else
                     f"huntlib's bounded search on the value less and plus one "
                     f"(the values {ref.FAMILIES[self.fam]['forms']} have no "
                     f"structure)")
            log("MILESTONE",
                f"past the proof crossing of {self.oeis} at filter {self.nl} = "
                f"{self.filter_n()}, {self.term} = {pc:,}: the largest value "
                f"formed exceeds the deterministic Miller-Rabin bound, so "
                f"classification is a strong probable-prime chain (the "
                f"census is counted and a NEAR is a health check either "
                f"way) and a DISCOVERY's values are each proved by {route} -- "
                f"re-verified before they are written; the ceiling is "
                f"{self.term} < {cpu.k_ceil(self.filter_n(), self.fam):.4g}")

    # ---------------------------------------------------------- checkpoint
    def state(self):
        return {"key": self.key,
                "engine": ENGINE_VERSION,
                "plan": PLAN_VERSION,
                "family": self.fam,
                "n": int(self.eng.n),
                "q2": int(self.eng.q2),
                "wheel": [self.eng.p1, self.eng.p2, self.eng.p3],
                "unit": int(self.eng.unit),
                "classes": [int(r) for r in self.eng.classes],
                "j": int(self.j),
                "u": int(self.u),
                "seg_periods": int(self.eng.seg_periods),
                "launches_per_segment": int(self.eng.launches_per_segment),
                "W": int(self.eng.W),
                "k": int(self.swept_k()),
                "k_start": int(self.x_start()),
                "start_x": int(self.start_x),
                "cover_x": int(self.cover_x),
                "zone_n": int(self.zone_n),
                "pending": [[int(k), int(r)] for k, r in self.pending],
                "cap": ({k: int(v) for k, v in self.cap.items()}
                        if self.cap else None),
                "found": dict(self.found),
                "census": {str(r): c for r, c in sorted(self.census.items())},
                "passed": list(self.passed),
                "elapsed": self.elapsed + (time.time() - self._t0),
                "discoveries": self.discoveries,
                "near": self.near,
                "survivors": self.survivors,
                "saved": time.strftime("%Y-%m-%d %H:%M:%S")}

    def mark_boundary(self):
        self._snapshot = self.state()

    def save(self):
        t_save = time.perf_counter()        # the snapshot is part of the cost
        self.mark_boundary()
        landed = checkpoint.save(self.ckpt, self._snapshot)
        cost = time.perf_counter() - t_save
        self._ckpt_t = time.time()
        self._ckpt_every_s = max(CKPT_MIN_S, cost / CKPT_COST_FRACTION)
        return landed

    def save_due(self):
        return time.time() - self._ckpt_t >= self._ckpt_every_s

    def save_boundary(self):
        return checkpoint.save(self.ckpt, self._snapshot or self.state())

    def load(self):
        st, kind = self.cursor.load(warn=lambda m: log("STAGE", m))
        if not st:
            return False
        self._load_kind = kind
        self._stored = st
        self._stored_w = int(st.get("W", 0))
        self._stored_n = st.get("n")
        self._stored_units = (int(st.get("seg_periods", 0)),
                              int(st.get("launches_per_segment", 0)))
        self.j = int(st["j"])
        self.u = int(st.get("u", 0))
        self.pending = [(int(k), int(r)) for k, r in st.get("pending", [])]
        cap = st.get("cap")
        self.cap = ({k: int(v) for k, v in cap.items()} if cap else None)
        self.cover_x = int(st.get("cover_x", 0))
        self.zone_n = int(st.get("zone_n", 0))
        self.start_x = int(st.get("start_x", 0))
        self.found = dict(st.get("found", {}))
        self.census = {int(r): int(c) for r, c in st.get("census", {}).items()}
        self.passed = list(st.get("passed", []))
        self.elapsed = float(st.get("elapsed", 0.0))
        self.discoveries = int(st.get("discoveries", 0))
        self.near = int(st.get("near", 0))
        self.survivors = int(st.get("survivors", 0))
        return True

    def swept_k(self):
        """The x below which EVERY value at or above the sweep's floor has
        been swept -- the coverage claim.  It is the period boundary, or
        the floor itself while the boundary is still under it (the first
        segment of a line, and the carried boundary after a promotion)."""
        return max(self.boundary * self.eng.W, self.x_start())

    def u_progress(self, jn, un):
        if self.cap and un:
            # under a cap a launch covers the periods up to the cap, not
            # the engine's whole width: the heartbeat's rate is the line's
            span = int(self.cap["j1"]) - int(jn)
            return int(jn * self.eng.W + span * self.eng.W * int(un)
                       // max(int(self.eng.launches_per_segment), 1))
        return self.eng.progress_k(jn, un)

    def segment_end(self):
        jmax = cpu.k_ceil(self.filter_n(), self.fam) // self.eng.W
        if self.cap:
            return min(int(self.cap["j1"]), jmax)
        return min(self.j + self.eng.seg_periods, jmax)

    # ------------------------------------------------------- the window cap
    def _a_n_level(self, run):
        """Whether a run is a(n)'s, the filter's: its index n or more on an
        at-least ladder, exactly n on an exact one (a longer exact chain is
        another index's, and caps nothing for a(n))."""
        p, n = ref.index_of(self.fam, run), self.filter_n()
        return p == n if ref.exact(self.fam) else p >= n

    def _cap_witnesses(self):
        """The pending values that could cap the window: a(n)-level runs
        under the current cap, not already tried, least first."""
        lim = int(self.cap["x"]) if self.cap else None
        return sorted({int(k) for k, r in self.pending
                       if self._a_n_level(r) and (lim is None or k < lim)
                       and int(k) not in self._cap_tried})

    def _cap_wanted(self):
        return cap_eligible(self.eng) and bool(self._cap_witnesses())

    def _apply_cap(self):
        """Prove a pending a(n)-level value and cap the window at it (the
        block comment at cap_eligible).  Called with the pipeline DRAINED,
        so (j, u) counts exactly the launches classified.  True if a cap was
        set or tightened."""
        n = self.filter_n()
        W = int(self.eng.W)
        j_end = self.segment_end()
        for x in self._cap_witnesses():
            self._cap_tried.add(x)
            jx = x // W
            if not self.j <= jx < j_end:
                log("ALARM", f"cap witness {self.term} = {x:,} lies in period "
                             f"{jx}, outside the window [{self.j}, {j_end})")
                continue
            nf = ref.nforms(self.fam, n)
            self.hb.doing(f"proving the {nf} values of a({n}) at "
                          f"{self.term} = {x:,} before capping the window")
            t0 = time.perf_counter()
            full = ref.run_length(self.fam, x, cpu.n_max(self.fam))
            if not self._a_n_level(full):
                log("ALARM" if ref.index_of(self.fam, full) < n else "STAGE",
                    f"cap witness {self.term} = {x:,} reads {full} forms by "
                    f"the oracle, not a({n})'s {nf}"
                    + ("" if ref.index_of(self.fam, full) < n else
                       " exactly (its chain runs past: another index's)")
                    + ": not capped")
                continue
            _certs, unproved = certify_run(x, nf, self.fam, n)
            if unproved:
                log("STAGE", f"window NOT capped at {self.term} = {x:,}: the "
                             f"certificates of forms {unproved} fell short "
                             f"(a probable prime caps nothing); the window "
                             f"runs to its end")
                continue
            j1 = jx + 1
            prev = self.cap
            how = "masked on the running engine"
            if prev is None:
                width = j1 - self.j
                pb = CAP_WIDTH_STEP * -(-width // CAP_WIDTH_STEP)
                if pb < int(self.eng.seg_periods):
                    try:
                        neng = narrow_engine(self.eng, pb)
                    except Exception as exc:          # masked instead
                        log("STAGE", f"the {pb}-period engine could not be "
                                     f"built ({exc}); the cap is masked on "
                                     f"the running engine")
                        neng = None
                    if neng is not None:
                        u_old = self.u
                        self.u = cap_cursor(self.eng, neng, self.u)
                        old, self.eng = self.eng, neng
                        how = (f"on an engine compiled for {pb} periods "
                               f"(launch {u_old:,} of the {old.seg_periods}-"
                               f"period window resumes as launch {self.u:,}"
                               f" of {self.eng.launches_per_segment:,}; the "
                               f"active class's unfinished third-level "
                               f"residue is swept again)")
                        del old
                        _free_device_pool()
                    else:
                        pb = int(self.eng.seg_periods)
                else:
                    pb = int(self.eng.seg_periods)
            else:
                pb = int(prev["pb"])
            self.cap = {"n": int(n), "x": int(x), "j1": int(j1), "pb": int(pb)}
            self.caps += 1
            log("STAGE",
                f"window CAPPED{' again' if prev else ''}: every one of the "
                f"{nf} values a({n}) asks of {self.term} = {x:,} is PROVED "
                f"({time.perf_counter() - t0:.1f} s), so no {self.term} above "
                f"it can be a({n}) and the window [{self.j}, "
                f"{j_end}) now ends at period {j1} -- the rest of it "
                f"{how}; the coverage claim at its close is {self.term} = "
                f"{j1 * W:,}, and the value is settled there in numerical "
                f"order with every other")
            self.hb.mark(self.u_progress(self.j, self.u))
            self.save()
            return True
        return False

    def _restore_cap(self):
        """A checkpoint written under a cap: rebuild the engine the rest of
        the window runs on, or drop a cap that no longer applies."""
        cap = self.cap
        ok = (int(cap.get("n", -1)) == self.filter_n() and self.j is not None
              and cap_eligible(self.eng)
              and self.j < int(cap["j1"]) <= self.j + int(self.eng.seg_periods)
              and int(cap["x"]) // int(self.eng.W) == int(cap["j1"]) - 1)
        if not ok:
            log("STAGE", f"window cap {cap} does not apply to this cursor "
                         f"(period {self.j}, filter {self.nl} = {self.filter_n()}): "
                         f"dropped, the window runs to its end")
            self.cap = None
            return
        pb = int(cap["pb"])
        if pb < int(self.eng.seg_periods):
            old, self.eng = self.eng, narrow_engine(self.eng, pb)
            del old
            _free_device_pool()
        log("STAGE", f"resuming under the window cap: a({cap['n']})'s proved "
                     f"witness {self.term} = {int(cap['x']):,} ends the window "
                     f"at period {int(cap['j1'])}, on the {pb}-period engine")

    # ------------------------------------------------------------- status
    def status_line(self):
        k = (self.hb.pos() or self.swept_k())
        cov = self.swept_k()
        rate = self.hb.rate()
        lo = self.boundary * self.eng.W
        cap = self.cap
        seg = (int(cap["j1"]) - self.boundary) if cap else self.eng.seg_periods
        pct = min(100.0, max(0.0, 100.0 * (k - lo) / (max(seg, 1) * self.eng.W)))
        parts = [f"swept to {self.swept_k():.6g}",
                 f"periods [{self.boundary}, {self.boundary + seg}) "
                 f"[{lo:.5g}, {lo + seg * self.eng.W:.5g}) {pct:.0f}%",
                 f"{self.oeis} filter {self.nl} = {self.filter_n()}"]
        if cap:
            parts.insert(2, f"window CAPPED at period {int(cap['j1'])} by the "
                            f"proved a({int(cap['n'])}) witness {self.term} = "
                            f"{int(cap['x']):,} ({int(cap['pb'])}-period "
                            f"engine)")
        if len(self.eng.classes) > 1:
            # a split plan: which of the window's classes is being worked
            ci, _ = self.eng.class_of(self.u)
            parts.insert(2, f"class {ci + 1}/{len(self.eng.classes)}")
        if rate:
            parts.append(f"{rate:.3g} {self.term}/s")
        parts.append(census_str(self.census, census_floor(self.fam),
                                self.frontier()))
        parts.append(f"finds {self.discoveries}")
        parts.append(f"survivors {self.survivors:,}")
        if self.workers:
            hw, t_ref = self._hw_ref
            now = time.time()
            frac = (self._hostwait - hw) / max(now - t_ref, 1e-9)
            self._hw_ref = (self._hostwait, now)
            parts.append(f"pool {self.workers}" +
                         (f" HOST-BOUND {100 * frac:.0f}% of the interval"
                          if frac >= 0.005 else ""))
        nr = self.next_rung(cov)
        if nr:
            lab, d = nr
            if d > k:
                eta = eta_str(d - k, rate) if rate else "?"
            else:
                eta = "inside the period being worked"
            parts.append(f"next {lab} {d:.4g} (ETA {eta})")
            p = model.p_by(self.fam, self.filter_n(),
                           model.floor_for(self.fam, self.filter_n(),
                                           self.frontier_k()), cov)
            parts.append(f"P(a({self.filter_n()}) under the claim) = "
                         f"{fmt_odds(p)}")
        stall = self.hb.stalled()
        if stall:
            parts.append(f"-- no segment closed since the last status: "
                         f"{stall[0]} for {stall[1]:.0f}s")
        return "  ".join(parts)

    # --------------------------------------------------------------- hits
    def handle(self, k, run):
        """Classify one value (`run` in forms).  True if it was a find."""
        frontier = self.frontier()
        kind = event_kind(self.fam, run, frontier, self.known())
        if kind is None:
            return False
        p = ref.index_of(self.fam, run)
        self.census[p] = self.census.get(p, 0) + 1
        if kind == "CENSUS":
            return False
        if kind == "NEAR":
            if self._stop_n is not None and p >= self.run_cap():
                # a drill reads runs no further than its bound: a value at
                # the cap may run on past it, and is not narrated
                return False
            self.near += 1
            ok, legs, _ = verify(k, run, self.fam, self.filter_n(), witness=False)
            if not ok:
                log("ALARM", f"NEAR candidate {self.term} = {k:,} run {run} "
                             f"forms failed verification: {legs}")
                raise SystemExit(2)
            u = unit_word(self.fam)
            log("NEAR", f"run {run_words(self.fam, run)} at {self.term} = {k:,} "
                        f"(run-{p} #{self.census[p]} of the campaign; "
                        f"verified) -- ONE {u} short of a({self.filter_n()})!")
            return False
        return self.record_discovery(k, run)

    def record_discovery(self, x, run):
        """Verify, certify and record a find; True if it settled an index
        (on an exact family a chain re-read longer than classified can land
        on an index already settled, and is then census)."""
        frontier = self.frontier()
        n = self.filter_n()
        self.hb.doing(f"verifying run-{run} {self.term}={x}")
        # the run, re-read with NO cap by the oracle: a run at the
        # classification's cap may be longer
        read_to = cpu.n_max(self.fam)
        full = ref.run_length(self.fam, x, read_to)
        settles = ref.settles(self.fam, full, self.known())
        if full < run or x < self.x_start() or (
                not settles and not ref.exact(self.fam)):
            log("ALARM", f"claimed {self.oeis} a({n}) = {x} (run {run}) is "
                         f"not a term by the oracle: run {full} forms, floor "
                         f"{self.x_start()}")
            raise SystemExit(2)
        if not settles:
            log("STAGE", f"{self.term} = {x:,} re-reads {run_words(self.fam, full)}"
                         f" uncapped: index {ref.index_of(self.fam, full)} "
                         f"is settled already, so it is census")
            return False
        run = full
        ok, legs, stop = verify(x, run, self.fam, n)
        if not ok:
            log("ALARM", f"claimed a({n}) = {x} failed the protocol: {legs}")
            raise SystemExit(2)
        self.hb.doing(f"certifying run-{run} {self.term}={x}")
        certs, unproved = certify_run(x, run, self.fam, n)
        routes = {}
        for c in certs.values():
            r = c.get("proof") if c else "none"
            routes[r] = routes.get(r, 0) + 1
        terms = {**ref.KNOWN[self.fam],
                 **{int(m): int(v) for m, v in self.found.items()}}
        also = also_settles(self.fam, x, run, settles, terms)
        fs = list(ref.forms(self.fam, ref.index_of(self.fam, run) + 1))[:run]
        vals = [ref.value(f, x) for f in fs]
        fx = term_factors(x)
        ev = {**evidence.header(self.oeis, ref.FAMILIES[self.fam]["forms"],
                                self.term, x, settles),
              "filter_n": int(n), "run": int(run),
              **({"pairs": int(ref.index_of(self.fam, run))}
                 if ref.shape(self.fam) == "pairs" else {}),
              "index": int(ref.index_of(self.fam, run)),
              "settles": settles,
              "conditions": {str(i): condition(self.fam, i) for i in range(len(fs))},
              "values": {str(i): int(v) for i, v in enumerate(vals)},
              f"{self.term}_factored": {str(p): e for p, e in sorted(fx.items())},
              **self._cert_base_record(x),
              "verification": legs,
              "stopper": {self.exp: stop["exp"],
                          "sign": "+" if stop["sign"] > 0 else "-",
                          "condition": condition(self.fam, stop["i"]),
                          "value": int(stop["value"]),
                          "why": stop["why"],
                          "factor": stop["factor"]},
              "certificates": certs,
              "certificates_verified": not unproved,
              "unproved": unproved,
              "proof_routes": routes,
              "also_settles": also,
              "least_claim": {"swept_from": int(self.x_start()),
                              "campaign_started_at": int(self.start_x),
                              "swept_to": int(x),
                              "floor": (f"{self.term} = {ref.x_min(self.fam, n)}, the "
                                        f"definition's floor: the runs are exact, "
                                        f"so a({n}) may lie below a({n - 1})"
                                        if ref.exact(self.fam) else
                                        f"a({frontier}) = {self.frontier_k()}, "
                                        f"inclusive: the conditions nest"),
                              "carried": (f"the line below {self.cover_x} was "
                                          f"classified by the previous filter "
                                          f"with runs read to the filter + "
                                          f"{RUN_AHEAD} {unit_word(self.fam)}s"
                                          if self.cover_x else None),
                              "exception_zone": list(self.zone()) if self.zone() else None,
                              "filter": int(n),
                              "wheel": int(self.eng.W),
                              "sieve_depth": int(self.eng.q2),
                              "fermat_stage": int(self.eng.prp),
                              "class": {"unit": int(self.eng.unit),
                                        "residues": [int(r) for r in self.eng.classes]},
                              "window_cap": ({"witness": int(self.cap["x"]),
                                              "swept_below": int(self.cap["j1"]) * int(self.eng.W),
                                              "why": (f"every value a({int(self.cap['n'])}) asks "
                                                      f"of the witness was proved before the "
                                                      f"window was cut short there")}
                                             if self.cap else None)},
              "engine": self.key}
        for m in settles:
            self.found[str(m)] = int(x)
        path = evidence.record(
            ev, self.evid, evidence_name(self.oeis, settles[0], x),
            self.ledger, key=self.term,
            label="%s a(%s)" % (self.oeis, ",".join(map(str, settles))))
        self.discoveries += 1
        proved = len(certs) - len(unproved)
        lines = [
            headline(self.oeis, settles, x),
            f"run {run_words(self.fam, run)}: {condition(self.fam, 0)} "
            f"through {condition(self.fam, run - 1)}",
            f"stopped at form {stop['i']} ({condition(self.fam, stop['i'])} fails: "
            f"the value is {stop['why']}"
            + (f" = {stop['factor']} x ..." if stop["factor"] else "") + ")",
            f"verified 3 ways, {proved} of {len(certs)} certificates "
            f"re-verified ({', '.join(f'{r} x{c}' for r, c in sorted(routes.items()))}), "
            f"evidence {path}"]
        if also:
            lines.append("also settles " + ", ".join(
                f"{a['sequence']} a({a['n']}) = {a[ref.DERIVED[a['sequence']]['term']]:,}"
                for a in also))
        if unproved:
            lines.append(f"UNPROVED at forms {unproved}: those values passed "
                         f"the Miller-Rabin chain and BPSW and no "
                         f"certificate landed within the bounded effort; "
                         f"the find stands on the three legs; certify them "
                         f"by hand from the evidence file")
        banner("DISCOVERY", lines)
        return True

    def _cert_base_record(self, x):
        """The evidence's record of the integer a certificate route factors,
        where it is not the term itself: p(1) + 1 on A341217."""
        B = cert_base(self.fam, x)
        if B is None or B == int(x):
            return {}
        fb = term_factors(B)
        return {"certificate_base": {
            "of": "p(1)+1", "value": int(B),
            "factored": {str(p): e for p, e in sorted(fb.items())},
            "why": "every value p(j) or p(j)+2 is 5^(j-1)*(p(1)+1) -+ 1"}}

    def follow_frontier(self, old_boundary_x):
        """After a find: rebuild the engine at the next open index; the
        classified line is carried and the sweep resumes at the old
        segment's end, re-denominated by floor into the new period with the
        clip at the old boundary."""
        old = self.eng
        self.cover_x = int(old_boundary_x)
        if self.filter_n() == int(old.n):
            # an EXACT family's find past the open index (a(k + 1) before
            # a(k)): it is settled and recorded, and the open index -- so
            # the filter, the engine and the line -- stays where it is
            log("STAGE",
                f"the find settles an index past the open a({self.filter_n()}),"
                f" which stays open: the filter stays at {self.nl} = "
                f"{self.filter_n()} and the sweep goes on from "
                f"{self.cover_x:,}")
            self.passed = [p for p in self.passed
                           if not any(p.startswith(f"a({m})")
                                      for m in self.found)]
            self.mark_boundary()
            return
        self.eng = self._build_engine(self.filter_n())
        self.key = config_key(self.fam)
        self.j = self.floor_period()
        self.u = 0
        self.boundary = self.j
        self.pending = []
        log("STAGE",
            f"filter follows the frontier: {self.nl} = {old.n} -> {self.eng.n}; the "
            f"wheel ({old.p1},{old.p2},{old.p3}) becomes "
            f"({self.eng.p1},{self.eng.p2},{self.eng.p3}), the class "
            f"{_class_str(old)} becomes {_class_str(self.eng)}, the depth "
            f"{old.q2} becomes {self.eng.q2}, the "
            f"period {old.W:.4g} becomes {self.eng.W:.4g}, the segment "
            f"{old.seg_periods} -> {self.eng.seg_periods} periods on the "
            f"{'WIDE' if self.eng.wide else 'narrow'} survivor record; "
            f"the line below {self.cover_x:,} is CARRIED (classified by the "
            f"old filter with runs read to {self.nl} + {RUN_AHEAD} "
            f"{unit_word(self.fam)}s) and the "
            f"sweep resumes there, floored into the new period {self.j} with "
            f"the clip at the old boundary; the ladder now aims at "
            f"a({self.filter_n()})")
        self.passed = [p for p in self.passed
                       if not any(p.startswith(f"a({m})")
                                  for m in self.found)]
        self._proof_logged = None
        self.cover_zone()
        self.check_proof_crossing(self.swept_k())
        self.size_pool()
        self.mark_boundary()

    # ------------------------------------------------------------ the zone
    def cover_zone(self):
        """Classify the exception zone of this filter on the host, once per
        filter: every integer between the sweep's floor and the engine's
        floor, through the same taxonomy as a device survivor.  Returns
        True if a find landed there."""
        n = self.filter_n()
        if self.zone_n == n:
            return False
        z = self.zone()
        found_now = False
        if z is not None:
            lo, hi = z
            self.hb.doing(f"covering the exception zone [{lo:,}, {hi:,}]")
            t0 = time.perf_counter()
            hits = cpu.prefix_hits(self.fam, n, self.eng.q2,
                                   floor=prp_forms(self.fam),
                                   read_n=self.run_cap())
            hits = [(x, r) for x, r in hits if x >= lo]
            for x, r in hits:
                self.survivors += 1
                if self.handle(x, r):
                    found_now = True
                    break
            log("STAGE",
                f"exception zone of {self.oeis} at filter {self.nl} = {n}: the "
                f"{hi - lo + 1:,} integers in [{lo:,}, {hi:,}] -- between the "
                f"sweep's floor and the engine's (a kill by a sieve prime "
                f"needs the value to exceed it) -- classified one at a time "
                f"on the host in {time.perf_counter() - t0:.1f} s: "
                f"{len(hits)} at index >= {census_floor(self.fam)}"
                + (", a FIND among them" if found_now else ""))
        self.zone_n = n
        return found_now

    # ----------------------------------------------------------- the pool
    def calibrate(self):
        sync = self.eng.cp.cuda.Stream.null.synchronize
        nl = self.eng.launches_per_segment
        jmax = cpu.k_ceil(self.filter_n(), self.fam) // self.eng.W
        j_end = min(self.j + self.eng.seg_periods * CAL_SEGMENTS, jmax)
        it = self.eng.sweep(self.j, j_end, u_from=self.u, k_min=self.k_min())
        surv, launches, u_prev, cov = [], 0, self.u, 0
        sync()
        t0 = time.perf_counter()
        try:
            for _jn, un, sv in it:
                launches += 1
                cov += (un if un else nl) - u_prev
                u_prev = un
                surv.extend(int(k) for k in sv)
                sync()
                el = time.perf_counter() - t0
                if (el >= CAL_MAX_S
                        or (len(surv) >= CAL_MIN_SURVIVORS and el >= CAL_MIN_S)):
                    break
        finally:
            it.close()
        dt = max(time.perf_counter() - t0, 1e-9)
        line = cov * self.eng.W * self.eng.seg_periods / max(nl, 1)
        forms = filter_forms(self.fam, self.filter_n())
        sample = surv[:CAL_SAMPLE]
        t1 = time.perf_counter()
        for k in sample:
            sprp_run(k, forms)
        cost = (time.perf_counter() - t1) / max(len(sample), 1)
        per_s = len(surv) / dt
        return {"launches": launches, "seconds": dt,
                "rate": line / dt,
                "survivors": len(surv), "per_s": per_s, "cost": cost,
                "need": per_s * cost}

    def size_pool(self):
        if self.args.workers is not None:
            want = max(1, int(self.args.workers))
            inline = want == 1
            how = f"--workers {want}"
        else:
            m = self.calibrate()
            self._sizing = m
            want = max(1, math.ceil(m["need"] * POOL_MARGIN))
            inline = False
            how = (f"measured on {m['launches']} launches, {m['seconds']:.2f} "
                   f"s of device at {m['rate']:.3g} {self.term}/s: "
                   f"{m['per_s']:,.0f} "
                   f"survivors/s x {1e6 * m['cost']:.1f} us = {m['need']:.2f} "
                   f"core-s per s, x{POOL_MARGIN:g} margin")
            cap = max(1, (os.cpu_count() or 2) - 1)
            if want > cap:
                log("WARN", f"the host binds: this filter needs {want} "
                            f"workers and the machine offers {cap}; the "
                            f"device will wait on the pool (back-pressure) "
                            f"and every [STATUS] line will say so")
                want = cap
        have = self.workers is not None and (self.pool is not None
                                             or self.workers == 1)
        if have and (want == self.workers
                     or (want < self.workers and 2 * want > self.workers)):
            return self.workers
        if self.pool is not None:
            self.pool.shutdown(wait=True, cancel_futures=True)
            self.pool = None
        self.workers = want
        if inline:
            log("STAGE", f"classification inline in the main thread ({how})")
            return want
        self.pool = _pool_factory(want)
        t_ramp = time.time()
        up = _pool.ramp(self.pool, want, ramp_s=self.args.worker_ramp)
        log("STAGE", f"classification pool: {up} workers ({how}), ramped "
                     f"one at a time at {self.args.worker_ramp:.2f} s in "
                     f"{time.time() - t_ramp:.1f} s, below-normal priority")
        return want

    def _backpressure(self, inflight):
        if len(inflight) <= BACKLOG_LAUNCHES:
            return
        t0 = time.perf_counter()
        while len(inflight) > BACKLOG_LAUNCHES:
            _cur, parts = inflight[0]
            for _ks, f in parts:
                f.result()
            self._drain(inflight, block=False)
        self._hostwait += time.perf_counter() - t0
        if not self._hostbound_logged:
            self._hostbound_logged = True
            log("WARN", f"host-bound: the classification pool ({self.workers} "
                        f"workers) is not keeping up with the device, which "
                        f"now waits on it ({BACKLOG_LAUNCHES} launches of "
                        f"back-pressure); the [STATUS] line carries the "
                        f"fraction of wall clock spent waiting")

    def _drain(self, inflight, block):
        # a run the frontier has already settled the successor of is
        # counted only, at every frontier this segment can reach (it only
        # rises, at the segment's end): COUNT it here rather than holding
        # its value to the segment's end
        frontier = self.frontier()
        known = self.known()
        while inflight:
            cur, parts = inflight[0]
            if not block and not all(f.done() for _ks, f in parts):
                break
            inflight.popleft()
            for ks, f in parts:
                for k, r in zip(ks, f.result()):
                    self.survivors += 1
                    kind = event_kind(self.fam, r, frontier, known)
                    if kind == "CENSUS":
                        p = ref.index_of(self.fam, r)
                        self.census[p] = self.census.get(p, 0) + 1
                    elif kind is not None:
                        self.pending.append((k, r))
            if cur[1]:
                self.j, self.u = cur
            else:
                self.u = 0
                self._period_done = True

    # ---------------------------------------------------------------- loop
    def run(self):
        target = int(self.args.to or cpu.k_ceil(self.filter_n(), self.fam))
        log("STAGE", f"campaign {self.key}")
        log("STAGE", device_report(self.eng.bytes_held()))
        cfg = self.eng.config()
        log("STAGE",
            f"sweeping the {self.term} line to {target:.4g}; {self.oeis} "
            f"({ref.FAMILIES[self.fam]['forms']}) filter {self.nl} = {self.filter_n()} "
            f"({ref.nforms(self.fam, self.filter_n())} conditions); wheel W = "
            f"{self.eng.W:,} in the class {_class_str(self.eng)} "
            f"({self.eng.R:,} residues a period, "
            f"{self.eng.R1} x {self.eng.R2} x {self.eng.R3}"
            + (f" x {len(self.eng.classes)} classes"
               if len(self.eng.classes) > 1 else "")
            + f", {100.0 * self.eng.density():.6f}% "
            f"of the line); a segment is {self.eng.seg_periods} periods "
            f"({self.eng.seg_periods * self.eng.W:.4g} of line) in "
            f"{self.eng.launches_per_segment} launches of "
            f"{cfg['cand_per_launch']:.3g} candidates; the sieve runs to "
            f"{self.eng.q2} and the device Fermat-tests the first "
            f"{len(self.eng.prp_forms)} conditions of every survivor; the "
            f"sweep's floor is {self.term} = {self.x_start():,}; resume at "
            f"period {self.j}, launch {self.u} ({self.term} = "
            f"{self.u_progress(self.j, self.u):,})")
        preds = model.predictions(self.fam, self.frontier(), self.frontier_k(),
                                  n_ahead=3,
                                  ceiling=cpu.k_ceil(self.filter_n(), self.fam))
        for n, qs in sorted(preds.items()):
            log("STAGE", "  a(%d): %s" % (n, "  ".join(
                "%s %.4g" % (q, v) for q, v in qs.items())))
        log("STAGE", "the heartbeat carries TWO numbers: 'swept to' is the "
                     "point on the line below which EVERY candidate above "
                     "the floor has been tested, and it advances one whole "
                     "segment (%.4g of line) at a time; 'periods .. X%%' is "
                     "progress THROUGH the segment being worked, whose "
                     "candidates arrive out of numerical order."
                     % (self.eng.seg_periods * self.eng.W))
        if len(self.eng.classes) > 1:
            log("STAGE", f"the unit holds a SPLIT prime, so {_class_str(self.eng)} "
                         f"are swept one after another inside every window of "
                         f"{self.eng.seg_periods} periods "
                         f"({self.eng.per_class:,} launches a class); 'swept "
                         f"to' advances only when the LAST class closes the "
                         f"window, and [STATUS] names the class being worked")
        self.check_proof_crossing(self.swept_k())
        self.size_pool()
        self.hb.mark(self.u_progress(self.j, self.u))
        self.hb.start(self.status_line)
        shutdown.on_interrupt(self._on_interrupt)
        stop_now = False
        self._plog_t = time.time()
        try:
            if self.cover_zone():
                self.follow_frontier(self.boundary * self.eng.W)
                stop_now = bool(self.args.stop_on_discovery)
                self.save()
            forms = filter_forms(self.fam, self.filter_n())
            while self.swept_k() < target and not stop_now:
                if self._stop_n is not None and self.filter_n() >= self._stop_n:
                    log("STAGE", f"drill bound: this drill campaign stops "
                                 f"before the filter for a({self.filter_n()})")
                    break
                j1 = self.segment_end()
                if j1 <= self.j:
                    break
                self.hb.doing(f"sieving periods [{self.j}, {j1}) "
                              f"[{self.j * self.eng.W:.4g}, "
                              f"{j1 * self.eng.W:.4g})")
                inflight = collections.deque()
                self._period_done = False
                since = 0
                capping = False
                it = self.eng.sweep(self.j, j1, u_from=self.u,
                                    k_min=self.k_min())
                for jn, un, surv in it:
                    inflight.append(((jn, un), _submit(self.pool, forms, surv)))
                    self._drain(inflight, block=False)
                    self._backpressure(inflight)
                    since += 1
                    if since >= CKPT_LAUNCHES and un and self.save_due():
                        since = 0
                        self.hb.mark(self.u_progress(self.j, self.u))
                        self.save()
                    if self.args.gpu_yield_ms:
                        time.sleep(self.args.gpu_yield_ms / 1000.0)
                    if un == 0:
                        break
                    if self._cap_wanted():
                        # an a(n)-level value is pending: stop launching,
                        # let the pool finish what is in flight, and cap
                        capping = True
                        break
                it.close()
                self.hb.doing(f"classifying the tail of periods "
                              f"[{self.j}, {j1})")
                self._drain(inflight, block=True)
                if capping and not self._period_done:
                    if self._apply_cap():
                        hook = getattr(self, "_drill_after_cap", None)
                        if hook is not None:       # the cap drill's interrupt
                            hook()
                    continue          # the window goes on, to segment_end()
                held = len(self.pending)
                # UNDER A CAP only the line below it was swept in every
                # class: a value seen above it is not settled here (the
                # next filter, or the next window, sweeps it again)
                cap_end = (int(self.cap["j1"]) * int(self.eng.W)
                           if self.cap else None)
                above = (sum(1 for k, _r in set(self.pending) if k >= cap_end)
                         if cap_end is not None else 0)
                found_now = False
                # A RUN AT THE CLASSIFICATION'S CAP IS "AT LEAST THAT LONG":
                # the pool reads runs to the filter plus RUN_AHEAD pairs, and
                # a find among the pending values moves the frontier before
                # the values after it are classified -- so a later value
                # stored at the old cap, whose true run passes the new
                # frontier, would be counted as census and lost.  Every
                # pending value at or past the cap the segment was swept
                # under is re-read uncapped by the oracle first (a drill
                # reads no further than the index it was opened for).
                cap0 = self.run_cap()
                read_to = (cpu.n_max(self.fam) if self._stop_n is None
                           else max(cap0, int(self._stop_n) - 1))
                # a value seen twice (the partial residue a cap re-sweeps)
                # is settled once
                for k, r in sorted(set(self.pending)):
                    if cap_end is not None and k >= cap_end:
                        continue
                    if ref.index_of(self.fam, r) >= cap0:
                        r = ref.run_length(self.fam, k, read_to)
                    if self.handle(k, r):
                        found_now = True
                self.pending = []
                j_lo = self.j
                self.j, self.u = j1, 0
                self.boundary = self.j
                capped, self.cap = self.cap, None
                self._plog_n += 1
                if found_now or capped or \
                        time.time() - self._plog_t >= PERIOD_LOG_S:
                    log("STAGE",
                        f"periods [{j_lo}, {j1}) "
                        f"complete: swept to {self.swept_k():,} "
                        f"(+{(j1 - j_lo) * self.eng.W:.4g} of "
                        f"line; {held} value{'' if held == 1 else 's'} one "
                        f"{unit_word(self.fam)} short of the frontier or past "
                        f"it classified in "
                        f"numerical order, the census counted as it came"
                        + (f"; the window was CAPPED at the proved witness "
                           f"{self.term} = {int(capped['x']):,}, and {above} "
                           f"value{'' if above == 1 else 's'} seen above the "
                           f"cap {'is' if above == 1 else 'are'} left to the "
                           f"sweep that covers it" if capped else "")
                        + (f"; {self._plog_n} segments closed since the last "
                           f"such line" if self._plog_n > 1 else "") + ")")
                    self._plog_t, self._plog_n = time.time(), 0
                if capped and not found_now:
                    # cannot happen (the witness is a(n)-level and below the
                    # cap); if it did, the next window must not run narrow
                    log("ALARM", f"the window capped at {capped} closed "
                                 f"without settling a find; the campaign "
                                 f"engine is rebuilt at full width")
                    self.eng = self._build_engine(self.filter_n())
                if found_now:
                    self.follow_frontier(self.boundary * self.eng.W)
                    forms = filter_forms(self.fam, self.filter_n())
                    stop_now = bool(self.args.stop_on_discovery)
                self.hb.mark(self.swept_k())
                self.check_rungs(self.swept_k())
                self.check_proof_crossing(self.swept_k())
                if found_now or self.save_due():
                    self.save()
                else:
                    self.mark_boundary()
                if stop_now:
                    log("STAGE", "stopping on discovery "
                                 "(--stop-on-discovery): THIS run confirmed "
                                 "a frontier-extending find")
        finally:
            self.hb.stop()
            if self.pool is not None:
                self.pool.shutdown(wait=False, cancel_futures=True)
        landed = self.save()
        log("STAGE", f"campaign stopped at {self.term} = {self.swept_k():,} "
                     f"({self.discoveries} find(s) this campaign; checkpoint "
                     f"{'written' if landed else 'DEFERRED -- held open'})")
        return 0

    def _on_interrupt(self):
        snap = self._snapshot or self.state()
        if self.save_boundary():
            return (f"checkpoint written at the last classified launch: "
                    f"period {int(snap['j'])}, u = {int(snap['u'])}, swept "
                    f"to {self.term} = {int(snap['k']):,} ({self.ckpt})")
        return (f"{self.ckpt} is held open by another process, so THIS "
                f"boundary (period {int(snap['j'])}, u = {int(snap['u'])}) "
                f"was not written; the run resumes from the last save that "
                f"landed")


# --------------------------------- selftest ---------------------------------

def _event_cases():
    """All four outcomes of the taxonomy, on this project's mathematics,
    in FORMS against a frontier INDEX: at filter n = 7 of A069179 (frontier
    6) a full run is 14 forms (or 15: a pair and a form), one short is 12 or
    13; at filter 9 of A066081 (frontier 8) a full run is 18, one short 16 or
    17; the census floor is 3 pairs = 6 forms.  A049500 at n = 16 (17 forms:
    p and sixteen shifts; census from index 5 = 6 forms), A124116 at n = 17
    (17 forms; census from 6), and A341217 at k = 7, whose runs are EXACT:
    a chain of 8 pairs settles a(8) alone, and one of 6 pairs is NEAR."""
    return [((FA, 14, 6), "DISCOVERY"),
            ((FA, 15, 6), "DISCOVERY"),
            ((FA, 17, 6), "DISCOVERY"),      # a long run settles two at once
            ((FA, 12, 6), "NEAR"),
            ((FA, 13, 6), "NEAR"),           # six pairs and a form: still NEAR
            ((FA, 11, 6), "CENSUS"),
            ((FA, 6, 6), "CENSUS"),
            ((FA, 5, 6), None),
            ((FA, 0, 6), None),
            ((FB, 18, 8), "DISCOVERY"),
            ((FB, 16, 8), "NEAR"),
            ((FB, 7, 8), "CENSUS"),
            ((FB, 4, 8), None),
            (("A049500", 17, 15), "DISCOVERY"),
            (("A049500", 16, 15), "NEAR"),
            (("A049500", 6, 15), "CENSUS"),
            (("A049500", 5, 15), None),
            (("A124116", 17, 16), "DISCOVERY"),
            (("A124116", 16, 16), "NEAR"),
            (("A124116", 6, 16), "CENSUS"),
            (("A124116", 5, 16), None),
            (("A341217", 14, 6), "DISCOVERY"),
            (("A341217", 16, 6), "DISCOVERY"),   # exact: settles a(8) alone
            (("A341217", 12, 6), "NEAR"),
            (("A341217", 6, 6), "CENSUS"),
            (("A341217", 5, 6), None)]


# The canaries: published terms a mini-hunt reaches from the index's floor
# in seconds, each in its forced class: A341217's a(5) and a(6) from its
# definition's floor (exact runs: the published terms re-derived as the
# FIRST chains of exactly five and six pairs), A049500's a(12), A124116's
# a(13) -- which is a(12), found AT its floor (inclusive) -- and A354456's
# a(12).
_CANARIES = ((FA, 5, 2310), (FA, 6, 30030), (FB, 7, 30030), (FB, 8, 30030),
             ("A341217", 5, 462), ("A341217", 6, 462), ("A049500", 12, 6),
             ("A124116", 13, 14), ("A354456", 12, 42))


def _stage_forms(fam, n):
    """How many leading forms of index n the device Fermat stage can form
    (its constants under 2^32): all of them, but on A124116 those up to
    10^9."""
    k = 0
    for a, b in ref.forms(fam, n):
        if a >= 1 << 32 or abs(b) >= 1 << 32:
            break
        k += 1
    return k


def _canary_hunt():
    """The stream must organically rediscover published terms, in every
    family, from the index's floor (inclusive), so FIRST is a claim about
    the line -- an exact-run first on A341217."""
    hits_all = []
    for fam, n, unit in _CANARIES:
        if cpu.forced_unit(n, fam) != unit:
            return False, f"CANARY FAIL: {fam} n = {n} forces {cpu.forced_unit(n, fam)}, not {unit}"
        want = ref.KNOWN[fam][n]
        q2 = 4096
        nf = ref.nforms(fam, n)
        rn = n + 1 if ref.exact(fam) else n

        def at(r):
            p = ref.index_of(fam, r)
            return p == n if ref.exact(fam) else p >= n
        # the device Fermat stage on every form it can form: what reaches the
        # host is a superset of every value whose run reaches the full form
        # count
        eng = gpu.GpuEngine(n, fam, p1=23, p2=37, p3=None, q2=q2,
                            unit=unit, prp=_stage_forms(fam, n))
        lo = x_floor(fam, n, ref.KNOWN[fam].get(n - 1, 0))
        pre = [x for x, r in cpu.prefix_hits(fam, n, q2, floor=nf, read_n=rn)
               if x >= lo and at(r)]
        if pre and min(pre) < want:
            return False, f"CANARY FAIL: {fam} n={n}: the zone holds {min(pre)}"
        start = max(lo, cpu.k_floor(q2, n, fam) + 1)
        ceng = cpu.CpuEngine(n, fam, q2=q2)
        surv = eng.survivors_j(start // eng.W, want // eng.W + 1, k_min=start)
        hits = [int(k) for k in surv if at(ceng.run_length(int(k), read_n=rn))]
        if not hits or min(hits) != want:
            return False, (f"CANARY FAIL: {fam} index n={n} unit={unit} "
                           f"found {min(hits) if hits else None}, "
                           f"expected a({n}) = {want}")
        hits_all.append(f"{fam} a({n}) (class {eng.r0} mod {unit})")
        del eng
    _free_device_pool()
    return True, ("canary ok: the GPU stream rediscovered " +
                  ", ".join(hits_all) + " as FIRST occurrences from each "
                  "index's floor (A341217's from its definition's floor, as "
                  "exact chains), in class space, every family, through the "
                  "device Fermat stage on every form it can form")


def _protocol_drill():
    """The discovery protocol, tested in BOTH directions, on every family:
    the published frontier term accepted at its true run with a factor
    witness for the stopper; a run one pair (two forms) too long, a run one
    FORM too long (the stopper would be prime), the previous term
    mislabelled, and a one-short claim all rejected."""
    rows = []
    for fam in ref.FAMILIES:
        top = max(ref.KNOWN[fam])
        x = ref.KNOWN[fam][top]
        run = ref.run_length(fam, x, top + 2)
        ok, legs, stop = verify(x, run, fam, top)
        if not ok or stop["i"] != run or stop["factor"] is None:
            return False, (f"PROTOCOL FAIL: genuine a({top}) = {x} ({fam}) at its "
                           f"run {run} rejected: {legs} {stop}")
        if stop["value"] % stop["factor"] or stop["factor"] in (1, stop["value"]):
            return False, f"PROTOCOL FAIL: {fam}: the witness is not a factor"
        if stop["exp"] != top + (0 if fam == FA else 1):
            return False, f"PROTOCOL FAIL: {fam}: the stopper's exponent is {stop['exp']}"
        for bad_run, why in ((run + 2, "one pair too long"),
                             (run + 1, "one form too long")):
            bad, legs_b, _ = verify(x, bad_run, fam, top + 1)
            if bad:
                return False, (f"PROTOCOL FAIL: fake run-{bad_run} claim ({why}) at "
                               f"{x} ({fam}) ACCEPTED ({legs_b})")
        fake, _lc, _ = verify(ref.KNOWN[fam][top - 1], run, fam, top)
        if fake:
            return False, f"PROTOCOL FAIL: {fam}: a({top - 1}) accepted as a run-{run}"
        short, _ls, _ = verify(x, run - 1, fam, top, witness=False)
        if short:
            return False, f"PROTOCOL FAIL: {fam}: a({top}) accepted one form short"
        rows.append(f"{fam} a({top}) at run {run_words(fam, run)} ("
                    f"stopper {condition(fam, run)} = {stop['factor']} x ...)")
    return True, ("protocol ok, every family: " + "; ".join(rows) +
                  " -- accepted with a factor witness; a run one pair too "
                  "long, one form too long (the stopper is prime), the "
                  "previous term mislabelled and a one-form-short claim all "
                  "rejected")


def _ceiling_drill():
    """Every ceiling RAISES rather than computing, on both families."""
    raised = []
    for fam, n, unit in ((FA, 7, 30030), (FB, 9, 570570)):
        eng = gpu.GpuEngine(n, fam, p1=23, p2=None, p3=None, q2=1024, unit=unit)
        ceil = cpu.k_ceil(n, fam)
        try:
            eng.sweep(ceil // eng.W - 1, ceil // eng.W + 2)
            return False, f"CEILING FAIL: {fam}: the GPU engine swept past k_ceil"
        except ValueError:
            raised.append(f"gpu k_ceil ({fam})")
        try:
            eng.sweep(0, 2)
            return False, f"CEILING FAIL: {fam}: the GPU engine swept period 0 unclipped"
        except ValueError:
            raised.append(f"gpu floor ({fam})")
        try:
            eng.sweep(0, 2, k_min=cpu.k_floor(1024, n, fam))
            return False, f"CEILING FAIL: {fam}: a clip AT the floor was accepted"
        except ValueError:
            raised.append(f"gpu k_min <= floor ({fam})")
        c = cpu.CpuEngine(n, fam, q2=1024)
        try:
            c.survivors(cpu.k_floor(1024, n, fam) + 1, ceil + 10)
            return False, f"CEILING FAIL: {fam}: the CPU engine swept past k_ceil"
        except ValueError:
            raised.append(f"cpu k_ceil ({fam})")
        try:
            c.survivors(cpu.k_floor(1024, n, fam), cpu.k_floor(1024, n, fam) + 10 ** 5)
            return False, f"CEILING FAIL: {fam}: the CPU engine swept at the floor"
        except ValueError:
            raised.append(f"cpu floor ({fam})")
        if cpu.k_ceil(n, fam) != ceiling.K_CEIL or not cpu.k_proof(n, fam) < ceil:
            return False, f"CEILING FAIL: {fam}'s ceiling is not huntlib's K_CEIL"
        jc = ceil // eng.W
        eng._check_window(jc - 1, jc, None)
        try:
            eng._check_window(jc, jc + 1, None)
            return False, "CEILING FAIL: the first period past the ceiling was accepted"
        except ValueError:
            raised.append(f"gpu k_ceil tight to one period ({fam})")
    try:
        gpu.wheel(3, FA, 59, unit=6)
        return False, "CEILING FAIL: an oversized flat wheel was built"
    except ValueError:
        raised.append("wheel RES_MAX")
    try:
        gpu.GpuEngine(5, FA, p1=37, p2=None, p3=None, q2=4096, unit=30)
        return False, "CEILING FAIL: a first-level modulus past u32 was built"
    except ValueError:
        raised.append("W1 < 2^32")
    # the residue list holds NRES_MAX kills a prime and a prime can kill up
    # to 2n: the first index past n_max (65: 130 > 128) is refused
    n = cpu.n_max(FA) + 1
    if ref.maxkills(FA, n) <= gpu.NRES_MAX:
        return False, f"CEILING FAIL: A069179 n = {n} fits the residue list"
    try:
        gpu.GpuEngine(n, FA, p1=29, p2=None, p3=None, q2=1024,
                      unit=cpu.forced_unit(n, FA))
        return False, "CEILING FAIL: a filter whose kills overflow the tail's residue list was accepted"
    except ValueError:
        raised.append(f"maxkills <= NRES_MAX (A069179 n = {n})")
    for fam, n, unit in ((FA, 7, 2 * 30030), (FA, 7, 17 * 30030),
                         (FB, 9, 23 * 570570), (FB, 9, 4), (FA, 7, 67)):
        try:
            gpu.GpuEngine(n, fam, p1=23, p2=None, p3=None, q2=1024, unit=unit)
            return False, f"CEILING FAIL: unit {unit}, which nothing forces on {fam} n = {n}, was accepted"
        except ValueError:
            raised.append(f"unit {unit} refused ({fam})")
    try:
        gpu.GpuEngine(9, "A000001", p1=13, p2=None, p3=None, q2=1024)
        return False, "CEILING FAIL: an unknown family was accepted"
    except KeyError:
        raised.append("family")
    return True, ("ceiling ok: %s all raise rather than compute" %
                  ", ".join(raised))


_BLS_ROUTES = ("bls75-thm1", "bls75-thm5", "bls75-thm15")


def _check_cert(c, N, label, routes=None):
    if c is None or c.get("proof") not in _BLS_ROUTES:
        return False, (f"{label}: not proved by a BLS75 route "
                       f"({c and c.get('proof')})")
    if routes is not None and c.get("proof") not in routes:
        return False, f"{label}: proved by {c.get('proof')}, not {routes}"
    if int(c["N"]) != N:
        return False, f"{label}: the proof is not about the value"
    ok, why = certificate.verify(c)
    if not ok:
        return False, f"{label}: does not re-verify: {why}"
    if certificate.verify(dict(c, N=N + 2))[0]:
        return False, f"{label}: verified for a neighbouring N"
    if certificate.verify({"proof": "deterministic-mr", "N": N})[0]:
        return False, f"{label}: a bare deterministic-MR claim past the bound passed"
    return True, ""


# The heights the A066081 route is measured at: the day-long filter (a(10)
# near 3e27) and the ceiling.
_FB_CERT_HEIGHTS = (10 ** 27, 10 ** 40)
_FB_CERT_SAMPLES = 8


def _certificate_drill():
    """A discovery past the proof crossing is PROVED on its own structure.
    A069179: every value of the published a(6) (under the bound: deterministic
    Miller-Rabin), then AT THE CEILING a term X = 570570 * p near 1e40 whose
    prime factor p is past the deterministic bound, with X + 1 prime proved
    by Theorem 1 and 2X' - 1 prime proved by Theorem 15, the subproof for p
    exercised and shown unstrippable.  A066081: the structureless route --
    huntlib's bounded search on m +- 2^j -- proves every sampled prime value
    at the day-long filter's height (1e27) and its success rate at the
    ceiling is MEASURED and reported (rule 5h: a lower ceiling needs a
    measurement, and this is it)."""
    parts = []
    t0 = time.time()
    fam, n = FA, 6
    x = ref.KNOWN[fam][n]
    run = ref.run_length(fam, x, n + 1)
    certs, unproved = certify_run(x, run, fam, n)
    if unproved or len(certs) != run or any(c.get("proof") != "deterministic-mr"
                                             for c in certs.values()):
        return False, f"CERTIFICATE FAIL: A069179 a(6)'s {run} values: {unproved}"
    parts.append(f"A069179 a(6)'s {run} values deterministic under the bound")
    # AT THE CEILING: X = 570570 * p with p a prime past the deterministic
    # bound whose p - 1 is smooth (so p itself is proved by Theorem 1 one
    # level down), and X + 1 prime (Theorem 1) -- then another X' of the
    # same shape with 2X' - 1 prime (Theorem 15)
    base = 2 ** 56 * 3 ** 28                   # 1.65e30: past the bound, smooth
    unit = 570570
    found = {}
    for c in range(1, 4000000):
        p = base * c + 1
        xv = unit * p
        if xv >= ceiling.K_CEIL:
            break
        if not sprp_base2(p) or not isprime(p):
            continue
        if "plus" not in found and isprime(xv + 1):
            found["plus"] = (xv, p)
        if "minus" not in found and isprime(2 * xv - 1):
            found["minus"] = (xv, p)
        if len(found) == 2:
            break
    if len(found) < 2:
        return False, "CERTIFICATE FAIL: no X of the ceiling drill's shapes"
    for which, form, route in (("plus", (1, 1), "bls75-thm1"),
                               ("minus", (2, -1), "bls75-thm15")):
        xv, p = found[which]
        fx = term_factors(xv)
        if p not in fx or p < MR_VALID_BELOW:
            return False, "CERTIFICATE FAIL: the ceiling drill's term lacks its big prime"
        N = ref.value(form, xv)
        proof = certify_value(N, FA, form, fx)
        ok, why = _check_cert(proof, N, f"{ref.form_text(FA, 1 if which == 'plus' else 2)} at X = {xv:.4g}", (route,))
        if not ok:
            return False, "CERTIFICATE FAIL (at the ceiling): " + why
        if not proof.get("subproofs"):
            return False, f"CERTIFICATE FAIL: the {route} ceiling certificate carries no subproof"
        if certificate.verify({a_: b_ for a_, b_ in proof.items()
                               if a_ != "subproofs"})[0]:
            return False, "CERTIFICATE FAIL: a proof stripped of its subproof verified"
        parts.append(f"{ref.form_text(FA, 1 if which == 'plus' else 2)} at X = "
                     f"{xv:.4g} ({len(str(N))} digits) by {route} with a subproof "
                     f"for the {len(str(p))}-digit prime factor of X, which cannot "
                     f"be stripped")
    # A066081: the structureless route, at the day-long height and at the
    # ceiling, on prime values m +- 2^j of the shape the campaign meets
    import random as _random
    rng = _random.Random(20261026)
    rates = []
    for height in _FB_CERT_HEIGHTS:
        proved = tried = 0
        while tried < _FB_CERT_SAMPLES:
            m = height + rng.randrange(0, 10 ** 12) * 570570 + 285285
            j = rng.randrange(1, 11)
            N = m + (1 << j) * (1 if tried % 2 else -1)
            if N < MR_VALID_BELOW or not isprime(N):
                continue
            tried += 1
            proof = certify_value(N, FB, (1, (1 << j) * (1 if tried % 2 else -1)), {})
            if proof is not None:
                ok, why = _check_cert(proof, N, f"m -+ 2^{j} at m = {m:.3g}")
                if not ok:
                    return False, "CERTIFICATE FAIL (A066081): " + why
                proved += 1
        rates.append((height, proved, tried))
        if height == _FB_CERT_HEIGHTS[0] and proved < tried:
            return False, (f"CERTIFICATE FAIL: A066081's bounded route proved "
                           f"{proved} of {tried} values at {height:.0e}, the "
                           f"day-long filter's height")
    parts.append("A066081's structureless route: " + ", ".join(
        f"{p}/{t} values proved at m ~ {h:.0e}" for h, p, t in rates))
    # A341217: the same route with 5 for 2 and p(1) + 1 for X.  a(6)'s twelve
    # values are under the bound; AT THE CEILING B = p(1) + 1 = 462 * P with
    # P a prime past the deterministic bound (P - 1 smooth), p(1) + 2 = B + 1
    # proved by Theorem 1 and p(2) = 5*B - 1 by Theorem 15, with the subproof
    # for P exercised and shown unstrippable
    fam = "A341217"
    x = ref.KNOWN[fam][6]
    run = ref.run_length(fam, x, 7)
    certs, unproved = certify_run(x, run, fam, 6)
    if unproved or len(certs) != run or any(c.get("proof") != "deterministic-mr"
                                             for c in certs.values()):
        return False, f"CERTIFICATE FAIL: A341217 a(6)'s {run} values: {unproved}"
    found5 = {}
    for c in range(1, 4000000):
        P = base * c + 1
        B = 462 * P
        if B >= ceiling.K_CEIL:
            break
        if not sprp_base2(P) or not isprime(P):
            continue
        if "plus" not in found5 and isprime(B + 1):
            found5["plus"] = (B, P)
        if "minus" not in found5 and isprime(5 * B - 1):
            found5["minus"] = (B, P)
        if len(found5) == 2:
            break
    if len(found5) < 2:
        return False, "CERTIFICATE FAIL: no p(1) + 1 of the ceiling drill's shapes"
    for which, i, route in (("plus", 1, "bls75-thm1"), ("minus", 2, "bls75-thm15")):
        B, P = found5[which]
        form = ref.forms(fam, 2)[i]
        N = ref.value(form, B - 1)
        fx = term_factors(cert_base(fam, B - 1))
        proof = certify_value(N, fam, form, fx)
        ok, why = _check_cert(proof, N, f"{ref.form_text(fam, i)} at p(1) = "
                                        f"{B - 1:.4g}", (route,))
        if not ok:
            return False, "CERTIFICATE FAIL (A341217, at the ceiling): " + why
        if not proof.get("subproofs"):
            return False, f"CERTIFICATE FAIL: A341217's {route} certificate carries no subproof"
        if certificate.verify({a_: b_ for a_, b_ in proof.items()
                               if a_ != "subproofs"})[0]:
            return False, "CERTIFICATE FAIL: A341217's proof stripped of its subproof verified"
        parts.append(f"A341217 {ref.form_text(fam, i)} at p(1) = {B - 1:.4g} "
                     f"({len(str(N))} digits) by {route} with a subproof for "
                     f"the {len(str(P))}-digit prime factor of p(1)+1")
    # A049500, A124116, A354456: the structureless route at each family's
    # day-long height (its a(21) median: 5e25 on A124116, 1e25 on A354456;
    # A049500's, 1.5e23, is under the deterministic bound, where the
    # classification is itself the proof, so it is sampled just past the
    # crossing), on prime values of its own forms
    for fam, height, shifts in (("A049500", 10 ** 25, (4, 4 ** 16, 4 ** 21)),
                                ("A124116", 5 * 10 ** 25, (10, 10 ** 9, 10 ** 21)),
                                ("A354456", 10 ** 25, (-5, -(5 ** 13), -(5 ** 21)))):
        proved = tried = draws = 0
        while tried < 2:
            draws += 1
            if draws > 20000:
                return False, f"CERTIFICATE FAIL: no prime {fam} value near {height:.0e}"
            xv = height + rng.randrange(0, 10 ** 12)
            sh = shifts[rng.randrange(0, len(shifts))]
            N = xv + sh
            if N < MR_VALID_BELOW or not isprime(N):
                continue
            tried += 1
            proof = certify_value(N, fam, (1, sh), {})
            ok, why = _check_cert(proof, N, f"{fam} value {N:.3g}")
            if not ok:
                return False, f"CERTIFICATE FAIL ({fam} at {height:.0e}): " + why
            proved += 1
        parts.append(f"{fam}'s structureless route {proved}/{tried} at "
                     f"{TERM(fam)} ~ {height:.0e}")
    parts.append(f"{time.time() - t0:.1f} s in all")
    return True, "certificates ok: " + "; ".join(parts)


def _resume_drill():
    """A split sweep must equal the unsplit sweep, exactly, across the seams
    a real interrupt leaves: a period boundary, the (j, u) sub-period
    cursor, and the clipped first period -- on both families' engine
    shapes in class space, the Fermat stage on and off."""
    total = 0
    for lab, fam, n, kw, x_at, span, cut in (
            ("one-level", FA, 4, dict(p1=17, p2=None, p3=None, q2=512, unit=210),
             10 ** 13, 300, 117),
            ("two-level", FA, 7, dict(p1=19, p2=31, p3=None, q2=512,
                                      unit=30030, pb=32),
             10 ** 16, 30, 11),
            ("three-level", FB, 10, dict(p1=23, p2=31, p3=41, q2=1024,
                                         unit=570570, pb=32),
             10 ** 18, 100, 37),
            ("Fermat stage", FA, 4, dict(p1=13, p2=23, p3=None,
                                         q2=2048, pb=32, prp=1, unit=210),
             10 ** 13, 60, 23)):
        eng = gpu.GpuEngine(n, fam, **kw)
        j0 = eng.j_of(x_at)
        whole = eng.survivors_j(j0, j0 + span)
        split = (eng.survivors_j(j0, j0 + cut)
                 + eng.survivors_j(j0 + cut, j0 + span))
        if not whole:
            return False, f"RESUME FAIL: {lab} window is empty -- vacuous"
        if sorted(whole) != sorted(split):
            return False, (f"RESUME FAIL: {lab}: {len(whole)} whole vs "
                           f"{len(split)} split")
        total += len(whole)
    # THE (j, u) SEAM, in the segment that starts at the clipped first
    # period and in an ordinary one, both families
    for eng, j0s in ((gpu.GpuEngine(7, FA, p1=19, p2=29, p3=37, q2=1024,
                                    nu=4, pb=32, unit=30030),
                      ((lambda e: e.j_of(9 * 10 ** 15), None), (lambda e: 0, 10 ** 6))),
                     (gpu.GpuEngine(10, FB, p1=23, p2=31, p3=41, q2=1024,
                                    nu=8, unit=570570, pb=32),
                      ((lambda e: e.j_of(10 ** 18), None),
                       (lambda e: 0, 10 ** 6)))):
        nl = eng.launches_per_segment
        if nl < 4:
            return False, "RESUME FAIL: the seam engine has no sub-segment cursor"
        seg = eng.seg_periods
        for jf, k_min in j0s:
            j0 = jf(eng)
            whole = sorted(eng.survivors_j(j0, j0 + seg, k_min=k_min))
            if not whole:
                return False, (f"RESUME FAIL: the (j, u) seam window is empty "
                               f"({eng.fam}, period {j0})")
            for cut in (1, 3, nl - 1):
                part, stopped = [], 0
                for _, un, sv in eng.sweep(j0, j0 + seg, k_min=k_min):
                    part.extend(sv)
                    stopped = un
                    if un == 0 or un >= cut:
                        break
                if stopped:
                    for _, _, sv in eng.sweep(j0, j0 + seg, u_from=stopped,
                                              k_min=k_min):
                        part.extend(sv)
                if sorted(part) != whole:
                    return False, (f"RESUME FAIL: the (j, u) seam at u = "
                                   f"{stopped} ({eng.fam}, period {j0}) "
                                   f"loses or repeats values: {len(part)} vs "
                                   f"{len(whole)}")
            total += len(whole)
    return True, (f"resume ok: split sweep == unsplit sweep on one-, two- and "
                  f"three-level wheels in the classes 0 (mod 210), 0 (mod "
                  f"30030) and 285,285 (mod 570,570), and with the Fermat "
                  f"stage on; across the (j, u) sub-segment seam on A069179 "
                  f"n = 7 and A066081 n = 10, and inside the clipped first "
                  f"segment on both ({total} survivors across the seams)")


def _cap_cursor_drill():
    """THE WINDOW CAP LOSES NOTHING BELOW IT AND CLAIMS NOTHING ABOVE IT: on a
    short wheel at A066081 n = 10 in the split plan's three classes (wide
    record, one third-level residue a launch, four launches a residue), a
    window swept to a launch cursor u on the full engine and then on the
    NARROW engine from cap_cursor(u) to a cap of P periods reports exactly the
    uncapped window's survivors below the cap -- at seams inside a residue,
    across residues, at a class boundary and one launch before the end --
    and the narrow engine reports nothing at or above the cap."""
    fam, n = FB, 10
    unit, classes = plan_for(fam, n)[:2]
    short = ((29, 37, 41), (17, 31), (67,))
    full = gpu.ClassEngine(n, fam, classes, unit=unit, p1=short[0],
                           p2=short[1], p3=short[2], q2=4096, pb=96,
                           seg_cap=96, nu=1, tchunk=1024, wide=True)
    if not cap_eligible(full):
        return False, "CAP FAIL: the drill's full engine is not cap-eligible"
    C, L = len(full.classes), int(full.per_class)
    ntc = -(-int(full.R1) // int(full.tchunk))
    if ntc < 3 or C < 2:
        return False, f"CAP FAIL: {ntc} launches a residue, {C} classes: no seams"
    W = int(full.W)
    j0 = 10 ** 24 // W + 1
    whole = full.survivors_j(j0, j0 + 96)
    narrows, checks, kept = {}, 0, 0
    for P in (1, 40, 95):
        lim = (j0 + P) * W
        want = {k for k in whole if k < lim}
        if not want:
            return False, f"CAP FAIL: no survivor below a {P}-period cap: vacuous"
        pb = CAP_WIDTH_STEP * -(-P // CAP_WIDTH_STEP)
        ne = narrows.get(pb)
        if ne is None:
            ne = narrows[pb] = narrow_engine(full, pb)
            if not cap_eligible(ne) or int(ne.seg_periods) != pb \
                    or ne.W != full.W or tuple(ne.classes) != tuple(full.classes):
                return False, f"CAP FAIL: the {pb}-period engine is not the full one narrowed"
        for cut in (1, ntc - 1, ntc + 1, L, 2 * L + 5, C * L - 1):
            pre, stopped = [], 0
            for _, un, sv in full.sweep(j0, j0 + 96):
                pre.extend(sv)
                stopped = un
                if un == 0 or un >= cut:
                    break
            if stopped == 0:
                return False, f"CAP FAIL: the cut at {cut} closed the window"
            u2 = cap_cursor(full, ne, stopped)
            post = []
            for _, _, sv in ne.sweep(j0, j0 + P, u_from=u2):
                post.extend(sv)
            if any(k >= lim for k in post):
                return False, (f"CAP FAIL: the {pb}-period engine reported a "
                               f"value at or above the {P}-period cap")
            got = {k for k in pre if k < lim} | set(post)
            if got != want:
                return False, (f"CAP FAIL: cap {P} periods, cut at u = "
                               f"{stopped} (class {full.class_of(stopped)[0]}): "
                               f"{len(want - got)} lost, {len(got - want)} "
                               f"invented of {len(want)}")
            checks += 1
            kept += len(want)
    # A TIGHTER CAP, MASKED: capped at 95 periods on the 96-period engine,
    # swept part of the way, then tightened to 40 on the SAME engine from
    # its own cursor (_apply_cap's second witness)
    ne, lim40 = narrows[96], (j0 + 40) * W
    want40 = {k for k in whole if k < lim40}
    pre, stopped = [], 0
    for _, un, sv in full.sweep(j0, j0 + 96):
        pre.extend(sv)
        stopped = un
        if un >= L + 7:
            break
    u2, mid, stopped2 = cap_cursor(full, ne, stopped), [], 0
    for _, un, sv in ne.sweep(j0, j0 + 95, u_from=cap_cursor(full, ne, stopped)):
        mid.extend(sv)
        stopped2 = un
        if un == 0 or un >= u2 + 9:
            break
    rest = []
    if stopped2:
        for _, _, sv in ne.sweep(j0, j0 + 40, u_from=stopped2):
            rest.extend(sv)
    got = {k for k in pre + mid if k < lim40} | set(rest)
    if any(k >= lim40 for k in rest) or got != want40:
        return False, (f"CAP FAIL: the cap tightened from 95 to 40 periods "
                       f"loses or invents values: {len(want40 - got)} lost, "
                       f"{len(got - want40)} invented")
    checks += 1
    del full, narrows
    _free_device_pool()
    return True, (f"window cap ok: on a short three-class wheel at A066081 "
                  f"n = 10 ({C} classes, {L} launches a class, {ntc} a "
                  f"residue), {checks} capped sweeps -- caps of 1, 40 and 95 "
                  f"of 96 periods on 32-, 64- and 96-period engines, cut at "
                  f"six seams, and one cap tightened from 95 to 40 periods "
                  f"on the same engine mid-sweep -- each report exactly the "
                  f"uncapped window's survivors below the cap and none above "
                  f"it ({kept:,} values compared)")


class _CapInterrupt(Exception):
    """The cap drill's interrupt, raised right after a cap lands."""


def _cap_run_drill():
    """THE CAP IN THE REAL LOOP, ON PUBLISHED GROUND: Campaign.run on scratch
    files at A066081 n = 7 (a(7) = 93,487,500,801,880,185 from a(6)) on a
    cap-eligible engine -- the wide record, one third-level residue a launch,
    128 periods -- finds a(7) mid-window, proves it, caps the window and
    finishes the rest on a narrower engine; the claim, the carried line and
    the evidence are the cap's.  Then the same campaign interrupted the
    moment the cap lands and resumed from its checkpoint: the resume rebuilds
    the narrow engine from the stored cap and ends identically."""
    import tempfile
    fam, n0 = FB, DRILL_N[FB]
    want = ref.KNOWN[fam][n0]
    if n0 + 1 > open_n(fam):
        return False, "CAP RUN FAIL: the drill would reach the open index"
    unit, _cls, p1, p2, p3, q2, _pb = plan_for(fam, n0)
    probe = gpu.GpuEngine(n0, fam, unit=unit, p1=p1, p2=p2, p3=p3, q2=q2,
                          pb=128, seg_cap=128, nu=1, wide=True, prp=PRP_FORMS)
    tch = 128 * -(-int(probe.R1) // (3 * 128))       # three launches a residue
    del probe

    class _Cap(Campaign):
        def _build_engine(self, n):
            if n != n0:
                return Campaign._build_engine(self, n)
            return gpu.GpuEngine(n, fam, unit=unit, p1=p1, p2=p2, p3=p3,
                                 q2=q2, pb=128, seg_cap=128, nu=1, wide=True,
                                 tchunk=tch, prp=PRP_FORMS)

    def campaign(tmp, hook=None):
        path = str(pathlib.Path(tmp) / "c.json")
        evid = str(pathlib.Path(tmp) / "evidence")
        args = _args_for(fam, start_n=n0, stop_n=n0 + 1, to=10 ** 18,
                         heartbeat=3600.0)
        c = _Cap(args, ckpt=path, cursor=policy(fam).at(path), evid=evid)
        if hook is not None:
            c._drill_after_cap = hook
        return c, evid

    def outcome(c, evid):
        import json as _json
        f = pathlib.Path(evid) / evidence_name(fam, n0, want)
        if not f.exists():
            return None
        with open(f) as fh:
            ev = _json.load(fh)
        return ({k: int(v) for k, v in c.found.items()}, int(c.cover_x),
                ev["least_claim"].get("window_cap"))

    # 1. uninterrupted
    tmp = tempfile.mkdtemp(prefix="doubling-cap-")
    c, evid = campaign(tmp)
    if c.run() != 0:
        return False, "CAP RUN FAIL: the run did not end cleanly"
    got = outcome(c, evid)
    if got is None or got[0] != {str(n0): want}:
        return False, f"CAP RUN FAIL: found {c.found}, published a({n0}) = {want}"
    if c.caps < 1:
        return False, "CAP RUN FAIL: the find never capped its window -- vacuous"
    cap = got[2]
    W = int(unit)
    for q in gpu._wheel_primes(p1, p2, p3):
        W *= int(q)
    end = (want // W + 1) * W
    if not cap or cap["witness"] != want or cap["swept_below"] != end \
            or got[1] != end:
        return False, (f"CAP RUN FAIL: the claim is {cap}, the carried line "
                       f"{got[1]}; the cap at a({n0}) ends at {end}")
    # 2. interrupted the moment the cap lands, then resumed
    tmp2 = tempfile.mkdtemp(prefix="doubling-cap-")

    def stop():
        raise _CapInterrupt()
    c2, evid2 = campaign(tmp2, hook=stop)
    try:
        c2.run()
        return False, "CAP RUN FAIL: the interrupt hook never fired"
    except _CapInterrupt:
        pass
    pb_cut = int(c2.cap["pb"]) if c2.cap else None
    c3, _ = campaign(tmp2)
    if not c3.cap or int(c3.eng.seg_periods) != pb_cut or pb_cut >= 128:
        return False, (f"CAP RUN FAIL: the resume did not rebuild the "
                       f"{pb_cut}-period engine from the stored cap "
                       f"({c3.cap}, {c3.eng.seg_periods} periods)")
    if c3.run() != 0:
        return False, "CAP RUN FAIL: the resumed run did not end cleanly"
    got3 = outcome(c3, evid2)
    if got3 != got:
        return False, f"CAP RUN FAIL: resumed {got3}, uninterrupted {got}"
    return True, (f"cap run ok: Campaign.run at {fam} n = {n0} on the wide "
                  f"record found a({n0}) = {want:,} mid-window, proved it, "
                  f"capped the window at period {end // W} and finished it on "
                  f"a {pb_cut}-period engine; the claim, the carried line and "
                  f"the evidence's window_cap are the cap's, and a campaign "
                  f"interrupted the moment the cap landed resumed on the "
                  f"rebuilt narrow engine and ended identically")


def _classification_drill():
    """The base-2 screen reads the same runs as the all-bases chain on real
    survivors, the pool's chunked answer == the serial one, and every
    frontier term reads its true run through the pool's own form lists."""
    fam, n = FA, 5
    # a shallow sieve over two dozen periods: ten forms sieved to 2048
    # leave three survivors in four periods, and the drill wants hundreds
    eng = gpu.GpuEngine(n, fam, p1=13, p2=23, p3=None, q2=256, unit=2310)
    j0 = eng.j_of(10 ** 9)
    surv = eng.survivors_j(j0, j0 + 24)
    if len(surv) < 3 * CHUNK:
        return False, f"CLASSIFY FAIL: only {len(surv)} survivors"
    forms = filter_forms(fam, n)
    two = [sprp_run(k, forms) for k in surv]
    ceng = cpu.CpuEngine(n, fam, q2=64)
    full = [ceng.run_length(k, read_n=read_index(fam, n)) for k in surv]
    if two != full:
        i = next(i for i in range(len(surv)) if two[i] != full[i])
        return False, (f"CLASSIFY FAIL: the base-2 screen read run {two[i]} "
                       f"and the all-bases chain {full[i]} at x = {surv[i]}")
    with _pool_factory(2) as pool:
        parts = _submit(pool, forms, surv)
        got = [r for ks, f in parts for r in f.result()]
    if got != full:
        return False, "CLASSIFY FAIL: the pool's chunked result differs"
    for f, n_, want in ((FA, 6, 12), (FA, 1, 3), (FA, 2, 5),
                        (FB, 8, 16), (FB, 1, 2), (FB, 3, 6),
                        ("A341217", 6, 12), ("A341217", 3, 6),
                        ("A049500", 15, 16), ("A049500", 13, 15),
                        ("A124116", 16, 16), ("A124116", 12, 13),
                        ("A354456", 14, 14)):
        x = ref.KNOWN[f][n_]
        if sprp_run(x, filter_forms(f, n_)) != want:
            return False, (f"CLASSIFY FAIL: {f} a({n_}) through the pool's forms "
                           f"reads {sprp_run(x, filter_forms(f, n_))}, not {want}")
    return True, (f"classification ok: the base-2 screen == the all-bases "
                  f"chain on {len(surv)} real survivors (max run "
                  f"{max(full)} forms), {len(parts)} pool chunks reassemble to the "
                  f"serial answer, and every frontier term reads its true run "
                  f"through the pool's own form lists (A069179 a(6) reads 12 "
                  f"forms, a(1) = 4 reads 3, a(2) = 6 reads 5; A066081 a(8) "
                  f"reads 16, a(1) = 5 reads 2, a(3) = 15 reads 6; A341217 "
                  f"a(6) reads 12 and a(3) = 5 reads 6; A049500 a(15) reads "
                  f"16 and a(13) = a(14) reads 15; A124116 a(16) reads 16 and "
                  f"a(12) = a(13) reads 13; A354456 a(14) reads 14)")


def _stop_on_discovery_drill():
    def stops(camp, flag=True):
        return bool(flag and camp.discoveries > camp._discoveries_at_start)

    class _C:
        def __init__(self, prior):
            self.discoveries = prior
            self._discoveries_at_start = prior
    for prior in (0, 1, 2, 7):
        c = _C(prior)
        if stops(c):
            return False, f"STOP DRILL FAIL: resumed with {prior} finds, stops at once"
        c.discoveries += 1
        if not stops(c):
            return False, f"STOP DRILL FAIL: {prior} prior finds, no stop on a new one"
    return True, ("stop-on-discovery ok: a resumed campaign with 0, 1, 2 or "
                  "7 finds already in the checkpoint does NOT stop before "
                  "finding something, and DOES stop on the next new find")


def _args_for(fam, **over):
    class _A:
        pass
    a = _A()
    d = dict(family=fam, fresh=False, to=None, stop_on_discovery=False,
             heartbeat=30.0, gpu_yield_ms=0.0, status=False, selftest=False,
             workers=1, worker_ramp=WORKER_RAMP_S, start_n=None, stop_n=None)
    d.update(over)
    for k, v in d.items():
        setattr(a, k, v)
    return a


# The index the drill campaigns OPEN at, per family: a(DRILL_N) and
# a(DRILL_N + 1) are published and seconds of device apart, and the run is
# BOUNDED before the filter of DRILL_N + 2 (`stop_n`), so no drill ever
# sweeps an open index (CLAUDE.md 0a): A069179's a(5) = 41,887,255,410 from
# a(4) = 253,680, then a(6) = 73,768,891,456,260; A066081's a(7) =
# 93,487,500,801,880,185 from a(6) = 616,517,522,595,975, then a(8) =
# 64,606,701,602,327,559,675; A341217's a(4) = 1,720,949 from its
# definition's floor (exact: the zone first, where a(1) to a(3) are census),
# then a(5) = 22,362,444,257; A049500's a(9) = 671,353 from a(8) = 163, then
# a(10) = 13,243,063; A124116's a(10) = 5,893,321 from a(9) = 54,621, then
# a(11) = 167,459,299; A354456's a(9) = 2,062,662 from its floor 5^9 + 2
# (above a(8) = 501,228), then a(10) = 211,097,334.
DRILL_N = {FA: 5, FB: 7, "A341217": 4, "A049500": 9, "A124116": 10,
           "A354456": 9}


def _promotion_drill():
    """A FIND MOVES THE FILTER and CARRIES THE LINE: the sweep resumes at
    the old boundary, floored into the new period with the clip at the
    boundary -- on scratch files, with the REAL published term as the find,
    on every family."""
    import tempfile
    tmp = tempfile.mkdtemp(prefix="doubling-promote-")
    path = str(pathlib.Path(tmp) / "c.json")
    rows = []
    for fam in ref.FAMILIES:
        n0 = DRILL_N[fam]
        found_x = ref.KNOWN[fam][n0]
        pol = policy(fam).at(path)
        c = Campaign(_args_for(fam, start_n=n0), ckpt=path, cursor=pol)
        before = (c.eng.n, c.eng.unit, c.eng.W, c.eng.q2,
                  (c.eng.p1, c.eng.p2, c.eng.p3), c.eng.nforms, c.eng.classes)
        if c.filter_n() != n0 or c.j != c.floor_period() or \
                c.x_start() != x_floor(fam, n0, ref.KNOWN[fam][n0 - 1]):
            return False, f"PROMOTION FAIL: {fam} drill campaign did not open at index {n0}"
        c.found[str(n0)] = int(found_x)      # what record_discovery does
        c.state()
        c.status_line()
        if not c.save_boundary():
            return False, f"PROMOTION FAIL: {fam}'s in-window save did not land"
        try:
            w = Campaign(_args_for(fam, start_n=n0), ckpt=path,
                         cursor=policy(fam).at(path))
        except ValueError as e:
            return False, f"PROMOTION FAIL: {fam}: the in-window checkpoint refused: {e}"
        if w.filter_n() != n0 or w.found or w.j != c.j:
            return False, f"PROMOTION FAIL: {fam}: the in-window checkpoint reopened wrong"
        # the old filter swept five segments past the find's own segment
        c.boundary = found_x // c.eng.W + 5 * c.eng.seg_periods
        swept_old = c.boundary * c.eng.W
        c.follow_frontier(swept_old)
        if c.eng.n != n0 + 1 or c.eng.nforms != ref.nforms(fam, n0 + 1) \
                or c.eng.nforms - before[5] != ref.nforms(fam, 1) - ref.nforms(fam, 0):
            return False, f"PROMOTION FAIL: {fam} did not move to n = {n0 + 1}"
        if tuple(c.eng.classes) != tuple(cpu.split_classes(n0 + 1, fam, c.eng.unit)):
            return False, f"PROMOTION FAIL: {fam}'s class did not follow the filter"
        if len(c.eng.classes) == 1:
            cpu.assert_unit(n0 + 1, fam, c.eng.unit)
        # the new filter starts at the carried line -- or at its own
        # definition's floor where that lies higher (A354456's 5^n + 2 at
        # n = 10 is past the line its n = 9 drill carries), with the clip at
        # the engine floor where THAT lies higher
        start = max(swept_old, x_floor(fam, n0 + 1, found_x))
        clip = max(start, cpu.k_floor(c.eng.q2, n0 + 1, fam) + 1)
        if c.cover_x != swept_old or c.x_start() != start:
            return False, (f"PROMOTION FAIL: {fam} did not carry the line to "
                           f"{start} (cover {c.cover_x}, start {c.x_start()})")
        if c.k_min() != clip or c.j != start // c.eng.W:
            return False, (f"PROMOTION FAIL: {fam} resumed at period {c.j}, "
                           f"clip {c.k_min()}; expected the period holding "
                           f"{start} with the clip at {clip}")
        if c.u != 0 or c.boundary != c.j or c.pending:
            return False, f"PROMOTION FAIL: {fam}'s cursor after the promotion"
        if any(p_.startswith(f"a({n0})") for p_ in c.passed):
            return False, f"PROMOTION FAIL: {fam} kept a retired rung"
        if not c.save():
            return False, f"PROMOTION FAIL: {fam}'s post-promotion save did not land"
        c2 = Campaign(_args_for(fam, start_n=n0), ckpt=path,
                      cursor=policy(fam).at(path))
        if (c2.filter_n(), c2.j, c2.u, c2.cover_x, c2.zone_n) != \
                (n0 + 1, c.j, 0, c.cover_x, c.zone_n):
            return False, f"PROMOTION FAIL: {fam} reloaded differently"
        import json as _json
        with open(path) as fh:
            st = _json.load(fh)
        st["n"] = n0
        checkpoint.save(path, st)
        try:
            Campaign(_args_for(fam, start_n=n0), ckpt=path,
                     cursor=policy(fam).at(path))
            return False, f"PROMOTION FAIL: {fam} read a cursor stored at the wrong index"
        except ValueError:
            pass
        for ext in ("", ".bak"):
            if os.path.exists(path + ext):
                os.remove(path + ext)
        rows.append(f"{fam} n = {n0} -> {n0 + 1}: wheel {before[4]} -> "
                    f"({c.eng.p1},{c.eng.p2},{c.eng.p3}), class {list(before[6])} (mod "
                    f"{before[1]}) -> {_class_str(c.eng)}, period "
                    f"{before[2]:.3g} -> {c.eng.W:.3g}, carried to the old "
                    f"boundary {swept_old:.4g}")
    return True, ("promotion ok: " + "; ".join(rows) + " -- the engine is "
                  "rebuilt with one more index of conditions, an interrupt "
                  "between the find and the promotion writes a checkpoint "
                  "that still opens, the classified line is carried to the "
                  "old boundary, the cursor round-trips, and a cursor stored "
                  "at the wrong index is REFUSED")


def _other_cursors_drill():
    """Every family's cursor policy reads all its declared keys through both
    readers and refuses a foreign one and another family's."""
    import tempfile
    tmp = tempfile.mkdtemp(prefix="doubling-cursor-")
    path = str(pathlib.Path(tmp) / "c.json")
    seen = 0
    fams = list(ref.FAMILIES)
    try:
        for fam in fams:
            pol = policy(fam).at(path)
            for key in pol.readable():
                checkpoint.save(path, {"key": key, "j": 7, "u": 0, "k": 11})
                st, kind = pol.load()
                if not st or kind is None:
                    return False, f"CURSOR FAIL: {fam} will not read {key}"
                pol.refuse_mismatch()
                seen += 1
            checkpoint.save(path, {"key": "not-a-real-key", "j": 7, "k": 11})
            st, _k = pol.load()
            if st:
                return False, f"CURSOR FAIL: {fam} read a foreign key"
            try:
                pol.refuse_mismatch()
                return False, f"CURSOR FAIL: {fam} did not refuse a foreign key"
            except checkpoint.CursorRefused:
                pass
            other = fams[(fams.index(fam) + 1) % len(fams)]
            checkpoint.save(path, {"key": config_key(other), "j": 7, "k": 11})
            try:
                pol.refuse_mismatch()
                return False, f"CURSOR FAIL: {fam} read {other}'s cursor"
            except checkpoint.CursorRefused:
                pass
    finally:
        for f in pathlib.Path(tmp).glob("*"):
            try:
                f.unlink()
            except OSError:
                pass
        try:
            pathlib.Path(tmp).rmdir()
        except OSError:
            pass
    return True, (f"cursor policies ok: all {seen} declared keys of the "
                  f"{len(fams)} families' policies pass BOTH readers; a "
                  f"foreign key and another family's key refuse")


# (unit, classes) at each opening: the forced unit's one class, or the split
# unit's three at n = 10 (23 in the unit, planner p2)
_WANT_UNIT = {(FA, 7): (30030, 1), (FA, 8): (30030, 1), (FA, 9): (570570, 1),
              (FA, 10): (13123110, 3), (FA, 11): (13123110, 1),
              (FB, 9): (570570, 1), (FB, 10): (13123110, 3),
              (FB, 11): (13123110, 1)}
# ... and the other bases' forced units by the reference's theorem (one class
# each: no split plan there yet): A341217 2*3*7*11, with 17 from k = 8, 19
# from 9, 23 from 11; A049500 6 at every n; A124116 2*7*17 at n = 17, with 19
# from 18 and 23 from 22; A354456 2*3*7 at n = 15, with 17 from 16 and 23
# from 22
_WANT_UNIT.update({("A341217", 7): (462, 1), ("A341217", 8): (7854, 1),
                   ("A341217", 9): (149226, 1), ("A341217", 10): (149226, 1),
                   ("A341217", 11): (3432198, 1)})
_WANT_UNIT.update({("A049500", n): (6, 1) for n in range(16, 23)})
# ... A049500's day-long filter on planner p3's split: 5 in the unit, two classes
_WANT_UNIT[("A049500", 21)] = (30, 2)
_WANT_UNIT.update({("A124116", 17): (238, 1), ("A124116", 22): (104006, 1)})
_WANT_UNIT.update({("A124116", n): (4522, 1) for n in range(18, 22)})
_WANT_UNIT.update({("A354456", 15): (42, 1), ("A354456", 22): (16422, 1)})
_WANT_UNIT.update({("A354456", n): (714, 1) for n in range(16, 22)})

# THE DAY-LONG FILTER of each family (CLAUDE.md 3b): the first whose median
# clock at the measured rate is a day or more, where its benchmark shape
# stands (OPTIMIZATION_LOG.md round 8 has the clocks).
DAY_LONG = {FA: 10, FB: 10, "A341217": 10, "A049500": 21, "A124116": 21,
            "A354456": 21}


def _adopt_drill():
    """A cursor written under an older PLAN at a filter whose wheel moved is
    ADOPTED, not read: the swept boundary re-denominated onto the live
    wheel's periods with flooring (no gap), the work cursor dropped, the
    counts carried -- and a cursor still under one period adopts to period
    0.  Armed at A069179 n = 10, the filter planner p2 moved (SPLIT_PLANS:
    the three-class wheel with 67), on a synthetic p1 cursor in a temporary
    file; nothing is swept (CLAUDE.md 0a): the campaign is built and
    inspected only -- and the engine it builds is the ClassEngine, whose
    cursor counts launches across the three classes."""
    import tempfile
    fam, n = FA, 10
    if not PREVIOUS_PLANS or not plan_moved(fam):
        return False, f"ADOPT FAIL: {fam} has no previous plan or no moved filter"
    tmp = tempfile.mkdtemp(prefix="doubling-adopt-")
    path = str(pathlib.Path(tmp) / "c.json")
    pol = policy(fam).at(path)
    old_key = config_key(fam, plan=PREVIOUS_PLANS[0])
    if old_key not in pol.adopt or old_key in pol.accept:
        return False, "ADOPT FAIL: the p1 key is not in `adopt` alone"
    # THE PLAN HISTORY, family by family: every filter a split plan or a
    # measured wheel moved is recorded under the version that moved it, and
    # each family's policy accepts exactly the older plans after which none
    # of its filters moved -- the live A069179 and A066081 cursors (p2, n =
    # 10 and 11) among them -- and adopts the rest (A049500's p2, p3 moved
    # its n = 21)
    recorded = {fn for v in PLAN_MOVES.values() for fn in v}
    if recorded != set(gpu.SPLIT_PLANS) | set(gpu.MEASURED_WHEELS):
        return False, (f"ADOPT FAIL: PLAN_MOVES records {sorted(recorded)}, the "
                       f"plans move {sorted(set(gpu.SPLIT_PLANS) | set(gpu.MEASURED_WHEELS))}")
    for f in ref.FAMILIES:
        pf = policy(f)
        for p in PREVIOUS_PLANS:
            key = config_key(f, plan=p)
            moved = any(g == f for v in (PREVIOUS_PLANS + (PLAN_VERSION,))[
                PREVIOUS_PLANS.index(p) + 1:] for g, _n in PLAN_MOVES.get(v, ()))
            if (key in pf.adopt, key in pf.accept) != (moved, not moved):
                return False, (f"ADOPT FAIL: {f}'s {p} cursor is "
                               f"{'adopted' if key in pf.adopt else 'accepted' if key in pf.accept else 'refused'}"
                               f" under {PLAN_VERSION}; its filters "
                               f"{'moved' if moved else 'did not move'} since")
    for f, want in ((FA, "accept"), (FB, "accept"), ("A049500", "adopt")):
        if config_key(f, plan="p2") not in getattr(policy(f), want):
            return False, f"ADOPT FAIL: {f}'s p2 cursor is not in `{want}`"
    # the p1 wheel of n = 10 (OPTIMIZATION_LOG.md round 1): 570,570 and
    # (17,23,29,31,37,41),(43,47,53),(59,61), 256-period segments of 70,356
    # launches -- a cursor one segment past the line's first period with a
    # partial second segment, and one under a period
    unit_old = cpu.forced_unit(n, fam)
    W_old = unit_old
    for q in (17, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61):
        W_old *= q
    x0 = ref.x_min(fam, n)
    k_old = 256 * W_old
    base = {"key": old_key, "engine": ENGINE_VERSION, "plan": PREVIOUS_PLANS[0],
            "family": fam, "n": n, "q2": 8192,
            "wheel": [[17, 23, 29, 31, 37, 41], [43, 47, 53], [59, 61]],
            "unit": unit_old, "W": W_old, "seg_periods": 256,
            "launches_per_segment": 70356, "k_start": x0, "start_x": x0,
            "cover_x": 0, "zone_n": n, "pending": [], "found": {},
            "census": {"6": 10, "7": 3}, "passed": ["a(10) Q1"],
            "elapsed": 1.5, "discoveries": 0, "near": 8, "survivors": 1000}
    try:
        for case, j, u, k in (("one segment closed, a partial second", 256, 6431, k_old),
                              ("under one period", 0, 5, x0)):
            checkpoint.save(path, dict(base, j=j, u=u, k=k))
            c = Campaign(_args_for(fam, start_n=n), ckpt=path, cursor=pol)
            W = int(c.eng.W)
            if W == W_old or len(c.eng.classes) != 3 \
                    or c.eng.launches_per_segment != 3 * c.eng.per_class:
                return False, (f"ADOPT FAIL: the live engine at n = {n} is not "
                               f"the three-class one (W {W}, classes "
                               f"{c.eng.classes})")
            want_j = max(k // W, 0)
            if c._load_kind != "adopted" or c.j != want_j or c.u != 0 \
                    or c.boundary != want_j:
                return False, (f"ADOPT FAIL ({case}): loaded as {c._load_kind}, "
                               f"period {c.j} launch {c.u}, expected period "
                               f"{want_j} launch 0")
            if c.j * W > k or (k >= W and (c.j + 1) * W <= k):
                return False, (f"ADOPT FAIL ({case}): period {c.j} x W = {c.j * W} "
                               f"against a boundary swept to {k}")
            if c.swept_k() != max(c.j * W, c.x_start()):
                return False, f"ADOPT FAIL ({case}): swept_k {c.swept_k()} after adoption"
            if c.census != {6: 10, 7: 3} or c.near != 8 or c.survivors != 1000 \
                    or c.passed != ["a(10) Q1"] or c.elapsed != 1.5:
                return False, f"ADOPT FAIL ({case}): the counts were not carried"
            if not c.save():
                return False, f"ADOPT FAIL ({case}): the adopted cursor did not save"
            st, kind = pol.load()
            if kind != "own" or int(st["j"]) != want_j or int(st["u"]) != 0 \
                    or int(st["W"]) != W or int(st["k"]) != c.swept_k() \
                    or st.get("classes") != list(c.eng.classes) \
                    or int(st["launches_per_segment"]) != c.eng.launches_per_segment:
                return False, (f"ADOPT FAIL ({case}): the saved cursor reads back "
                               f"{kind}, period {st.get('j')}, W {st.get('W')}, "
                               f"classes {st.get('classes')}")
            c2 = Campaign(_args_for(fam, start_n=n), ckpt=path, cursor=pol)
            if c2._load_kind != "own" or c2.j != want_j or c2.u != 0 \
                    or c2._stored_units != (c.eng.seg_periods, c.eng.launches_per_segment):
                return False, f"ADOPT FAIL ({case}): the adopted cursor did not reload as its own"
            del c, c2
    finally:
        for f in pathlib.Path(tmp).glob("*"):
            try:
                f.unlink()
            except OSError:
                pass
        try:
            os.rmdir(tmp)
        except OSError:
            pass
    return True, (f"adopt drill ok: every family's policy accepts the older "
                  f"plans after which none of its filters moved (the live "
                  f"p2 cursors of A069179 and A066081 among them) and adopts "
                  f"the rest (A049500's p2: planner {PLAN_VERSION} split its "
                  f"n = 21), PLAN_MOVES naming every split and measured "
                  f"filter; a p1 cursor at {fam} n = {n} (W = {W_old:.4g}, "
                  f"256-period segments) is ADOPTED onto the live "
                  f"three-class engine (W = {W:.4g}): the swept boundary "
                  f"floors into the new period with no gap, the work cursor "
                  f"is dropped, the counts carry, and the saved cursor reloads "
                  f"as the campaign's own with its three classes and their "
                  f"launches a window in the units -- both for a cursor a "
                  f"segment in and one under a period")


def _families_stay_apart():
    """No two campaigns may read each other's cursor; the plan is admissible
    at every opening, in the forced class, with an expected sweep near the
    unavoidable one; and the benchmark shape at each opening names the
    campaign's own plan (rule 5g)."""
    import score as _score
    keys = [config_key(f) for f in ref.FAMILIES]
    paths = [ckpt_path(f) for f in ref.FAMILIES]
    if len(set(keys)) != len(keys) or len(set(paths)) != len(paths):
        return False, "FAMILY FAIL: two campaigns share a key or checkpoint"
    if len({ledger_path(f) for f in ref.FAMILIES}) != len(ref.FAMILIES):
        return False, "FAMILY FAIL: the families share a ledger"
    tight = []
    for fam, n in [o for f in ref.FAMILIES for o in gpu.openings(f)]:
        unit, classes, p1, p2, p3, q2, pb = plan_for(fam, n)
        if len(classes) == 1:
            cpu.assert_unit(n, fam, unit)
        for r in classes:
            cpu.assert_class(n, fam, unit, r)
        if tuple(classes) != tuple(cpu.split_classes(n, fam, unit)):
            return False, (f"FAMILY FAIL: {fam} n = {n}: the plan's classes "
                           f"{classes} are not every class of the unit {unit}")
        if (fam, n) in _WANT_UNIT and (unit, len(classes)) != _WANT_UNIT[(fam, n)]:
            return False, (f"FAMILY FAIL: {fam} n = {n}: the unit is {unit} with "
                           f"{len(classes)} classes, not {_WANT_UNIT[(fam, n)]}")
        W = unit
        for q in gpu._wheel_primes(p1, p2, p3):
            W *= q
        _wide, pv = gpu._record_for(W // unit, q2, pb)
        floor_k = model.plan_floor(fam, n)
        ideal = model.expected_sweep(fam, n, floor_k, floor_k, 1.0)
        swept = model.expected_sweep(fam, n, floor_k, (floor_k // W) * W, pv * W)
        if swept > PLAN_WASTE_MAX * ideal:
            return False, (f"FAMILY FAIL: {fam} n = {n} plans a segment of "
                           f"{pv} periods x {W:.4g}, whose expected sweep "
                           f"to a confirmed find is {swept / ideal:.2f}x "
                           f"the unavoidable one")
        tight.append((ideal / swept, fam, n))
    lv = lambda z: tuple(z or ())               # noqa: E731
    seen = set()
    labels = set()
    past = []
    for row in _score.resolved_shapes():
        (label, f, n, p1, p2, p3, q2, _j0, _b, _r, _c, _x, unit, _nu, pb) = row[:15]
        labels.add(label)
        if label.startswith("SCORE1") or label.startswith("SCORE2") or label == "SCORE6":
            continue
        if label in _score.PAST_PLAN_SHAPES:
            past.append(label)
            if (lv(p1), lv(p2), lv(p3)) == tuple(lv(z) for z in plan_for(f, n)[2:5]):
                return False, (f"FAMILY FAIL: benchmark shape {label} is listed "
                               f"as a PAST plan's wheel but names the live plan "
                               f"at {f} n = {n}: drop it or rename it")
            continue
        want = plan_for(f, n)
        got = (unit, lv(p1), lv(p2), lv(p3), q2, pb)
        if got != (want[0], lv(want[2]), lv(want[3]), lv(want[4]), want[5], want[6]):
            return False, (f"FAMILY FAIL: benchmark shape {label} names {got} "
                           f"and the campaign plans {want} at {f} n = {n}: "
                           f"re-freeze the shape at the plan (and log it)")
        seen.add((f, n))
    for fam in ref.FAMILIES:
        if (fam, open_n(fam)) not in seen or (fam, DAY_LONG[fam]) not in seen:
            return False, (f"FAMILY FAIL: no benchmark shape at {fam}'s opening "
                           f"or its day-long filter {DAY_LONG[fam]} ({sorted(seen)})")
    for label in past:
        if _score.PAST_PLAN_SHAPES[label] not in labels:
            return False, (f"FAMILY FAIL: the past-plan shape {label} has no live "
                           f"shape {_score.PAST_PLAN_SHAPES[label]} beside it")
    tight.sort()
    return True, ("families stay apart: %d distinct config keys, checkpoint "
                  "files and ledgers, the plan is admissible at every opening "
                  "in the forced classes (6 to 13,123,110: X even, m odd, "
                  "p(1) == -1, p == 1 mod 6, a(n) odd, k even) and in every "
                  "class of the split units at n = 10 of A069179 and A066081 "
                  "(three, the walk of 13,123,110) and at n = 21 of A049500 "
                  "(two, p == 7, 13 mod 30), every plan's expected "
                  "sweep to a CONFIRMED find stays near the unavoidable one "
                  "(the worst is %s n = %d at %.2fx, against a %gx bound), "
                  "and the benchmark shapes at each family's opening and "
                  "day-long filter name exactly the configuration the "
                  "campaign plans there"
                  % (len(keys), tight[0][1], tight[0][2], 1 / tight[0][0],
                     PLAN_WASTE_MAX))


def _campaign_wiring_drill(fam):
    """Build a campaign and exercise everything the loop touches, without
    sweeping a whole period."""
    import tempfile
    tmp = tempfile.mkdtemp(prefix="doubling-drill-")
    path = str(pathlib.Path(tmp) / "c.json")
    n0 = open_n(fam)
    pol = policy(fam).at(path)
    a = _args_for(fam)
    try:
        c = Campaign(a, ckpt=path, cursor=pol)
        if c.filter_n() != n0:
            return False, f"WIRING FAIL: filter {c.filter_n()}, expected {n0}"
        floor = c.x_start()
        want_floor = x_floor(fam, n0, ref.KNOWN[fam][n0 - 1])
        if floor != want_floor or (c.j, c.u) != (c.floor_period(), 0):
            return False, (f"WIRING FAIL: a fresh campaign starts at {floor} "
                           f"(j, u) = ({c.j}, {c.u}); expected {want_floor}")
        if c.k_min() != max(floor, cpu.k_floor(c.eng.q2, n0, fam) + 1):
            return False, f"WIRING FAIL: the clip is {c.k_min()}"
        unit, classes, p1, p2, p3, q2, pb = plan_for(fam, n0)
        if (c.eng.n, c.eng.fam, c.eng.unit, c.eng.q2, c.eng.pv) != (n0, fam, unit, q2, pb) \
                or (c.eng.p1, c.eng.p2, c.eng.p3) != (p1, p2, p3) \
                or tuple(c.eng.classes) != tuple(classes) \
                or c.eng.prp != prp_forms(fam) or c.eng.prp != PRP_FORMS:
            return False, "WIRING FAIL: the engine is not the PLANNED one"
        line = c.status_line()
        for want in ("swept to", fam, "census", f"periods [{c.floor_period()},"):
            if want not in line:
                return False, f"WIRING FAIL: status line lacks {want!r}"
        # a run AT the census floor is census; one form under it is nothing
        cf = census_floor(fam)
        nf = lambda m: ref.nforms(fam, m)                # noqa: E731
        if c.handle(floor + 1, nf(cf)) is not False or c.census.get(cf) != 1:
            return False, "WIRING FAIL: a census run was not counted"
        if c.handle(floor + 3, nf(cf) - 1) is not False or cf - 1 in c.census:
            return False, "WIRING FAIL: a run under the floor was counted"
        # the at-least frontiers lie far above the zone; the exact family's
        # line starts at its definition's floor, so its opening HAS the zone
        want_zone = ((floor, cpu.k_floor(c.eng.q2, n0, fam))
                     if ref.exact(fam) else None)
        if c.zone() != want_zone:
            return False, f"WIRING FAIL: {fam}'s zone at its opening is {c.zone()}"
        if c.cover_zone() or c.zone_n != n0 or c.cover_zone():
            return False, "WIRING FAIL: the zone cover is not once per filter"
        jf = c.floor_period()
        fr = c.frontier()
        if fr - 1 < cf:
            return False, f"WIRING FAIL: the drain drill needs a census run under {fr}"
        cen0 = c.census.get(fr - 1, 0)
        cen3 = c.census.get(cf, 0)
        inflight = collections.deque()
        inflight.append(((jf, 52), [([5, 6, 7, 8],
                                     _Done([nf(cf), nf(fr - 1), nf(fr), nf(fr + 1)]))]))
        inflight.append(((jf, 104), [([9], _Done([0]))]))
        c._drain(inflight, block=True)
        if c.pending != [(7, nf(fr)), (8, nf(fr + 1))] or (c.j, c.u) != (jf, 104) \
                or c.census.get(fr - 1, 0) != cen0 + 1 \
                or c.census.get(cf, 0) != cen3 + 1:
            return False, (f"WIRING FAIL: the drain left {c.pending}, "
                           f"({c.j}, {c.u}), census {c.census} (a census run "
                           f"is COUNTED at the drain, a NEAR or a find held)")
        c.pending = []
        nxt = c.next_rung(c.swept_k())
        if not nxt or not nxt[0].startswith(f"a({n0})"):
            return False, f"WIRING FAIL: the ladder aims at {nxt}"
        c.check_rungs(c.swept_k())
        builds = c._lad.builds
        for _ in range(25):
            c.ladder()
            c.next_rung(c.swept_k())
            c.check_rungs(c.swept_k())
        if c._lad.builds != builds:
            return False, "WIRING FAIL: ladder reads at a standing frontier rebuilt"
        c.args.workers = None
        c.u = 0
        before = (c.j, c.u, c.survivors, list(c.pending), dict(c.census))
        m = c.calibrate()
        if (m["launches"] < 1 or m["rate"] <= 0
                or not 0 <= m["cost"] < 0.05 or m["need"] < 0):
            return False, f"WIRING FAIL: the sizing measurement is {m}"
        if (c.j, c.u, c.survivors, list(c.pending), dict(c.census)) != before:
            return False, "WIRING FAIL: the calibration moved the campaign"
        w = c.size_pool()
        ms = c._sizing
        if (ms is None or w != max(1, math.ceil(ms["need"] * POOL_MARGIN))
                or c.workers != w or c.pool is None):
            return False, f"WIRING FAIL: size_pool gave {w} workers from {ms}"
        pool_obj = c.pool
        w2 = c.size_pool()
        if not (c.pool is pool_obj or w2 > w or 2 * w2 <= w):
            return False, "WIRING FAIL: re-sizing rebuilt the pool inside the noise band"
        w = c.workers

        class _Slow:
            def __init__(self, v):
                self._v, self._d = v, False

            def done(self):
                return self._d

            def result(self):
                self._d = True
                return self._v
        s0 = c.survivors
        inflight = collections.deque()
        for i in range(BACKLOG_LAUNCHES + 5):
            inflight.append(((jf, 200 + i), [([11 + i], _Slow([3]))]))
        c._drain(inflight, block=False)
        if len(inflight) != BACKLOG_LAUNCHES + 5:
            return False, "WIRING FAIL: the drain took launches not yet classified"
        c._backpressure(inflight)
        if (len(inflight) != BACKLOG_LAUNCHES or c._hostwait <= 0
                or not c._hostbound_logged or c.survivors != s0 + 5
                or (c.j, c.u) != (jf, 204)):
            return False, f"WIRING FAIL: back-pressure left {len(inflight)} in flight"
        c._hostwait, c._hostbound_logged = 0.0, False
        line = c.status_line()
        if f"pool {w}" not in line or "HOST-BOUND" in line:
            return False, f"WIRING FAIL: status line pool fragment: {line}"
        # coverage has not moved: the odds read 0 to the whole percent
        p_read = odds_in(line, f"P(a({n0}) under the claim) = ")
        if (p_read is None or p_read >= 0.5
                or f"next a({n0})" not in line):
            return False, f"WIRING FAIL: the status line reads the rungs off progress: {line}"
        c.pool.shutdown(wait=True, cancel_futures=True)
        c.pool, c.workers, c.args.workers = None, None, 1
        c.found[str(n0)] = int(floor + 4)
        if c.frontier() != n0 or c.filter_n() != n0 + 1:
            return False, "WIRING FAIL: a find did not move the frontier"
        aim = c.next_rung(c.swept_k())
        if c._lad.builds != builds + 1:
            return False, "WIRING FAIL: the frontier moved and the ladder was served from cache"
        if not aim or not aim[0].startswith((f"a({n0 + 1})", "engine ceiling")):
            return False, f"WIRING FAIL: after finding a({n0}) the campaign aims at {aim}"
        c.found.pop(str(n0))
        if c.frontier() != n0 - 1 or c.filter_n() != n0:
            return False, "WIRING FAIL: the frontier did not come back"
        c._lad.invalidate()
        c.mark_boundary()
        c._ckpt_t = time.time()
        if c.save_due():
            return False, "WIRING FAIL: a save was due right after a save"
        c._ckpt_t = 0.0
        if not c.save_due():
            return False, "WIRING FAIL: a save was not due after the interval"
        c.save()
        d = Campaign(a, ckpt=path, cursor=pol)
        if (d.j, d.u, d.pending, d.census, d.survivors, d.zone_n) != (
                c.j, c.u, c.pending, c.census, c.survivors, c.zone_n):
            return False, "WIRING FAIL: reload gave a different state"
        msg = c._on_interrupt()
        if "checkpoint written at the last classified launch" not in msg:
            return False, f"WIRING FAIL: the interrupt path said {msg!r}"
        st, kind = pol.load()
        if kind != "own" or int(st["u"]) != c.u:
            return False, "WIRING FAIL: the boundary snapshot did not land"
    finally:
        for f in pathlib.Path(tmp).glob("*"):
            try:
                f.unlink()
            except OSError:
                pass
        try:
            pathlib.Path(tmp).rmdir()
        except OSError:
            pass
    return True, (f"campaign wiring ok ({fam}): a campaign builds from nothing "
                  f"AT its floor ({TERM(fam)} = {floor:,}, inclusive) "
                  f"with the PLANNED engine at {ref.index_letter(fam)} = {n0}, "
                  f"unit {unit}, wheel "
                  f"({p1},{p2},{p3}), depth {q2} and the Fermat stage on "
                  f"{prp_forms(fam)} forms"
                  + (f", the exception zone below the engine floor covered "
                     f"once" if ref.exact(fam) else "")
                  + f"; its status line and rung ladder aim "
                  f"at a({n0}), 75 ladder reads at a standing frontier cost "
                  f"0 model rebuilds while a find costs exactly 1, the pool "
                  f"is sized from a live measurement ({ms['per_s']:,.0f} "
                  f"values/s x {1e6 * ms['cost']:.0f} us), back-pressure "
                  f"times the wait, the drain keeps the work cursor behind "
                  f"the classified launches, and the checkpoint round trips "
                  f"through both the normal save and the interrupt snapshot")


def _rediscovery_run_drill(fam):
    """THE REAL LOOP, END TO END, ON PUBLISHED GROUND: `Campaign.run` itself,
    on scratch files, opened at DRILL_N and bounded before DRILL_N + 2: it
    finds a(DRILL_N) and a(DRILL_N + 1), carries the line between them, and
    stops."""
    import json as _json
    import tempfile
    tmp = tempfile.mkdtemp(prefix="doubling-rerun-")
    path = str(pathlib.Path(tmp) / "c.json")
    evid = str(pathlib.Path(tmp) / "evidence")
    n0 = DRILL_N[fam]
    want = {str(n): ref.KNOWN[fam][n] for n in (n0, n0 + 1)}
    if n0 + 2 > open_n(fam):
        return False, f"RERUN FAIL: {fam}'s drill would reach the open index"
    args = _args_for(fam, start_n=n0, stop_n=n0 + 2,
                     to=want[str(n0 + 1)] + 10 ** 7, heartbeat=3600.0)
    c = Campaign(args, ckpt=path, cursor=policy(fam).at(path), evid=evid)
    rc = c.run()
    found = {k: int(v) for k, v in c.found.items()}
    if rc != 0 or found != want:
        return False, f"RERUN FAIL: {fam} from index {n0} found {c.found}, published {want}"
    if c.discoveries != 2 or c.filter_n() != n0 + 2:
        return False, f"RERUN FAIL: {c.discoveries} discoveries, filter {c.filter_n()}"
    exp = ref.exp_letter(fam)
    for n in (n0, n0 + 1):
        x = want[str(n)]
        f = pathlib.Path(evid) / evidence_name(fam, n, x)
        if not f.exists():
            return False, f"RERUN FAIL: no evidence file for a({n})"
        with open(f) as fh:
            ev = _json.load(fh)
        ok, msg = evidence.check_names(ev, TERM(fam))
        if not ok:
            return False, f"RERUN FAIL: a({n})'s evidence: {msg}"
        if ev["oeis_terms"] != {str(n): x} or ev["settles"] != [n] or ev["filter_n"] != n:
            return False, f"RERUN FAIL: a({n})'s evidence files it under {ev['oeis_terms']}"
        run = ev["run"]
        vals = [ref.value(fm, x) for fm in ref.forms(fam, n + 1)[:run]]
        if ev["unproved"] or ev["index"] != n \
                or not ref.nforms(fam, n) <= run < ref.nforms(fam, n + 1) \
                or (ref.shape(fam) == "pairs" and ev["pairs"] != n) \
                or len(ev["values"]) != run \
                or [int(v) for v in ev["values"].values()] != vals \
                or ev["least_claim"]["swept_from"] > x \
                or ev["stopper"].get(exp) != (n if fam == FA else n + 1):
            return False, f"RERUN FAIL: a({n})'s evidence is not self-contained"
        prod = 1
        for p, e in ev[f"{TERM(fam)}_factored"].items():
            prod *= int(p) ** int(e)
        if prod != x:
            return False, f"RERUN FAIL: a({n})'s factorization of the term is wrong"
        cb = ev.get("certificate_base")
        if (cert_base(fam, x) not in (None, x)) != (cb is not None):
            return False, f"RERUN FAIL: a({n})'s certificate base is {cb}"
        if cb is not None:
            pb_ = 1
            for p, e in cb["factored"].items():
                pb_ *= int(p) ** int(e)
            if pb_ != cert_base(fam, x) or int(cb["value"]) != pb_:
                return False, f"RERUN FAIL: a({n})'s p(1)+1 is factored wrong"
        want_also = ([{"sequence": "A068635", "n": n, "a(n)": x - 1}]
                     if fam == FA else [])
        if ev["also_settles"] != want_also:
            return False, f"RERUN FAIL: a({n})'s riders are {ev['also_settles']}"
    ok, msg = evidence.gate_names(evid, TERM(fam))
    if not ok:
        return False, "RERUN FAIL: " + msg
    return True, (f"rediscovery run ok: Campaign.run, opened at index {n0} of "
                  f"{fam} on scratch files, found a({n0}) = {want[str(n0)]:,}, "
                  f"carried the line, and found a({n0 + 1}) = "
                  f"{want[str(n0 + 1)]:,}, then stopped before the filter of "
                  f"a({n0 + 2}); each evidence file is named and keyed by the "
                  f"OEIS index, carries the term's factorization, every "
                  f"value's certificate, the stopper with its factor"
                  + (" and the A068635 rider" if fam == FA else "")
                  + f", and passes the naming gate ({c.survivors:,} values "
                  f"classified, census {dict(sorted(c.census.items()))})")


def _zone_drill():
    """The exception zone can hold terms, and the host finds them: A069179's
    a(1) = 4 and a(2) = 6 lie in the zone of their filters, A066081's a(1)
    = 5, a(2) = 9 and a(3) = 15 likewise, and so do A341217's a(2) = 11 and
    a(3) = 5 (exact chains), A049500's a(4) = 7 and a(8) = 163, A124116's
    a(3) = 9 and a(6) = 847 and A354456's a(3) = 132 and a(6) = 17,514 (its
    zone at n = 6 runs to 5^6 + 4096) -- the host's walk finds each first,
    agreeing with the oracle's walk, and finds nothing at the filters whose
    terms lie above the zone."""
    q2 = 4096

    def walk(fam, n, oracle=False):
        nf = ref.nforms(fam, n)
        rn = n + 1 if ref.exact(fam) else n
        if oracle:
            got = ref.prefix_hits(fam, n, ref.x_min(fam, n),
                                  cpu.k_floor(q2, n, fam), floor=nf, read_n=rn)
        else:
            got = cpu.prefix_hits(fam, n, q2, floor=nf, read_n=rn)
        if ref.exact(fam):
            got = [(x, r) for x, r in got if ref.index_of(fam, r) == n]
        return [(x, r) for x, r in got if x >= ref.floor_x(fam, n)]
    for fam, n, want in ((FA, 1, 4), (FA, 2, 6), (FB, 1, 5), (FB, 2, 9), (FB, 3, 15),
                         ("A341217", 2, 11), ("A341217", 3, 5),
                         ("A049500", 4, 7), ("A049500", 8, 163),
                         ("A124116", 3, 9), ("A124116", 6, 847),
                         ("A354456", 3, 132), ("A354456", 6, 17514)):
        hits = walk(fam, n)
        if not hits or hits[0][0] != want:
            return False, f"ZONE FAIL: the zone of {fam} n = {n} reads {hits[:3]}"
        if walk(fam, n, oracle=True) != hits:
            return False, f"ZONE FAIL: the oracle's zone walk differs from the engine's at {fam} n = {n}"
    for fam, n in ((FA, 3), (FB, 4), ("A341217", 4), ("A049500", 9),
                   ("A124116", 7), ("A354456", 7)):
        if walk(fam, n):
            return False, f"ZONE FAIL: the zone of {fam} n = {n} holds a solution"
    return True, (f"zone ok: A069179's a(1) = 4 and a(2) = 6, A066081's a(1) "
                  f"= 5, a(2) = 9 and a(3) = 15, A341217's a(2) = 11 and a(3) "
                  f"= 5 (exact), A049500's a(4) = 7 and a(8) = 163, A124116's "
                  f"a(3) = 9 and a(6) = 847 and A354456's a(3) = 132 and a(6) "
                  f"= 17,514 lie in the exception zone of their filters (to "
                  f"{q2} plus the smallest value's offset) and the host's walk "
                  f"finds them first, agreeing with the oracle's; the next "
                  f"term of each family lies above it")


def _rider_drill():
    """The derived entry's rule (also_settles): every A069179 find at index n
    settles A068635(n) = X - 1, one rider per settled index, carried under
    a(n) (its name gives the term no letter); A066081 has no rider; the
    published terms give A068635's published data."""
    K = dict(ref.KNOWN[FA])
    x = K[6] + 30030
    got = also_settles(FA, x, 14, [7], K)
    if got != [{"sequence": "A068635", "n": 7, "a(n)": x - 1}]:
        return False, f"RIDER FAIL: a single settle gives {got}"
    got = also_settles(FA, x, 16, [7, 8], K)
    if got != [{"sequence": "A068635", "n": 7, "a(n)": x - 1},
               {"sequence": "A068635", "n": 8, "a(n)": x - 1}]:
        return False, f"RIDER FAIL: a double settle gives {got}"
    if also_settles(FB, ref.KNOWN[FB][8] + 570570, 18, [9]):
        return False, "RIDER FAIL: A066081 has a rider"
    d = ref.DERIVED["A068635"]
    data = {i + 1: int(v) for i, v in enumerate(d["data"].split(","))}
    for m in range(1, 7):
        got = also_settles(FA, K[m], 2 * m, [m], K)
        if got != [{"sequence": "A068635", "n": m, "a(n)": data[m]}]:
            return False, f"RIDER FAIL: the published a({m}) gives {got}"
    return True, ("rider drill ok: every A069179 find settles A068635 at each "
                  "index it settles, as X - 1 under a(n); A066081 settles no "
                  "rider; the six published terms give A068635's six data")


def _evidence_names_drill():
    for fam in ref.FAMILIES:
        top = max(ref.KNOWN[fam])
        ev = dict(evidence.header(fam, ref.FAMILIES[fam]["forms"], TERM(fam),
                                  ref.KNOWN[fam][top], [top]), settles=[top])
        ok, msg = evidence.check_names(ev, TERM(fam))
        if not ok:
            return False, f"EVIDENCE NAMES FAIL: {fam} writer: {msg}"
    os.makedirs(EVID, exist_ok=True)
    return evidence.gate_names(EVID, lambda rec: TERM(rec["sequence"]))


def selftest(fam=FA):
    t0 = time.time()
    rows = []
    for g in (ref.GATES + cpu.GATES + gpu.GATES + model.GATES
              + certificate.GATES + ceiling.GATES):
        rows.append(g())
    rows.append(drills.event_kind_drill(
        lambda c: event_kind(*c), _event_cases()))
    for d in drills.standard(pool_factory=_pool_factory,
                             cursor=policy(FA)):
        rows.append(d)
    rows.append(_other_cursors_drill())
    for d in (_ceiling_drill, _zone_drill, _canary_hunt, _protocol_drill,
              _certificate_drill, _resume_drill, _promotion_drill,
              _classification_drill, _stop_on_discovery_drill,
              _adopt_drill, _families_stay_apart, _cap_cursor_drill,
              _cap_run_drill):
        rows.append(d())
    for f in ref.FAMILIES:
        rows.append(_campaign_wiring_drill(f))
        rows.append(_rediscovery_run_drill(f))
    rows.append(_evidence_names_drill())
    rows.append(_rider_drill())
    bad = 0
    for ok, msg in rows:
        log("GATE" if ok else "ALARM", ("PASS " if ok else "FAIL ") + msg)
        bad += 0 if ok else 1
    log("STAGE",
        f"{len(rows) - bad}/{len(rows)} green in {time.time() - t0:.0f}s")
    if bad:
        log("ALARM", f"{bad} FAILURES")
        return 1
    banner("STAGE", ["ALL GREEN"])
    return 0


# ---------------------------------- status ----------------------------------

def _status(fam):
    fam = ref.family(fam)
    pol = policy(fam)
    st, kind = pol.load(warn=lambda m: log("STAGE", m))
    if not st:
        log("STATUS", f"no checkpoint for {config_key(fam)} yet")
        return 0
    cen = {int(r): int(c) for r, c in st.get("census", {}).items()}
    front = max(ref.KNOWN[fam])
    while str(front + 1) in st.get("found", {}):
        front += 1
    head = f"{fam} filter {ref.index_letter(fam)} = {front + 1}"
    if kind == "adopted":
        # an older plan's cursor at a filter whose wheel moved: say what the
        # next start will do with it (Campaign.adopt_cursor), reading only
        unit, _classes, p1, p2, p3, _q2, _pb = plan_for(fam, front + 1)
        Wn = unit
        for q in gpu._wheel_primes(p1, p2, p3):
            Wn *= q
        log("STATUS", f"  cursor from plan {st.get('plan', '?')} (W = "
                      f"{int(st.get('W', 0)):,}): the next start ADOPTS it "
                      f"onto this plan's W = {Wn:,} as period "
                      f"{int(st['k']) // Wn}, launch 0 (the old work cursor "
                      f"is dropped and the segment there is swept again)")
    log("STATUS", "  ".join([
        head,
        f"swept to {TERM(fam)} = {int(st['k']):,}",
        f"work cursor period {int(st['j'])} u = {int(st.get('u', 0))}",
        census_str(cen, census_floor(fam), front),
        f"finds {st.get('discoveries', 0)}",
        f"near {st.get('near', 0)}",
        f"survivors {int(st.get('survivors', 0)):,}",
        f"elapsed {float(st.get('elapsed', 0)) / 3600:.2f} h",
        f"saved {st.get('saved', '?')}"]))
    cap = st.get("cap")
    if cap:
        log("STATUS", f"  window CAPPED at period {int(cap['j1'])} by the proved "
                      f"a({int(cap['n'])}) witness {TERM(fam)} = "
                      f"{int(cap['x']):,}: the rest of the window runs on a "
                      f"{int(cap['pb'])}-period engine and the claim at its "
                      f"close is {TERM(fam)} = "
                      f"{int(cap['j1']) * int(st.get('W', 0)):,}")
    for n, k in sorted(st.get("found", {}).items(), key=lambda x: int(x[0])):
        log("STATUS", f"  found: a({n}) = {TERM(fam)} = {int(k):,}"
                      if TERM(fam) != "a(n)" else f"  found: a({n}) = {int(k):,}")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--family", default=FA,
                    help="which sequence to hunt: " +
                         ", ".join(ref.FAMILIES) + f" (default {FA})")
    ap.add_argument("--selftest", action="store_true",
                    help="run the full gate battery and exit")
    ap.add_argument("--status", action="store_true",
                    help="read the checkpoint and say where the hunt is")
    ap.add_argument("--to", type=float, default=None,
                    help="stop at this depth on the term's line (default: "
                         "the engine ceiling, 1e40)")
    ap.add_argument("--stop-on-discovery", action="store_true",
                    help="checkpoint and exit once THIS RUN confirms a find")
    ap.add_argument("--heartbeat", type=float, default=30.0,
                    help="seconds between [STATUS] lines (default 30)")
    ap.add_argument("--workers", type=int, default=None,
                    help="classification pool size. By default it is "
                         "MEASURED at the campaign's own filter and "
                         "re-measured at every promotion: ceil(core-seconds "
                         "per second x 2). 1 classifies in the main thread "
                         "(a throttle, not a speed)")
    ap.add_argument("--worker-ramp", type=float, default=WORKER_RAMP_S,
                    help=f"seconds between worker starts (default {WORKER_RAMP_S})")
    ap.add_argument("--gpu-yield-ms", type=float, default=0.0,
                    help="idle the device this long after every launch "
                         "(1 ms against a launch of tens of ms costs a few "
                         "percent of the rate)")
    ap.add_argument("--gentle", action="store_true",
                    help="preset: --gpu-yield-ms 2 --workers 1 --worker-ramp 1.0")
    ap.add_argument("--fresh", action="store_true",
                    help="discard an existing cursor deliberately")
    args = ap.parse_args(argv)
    args.family = ref.family(args.family)
    if args.gentle:
        args.gpu_yield_ms = args.gpu_yield_ms or 2.0
        args.workers = 1
        args.worker_ramp = max(args.worker_ramp, 1.0)
    if args.selftest:
        return selftest(args.family)
    if args.status:
        return _status(args.family)
    if args.to:
        args.to = int(args.to)
    policy(args.family).refuse_mismatch(
        fresh=args.fresh,
        describe=lambda st: (f"period {st.get('j')}, u = {st.get('u')}, "
                             f"swept to {TERM(args.family)} = {st.get('k')}"))
    if args.fresh:
        for p in (ckpt_path(args.family), ckpt_path(args.family) + ".bak"):
            if os.path.exists(p):
                os.remove(p)
    return Campaign(args).run()


# Ctrl+C is a normal exit everywhere in this repo (CONVENTIONS.md
# "Stopping a run"): one path out, no traceback, exit 130.
if __name__ == "__main__":
    sys.exit(shutdown.graceful(main) or 0)
