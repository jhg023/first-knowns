# launch.py -- THE CAMPAIGN for the balanced-power entries (owner-started;
# see README.md).
#
#   A052093 / A052094  fourth powers whose digits occur with same frequency n
#   A054212 / A054213  fifth powers     ...
#   A052071 / A052072  cubes            ...
#   A052099            squares with n distinct digits each n times (complete)
#
#   python launch.py --selftest    the gate battery (never sweeps open line)
#   python launch.py --status      read the checkpoint; writes nothing
#   python launch.py               THE HUNT -- the owner's command only
#       --family A                 A052093 (default), A054212, A052071 (each
#                                  hunts n, n + 1, ... without end) or
#                                  A052099 (complete: stops at once)
#       --to X                     stop once the current LINE's sweep has
#                                  passed X roots from its start (opt-in)
#       --stop-on-discovery        stop once THIS RUN confirms a new term
#       --fresh                    discard the family's checkpoint
#       --heartbeat S              [STATUS] every S seconds (default 30)
#       --gpu-yield-ms N           idle the device N ms after every segment
#                                  (a segment is ~2 s: ~0.5% per 10 ms)
#       --gentle                   idle 10% of each segment's time (~9%)
#
# WHAT A RUN DOES.  First a canary prelude: for every published term of the
# family's canary list the GPU engine sweeps every line of that n from its
# start -- each shorter length whole, the term's own length to the published
# root -- and must find exactly the published root, and nothing before it.
# Then the open terms in order: for the first open n, the lines k = 1, 2,
# ... (N = k*n digits; a shorter power is a smaller one), each swept from its
# start root upward in segments; a line swept to its end with no term
# promotes to k + 1; the first term found is a(n), confirmed three ways
# (README, "Trust"), written to evidence/ for BOTH entries (the root and the
# power), and the campaign moves to n + 1, line k = 1.  A pair at distance 1
# is a [NEAR] line; the rest is census, counted per line.
#
# THERE IS NO LAST TERM (CLAUDE.md 5b).  A same-frequency campaign hunts
# n + 1 after n for ever; it stops on its own only at the engine's ceiling
# (a line of more than balanced_gpu.MAX_DIGITS = 127 digits, which no
# campaign reaches: README, "The ceiling").  A052099 ends at n = 10 because
# the entry does.  The model's file holds tables ahead to TABLE_THROUGH; a
# later line's table is built on demand, once.
#
# OPENINGS (CLAUDE.md 5g): a fresh start opens the family's first open n at
# k = 1 (the short lines take milliseconds) and promotes through each length;
# a find promotes to n + 1; a resume reopens at the line and root it stopped.
# One engine configuration rule serves every line (balanced_gpu.choose_K and
# the census block per line, balanced_reference.spec); BENCHMARKS.md has the
# measured rate at each family's opening and day-long lines.
#
# HOST SIDE.  The device lists only the pairs at distance <= 1; the host
# verifies each with the oracle.  There is no classification pool: the device
# is the only side that sweeps (BENCHMARKS.md, "The host side").
#
# ASCII-only log; Ctrl+C is a normal exit (boundary checkpoint, one line,
# exit 130, no traceback).

import argparse
import copy
import math
import os
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))

from huntlib.hlog import log, banner, Heartbeat               # noqa: E402
from huntlib.hostcost import HostCost                         # noqa: E402
from huntlib import checkpoint, evidence, hostcost, shutdown  # noqa: E402
from huntlib.rungs import Ladder, LiveLadder                  # noqa: E402

import balanced_reference as ref                              # noqa: E402
import balanced_search as cpu                                 # noqa: E402
import balanced_model as model                                # noqa: E402

FAMILIES = ref.FAMILIES
DEFAULT_FAMILY = "A052093"
LETTER = "a(n)"
FORMS = {
    "A052099": ("a(n) = smallest nonzero square with n distinct digits each "
                "occurring exactly n times"),
    "A052093": ("a(n)^4 is the smallest fourth power whose decimal expansion "
                "digits occur with same frequency n"),
    "A052094": ("a(n) = smallest fourth power whose decimal expansion digits "
                "occur with same frequency n"),
    "A054212": ("a(n)^5 is the smallest fifth power whose decimal digits "
                "occur with same frequency n"),
    "A054213": ("a(n) = smallest fifth power whose decimal expansion digits "
                "occur with same frequency n"),
    "A052071": ("a(n)^3 is the smallest cube whose digits occur with the "
                "same frequency n"),
    "A052072": ("a(n) = smallest cube whose digits occur with the same "
                "frequency n"),
    "A052070": ("a(n) = smallest square all of whose digits occur with the "
                "same frequency n"),
}
EVID_DIR = str(HERE / "evidence")
# A052099's campaign (2026-11-29) wrote this file under this key; engine v3
# covers the identical line with the identical census (its four frozen
# fingerprints reproduce bit for bit), so its cursor is INHERITED
A052099_V2_KEY = ("A052099|line=roots-from-ceil-sqrt-start|census-blocks="
                  + ",".join(f"{n}:{u}" for n, u in
                             sorted(ref.REGION_DIGITS.items()))
                  + f"|census-floor={ref.CENSUS_FLOOR}")
CANARIES = {"A052099": (2, 3, 4, 5, 6, 7),
            "A052093": (2, 3, 4, 5, 6, 7),
            "A054212": (2, 3, 4, 5, 6, 7, 8, 9, 10),
            "A052071": (2, 3, 4, 5, 6, 7, 8, 9)}
SEG_TARGET_S = {"union": 0.5, "set": 2.0}   # device time a segment aims at
SLOW_HOST_S = 5.0           # a host step this long gets a [WARN] (hostcost)
# the CPU engine re-sweeps this far below a find (mode "set" runs one pass
# per digit set a block allows: ~1 s at 3e5 roots)
CPU_LEG_ROOTS = {"union": 2 * 10 ** 6, "set": 3 * 10 ** 5}


def config_key(fam):
    """What a family's cursor CLAIMS: every root of each line below it swept,
    each judged by its census block (block sizes, floor and mode are part of
    that claim).  Engine versions that reproduce the frozen fingerprints
    cover the identical line with the identical census and keep the key."""
    if fam == "A052099":
        return (f"A052099|v3|e=2|lines=n*n digits from ceil(sqrt(start))|"
                f"census=union blocks "
                + ",".join(f"{n}:{u}" for n, u in
                           sorted(ref.REGION_DIGITS.items()))
                + f"|floor={ref.CENSUS_FLOOR}")
    e = FAMILIES[fam]["e"]
    return (f"{fam}|e={e}|lines=k*n digits, k=1..10, from the root of each "
            f"start|census=(block,set) pairs, blocks 10^{ref.SET_U}|floor="
            f"{ref.SET_FLOOR}|xor-mix={ref.XOR_MIX:x}")


def ckpt_path(fam):
    if fam == "A052099":
        return str(HERE / "campaign_checkpoint.json")
    return str(HERE / f"campaign_checkpoint_{fam.lower()}.json")


def ledger_name(fam):
    if fam == "A052099":
        return "balanced_discoveries.json"
    return f"{fam.lower()}_discoveries.json"


def cursor_policy(fam, path=None):
    return checkpoint.CursorPolicy(
        path or ckpt_path(fam), config_key(fam),
        accept=(A052099_V2_KEY,) if fam == "A052099" else ())


CURSORS = {fam: cursor_policy(fam) for fam in FAMILIES}


class CampaignAlarm(RuntimeError):
    """A canary missed, a leg disagreed, a term below a start: an engine
    bug by definition.  The campaign halts (exit 2)."""


def event_kind(depth, T, dist, floor):
    """The discovery-once taxonomy for one census pair of an open line: a
    fully clean pair at distance 0 is a DISCOVERY (the term), at distance 1
    a NEAR (one digit change from a term), any other pair clean to the
    line's floor is CENSUS (counted), anything shallower is nothing."""
    if depth < T:
        return "CENSUS" if depth >= floor else None
    if dist == 0:
        return "DISCOVERY"
    if dist == 1:
        return "NEAR"
    return "CENSUS"


