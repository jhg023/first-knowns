# launch.py -- THE CAMPAIGN for A052099 (owner-started; see README.md).
#
# A052099: smallest nonzero square with n distinct digits each occurring
# exactly n times.  a(1)..a(7) are published; a(8), a(9), a(10) are open,
# and finding them completes the entry (there are only ten digits).
#
#   python launch.py --selftest    the gate battery (never sweeps open line)
#   python launch.py --status      read the checkpoint; writes nothing
#   python launch.py               THE HUNT -- the owner's command only
#       --to X                     stop once the current term's sweep has
#                                  passed X roots from its start (opt-in)
#       --stop-on-discovery        stop once THIS RUN confirms a new term
#       --fresh                    discard the checkpoint, start at a(8)
#       --heartbeat S              [STATUS] every S seconds (default 30)
#       --gpu-yield-ms N           idle the device N ms after every segment
#                                  (a segment is ~0.5 s: ~2% per 10 ms)
#       --gentle                   idle 10% of each segment's time (~9%)
#
# WHAT A RUN DOES.  First a canary prelude: the GPU engine sweeps n = 2..7
# from each start to the published root and must find exactly a(n), the
# least term, and nothing before it (a(7) is 3.7e11 roots in; ~6 s).  Then
# the open terms in order, a(8), a(9), a(10), each its own line: the roots
# from ceil(sqrt(start(n))) upward (from the census block holding it), in
# segments of whole census blocks.  Every square at distance 0 the engine
# lists is a term; the least one of a segment, with every earlier segment
# clean, is a(n).  It is confirmed three ways (README, "Trust"), written to
# evidence/, and the campaign moves to the next n.  A square at distance 1
# is a [NEAR] line; the rest is census, counted.  After a(10) the sequence
# is complete and the campaign stops: the last term is the ceiling.
#
# OPENINGS (CLAUDE.md 5g): a fresh start opens a(8) in its start region
# (0 and 1 exhausted); a(8) found promotes to a(9) (0, 1, 2 exhausted for
# its first 3.3e13 roots, then 0 and 1); a(9) found promotes to a(10)
# (0, 1, 2 exhausted for 1e20 roots -- the whole of any plausible search);
# a resume reopens at whichever term and root it stopped.  One engine
# configuration rule serves all of them (balanced_gpu.choose_K, per census
# block); BENCHMARKS.md has the measured rate at each and score.py freezes
# a shape at each opening and at the day-long one, a(10)'s.
#
# HOST SIDE.  The device lists only the squares at distance <= 1 (a few
# dozen per term); the host verifies each with the oracle in microseconds.
# There is no classification pool to size: the device is the only side
# (BENCHMARKS.md: host time per segment).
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
from huntlib.rungs import Ladder, LiveLadder, eta_str         # noqa: E402

import balanced_reference as ref                              # noqa: E402
import balanced_search as cpu                                 # noqa: E402
import balanced_model as model                                # noqa: E402

SEQUENCE = "A052099"
LETTER = "a(n)"
FORMS = ("a(n) = smallest nonzero square with n distinct digits each "
         "occurring exactly n times")
CKPT = str(HERE / "campaign_checkpoint.json")
EVID_DIR = str(HERE / "evidence")
LEDGER_NAME = "balanced_discoveries.json"
# The key names what a cursor CLAIMS: every root of the term's line below it
# swept, each judged by its census block (the block sizes and the census
# floor are part of that claim, since they define the census it carries).
# Engine versions that reproduce the frozen fingerprints cover the identical
# line with the identical census and need no new key.
CONFIG_KEY = (f"{SEQUENCE}|line=roots-from-ceil-sqrt-start|census-blocks="
              + ",".join(f"{n}:{u}" for n, u in sorted(ref.REGION_DIGITS.items()))
              + f"|census-floor={ref.CENSUS_FLOOR}")
CURSOR = checkpoint.CursorPolicy(CKPT, CONFIG_KEY)
OPEN_TERMS = ref.OPEN
CANARIES = (2, 3, 4, 5, 6, 7)
SEG_TARGET_S = 0.5          # a segment is about this long: a find re-sweeps its
                            # segment up to the term, and the rest of it is
                            # over-swept, so a short segment keeps both small
                            # (OPTIMIZATION_LOG.md, the over-sweep price)