def lkey(n, k):
    return f"{n}:{k}"


def line_start(L):
    """Where a line's sweep begins: the start of the census block holding its
    start root (the roots before the start in that block are swept too; their
    powers are below the line's start value and cannot be terms)."""
    r0 = ref.root_lo(L)
    U = 10 ** L.u
    return max(r0 - r0 % U, ref.digits_root_lo(L))


# Round 18.8: THE ETA COMES FROM THE LINE'S WORK PROFILE, NOT ITS CURRENT
# RATE.  The engine's rate swings 25x and more along a line and the start
# of every line is its slowest stretch, so the distance to a rung over the
# current rate read 4.4 days to the cubes' Q1 where ~11 h was the truth
# (OPTIMIZATION_LOG 18.7-18.8).  The profile (balanced_model.work_cost)
# says how much work lies between two offsets, from the digits alone; this
# run's own sweep of the line says what a unit of it costs on this GPU.
CAL_MIN_S = 20.0    # seconds of a line's sweep before they replace the prior


def eta_seconds(L, pos, d, cal=None, K=9):
    """Seconds to sweep line L from offset pos to offset d: the work profile
    between them times the seconds a unit of it has cost this run's sweep of
    the line -- cal = [root from, its time, root to, its time], from the
    first segment past the ramp -- or model.WORK_PRIOR_S until that sweep
    has CAL_MIN_S of wall clock and work enough in it to read (a stretch the
    planner rules out whole costs launch overhead, not work)."""
    r0 = ref.root_lo(L)
    cost = model.work_cost(L, r0 + int(pos), r0 + int(d), K)
    spc = model.WORK_PRIOR_S
    if cal is not None and cal[3] - cal[1] >= CAL_MIN_S:
        el = cal[3] - cal[1]
        cc = model.work_cost(L, cal[0], cal[2], K)
        if cc * model.WORK_PRIOR_S >= 0.2 * el:
            spc = el / cc
    return cost * spc


def depth_tokens(L):
    return (24, 32, 40, 48, 56) if L.mode == "union" else (27, 36, 45, 54, 63)


def fresh_line():
    return {"next_r": None, "census": {}, "dist": {}, "full": 0, "near": 0,
            "done": False}


def fresh_state(fam, terms):
    return {"key": config_key(fam), "family": fam, "open": list(terms),
            "terms": {}, "lines": {}, "finds": 0, "passed": [],
            "odds_passed": [], "decade": {}, "clock_s": 0.0, "swept": 0}


def from_v2(st):
    """A052099's 2026-11-29 checkpoint (keyed by n) in this launcher's
    form (keyed by line n:n): the same cursors, census and finds."""
    out = fresh_state("A052099", ref.A052099_OPEN)
    out["key"] = st["key"]
    for n_s, r in st.get("next_r", {}).items():
        line = fresh_line()
        line["next_r"] = r
        line["census"] = dict(st.get("census", {}).get(n_s, {}))
        line["dist"] = dict(st.get("dist", {}).get(n_s, {}))
        line["full"] = st.get("full", {}).get(n_s, 0)
        line["near"] = st.get("near", {}).get(n_s, 0)
        out["lines"][f"{n_s}:{n_s}"] = line
    for n_s, t in st.get("terms", {}).items():
        t = dict(t)
        t.setdefault("k", int(n_s))
        out["terms"][n_s] = t
        out["lines"][f"{n_s}:{n_s}"]["done"] = True
    for f in ("finds", "passed", "odds_passed", "decade", "clock_s", "swept"):
        if f in st:
            out[f] = st[f]
    return out