SLOW_HOST_S = 5.0           # a host step this long gets a [WARN] (hostcost)
CPU_LEG_ROOTS = 2 * 10 ** 6  # the CPU engine re-sweeps this far below a find
DEPTH_TOKENS = (24, 32, 40, 48, 56)


class CampaignAlarm(RuntimeError):
    """A canary missed, a leg disagreed, a term below a start: an engine
    bug by definition.  The campaign halts (exit 2)."""


def event_kind(depth, T, dist):
    """The discovery-once taxonomy for one examined square of an open term's
    line: a fully clean square at distance 0 is a DISCOVERY (the term), at
    distance 1 a NEAR (one digit short of a term), any other square clean to
    the census floor is CENSUS (counted), anything shallower is nothing."""
    if depth < T:
        return "CENSUS" if depth >= ref.CENSUS_FLOOR else None
    if dist == 0:
        return "DISCOVERY"
    if dist == 1:
        return "NEAR"
    return "CENSUS"


def unit(n):
    return 10 ** ref.REGION_DIGITS[n]


def line_start(n):
    """Where a term's sweep begins: the start of the census block holding
    ceil(sqrt(start(n))) (the roots before the start in that block are swept
    too; their squares are below start(n) and cannot be terms)."""
    r0 = ref.root_lo(n)
    return max(r0 - r0 % unit(n), ref.digits_root_lo(n))


def fresh_state(terms=OPEN_TERMS):
    return {"key": CONFIG_KEY, "n": terms[0],
            "next_r": {str(n): line_start(n) for n in terms},
            "terms": {}, "census": {str(n): {} for n in terms},
            "dist": {str(n): {} for n in terms},
            "full": {str(n): 0 for n in terms},
            "near": {str(n): 0 for n in terms}, "finds": 0,
            "passed": [], "odds_passed": [], "decade": {}, "clock_s": 0.0,
            "swept": 0}


class Campaign:
    def __init__(self, engine, ckpt=CKPT, evid_dir=EVID_DIR, terms=OPEN_TERMS,
                 canaries=CANARIES, stop_on_discovery=False, to=None,
                 heartbeat=30.0, gpu_yield_ms=0.0, gentle=False, fresh=False,
                 say=log, announce=banner):
        self.e = engine
        self.ckpt = ckpt
        self.policy = CURSOR.at(ckpt)
        self.evid_dir = evid_dir
        self.ledger = os.path.join(evid_dir, LEDGER_NAME)
        self.terms = tuple(terms)
        self.canaries = tuple(canaries)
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
        self.seg_blocks = 1
        st = None
        if not fresh:
            st, _kind = self.policy.load(warn=lambda m: self.say("WARN", m))
        self.resumed = st is not None
        self.st = st if st is not None else fresh_state(self.terms)
        self.boundary = copy.deepcopy(self.st)
        self._lad = LiveLadder(self._build_ladder)
        self._odds = {}

    # ------------------------------------------------------------ frontier
    def current(self):
        """The open term being hunted, or None when every term is found."""
        for n in self.terms:
            if str(n) not in self.st["terms"]:
                return n
        return None

    def offset(self, n=None):
        n = self.current() if n is None else n
        if n is None:
            return 0
        return self.st["next_r"][str(n)] - ref.root_lo(n)

    def _build_ladder(self, n):
        try:
            preds = model.load_predictions()
        except Exception:
            preds = {}
        if n not in preds:
            preds = model.predictions((n,))
        top = float(model.r_end(n) - model.r0_of(n))
        return Ladder.from_predictions({n: preds[n]}, ceiling=top,
                                       ceiling_label=f"the end of the "
                                       f"{n * n}-digit squares")

    def ladder(self):
        n = self.current()
        return self._lad.get(n if n is not None else 0)

    def odds(self):
        """P(a(n) within the roots swept so far), from a table built once per
        term (never in the segment loop: CONVENTIONS.md, 'The model is
        EXPENSIVE')."""
        n = self.current()
        if n is None:
            return None
        if n not in self._odds:
            # precomputed in model_results.json; built here only if absent
            self._odds[n] = model.load_odds_table(n) or model.odds_table(n)
        return model.odds_at(self._odds[n], max(self.offset(n), 0))

    # -------------------------------------------------------------- events
    def _alarm(self, msg):
        self.say("ALARM", msg)
        raise CampaignAlarm(msg)

    def prelude(self):
        """The canaries: from each start to the published root, the engine
        must list exactly a(n) at distance 0, and nothing before it."""
        for n in self.canaries:
            v = ref.KNOWN[n]
            rt = math.isqrt(v)
            if self.hb is not None:
                self.hb.doing(f"canary prelude: sweeping n = {n} from its "
                              f"start to a({n})")
            t0 = time.time()
            c = self.e.sweep(n, line_start(n), rt + 1)
            hits = [r for r, d in c["emit"] if d == 0]
            if hits != [rt]:
                self._alarm(f"canary a({n}): the sweep from the start listed "
                            f"{hits[:4]} as terms, want exactly [{rt}]")
            self.say("CANARY-GOLD", f"a({n}) = {v} rediscovered as the least "
                                    f"term from the start ({rt - ref.root_lo(n):,}"
                                    f" roots in, {time.time() - t0:.1f} s)")

    def _bump(self, n, c):
        k = str(n)
        cen = self.st["census"][k]
        for d, v in c["cnt"].items():
            cen[str(d)] = cen.get(str(d), 0) + v
        dist = self.st["dist"][k]
        for d, v in c["dist"].items():
            dist[str(d)] = dist.get(str(d), 0) + v
        self.st["full"][k] += c["full"]

    def census_str(self, n=None):
        n = self.current() if n is None else n
        if n is None:
            n = self.terms[-1]
        k = str(n)
        cen = self.st["census"].get(k, {})
        parts = []
        for D in DEPTH_TOKENS:
            parts.append(f"{D}:{sum(v for d, v in cen.items() if int(d) >= D)}")
        parts.append(f"full:{self.st['full'].get(k, 0)}")
        dist = self.st["dist"].get(k, {})
        dd = " ".join(f"{d}:{dist.get(str(d), 0)}" for d in (1, 2, 3)) + \
            f" 4+:{sum(v for d, v in dist.items() if int(d) >= 4)}"
        return "census depth " + " ".join(parts) + " | dist " + dd

    def _near(self, n, r):
        with self.hc.item(f"verifying the distance-1 square at root {r}"):
            if ref.distance(r * r, n) != 1:
                self._alarm(f"root {r}: listed at distance 1, the oracle "
                            f"says {ref.distance(r * r, n)}")
            k = str(n)
            self.st["near"][k] += 1
            self.say("NEAR", f"a({n}): the square of root {r} is ONE digit "
                             f"change from a term ({r - ref.root_lo(n):,} roots "
                             f"from the start; near #{self.st['near'][k]} of "
                             f"a({n})'s search; verified by the oracle)")

    def _discovery(self, n, r, seg_lo, seg_hi):
        st = self.st
        v = r * r
        self.hc.expect("discovery verification")
        self.say("STAGE", f"candidate a({n}) at root {r}: running the three "
                          f"confirmations")
        if self.hb is not None:
            self.hb.doing(f"verifying a candidate a({n}) at root {r}")
        # leg 2: the definition (the oracle)
        leg2 = ref.is_term(v, n) and ref.distance(v, n) == 0
        if not leg2:
            self._alarm(f"root {r}: listed at distance 0 but the oracle says "
                        f"its square is not a term")
        # leg 3a: the census block holding the find, re-swept by the GPU
        # engine at a different wheel depth -- the census must be identical
        b_lo, b_hi = cpu.block(n, r)
        b_lo, b_hi = max(b_lo, seg_lo), min(b_hi, seg_hi)
        base = self.e.sweep(n, b_lo, b_hi)
        R = self.e.region(n, *cpu.block(n, r))
        K = self.e.choose_K(n, R)
        alt = self.e.sweep(n, b_lo, b_hi, K=max(1, K - 1))
        ok3a, m3a = cpu.compare(base, alt, ref.CENSUS_FLOOR)
        hits_alt = [x for x, d in alt["emit"] if d == 0]
        if not ok3a or not hits_alt or min(hits_alt) != r:
            self._alarm(f"root {r}: the alternate-wheel re-sweep of its block "
                        f"disagrees ({m3a}; terms {hits_alt[:3]})")
        # leg 3b: the CPU engine, an independent implementation, over the
        # roots just below the find
        lo3 = max(ref.root_lo(n), r - CPU_LEG_ROOTS)
        c3 = cpu.census(n, lo3, r + 1)
        hits3 = [x for x, d in c3["emit"] if d == 0]
        if hits3 != [r] or not cpu.is_term(v, n):
            self._alarm(f"root {r}: the CPU engine's re-sweep of [{lo3}, {r}] "
                        f"lists terms {hits3[:3]}")
        counts = {str(d): k for d, k in sorted(ref.counts(v).items())}
        p_model = self.odds()
        out = evidence.header(SEQUENCE, FORMS, LETTER, v, [n])
        out.update({
            "n": n, "settles": [n],
            "root": r,
            "digit_counts": counts,
            "verification": "3-way",
            "leg1_engine": (f"GPU engine {self._engine_name()}: listed at "
                            f"distance 0 (every one of its n^2 digits counted "
                            f"on the device)"),
            "leg2_definition": ("oracle: math.isqrt(a(n))^2 == a(n), str() has "
                                "n^2 digits, n distinct, each n times; distance "
                                "0 over every n-subset of the digits"),
            "leg3_rederivation": {
                "alternate_wheel": (f"the census block [{b_lo}, {b_hi}) re-swept "
                                    f"at wheel depth {max(1, K - 1)} (production "
                                    f"{K}): identical census, least term the "
                                    f"same root"),
                "cpu_engine": (f"balanced_search.census over the roots "
                               f"[{lo3}, {r}]: this root is its only term; "
                               f"digit counts by divmod agree")},
            "least_claim": {
                "swept_from_root": line_start(n),
                "start_root": ref.root_lo(n),
                "swept_to_root": r,
                "roots_examined_from_start": r - ref.root_lo(n),
                "basis": ("every root from ceil(sqrt(start(n))) to this one "
                          "was examined in order by the GPU engine, each "
                          "square judged by the census block holding it; a "
                          "root it did not list was dropped only for an "
                          "exhausted digit below the block's common prefix "
                          "or for a residue mod 3 no digit set allows, and "
                          "start(n) is the least admissible value (README)"),
                "canaries": (f"a({self.canaries[0]})..a({self.canaries[-1]}) "
                             f"rediscovered from their starts by this run"
                             if self.canaries else "none"),
                "cursor_key": CONFIG_KEY},
            "census_at_find": self.census_str(n),
            "model_P_at_find": p_model,
            "found_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        })
        name = f"balanced_a{n}.json"
        evidence.record(out, self.evid_dir, name, self.ledger, key=LETTER,
                        label="DISCOVERY")
        lad_before = self.ladder()
        st["terms"][str(n)] = {"n": n, "root": r, "value": str(v),
                               "offset": r - ref.root_lo(n),
                               "found_utc": out["found_utc"]}
        st["finds"] += 1
        self.found_this_run = True
        self._wrote_evidence = True
        self.announce("DISCOVERY", [
            f"{SEQUENCE} a({n}) = {v}",
            f"the square of {r}; {r - ref.root_lo(n):,} roots from the start "
            f"(model P {100 * (p_model or 0):.0f}% by then)",
            "verified 3-way: the device's digit counts; the oracle (str); an "
            "alternate-wheel GPU re-sweep and the CPU engine",
            f"evidence: evidence/{name}"])
        retired = lad_before.retired_by(n, n - 1, only_term=n)
        nxt = self.current()
        self.say("RUNG", f"a({n}) found: retired {retired or 'no rungs'}; "
                         + (f"the campaign moves to a({nxt})" if nxt else
                            "every open term is found -- the entry is "
                            "complete"))

    def _engine_name(self):
        return getattr(self.e, "name", "balanced_gpu")

    # ------------------------------------------------------------ boundary
    def _check_rungs(self):
        n = self.current()
        if n is None:
            return
        st = self.st
        pos = self.offset(n)
        lad = self.ladder()
        for lab in lad.newly_passed(pos, n - 1, st["passed"], only_term=n):
            st["passed"].append(lab)
            nxt = lad.next_rung(pos, n - 1, only_term=n)
            self.say("RUNG", f"passed {lab} ("
                             f"{lad.progress_str(pos, n - 1, st['passed'], only_term=n)})"
                             + (f" -- next: {nxt[0]} at {nxt[1]:.3g}"
                                if nxt else ""))
        d = int(math.log10(pos)) if pos > 0 else 0
        k = str(n)
        if d > st["decade"].get(k, 0) and d >= 6:
            st["decade"][k] = d
            self.say("MILESTONE", f"a({n}): swept the first 10^{d} roots from "
                                  f"the start; {self.census_str(n)}; near "
                                  f"{st['near'][k]}")
        p = self.odds()
        for q in (25, 50, 75, 90):
            tag = f"{n}:{q}"
            if p is not None and p * 100 >= q and tag not in st["odds_passed"]:
                st["odds_passed"].append(tag)
                self.say("MILESTONE", f"past the model's {q}% point for "
                                      f"a({n}) ({pos:.4g} roots from the "
                                      f"start); {self.census_str(n)}")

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
        n = self.boundary.get("n")
        cur = None
        for t in self.terms:
            if str(t) not in self.boundary["terms"]:
                cur = t
                break
        where = (f"a({cur}) at {self.boundary['next_r'][str(cur)] - ref.root_lo(cur):,}"
                 f" roots from its start" if cur else "every term found")
        return f"checkpoint {what} at the last segment boundary: {where}"

    # -------------------------------------------------------------- status
    def status_line(self):
        st = self.st
        n = self.current()
        rate = self.hb.rate() if self.hb else 0.0
        if n is None:
            return f"every open term found; {st['finds']} new"
        pos = self.offset(n)
        bits = [f"a({n})", f"{max(pos, 0):.5g} roots from the start",
                f"{rate:.3g} roots/s", self.census_str(n),
                f"near {st['near'][str(n)]}",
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
        lad = self.ladder()
        bits.append(lad.status_str(max(pos, 0), n - 1, rate=rate,
                                   only_term=n))
        s = " | ".join(bits)
        stall = self.hb.stalled() if self.hb else None
        if stall:
            s += (f" -- no segment closed since the last status: "
                  f"{stall[0]} for {stall[1]:.0f}s")
        return s

    # ----------------------------------------------------------------- run
    def segment(self, n):
        """Sweep whole census blocks of a(n)'s line from the cursor."""
        st = self.st
        k = str(n)
        cur = st["next_r"][k]
        u = unit(n)
        end = cur + self.seg_blocks * u
        end -= end % u
        end = max(end, cur + 1)
        top = ref.root_hi(n) + 1
        end = min(end, top)
        if self.to is not None:
            end = min(end, max(cur + 1, ref.root_lo(n) + self.to))
        self.hb.doing(f"sweeping a({n}) from {cur - ref.root_lo(n):,} roots "
                      f"past its start")
        t0 = time.time()
        c = self.e.sweep(n, cur, end)
        hits = sorted(r for r, d in c["emit"] if d == 0)
        if hits and hits[0] < ref.root_lo(n):
            self._alarm(f"a term below start({n}) at root {hits[0]}: impossible")
        if hits and hits[0] + 1 < end:
            # a term's line ENDS at its root: re-sweep the segment up to the
            # find, so the census of the line (and the cursor) do not depend
            # on how long this segment happened to be
            end = hits[0] + 1
            c = self.e.sweep(n, cur, end)
            hits = sorted(r for r, d in c["emit"] if d == 0)
        t1 = time.time()
        self.dev_s += t1 - t0
        for r, d in c["emit"]:
            if d == 1 and r >= ref.root_lo(n) and (not hits or r < hits[0]):
                self._near(n, r)
        self._bump(n, c)
        st["swept"] += end - cur
        st["next_r"][k] = end
        if hits:
            with self.hc.item(f"confirming a({n}) at root {hits[0]}"):
                self._discovery(n, hits[0], cur, end)
        self.host_s += time.time() - t1
        # the next segment: whole blocks for ~SEG_TARGET_S of device time
        per_block = (t1 - t0) / max((end - cur) / u, 1e-9)
        self.seg_blocks = max(1, min(4096, int(SEG_TARGET_S /
                                               max(per_block, 1e-6))))
        if hits:
            # a new term starts from one block and grows again: its blocks
            # and its rate are its own, and a first segment sized on the
            # last term's once over-swept a(6) by 10^11 roots in a drill
            self.seg_blocks = 1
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
                n = self.current()
                if n is None:
                    why = ("every open term is found: the entry is complete "
                           "(the last term is the ceiling)")
                    break
                if self.stop_on_discovery and self.found_this_run:
                    why = "--stop-on-discovery: this run confirmed a new term"
                    break
                if st["next_r"][str(n)] > ref.root_hi(n):
                    why = (f"swept every root of a({n})'s line: the end of the "
                           f"{n * n}-digit squares, with no term (impossible "
                           f"by the model; reported as a ceiling)")
                    break
                if self.to is not None and self.offset(n) >= self.to:
                    why = f"reached --to {self.to:g} roots on a({n})'s line"
                    break
                self.segment(n)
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
        n = self.current()
        where = (f"a({n}) swept {self.offset(n):,} roots from its start"
                 if n else "no open term left")
        self.say("STAGE", f"stopped: {why}; {where}; {st['finds']} new term"
                          f"{'s' if st['finds'] != 1 else ''}; checkpoint "
                          f"{'written' if landed else 'DEFERRED (locked)'}")
        return 0


# --------------------------------------------------------------- commands
def print_status(policy=CURSOR):
    st, kind = policy.load(warn=lambda m: log("WARN", m))
    if st is None:
        print("no checkpoint: a fresh campaign runs the canary prelude "
              "(a(2)..a(7)) and opens a(8) at its start")
        return 0
    print(f"{SEQUENCE}: {FORMS}")
    print(f"  [{st['key']}]  campaign clock {st['clock_s'] / 3600:.2f} h")
    terms = sorted(int(k) for k in st["next_r"])
    for n in terms:
        k = str(n)
        if k in st["terms"]:
            t = st["terms"][k]
            print(f"  a({n}) = {t['value']}   (root {t['root']}, "
                  f"{t['offset']:,} roots from the start; found {t['found_utc']})")
        elif k in st["next_r"]:
            off = st["next_r"][k] - ref.root_lo(n)
            print(f"  a({n}) open: swept {max(off, 0):,} roots from its start "
                  f"(every root below {st['next_r'][k]})")
    for n in terms:
        k = str(n)
        if k in st["census"]:
            cen = st["census"][k]
            toks = " ".join(f"{D}:{sum(v for d, v in cen.items() if int(d) >= D)}"
                            for D in DEPTH_TOKENS)
            print(f"  a({n}) census depth {toks} full:{st['full'][k]}; "
                  f"near {st['near'][k]}")
    return 0


def _engine():
    import balanced_gpu
    return balanced_gpu.Engine()


def campaign(args, policy=CURSOR, evid_dir=EVID_DIR, say=log,
             announce=banner, terms=OPEN_TERMS, canaries=CANARIES,
             engine=None):
    """The owner's entry point.  `policy`, `evid_dir`, `say`, `announce`,
    `terms`, `canaries` and `engine` exist so that the selftest can drive
    THIS function, unchanged, over KNOWN territory (published terms cut back
    from the table) against a scratch checkpoint -- never over an open term."""
    import balanced_gpu
    from huntlib.gpu import device_report
    policy.refuse_mismatch(
        fresh=args.fresh,
        describe=lambda s: f"cursors {s.get('next_r')}")
    if engine is None:
        if not balanced_gpu.available():
            say("ALARM", "no CUDA device: this campaign runs on the GPU engine")
            return 2
        engine = balanced_gpu.Engine()
    say("STAGE", f"{SEQUENCE}: smallest nonzero square with n distinct digits "
                 f"each occurring exactly n times; open "
                 + ", ".join(f"a({n})" for n in terms))
    say("STAGE", device_report(engine.held_bytes()))
    c = Campaign(engine, ckpt=policy.path, evid_dir=evid_dir, terms=terms,
                 canaries=canaries, stop_on_discovery=args.stop_on_discovery,
                 to=args.to, heartbeat=args.heartbeat,
                 gpu_yield_ms=args.gpu_yield_ms, gentle=args.gentle,
                 fresh=args.fresh, say=say, announce=announce)
    n = c.current()
    say("STAGE", ("resuming" if c.resumed else "fresh start") +
        (f" at a({n}), {max(c.offset(n), 0):,} roots from its start" if n
         else ": every term already found") +
        f"; {c.st['finds']} new term(s) so far; host verification in-process"
        f" (no pool: the device lists a few dozen squares a term)")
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


def drills(engine):
    """The launcher's own drills, as [(ok, msg)].  Every campaign driven
    here runs over KNOWN territory: the published table cut back so that
    a(4), a(5), a(6) play the open terms."""
    import argparse as _ap
    import tempfile
    from huntlib import drills as hdrills
    out = []
    out.append(hdrills.event_kind_drill(
        lambda c: event_kind(*c),
        [((64, 64, 0), "DISCOVERY"), ((64, 64, 1), "NEAR"),
         ((64, 64, 5), "CENSUS"), ((30, 64, None), "CENSUS"),
         ((23, 64, None), None), ((24, 64, None), "CENSUS")]))
    v8 = ref.KNOWN[7]
    ev = evidence.header(SEQUENCE, FORMS, LETTER, v8, [7])
    ev["settles"] = [7]
    good = evidence.check_names(ev, LETTER)[0]
    bad = evidence.check_names(dict(ev, forms="the square x^2 with ..."),
                               LETTER)[0]
    gn = evidence.gate_names(EVID_DIR, LETTER)
    out.append((good and not bad and gn[0],
                "evidence names: the record carries the square under `a(n)` "
                "beside a `forms` stated in the entry's own words, with its "
                "oeis_terms map; a `forms` without a(n) is refused; " + gn[1]))
    tmp = tempfile.mkdtemp(prefix="balanced-drill-")
    try:
        cut = (4, 5, 6)
        # (a) the loop over known territory: discoveries, evidence, resume
        lines = []
        kw = dict(say=_quiet(lines), announce=_quiet(lines), heartbeat=3600,
                  terms=cut, canaries=(2, 3))
        a = Campaign(engine, ckpt=os.path.join(tmp, "a.json"),
                     evid_dir=os.path.join(tmp, "ev-a"), **kw)
        a.run()
        got = {int(k): int(t["value"]) for k, t in a.st["terms"].items()}
        b1 = Campaign(engine, ckpt=os.path.join(tmp, "b.json"),
                      evid_dir=os.path.join(tmp, "ev-b"), to=10 ** 7, **kw)
        b1.run()
        mid = dict(b1.st["terms"])
        b2 = Campaign(engine, ckpt=os.path.join(tmp, "b.json"),
                      evid_dir=os.path.join(tmp, "ev-b"), **kw)
        b2.run()
        same = all(a.st[f] == b2.st[f] for f in
                   ("next_r", "census", "dist", "full", "near", "finds"))
        same = same and {k: t["root"] for k, t in a.st["terms"].items()} == \
            {k: t["root"] for k, t in b2.st["terms"].items()}
        led = evidence.load_ledger(os.path.join(tmp, "ev-a", LEDGER_NAME))
        names = evidence.gate_names(os.path.join(tmp, "ev-a"), LETTER)
        gold = sum(1 for tag, _ in lines if tag == "CANARY-GOLD")
        out.append((got == {n: ref.KNOWN[n] for n in cut} and same
                    and b2.resumed and list(mid) == ["4"] and names[0]
                    and len(led) == 3 and gold == 6
                    and all(r["verification"] == "3-way" for r in led)
                    and [r["oeis_terms"] for r in led] ==
                    [{str(n): ref.KNOWN[n]} for n in cut],
                    f"campaign drill (the table cut back to a(3)): the loop "
                    f"finds a(4), a(5), a(6) in order, each confirmed 3-way and "
                    f"evidenced under `a(n)`; a run stopped by --to inside "
                    f"a(5)'s line and resumed ends in the identical state "
                    f"(cursors, census, distances, finds)"))
        # (b) --stop-on-discovery on the RESUMED case
        stops = []
        for _ in range(4):
            c = Campaign(engine, ckpt=os.path.join(tmp, "c.json"),
                         evid_dir=os.path.join(tmp, "ev-c"),
                         stop_on_discovery=True, **kw)
            before = c.st["finds"]
            c.run()
            stops.append((before, c.st["finds"], c.current()))
        flow = stops == [(0, 1, 5), (1, 2, 6), (2, 3, None), (3, 3, None)]
        out.append((flow,
                    f"stop-on-discovery drill: a fresh run stops at its first "
                    f"find (a(4)); runs resumed with 1 and 2 prior finds stop "
                    f"only after finding a(5) and a(6) themselves; a run with "
                    f"every term found ends at once ({stops})"))
        # (c) a stream that drops a canary, or lists a non-term, must ALARM

        class Bent:
            def __init__(self, e, drop=None, fake=None):
                self.e, self.drop, self.fake = e, drop, fake

            def sweep(self, n, lo, hi, K=None):
                c = self.e.sweep(n, lo, hi, K=K)
                c = dict(c, emit=[(r, d) for r, d in c["emit"]
                                  if r != self.drop])
                if self.fake and lo <= self.fake < hi:
                    c["emit"] = sorted(c["emit"] + [(self.fake, 0)])
                return c

            def region(self, *a):
                return self.e.region(*a)

            def choose_K(self, *a):
                return self.e.choose_K(*a)

            def held_bytes(self):
                return 0
        alarms = 0
        rt3 = math.isqrt(ref.KNOWN[3])
        fake = ref.root_lo(4) + 777
        for bent in (Bent(engine, drop=rt3), Bent(engine, fake=fake)):
            try:
                Campaign(bent, ckpt=os.path.join(tmp, "d.json"),
                         evid_dir=os.path.join(tmp, "ev-d"), fresh=True,
                         **kw).run()
            except CampaignAlarm:
                alarms += 1
        out.append((alarms == 2,
                    "alarm drill: a stream that drops the canary a(3), and one "
                    "that lists a non-term at distance 0 in a(4)'s line (the "
                    "oracle leg refuses it), both HALT the campaign"))
        # (d) the owner's entry point itself, over known territory, with
        #     both throttles, and the refusal of a foreign cursor
        lines3 = []
        pol = CURSOR.at(os.path.join(tmp, "e.json"))
        ns = _ap.Namespace(to=None, fresh=False, heartbeat=3600,
                           stop_on_discovery=False, gpu_yield_ms=1.0,
                           gentle=True)
        rc = campaign(ns, policy=pol, evid_dir=os.path.join(tmp, "ev-e"),
                      say=_quiet(lines3), announce=_quiet(lines3), terms=cut,
                      canaries=(2, 3), engine=engine)
        st3, _ = pol.load()
        with open(pol.path, "w") as fh:
            fh.write('{"key": "some-other-engine", "next_r": {}}')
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
        # (e) the ladder and the odds are cached on the term; --status reads
        c = Campaign(engine, ckpt=os.path.join(tmp, "b.json"),
                     evid_dir=os.path.join(tmp, "ev-b"), **dict(kw, terms=(8,)),
                     fresh=True)
        b0 = c._lad.builds
        for _ in range(50):
            c.ladder()
            c.odds()
        cached = c._lad.builds - b0 == 1 and len(c._odds) == 1
        aims = c.ladder().next_rung(0, 7, only_term=8)
        import contextlib
        import io
        pa = os.path.join(tmp, "a.json")
        m0 = os.path.getmtime(pa)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            print_status(CURSOR.at(pa))
        st4, kind4 = CURSOR.at(pa).load()
        out.append((cached and aims is not None and aims[0].startswith("a(8)")
                    and st4 is not None and kind4 == "own"
                    and os.path.getmtime(pa) == m0
                    and f"a(4) = {ref.KNOWN[4]}" in buf.getvalue(),
                    "wiring drill: fifty ladder and odds reads at a standing "
                    "term cost one build each; the ladder aims at a(8)'s Q1; "
                    "--status prints the found terms and does not write the "
                    "checkpoint"))
        # (f) a slow host step is announced with its root and kept in [STATUS]
        out.append(hostcost.drill())
        lines6, slow = [], []

        class Slow(Campaign):
            def _near(self, n, r):
                if not slow:
                    slow.append(r)
                    with self.hc.item(f"verifying the distance-1 square at "
                                      f"root {r}"):
                        time.sleep(0.12)
                    return
                return super()._near(n, r)
        # a(5)'s line to 10^7 roots: NEARs, and no find to outlast the slow one
        sc = Slow(engine, ckpt=os.path.join(tmp, "s.json"),
                  evid_dir=os.path.join(tmp, "ev-s"), fresh=True,
                  say=_quiet(lines6), announce=_quiet(lines6), heartbeat=3600,
                  terms=(5,), canaries=(), to=10 ** 7)
        sc.hc.warn_s = 0.1
        sc.run()
        warns = [m for tag, m in lines6 if tag == "WARN" and "host step" in m]
        out.append((len(slow) == 1 and len(warns) == 1
                    and f"root {slow[0]}" in warns[0]
                    and f"root {slow[0]}" in sc.hc.status(),
                    f"slow-step drill: a NEAR whose handling takes 0.12 s "
                    f"against a 0.1 s threshold gets one [WARN] naming its "
                    f"root, and [STATUS] keeps it as the slowest step"))
    finally:
        import shutil
        shutil.rmtree(tmp, ignore_errors=True)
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
    results += hdrills.standard(pool_factory=None, cursor=CURSOR)
    for good, msg in results:
        print(("PASS " if good else "FAIL ") + msg, flush=True)
        ok = ok and good
    print(("ALL GREEN" if ok else "RED") + f"  ({time.time() - t0:.0f}s)")
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description="A052099 campaign")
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
        return print_status()
    return campaign(args)


if __name__ == "__main__":
    sys.exit(shutdown.graceful(main))