class Campaign:
    def __init__(self, engine, fam=DEFAULT_FAMILY, ckpt=None, evid_dir=EVID_DIR,
                 terms=None, canaries=None, stop_on_discovery=False, to=None,
                 heartbeat=30.0, gpu_yield_ms=0.0, gentle=False, fresh=False,
                 say=log, announce=banner, known=None, first=None):
        self.e = engine
        self.fam = fam
        self.F = FAMILIES[fam]
        self.ckpt = ckpt or ckpt_path(fam)
        self.policy = CURSORS[fam].at(self.ckpt)
        self.evid_dir = evid_dir
        self.ledger = os.path.join(evid_dir, ledger_name(fam))
        # None: every n from the family's first open one upward, WITH NO LAST
        # TERM (balanced_reference.open_terms; CLAUDE.md 5b).  A tuple bounds
        # the run to those terms: the drills' known territory only.
        self.terms = None if terms is None else tuple(terms)
        self.first = first
        # the longest line the engine sweeps: a campaign that reaches it
        # stops there, the only end a same-frequency campaign has
        import balanced_gpu
        self.max_digits = int(getattr(engine, "max_digits",
                                      balanced_gpu.MAX_DIGITS))
        self.canaries = tuple(CANARIES[fam] if canaries is None else canaries)
        # the published terms the canaries and drills read (cut back in drills)
        self.known = dict(known if known is not None else ref.KNOWN[fam])
        self.stop_on_discovery = stop_on_discovery
        self.to = None if to is None else int(to)
        self.interval = float(heartbeat)
        self.yield_s = float(gpu_yield_ms) / 1000.0
        self.gentle = gentle
        self.say, self.announce = say, announce
        self.found_this_run = False          # the --stop-on-discovery latch
        self.hb = None
        self.hc = HostCost(say=say, warn_s=SLOW_HOST_S)
        self.host_s = 0.0
        self.dev_s = 0.0
        self.wall0 = time.time()
        self._last_save = 0.0
        self._wrote_evidence = False
        self.seg = None
        st, kind = (None, None)
        if not fresh:
            st, kind = self.policy.load(warn=lambda m: self.say("WARN", m))
            if st is not None and kind == "inherited":
                st = from_v2(st)
                st["key"] = config_key(fam)
        self.resumed = st is not None
        self.st = st if st is not None else fresh_state(
            fam, self.terms or (self.first or ref.FIRST_OPEN[fam],))
        self.boundary = copy.deepcopy(self.st)
        self._lad = LiveLadder(self._build_ladder)
        self._tables = {}
        # per line: this run's sweep of it past the ramp, for the ETA
        # ([root from, time, root to, time]; eta_seconds)
        self._cal = {}

    # ------------------------------------------------------------ frontier
    def spec(self, n, k):
        return ref.spec(self.fam, n, k if self.fam != "A052099" else None)

    def hunted(self):
        """The terms this run hunts, in order: without end for a
        same-frequency entry, to n = 10 for A052099, or a drill's tuple."""
        if self.terms is not None:
            return iter(self.terms)
        return ref.open_terms(self.fam, self.first)

    def current(self):
        """(n, k) of the line being hunted; (n, None) when n has no line left
        to sweep (every length swept with no term, or the next one past the
        engine's ceiling: stuck() says which); None only when a FINITE list
        is exhausted -- A052099's ten terms, or a drill's tuple."""
        for n in self.hunted():
            if str(n) in self.st["terms"]:
                continue
            for k in ref.lengths(self.fam, n):
                line = self.st["lines"].get(lkey(n, k))
                if line is None or not line["done"]:
                    if self.spec(n, k).N > self.max_digits:
                        return n, None
                    return n, k
            return n, None
        return None

    def stuck(self, n):
        """Why a(n) has no line left: the engine's ceiling, or every length
        swept."""
        for k in ref.lengths(self.fam, n):
            line = self.st["lines"].get(lkey(n, k))
            if line is None or not line["done"]:
                N = self.spec(n, k).N
                return (f"the engine's ceiling: a({n})'s next length is {N} "
                        f"digits, past the {self.max_digits} the GPU engine "
                        f"sweeps (balanced_gpu.MAX_DIGITS; README, \"The "
                        f"ceiling\")")
        return (f"every length of a({n}) swept with no term (ten distinct "
                f"digits; impossible by the model, reported as a ceiling)")

    def line(self, n, k):
        key = lkey(n, k)
        if key not in self.st["lines"]:
            ln = fresh_line()
            ln["next_r"] = line_start(self.spec(n, k))
            self.st["lines"][key] = ln
        ln = self.st["lines"][key]
        if ln["next_r"] is None:
            ln["next_r"] = line_start(self.spec(n, k))
        return ln

    def offset(self, n=None, k=None):
        cur = self.current() if n is None else (n, k)
        if cur is None or cur[1] is None:
            return 0
        n, k = cur
        return self.line(n, k)["next_r"] - ref.root_lo(self.spec(n, k))

    def _table(self, n, k):
        """The model's table for line (n, k) and P(no term on the shorter
        lines): from model_results.json, built here only if absent (a term
        past the file's TABLE_THROUGH, or a drill's) -- once per line, cached,
        at most a few seconds."""
        key = (n, k)
        if key not in self._tables:
            L = self.spec(n, k)
            if self.fam == "A052099":
                t = model.load_odds_table(n) or model.odds_table_a052099(n)
                self._tables[key] = (t, 1.0)
            else:
                try:
                    m = model.load_model()
                    t = [(int(x), float(E)) for x, E in
                         m["line_tables"][f"{self.fam}:{n}:{k}"]]
                    pn = m["terms"][f"{self.fam}:{n}"]["lines"][str(k)][
                        "P_none_before"]
                except Exception:
                    # a line the file does not hold: the same table and the
                    # same P(none before), built by the same functions
                    t = model.line_table(L)
                    pn = model.p_none_before(self.fam, n, k)
                self._tables[key] = (t, pn)
        return self._tables[key]

    def _build_ladder(self, frontier, n, k):
        L = self.spec(n, k)
        top = float(ref.root_hi(L) + 1 - ref.root_lo(L))
        lab = f"the end of the {L.N}-digit powers"
        if self.fam == "A052099":
            try:
                preds = model.load_predictions()
            except Exception:
                preds = {}
            if n not in preds:
                preds = model.predictions_a052099((n,))
            return Ladder.from_predictions({n: preds[n]}, ceiling=top,
                                           ceiling_label=lab)
        t, pn = self._table(n, k)
        qs = model.line_quantiles(t, pn)
        qs = {q: x for q, x in qs.items() if x}
        return Ladder.from_predictions({n: qs}, ceiling=top, ceiling_label=lab)

    def ladder(self):
        cur = self.current()
        if cur is None or cur[1] is None:
            return Ladder()
        n, k = cur
        return self._lad.get(n - 1, n, k)

    def odds(self):
        """P(a(n) within the roots swept so far, or on a shorter line)."""
        cur = self.current()
        if cur is None or cur[1] is None:
            return None
        n, k = cur
        t, pn = self._table(n, k)
        x = max(self.offset(n, k), 0)
        if self.fam == "A052099":
            return model.odds_at(t, x)
        return model.odds_at(t, x, pn)

    # -------------------------------------------------------------- events
    def _alarm(self, msg):
        self.say("ALARM", msg)
        raise CampaignAlarm(msg)

    def _term_root(self, n):
        v = self.known[n]
        return ref.iroot(v, self.F["e"]) if self.fam == "A052099" else v

    def prelude(self):
        """The canaries: for each, every line of its n from the start -- the
        shorter lengths whole, its own length to the published root -- must
        list exactly the published root at distance 0, and nothing before."""
        for n in self.canaries:
            rt = self._term_root(n)
            Lt = ref.term_line(self.fam, n, self.known[n])[0] \
                if self.fam != "A052099" else self.spec(n, n)
            t0 = time.time()
            swept = 0
            for k in ref.lengths(self.fam, n):
                L = self.spec(n, k)
                if L.N > Lt.N:
                    break
                if self.hb is not None:
                    self.hb.doing(f"canary prelude: n = {n}, the {L.N}-digit "
                                  f"powers")
                hi = (rt + 1) if L.N == Lt.N else ref.root_hi(L) + 1
                c = self.e.sweep(L, line_start(L), hi)
                swept += hi - line_start(L)
                hits = [r for r, d in c["emit"] if d == 0]
                want = [rt] if L.N == Lt.N else []
                if hits != want:
                    self._alarm(f"canary a({n}) of {self.fam}: the "
                                f"{L.N}-digit line listed {hits[:4]} as terms, "
                                f"want exactly {want}")
            self.say("CANARY-GOLD",
                     f"{self.fam} a({n}) = {self.known[n]} rediscovered as the "
                     f"least term over every line of n = {n} ({swept:.3g} roots "
                     f"swept, {time.time() - t0:.1f} s)")

    def _bump(self, ln, c):
        for d, v in c["cnt"].items():
            ln["census"][str(d)] = ln["census"].get(str(d), 0) + v
        for d, v in c["dist"].items():
            ln["dist"][str(d)] = ln["dist"].get(str(d), 0) + v
        ln["full"] += c["full"]

    def census_str(self, n=None, k=None):
        cur = self.current() if n is None else (n, k)
        if cur is None or cur[1] is None:
            return "census --"
        n, k = cur
        L = self.spec(n, k)
        ln = self.line(n, k)
        cen = ln["census"]
        parts = [f"{D}:{sum(v for d, v in cen.items() if int(d) >= D)}"
                 for D in depth_tokens(L)]
        parts.append(f"full:{ln['full']}")
        dist = ln["dist"]
        dd = " ".join(f"{d}:{dist.get(str(d), 0)}" for d in (1, 2, 3)) + \
            f" 4+:{sum(v for d, v in dist.items() if int(d) >= 4)}"
        return "census depth " + " ".join(parts) + " | dist " + dd

    def _near(self, L, ln, r):
        with self.hc.item(f"verifying the distance-1 power at root {r}"):
            d = ref.distance(r ** L.e, L)
            if d != 1:
                self._alarm(f"root {r}: listed at distance 1, the oracle "
                            f"says {d}")
            ln["near"] += 1
            self.say("NEAR", f"{self.fam} a({L.n}): the power of root {r} is "
                             f"ONE digit change from a term ({L.N} digits; "
                             f"{r - ref.root_lo(L):,} roots from the line's "
                             f"start; near #{ln['near']} of this line; "
                             f"verified by the oracle)")

    def _discovery(self, L, r, seg_lo, seg_hi):
        st = self.st
        n, k, e = L.n, L.k, L.e
        v = r ** e
        self.hc.expect("discovery verification")
        self.say("STAGE", f"candidate {self.fam} a({n}) at root {r}: running "
                          f"the three confirmations")
        if self.hb is not None:
            self.hb.doing(f"verifying a candidate a({n}) at root {r}")
        # leg 2: the definition (the oracle)
        leg2 = ref.is_term(v, self.fam, n) and ref.is_term_value(v, L) and \
            ref.distance(v, L) == 0
        if not leg2:
            self._alarm(f"root {r}: listed at distance 0 but the oracle says "
                        f"its power is not a term")
        # leg 3a: the census block holding the find, re-swept by the GPU
        # engine at a different wheel depth -- the census must be identical
        b_lo, b_hi = cpu.block(L, r)
        b_lo, b_hi = max(b_lo, seg_lo), min(b_hi, seg_hi)
        K = self.e.choose_K(L, b_lo, b_hi)
        base = self.e.sweep(L, b_lo, b_hi, K=K)
        alt = self.e.sweep(L, b_lo, b_hi, K=max(1, K - 1))
        ok3a, m3a = cpu.compare(base, alt, L.floor)
        hits_alt = [x for x, d in alt["emit"] if d == 0]
        if not ok3a or not hits_alt or min(hits_alt) != r:
            self._alarm(f"root {r}: the alternate-wheel re-sweep of its block "
                        f"disagrees ({m3a}; terms {hits_alt[:3]})")
        # leg 3b: the CPU engine, an independent implementation, over the
        # roots just below the find
        lo3 = max(ref.root_lo(L), r - CPU_LEG_ROOTS[L.mode])
        c3 = cpu.census(L, lo3, r + 1)
        hits3 = [x for x, d in c3["emit"] if d == 0]
        if hits3 != [r] or not cpu.is_term(v, L):
            self._alarm(f"root {r}: the CPU engine's re-sweep of [{lo3}, {r}] "
                        f"lists terms {hits3[:3]}")
        counts = {str(d): c for d, c in sorted(ref.counts(v).items())}
        p_model = self.odds()
        lines = []
        for kk in ref.lengths(self.fam, n):
            Lk = self.spec(n, kk)
            lnk = self.line(n, kk)
            if kk == k:
                lines.append({"distinct_digits": kk, "digits": Lk.N,
                              "swept_from_root": line_start(Lk),
                              "start_root": ref.root_lo(Lk),
                              "swept_to_root": r})
                break
            lines.append({"distinct_digits": kk, "digits": Lk.N,
                          "swept_from_root": line_start(Lk),
                          "start_root": ref.root_lo(Lk),
                          "swept_to_root": ref.root_hi(Lk), "whole": True,
                          "terms": 0})
        common = {
            "n": n, "settles": [n], "root": r, "power": v, "digits": L.N,
            "distinct_digits": k, "digit_counts": counts,
            "verification": "3-way",
            "leg1_engine": (f"GPU engine {getattr(self.e, 'name', '')}: "
                            f"listed at distance 0 (every one of its {L.N} "
                            f"digits counted on the device)"),
            "leg2_definition": ("oracle: an exact integer e-th root gives it "
                                "back; str() has N digits, k distinct, each n "
                                "times; distance 0 over every k-subset"),
            "leg3_rederivation": {
                "alternate_wheel": (f"the census block [{b_lo}, {b_hi}) "
                                    f"re-swept at wheel depth {max(1, K - 1)} "
                                    f"(production {K}): identical census, "
                                    f"least term the same root"),
                "cpu_engine": (f"balanced_search.census over the roots "
                               f"[{lo3}, {r}]: this root is its only term; "
                               f"digit counts by divmod agree")},
            "least_claim": {
                "lines": lines,
                "basis": ("every line of n shorter than this one swept whole "
                          "and this one from its start to the root, every "
                          "root judged by the census block holding it; a "
                          "root the engine did not list was dropped only for "
                          "a digit its block's sets forbid below the common "
                          "prefix, a class mod 9 its set excludes, or an "
                          "infeasible prefix; each start is the least "
                          "admissible value of its length (README)"),
                "canaries": (f"a({self.canaries[0]})..a({self.canaries[-1]}) "
                             f"rediscovered over every line of their n by "
                             f"this run" if self.canaries else "none"),
                "cursor_key": config_key(self.fam)},
            "census_at_find": self.census_str(n, k),
            "model_P_at_find": p_model,
            "found_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        }
        recs = []
        if self.fam == "A052099":
            out = evidence.header("A052099", FORMS["A052099"], LETTER, v, [n])
            out.update(common)
            recs.append((out, f"balanced_a{n}.json"))
        else:
            rs, ps = self.F["root_seq"], self.F["power_seq"]
            a = evidence.header(rs, FORMS[rs], LETTER, r, [n])
            a.update(common)
            a["also_settles"] = [{"sequence": ps, "n": n, LETTER: v}]
            b = evidence.header(ps, FORMS[ps], LETTER, v, [n])
            b.update(common)
            b["also_settles"] = [{"sequence": rs, "n": n, LETTER: r}]
            recs += [(a, f"{rs}_a{n}.json"), (b, f"{ps}_a{n}.json")]
        for out, name in recs:
            evidence.record(out, self.evid_dir, name, self.ledger, key=LETTER,
                            label="DISCOVERY")
        lad_before = self.ladder()
        st["terms"][str(n)] = {"n": n, "k": k, "root": r, "value": str(v),
                               "offset": r - ref.root_lo(L),
                               "found_utc": common["found_utc"]}
        self.line(n, k)["done"] = True
        st["finds"] += 1
        self.found_this_run = True
        self._wrote_evidence = True
        self.announce("DISCOVERY", [
            f"{self.fam} a({n}) = {r}" + ("" if self.fam == "A052099" else
                                          f"   ({self.F['power_seq']} a({n}) = "
                                          f"{v})"),
            f"{L.N} digits, {k} distinct each {n} times; "
            f"{r - ref.root_lo(L):,} roots from the start of its line (model P "
            f"{100 * (p_model or 0):.0f}% by then)",
            "verified 3-way: the device's digit counts; the oracle (str); an "
            "alternate-wheel GPU re-sweep and the CPU engine",
            "evidence: " + ", ".join(f"evidence/{nm}" for _o, nm in recs)])
        retired = lad_before.retired_by(n, n - 1, only_term=n)
        nxt = self.current()
        self.say("RUNG", f"a({n}) found: retired {retired or 'no rungs'}; "
                         + (f"the campaign moves to a({nxt[0]})" if nxt else
                            "the entry is complete" if self.terms is None
                            else "every term of this drill's list is found"))

    # ------------------------------------------------------------ boundary
    def _check_rungs(self):
        cur = self.current()
        if cur is None or cur[1] is None:
            return
        n, k = cur
        st = self.st
        pos = self.offset(n, k)
        lad = self.ladder()
        for lab in lad.newly_passed(pos, n - 1, st["passed"], only_term=n):
            st["passed"].append(lab)
            nxt = lad.next_rung(pos, n - 1, only_term=n)
            self.say("RUNG", f"passed {lab} on the {self.spec(n, k).N}-digit "
                             f"line ({lad.progress_str(pos, n - 1, st['passed'], only_term=n)})"
                             + (f" -- next: {nxt[0]} at {nxt[1]:.3g}"
                                if nxt else ""))
        d = int(math.log10(pos)) if pos > 0 else 0
        key = lkey(n, k)
        if d > st["decade"].get(key, 0) and d >= 9:
            st["decade"][key] = d
            self.say("MILESTONE", f"a({n}): swept the first 10^{d} roots of "
                                  f"the {self.spec(n, k).N}-digit length; "
                                  f"{self.census_str(n, k)}")
        p = self.odds()
        for q in (25, 50, 75, 90):
            tag = f"{n}:{q}"
            if p is not None and p * 100 >= q and tag not in st["odds_passed"]:
                st["odds_passed"].append(tag)
                self.say("MILESTONE", f"past the model's {q}% point for "
                                      f"a({n}) ({pos:.4g} roots into the "
                                      f"{self.spec(n, k).N}-digit line); "
                                      f"{self.census_str(n, k)}")

    def mark_boundary(self):
        self.st["clock_s"] += time.time() - self._clock_t
        self._clock_t = time.time()
        self.boundary = copy.deepcopy(self.st)

    def save(self, force=False):
        now = time.time()
        if not (force or self._wrote_evidence
                or now - self._last_save >= self.interval):
            return None
        landed = checkpoint.save(self.ckpt, self.boundary)
        if landed:
            self._last_save = now
            self._wrote_evidence = False
        return landed

    def _on_interrupt(self):
        landed = checkpoint.save(self.ckpt, self.boundary)
        what = ("written" if landed else
                "NOT written (file locked; the previous one stands)")
        st = self.boundary
        where = "every term of this run found"
        for n in self.hunted():
            if str(n) in st["terms"]:
                continue
            for k in ref.lengths(self.fam, n):
                ln = st["lines"].get(lkey(n, k))
                if ln is None or not ln["done"]:
                    L = self.spec(n, k)
                    r = ln["next_r"] if ln and ln["next_r"] else line_start(L)
                    where = (f"a({n}) on the {L.N}-digit line at "
                             f"{r - ref.root_lo(L):,} roots from its start")
                    break
            break
        return f"checkpoint {what} at the last segment boundary: {where}"

    # -------------------------------------------------------------- status
    def status_line(self):
        st = self.st
        cur = self.current()
        rate = self.hb.rate() if self.hb else 0.0
        if cur is None:
            return (f"{self.fam}: every term of the entry found; "
                    f"{st['finds']} new")
        n, k = cur
        if k is None:
            return f"{self.fam} a({n}): stopped at {self.stuck(n)}"
        L = self.spec(n, k)
        pos = self.offset(n, k)
        span = ref.root_hi(L) + 1 - ref.root_lo(L)
        bits = [f"{self.fam} a({n}), the {L.N}-digit length",
                f"{max(pos, 0):.5g} of {span:.3g} roots from the line's start",
                f"{rate:.3g} roots/s", self.census_str(n, k),
                f"near {self.line(n, k)['near']}",
                f"terms new {st['finds']}"]
        wall = max(time.time() - self.wall0, 1e-9)
        bits.append(f"device {100 * self.dev_s / wall:.0f}% host "
                    f"{100 * self.host_s / wall:.1f}% of wall")
        slow = self.hc.status()
        if slow:
            bits.append(slow)
        p = self.odds()
        if p is not None:
            bits.append(f"P(a({n}) by now) {100 * p:.0f}%")
        bits.append(self.next_str(L, n, k, max(pos, 0), rate))
        s = " | ".join(bits)
        stall = self.hb.stalled() if self.hb else None
        if stall:
            s += (f" -- no segment closed since the last status: "
                  f"{stall[0]} for {stall[1]:.0f}s")
        return s

    def next_str(self, L, n, k, pos, rate):
        """`next: a(14) Q1 at 4.03e+21 (ETA 11.1h)`: the ETA from the line's
        work profile (eta_seconds) in mode "set"; from the current rate in
        mode "union" (A052099, complete), or if the profile fails -- said in
        the line, never silently."""
        lad = self.ladder()
        nxt = lad.next_rung(pos, n - 1, n)
        if L.mode != "set" or nxt is None or nxt[1] <= pos:
            return lad.status_str(pos, n - 1, rate=rate, only_term=n)
        K = min(getattr(self.e, "k_max_set", 9),
                L.u + getattr(self.e, "sub_digits", 4))
        try:
            s = eta_seconds(L, pos, nxt[1], self._cal.get(lkey(n, k)), K)
        except Exception as exc:
            return (lad.status_str(pos, n - 1, rate=rate, only_term=n)
                    + f" (ETA at the current rate: the work profile failed: "
                      f"{exc!r})")
        return lad.status_str(pos, n - 1, rate=(nxt[1] - pos) / s
                              if s > 0 else None, only_term=n)

    # ----------------------------------------------------------------- run
    def segment(self, n, k):
        """Sweep the next stretch of line (n, k) from its cursor."""
        st = self.st
        L = self.spec(n, k)
        ln = self.line(n, k)
        cur = ln["next_r"]
        top = ref.root_hi(L) + 1
        if self.seg is None:
            self.seg = 10 ** L.u
        end = min(top, cur + max(1, int(self.seg)))
        if self.to is not None:
            end = min(end, max(cur + 1, ref.root_lo(L) + self.to))
        self.hb.doing(f"sweeping a({n}) on the {L.N}-digit line from "
                      f"{cur - ref.root_lo(L):,} roots past its start")
        t0 = time.time()
        c = self.e.sweep(L, cur, end)
        hits = sorted(r for r, d in c["emit"] if d == 0)
        if hits and hits[0] < ref.root_lo(L):
            self._alarm(f"a term below the line's start at root {hits[0]}: "
                        f"impossible")
        if hits and hits[0] + 1 < end:
            # a term's line ENDS at its root: re-sweep the segment up to the
            # find, so the census and the cursor do not depend on how long
            # this segment happened to be
            end = hits[0] + 1
            c = self.e.sweep(L, cur, end)
            hits = sorted(r for r, d in c["emit"] if d == 0)
        t1 = time.time()
        self.dev_s += t1 - t0
        # the ETA's calibration: this run's sweep of the line from its first
        # segment past the ramp (segments start at one census block and grow
        # 4x; the ramp's small ones are mostly launch overhead)
        # (a new list each time: the heartbeat's thread reads it whole)
        cal = self._cal.get(lkey(n, k))
        if cal is not None:
            self._cal[lkey(n, k)] = [cal[0], cal[1], end, t1]
        elif t1 - t0 >= 0.5 * SEG_TARGET_S[L.mode]:
            self._cal[lkey(n, k)] = [end, t1, end, t1]
        for r, d in c["emit"]:
            if d == 1 and r >= ref.root_lo(L) and (not hits or r < hits[0]):
                self._near(L, ln, r)
        self._bump(ln, c)
        st["swept"] += end - cur
        ln["next_r"] = end
        if hits:
            with self.hc.item(f"confirming a({n}) at root {hits[0]}"):
                self._discovery(L, hits[0], cur, end)
        elif end >= top:
            ln["done"] = True
            self.say("STAGE", f"{self.fam} a({n}): no term among the {L.N}-"
                              f"digit powers: all {top - line_start(L):,} roots "
                              f"of the length swept; {self.census_str(n, k)}; "
                              f"moving to "
                              + (f"the {L.N + n}-digit length" if k < 10
                                 else "no further length (ten digits)"))
        self.host_s += time.time() - t1
        # the next segment: ~SEG_TARGET_S of device time, grown at most 4x
        dt = max(t1 - t0, 1e-4)
        want = (end - cur) * SEG_TARGET_S[L.mode] / dt
        self.seg = max(10 ** L.u, min(want, 4 * (end - cur)))
        if hits or ln["done"]:
            # a new line starts from one block and grows: its blocks and its
            # rate are its own
            self.seg = None
        pause = self.yield_s + (0.1 * (t1 - t0) if self.gentle else 0.0)
        if pause > 0:
            time.sleep(pause)

    def run(self):
        st = self.st
        self._clock_t = time.time()
        self.hb = Heartbeat(self.interval)
        self.hc.hb = self.hb
        self.hb.mark(st["swept"])
        self.hb.start(self.status_line)
        cb = shutdown.on_interrupt(self._on_interrupt)
        why = None
        try:
            if self.canaries:
                self.prelude()
            while True:
                cur = self.current()
                if cur is None:
                    # only a FINITE list ends: A052099 (n <= 10), or a drill
                    why = ("every term of the entry is found: it is complete "
                           "(n distinct digits, so n <= 10)"
                           if self.terms is None else
                           "every term of this drill's list is found")
                    break
                n, k = cur
                if k is None:
                    why = self.stuck(n)
                    break
                if self.stop_on_discovery and self.found_this_run:
                    why = "--stop-on-discovery: this run confirmed a new term"
                    break
                if self.to is not None and self.offset(n, k) >= self.to:
                    why = (f"reached --to {self.to:g} roots on a({n})'s "
                           f"{self.spec(n, k).N}-digit line")
                    break
                self.segment(n, k)
                self._check_rungs()
                self.mark_boundary()
                self.hb.mark(st["swept"])
                self.save()
        finally:
            self.hb.stop()
            try:
                shutdown._callbacks.remove(cb)
            except ValueError:
                pass
        landed = self.save(force=True)
        cur = self.current()
        where = (f"a({cur[0]}) on the {self.spec(*cur).N}-digit line, "
                 f"{self.offset(*cur):,} roots from its start"
                 if cur and cur[1] else
                 f"a({cur[0]}) has no line left" if cur else
                 "nothing left to hunt")
        self.say("STAGE", f"stopped: {why}; {where}; {st['finds']} new term"
                          f"{'s' if st['finds'] != 1 else ''}; checkpoint "
                          f"{'written' if landed else 'DEFERRED (locked)'}")
        return 0


# --------------------------------------------------------------- commands
def print_status(fam=DEFAULT_FAMILY, policy=None):
    policy = policy or CURSORS[fam]
    st, kind = policy.load(warn=lambda m: log("WARN", m))
    F = FAMILIES[fam]
    if st is None:
        print(f"{fam}: no checkpoint: a fresh campaign runs the canary prelude "
              f"and opens a({ref.FIRST_OPEN[fam]}) at k = 1, then every n "
              f"after it" + (" to a(10)" if fam in ref.LAST_N else
                             ", with no last term"))
        return 0
    if kind == "inherited":
        st = from_v2(st)
    print(f"{fam}: {ref.NAMES[fam]}" + (f"  (with {F['power_seq']})"
                                        if F["root_seq"] else ""))
    print(f"  [{st['key']}]  campaign clock {st['clock_s'] / 3600:.2f} h")
    for n_s, t in sorted(st["terms"].items(), key=lambda x: int(x[0])):
        if fam == "A052099":
            print(f"  a({n_s}) = {t['value']}   (root {t['root']}, "
                  f"{t['offset']:,} roots from the start; found {t['found_utc']})")
        else:
            print(f"  {fam} a({n_s}) = {t['root']}   {F['power_seq']} "
                  f"a({n_s}) = {t['value']}   ({len(t['value'])} digits, "
                  f"{t['k']} distinct; found {t['found_utc']})")
    for key, ln in sorted(st["lines"].items(),
                          key=lambda x: tuple(int(v) for v in x[0].split(":"))):
        n, k = (int(v) for v in key.split(":"))
        L = ref.spec(fam, n, k if fam != "A052099" else None)
        cen = ln["census"]
        toks = " ".join(f"{D}:{sum(v for d, v in cen.items() if int(d) >= D)}"
                        for D in depth_tokens(L))
        r = ln["next_r"] or line_start(L)
        state = ("done" if ln["done"] else
                 f"open, swept {max(r - ref.root_lo(L), 0):,} roots from its start")
        print(f"  a({n}), the {L.N}-digit length: {state}; census depth {toks} "
              f"full:{ln['full']}; near {ln['near']}")
    nxt = next((n for n in ref.open_terms(fam) if str(n) not in st["terms"]),
               None)
    print(f"  next open term: a({nxt}) (the hunt has no last term)"
          if nxt is not None and fam not in ref.LAST_N else
          f"  next open term: a({nxt})" if nxt is not None
          else "  every term of the entry is found: it is complete")
    return 0


def campaign(args, fam=None, policy=None, evid_dir=EVID_DIR, say=log,
             announce=banner, terms=None, canaries=None, engine=None,
             known=None):
    """The owner's entry point.  `policy`, `evid_dir`, `say`, `announce`,
    `terms`, `canaries`, `known` and `engine` exist so that the selftest can
    drive THIS function, unchanged, over KNOWN territory (published terms cut
    back from the table) against a scratch checkpoint -- never over an open
    term."""
    import balanced_gpu
    from huntlib.gpu import device_report
    fam = fam or args.family
    policy = policy or CURSORS[fam]
    policy.refuse_mismatch(
        fresh=args.fresh,
        describe=lambda s: f"lines {list(s.get('lines', s.get('next_r', {})))}")
    if engine is None:
        if not balanced_gpu.available():
            say("ALARM", "no CUDA device: this campaign runs on the GPU engine")
            return 2
        engine = balanced_gpu.Engine()
    F = FAMILIES[fam]
    say("STAGE", f"{fam}: {ref.NAMES[fam]}" +
        (f" (and {F['power_seq']}, its powers)" if F["root_seq"] else ""))
    say("STAGE", device_report(engine.held_bytes()))
    c = Campaign(engine, fam=fam, ckpt=policy.path, evid_dir=evid_dir,
                 terms=terms, canaries=canaries,
                 stop_on_discovery=args.stop_on_discovery, to=args.to,
                 heartbeat=args.heartbeat, gpu_yield_ms=args.gpu_yield_ms,
                 gentle=args.gentle, fresh=args.fresh, say=say,
                 announce=announce, known=known)
    cur = c.current()
    say("STAGE", ("resuming" if c.resumed else "fresh start") +
        (f" at a({cur[0]}), the {c.spec(*cur).N}-digit line, "
         f"{max(c.offset(*cur), 0):,} roots from its start"
         if cur and cur[1] else ": nothing open") +
        f"; {c.st['finds']} new term(s) so far; host verification in-process"
        f" (no pool: the device lists a few pairs a line)")
    try:
        return c.run()
    except CampaignAlarm:
        checkpoint.save(c.ckpt, c.boundary)
        say("STAGE", "HALTED on an alarm; the checkpoint stands at the last "
                     "good segment boundary; exit 2")
        return 2


# ------------------------------------------------------------ the selftest
def _quiet(lines):
    return lambda tag, msg: lines.append((tag, msg if isinstance(msg, str)
                                          else " / ".join(msg)))


def _eta_drill(engine, tmp):
    """Round 18.8: a campaign standing where the owner's A052093 campaign
    stood (a(14), the 84-digit line, 8.72e16 roots in, its live rate there
    5.5e14 roots/s) prints the work profile's ETA in [STATUS]: the prior
    before its sweep is calibrated, this run's own seconds per unit of work
    after, the prior again for a calibration too short to read -- and none
    of them the distance over the current rate (3.8 days to Q1 there, where
    the profile and the measured strata say ~1.5 days).  No sweep runs."""
    from huntlib.rungs import eta_str
    fam, n, k = "A052093", 14, 6
    c = Campaign(engine, fam=fam, ckpt=os.path.join(tmp, "eta.json"),
                 evid_dir=os.path.join(tmp, "ev-eta"), fresh=True,
                 say=_quiet([]), announce=_quiet([]), heartbeat=3600,
                 terms=(n,), canaries=())
    L = c.spec(n, k)
    r0 = ref.root_lo(L)
    for kk in ref.lengths(fam, n):
        ln = c.st["lines"].setdefault(lkey(n, kk), fresh_line())
        if kk < k:
            ln["done"] = True
    pos = 87240976275656378
    c.st["lines"][lkey(n, k)]["next_r"] = r0 + pos
    lab, d = c.ladder().next_rung(pos, n - 1, n)
    live = 5.5e14
    K = min(engine.k_max_set, L.u + engine.sub_digits)
    prior = eta_seconds(L, pos, d, None, K)
    c._cal[lkey(n, k)] = [r0 + 43440000000000000, 0.0,
                          r0 + 79736000000000000, 66.0]
    calib = eta_seconds(L, pos, d, c._cal[lkey(n, k)], K)
    line_cal = c.next_str(L, n, k, pos, live)
    short = eta_seconds(L, pos, d, [r0 + 43440000000000000, 0.0,
                                    r0 + 45000000000000000, 5.0], K)
    c._cal.clear()
    line_prior = c.next_str(L, n, k, pos, live)
    want_prior = f"ETA {eta_str(d - pos, (d - pos) / prior)}"
    want_cal = f"ETA {eta_str(d - pos, (d - pos) / calib)}"
    naive = (d - pos) / live
    ok = ("Q1" in lab and want_prior in line_prior and want_cal in line_cal
          and short == prior and calib != prior
          and prior < naive / 1.8 and calib < naive / 1.8
          and f"ETA {eta_str(d - pos, live)}" not in line_prior)
    return (ok, f"ETA drill (A052093 a(14) at 8.72e16 roots into the 84-digit "
                f"line, the owner's cursor): [STATUS] reads the work "
                f"profile's {lab} ETA -- {prior / 3600:.0f} h at the prior, "
                f"{calib / 3600:.0f} h calibrated on 66 s of this run's sweep, "
                f"the prior again under {CAL_MIN_S:.0f} s -- not the "
                f"{naive / 86400:.1f} days of the distance over the current "
                f"rate")


def drills(engine):
    """The launcher's own drills, as [(ok, msg)].  Every campaign driven
    here runs over KNOWN territory: the published tables cut back so that
    published terms play the open ones."""
    import argparse as _ap
    import tempfile
    from huntlib import drills as hdrills
    out = []
    out.append(hdrills.event_kind_drill(
        lambda c: event_kind(*c),
        [((72, 72, 0, 27), "DISCOVERY"), ((72, 72, 1, 27), "NEAR"),
         ((72, 72, 5, 27), "CENSUS"), ((30, 72, None, 27), "CENSUS"),
         ((26, 72, None, 27), None), ((27, 72, None, 27), "CENSUS"),
         ((24, 64, None, 24), "CENSUS"), ((23, 64, None, 24), None)]))
    # evidence names: both entries of a find, each under a(n) in its own words
    good = True
    for fam in ("A052093", "A054212", "A052071"):
        F = FAMILIES[fam]
        n = max(ref.KNOWN[fam])
        r = ref.KNOWN[fam][n]
        a = dict(evidence.header(F["root_seq"], FORMS[F["root_seq"]], LETTER,
                                 r, [n]), settles=[n])
        b = dict(evidence.header(F["power_seq"], FORMS[F["power_seq"]], LETTER,
                                 r ** F["e"], [n]), settles=[n])
        good = good and evidence.check_names(a, LETTER)[0] and \
            evidence.check_names(b, LETTER)[0]
        bad = evidence.check_names(dict(a, forms="the root x with ..."),
                                   LETTER)[0]
        good = good and not bad
    gn = evidence.gate_names(EVID_DIR, LETTER)
    out.append((good and gn[0],
                "evidence names: a find's two records carry the root under the "
                "root entry's a(n) and the power under the power entry's a(n), "
                "each beside a `forms` in that entry's own words with its "
                "oeis_terms map; a `forms` without a(n) is refused; " + gn[1]))
    tmp = tempfile.mkdtemp(prefix="balanced-drill-")
    try:
        # the campaign over known territory: A054212 with a(4), a(5), a(6)
        # playing the open terms (every line of n = 4, 5, 6 below each)
        fam = "A054212"
        cut = (4, 5, 6)
        lines = []
        kw = dict(fam=fam, say=_quiet(lines), announce=_quiet(lines),
                  heartbeat=3600, terms=cut, canaries=(2, 3))
        a = Campaign(engine, ckpt=os.path.join(tmp, "a.json"),
                     evid_dir=os.path.join(tmp, "ev-a"), **kw)
        a.run()
        got = {int(k): int(t["root"]) for k, t in a.st["terms"].items()}
        b1 = Campaign(engine, ckpt=os.path.join(tmp, "b.json"),
                      evid_dir=os.path.join(tmp, "ev-b"), to=3 * 10 ** 7, **kw)
        b1.run()
        mid = dict(b1.st["terms"])
        b2 = Campaign(engine, ckpt=os.path.join(tmp, "b.json"),
                      evid_dir=os.path.join(tmp, "ev-b"), **kw)
        b2.run()
        same = all(a.st[f] == b2.st[f] for f in ("lines", "finds"))
        same = same and {k: t["root"] for k, t in a.st["terms"].items()} == \
            {k: t["root"] for k, t in b2.st["terms"].items()}
        led = evidence.load_ledger(os.path.join(tmp, "ev-a", ledger_name(fam)))
        names = evidence.gate_names(os.path.join(tmp, "ev-a"), LETTER)
        gold = sum(1 for tag, _ in lines if tag == "CANARY-GOLD")
        seqs = sorted((r["sequence"], int(next(iter(r["oeis_terms"]))))
                      for r in led)
        want_seqs = sorted([("A054212", n) for n in cut] +
                           [("A054213", n) for n in cut])
        out.append((got == {n: ref.KNOWN[fam][n] for n in cut} and same
                    and b2.resumed and sorted(mid) == ["4", "5"] and names[0]
                    and len(led) == 6 and gold == 6 and seqs == want_seqs
                    and all(r["verification"] == "3-way" for r in led),
                    f"campaign drill (A054212 cut back to a(3)): the loop finds "
                    f"a(4), a(5), a(6) in order over every line of each n, each "
                    f"confirmed 3-way and evidenced for both entries (A054212 "
                    f"the root, A054213 the power); a run stopped by --to on "
                    f"a(6)'s 42-digit line and resumed ends in the identical "
                    f"state"))
        # --stop-on-discovery on the RESUMED case
        stops = []
        for _ in range(4):
            c = Campaign(engine, ckpt=os.path.join(tmp, "c.json"),
                         evid_dir=os.path.join(tmp, "ev-c"),
                         stop_on_discovery=True, **kw)
            before = c.st["finds"]
            c.run()
            cur = c.current()
            stops.append((before, c.st["finds"], cur[0] if cur else None))
        flow = stops == [(0, 1, 5), (1, 2, 6), (2, 3, None), (3, 3, None)]
        out.append((flow,
                    f"stop-on-discovery drill: a fresh run stops at its first "
                    f"find (a(4)); runs resumed with 1 and 2 prior finds stop "
                    f"only after finding a(5) and a(6) themselves; a run with "
                    f"every term found ends at once ({stops})"))
        # NO LAST TERM (CLAUDE.md 5b): opened at a(4) with no term list, the
        # campaign finds a(4), a(5), a(6) and goes on to a(7) by itself; only
        # --to (10^8 roots, past every shorter line and those three terms)
        # stops it, on a(7)'s 49-digit line.  a(7) is published (56 digits):
        # known territory throughout.
        lines7 = []
        oc = Campaign(engine, ckpt=os.path.join(tmp, "o.json"),
                      evid_dir=os.path.join(tmp, "ev-o"), fam=fam,
                      say=_quiet(lines7), announce=_quiet(lines7),
                      heartbeat=3600, canaries=(), first=4, to=10 ** 8)
        oc.run()
        ofound = {int(k): int(t["root"]) for k, t in oc.st["terms"].items()}
        ostop = [m for tag, m in lines7 if tag == "STAGE"
                 and m.startswith("stopped:")]
        moved = [m for tag, m in lines7 if tag == "RUNG"
                 and "moves to a(7)" in m]
        out.append((ofound == {n: ref.KNOWN[fam][n] for n in (4, 5, 6)}
                    and oc.current() == (7, 7) and len(moved) == 1
                    and len(ostop) == 1 and "--to" in ostop[0],
                    "no-last-term drill: A054212 opened at a(4) with no term "
                    "list finds a(4), a(5), a(6), moves on to a(7) by itself "
                    "and is stopped only by --to, 10^8 roots into a(7)'s "
                    "49-digit line"))
        # THE CEILING: the engine refuses a line past MAX_DIGITS, and a
        # campaign whose engine sweeps only 35 digits stops at a(4)'s
        # 36-digit length, saying so, with every shorter length swept
        import balanced_gpu
        try:
            engine.sweep(ref.spec("A052093", 64, 2), 10 ** 31, 10 ** 31 + 1)
            refused = False
        except ValueError:
            refused = True

        class Capped:
            max_digits = 35

            def __init__(self, e):
                self.e = e

            def sweep(self, L, lo, hi, K=None):
                return self.e.sweep(L, lo, hi, K=K)

            def choose_K(self, *a):
                return self.e.choose_K(*a)

            def held_bytes(self):
                return 0
        lines8 = []
        cc = Campaign(Capped(engine), ckpt=os.path.join(tmp, "x.json"),
                      evid_dir=os.path.join(tmp, "ev-x"), fam=fam,
                      say=_quiet(lines8), announce=_quiet(lines8),
                      heartbeat=3600, canaries=(), first=4)
        cc.run()
        cstop = [m for tag, m in lines8 if tag == "STAGE"
                 and m.startswith("stopped:")]
        out.append((refused and balanced_gpu.MAX_DIGITS == 127
                    and cc.current() == (4, None) and not cc.st["terms"]
                    and all(cc.st["lines"][f"4:{k}"]["done"]
                            for k in range(1, 9))
                    and len(cstop) == 1
                    and "engine's ceiling: a(4)'s next length is 36" in cstop[0],
                    "ceiling drill: the GPU engine refuses a 128-digit line "
                    "(MAX_DIGITS = 127); a campaign on an engine capped at 35 "
                    "digits sweeps a(4)'s lengths to 32 digits and stops at "
                    "the 36-digit one, naming the ceiling"))

        # a stream that drops a canary, or lists a non-term, must ALARM
        class Bent:
            def __init__(self, e, drop=None, fake=None):
                self.e, self.drop, self.fake = e, drop, fake

            def sweep(self, L, lo, hi, K=None):
                c = self.e.sweep(L, lo, hi, K=K)
                c = dict(c, emit=[(r, d) for r, d in c["emit"]
                                  if r != self.drop])
                if self.fake and lo <= self.fake < hi:
                    c["emit"] = sorted(c["emit"] + [(self.fake, 0)])
                return c

            def choose_K(self, *a):
                return self.e.choose_K(*a)

            def held_bytes(self):
                return 0
        alarms = 0
        rt3 = ref.KNOWN[fam][3]
        fake = ref.root_lo(ref.spec(fam, 4, 8)) + 777
        for bent in (Bent(engine, drop=rt3), Bent(engine, fake=fake)):
            try:
                Campaign(bent, ckpt=os.path.join(tmp, "d.json"),
                         evid_dir=os.path.join(tmp, "ev-d"), fresh=True,
                         **kw).run()
            except CampaignAlarm:
                alarms += 1
        out.append((alarms == 2,
                    "alarm drill: a stream that drops the canary a(3), and one "
                    "that lists a non-term at distance 0 on a(4)'s 32-digit line "
                    "(the oracle leg refuses it), both HALT the campaign"))
        # the owner's entry point itself, with both throttles, and the refusal
        # of a foreign cursor
        lines3 = []
        pol = CURSORS[fam].at(os.path.join(tmp, "e.json"))
        ns = _ap.Namespace(to=None, fresh=False, heartbeat=3600, family=fam,
                           stop_on_discovery=False, gpu_yield_ms=1.0,
                           gentle=True)
        rc = campaign(ns, policy=pol, evid_dir=os.path.join(tmp, "ev-e"),
                      say=_quiet(lines3), announce=_quiet(lines3), terms=cut,
                      canaries=(2, 3), engine=engine)
        st3, _ = pol.load()
        with open(pol.path, "w") as fh:
            fh.write('{"key": "some-other-engine", "lines": {}}')
        try:
            campaign(ns, policy=pol, evid_dir=os.path.join(tmp, "ev-e"),
                     say=_quiet(lines3), announce=_quiet(lines3), terms=cut,
                     canaries=(2, 3), engine=engine)
            refused = False
        except checkpoint.CursorRefused:
            refused = True
        out.append((rc == 0 and st3 is not None and st3["finds"] == 3
                    and refused,
                    "entry-point drill: campaign() itself, over the cut-back "
                    "table on a scratch checkpoint, reports the device, finds "
                    "the three terms with both throttles on, and refuses a "
                    "checkpoint written under another key"))
        # A052099's own checkpoint (engine v2's key and format) is read as
        # the identical line, by the campaign and by --status, without a write
        import shutil
        src = ckpt_path("A052099")
        if os.path.exists(src):
            cp_ = os.path.join(tmp, "v2.json")
            shutil.copyfile(src, cp_)
            pol9 = CURSORS["A052099"].at(cp_)
            pol9.refuse_mismatch(fresh=False)
            c9 = Campaign(engine, fam="A052099", ckpt=cp_,
                          evid_dir=os.path.join(tmp, "ev-9"),
                          say=_quiet([]), announce=_quiet([]), heartbeat=3600,
                          canaries=())
            m0 = os.path.getmtime(cp_)
            import contextlib
            import io
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                print_status("A052099", pol9)
            ok9 = (c9.resumed and c9.current() is None
                   and c9.st["finds"] == 3
                   and str(ref.FOUND_HERE["A052099"][10]) in buf.getvalue()
                   and os.path.getmtime(cp_) == m0)
            what9 = ("A052099's 2026-11-29 checkpoint (engine v2's key) is "
                     "inherited: the campaign reads its three finds and "
                     "nothing open, --status prints a(10), nothing is written")
        else:
            ok9, what9 = True, ("A052099's checkpoint is absent here (a fresh "
                                "checkout): its policy is drilled below")
        out.append((ok9, "inherited-cursor drill: " + what9))
        # the ladder and the odds are cached on the line; --status reads
        c = Campaign(engine, ckpt=os.path.join(tmp, "w.json"),
                     evid_dir=os.path.join(tmp, "ev-w"), fresh=True,
                     **dict(kw, terms=(11,), fam="A054212"))
        c.st["lines"]["11:1"] = dict(fresh_line(), done=True, next_r=0)
        for kk in range(2, 7):
            c.st["lines"][f"11:{kk}"] = dict(fresh_line(), done=True,
                                             next_r=0)
        b0 = c._lad.builds
        for _ in range(50):
            c.ladder()
            c.odds()
        cached = c._lad.builds - b0 == 1 and len(c._tables) == 1
        aims = c.ladder().next_rung(0, 10, only_term=11)
        import contextlib
        import io
        pa = os.path.join(tmp, "a.json")
        m0 = os.path.getmtime(pa)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            print_status(fam, CURSORS[fam].at(pa))
        st4, kind4 = CURSORS[fam].at(pa).load()
        out.append((cached and aims is not None and aims[0].startswith("a(11)")
                    and st4 is not None and kind4 == "own"
                    and os.path.getmtime(pa) == m0
                    and f"a(5) = {ref.KNOWN[fam][5]}" in buf.getvalue(),
                    f"wiring drill: fifty ladder and odds reads on a standing "
                    f"line cost one build; on A054212 a(11)'s 77-digit line "
                    f"the ladder aims at {aims[0] if aims else None}; --status "
                    f"prints the found terms and does not write the "
                    f"checkpoint"))
        # a slow host step is announced with its root and kept in [STATUS]
        out.append(hostcost.drill())
        lines6, slow = [], []

        class Slow(Campaign):
            def _near(self, L, ln, r):
                if not slow:
                    slow.append(r)
                    with self.hc.item(f"verifying the distance-1 power at "
                                      f"root {r}"):
                        time.sleep(0.12)
                    return
                return super()._near(L, ln, r)
        # A052099 a(5)'s line to 10^7 roots: NEARs, and no find
        sc = Slow(engine, fam="A052099", ckpt=os.path.join(tmp, "s.json"),
                  evid_dir=os.path.join(tmp, "ev-s"), fresh=True,
                  say=_quiet(lines6), announce=_quiet(lines6), heartbeat=3600,
                  terms=(5,), canaries=(), to=10 ** 7,
                  known=ref.KNOWN["A052099"])
        sc.hc.warn_s = 0.1
        sc.run()
        warns = [m for tag, m in lines6 if tag == "WARN" and "host step" in m]
        out.append((len(slow) == 1 and len(warns) == 1
                    and f"root {slow[0]}" in warns[0]
                    and f"root {slow[0]}" in sc.hc.status(),
                    "slow-step drill: a NEAR whose handling takes 0.12 s "
                    "against a 0.1 s threshold gets one [WARN] naming its "
                    "root, and [STATUS] keeps it as the slowest step"))
        out.append(_eta_drill(engine, tmp))
    finally:
        import shutil
        shutil.rmtree(tmp, ignore_errors=True)
    # every family's cursor policy, both readers (A052099's with its old key)
    for fam in FAMILIES:
        out.append(hdrills.cursor_policy_drill(CURSORS[fam]))
    return out


def selftest():
    import balanced_gpu
    from huntlib import drills as hdrills
    t0 = time.time()
    ok = ref.selftest()
    ok = cpu.selftest() and ok
    for g in model.GATES:
        good, msg = g()
        print(("PASS " if good else "FAIL ") + msg, flush=True)
        ok = ok and good
    e = balanced_gpu.Engine() if balanced_gpu.available() else None
    ok = balanced_gpu.selftest(e) and ok
    results = []
    if e is not None:
        results += drills(e)
    results += hdrills.standard(pool_factory=None, cursor=CURSORS["A052099"])
    for good, msg in results:
        print(("PASS " if good else "FAIL ") + msg, flush=True)
        ok = ok and good
    print(("ALL GREEN" if ok else "RED") + f"  ({time.time() - t0:.0f}s)")
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description="balanced-power campaigns")
    ap.add_argument("--family", default=DEFAULT_FAMILY, choices=list(FAMILIES))
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--to", type=float, default=None)
    ap.add_argument("--stop-on-discovery", action="store_true")
    ap.add_argument("--fresh", action="store_true")
    ap.add_argument("--heartbeat", type=float, default=30.0)
    ap.add_argument("--gpu-yield-ms", type=float, default=0.0)
    ap.add_argument("--gentle", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        return selftest()
    if args.status:
        return print_status(args.family)
    return campaign(args)


if __name__ == "__main__":
    sys.exit(shutdown.graceful(main))
