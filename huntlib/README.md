# huntlib

> **Authorship disclaimer:** None of this code was written by me — it was
> entirely authored by **Claude (Anthropic's AI)** at my direction. The
> repository as a whole is developed with Claude and with ChatGPT through
> Codex (see the top-level README); huntlib itself is Claude's.

The shared library behind every hunt in this repository. Projects add
the repo root to `sys.path` and import:

```python
from huntlib.hlog import log, banner, census_str, Heartbeat
from huntlib import checkpoint
from huntlib.primes import (mr_is_prime, sprp_base2, factor_witness,
                            MR_VALID_BELOW)
from huntlib.certificate import prove, verify, factor_partial, factor_full
from huntlib.ceiling import K_CEIL
from huntlib.gpu import barrett_magics, device_report
from huntlib.rungs import Ladder, eta_str
from huntlib import evidence, frontier, pool, scoring, shutdown, drills
from huntlib.hostcost import HostCost, price_line
```

| module | contents |
|--------|----------|
| `hlog` | timestamped tagged logging + the repo-wide tag taxonomy; `census_str` — the one format every `[STATUS]` line uses for the census counts per run length (`census 7:280 8:71 9:28 10:8`); `fmt_odds` — the one format every log line uses for a live model probability, a percentage to two decimals (`0.03%`, `41.27%`), and `odds_in`, which reads one back out of a line for a drill; `Heartbeat` — the wall-clock `[STATUS]` timer thread every launcher runs (mark positions at segment boundaries, `doing()` around long steps, `scope()` to name a step and put the segment's label back after it; it reports the end-to-end rate and, when nothing has moved, what the launcher is stuck on) |
| `checkpoint` | config-keyed JSON checkpoints that survive the MACHINE, not just the process: temp file, **`fsync`**, `os.replace`, and the previous file rotated to `.bak`. The fsync is not optional — a rename is atomic for the directory *entry* while the *data* may still be in the page cache, and an abrupt stop once left this repo a 785-byte checkpoint of pure NUL. `load` falls back to the `.bak` and otherwise raises `CheckpointCorrupt`, because "absent" and "corrupt" demand opposite responses from a live frontier. A save that a **file lock** defeats may not end a run: `os.replace` is `MoveFileExW`, which needs DELETE access on both ends, and any Windows reader — scanner, indexer, `open()` — withholds it, so the replaces are retried to a bounded deadline and `save` then DEFERS (returns `False`) rather than raising, escalating with `SaveBlocked` only after ten minutes. `save_json` still raises: it writes evidence too, and a discovery artefact may never be silently skipped |
| `primes` | deterministic Miller–Rabin (valid < 3.317×10²⁴, bound exported as a constant); `sprp_base2`, a single strong test to base 2 — worth having separately because its verdict is **asymmetric**: a failure is a *proof* of compositeness, so one modular exponentiation can rigorously bound a run length that seven would only pin down exactly; and factor witnesses (trial division, a bounded Brent rho, then sympy's ECM — never unbounded: a rho on a semiprime run breaker once stalled a live campaign for 105 s) |
| `certificate` | primality **proofs**, where a strong test is only evidence: BLS75 Theorem 1 (N−1 factored past √N), Theorem 5 (past ∛N, with the `r² − 8s` side condition) and **Theorem 15 (N+1 factored past √N + 1, with a Lucas sequence per prime of F sharing one discriminant)** — the route a value `m·k − 1` needs, since its structure is on `N + 1 = m·k`; a bounded partial factorization (trial division, bounded Brent rho, bounded ECM — then it gives up and *says so*) and `factor_full` (the bounded chain, then `factorint`, for the one factorization of `k` a discovery pays); and bounded recursion on **both sides** for a prime factor past the deterministic bound. Every prime admitted into F is proved, so a certificate is a finite tree whose leaves are all deterministic Miller–Rabin. `verify` re-checks a proof from scratch and trusts nothing in it |
| `ceiling` | **the measured k ceiling a new project starts from** — `K_CEIL = 10⁴⁰` on both signs, because with both certificate routes and the recursion nothing about a value's *size* bounds a hunt; only the cost of factoring `k` once per discovery does, and the worst case (a balanced semiprime) was measured at seconds to `10⁴⁰`. `hard_k` / `big_prime_k` build the two worst shapes at a height, `certificate_cost` times a discovery's certificate on both routes, `subproof_rate` measures how often a structureless prime near a height is proved, and `gate_ceiling` drills the machinery at `K_CEIL` in every project's battery (CLAUDE.md 5h) |
| `gpu` | Barrett magic-multiply reciprocals: the host-side helper and the canonical CUDA snippet that every kernel uses in place of hardware u64 division; `device_report`, the one line of machine state a days-long campaign owes its own log — **read-only**, it names levers and never pulls them |
| `pool` | the host classification pool, **ramped rather than stamped**: `ProcessPoolExecutor` spawns on submit only when no worker is idle, so a segment's worth of chunks starts every interpreter in the same instant — the largest and fastest load step a campaign makes, and one it has a whole segment of slack to avoid. `ramp` holds each worker busy while the next is asked for; `worker_init` goes deaf to Ctrl+C, drops its own priority and pays its imports inside the ramp |
| `frontier` | settledness bookkeeping over the literature table, earlier campaigns and the checkpoint's runtime table: `settled_at`, `next_open`, `top_settled`, the monotone and per-term settle policies, and the census counters. `event_kind` deliberately stays in each project — the rule is repo-wide, the mathematics is not |
| `rungs` | the progress ladder of an indefinite campaign. Nothing here stores a ladder: every method takes the LIVE frontier and derives the live rungs from it, so **a rung cannot fail to retire with its term** — the failure this module exists to make impossible, after a campaign spent hours advertising a depth belonging to a term it had already found |
| `evidence` | first-occurrence evidence files and their ledger, keyed by the value and upserted, so the segment redone after an interrupt rewrites its discovery instead of appending a second copy — and written through the same fsync-and-replace path as a checkpoint |
| `scoring` | the gates × fingerprinted-benchmark SCORE contract |
| `shutdown` | Ctrl+C as a **normal exit**: `graceful(main)` wraps every entry point and is the only place a `KeyboardInterrupt` is caught; `on_interrupt(cb)` registers what to save (LIFO, a returned string is logged as `[STAGE]`); `ignore_in_worker()` is the first line of every pool initializer, so workers stay quiet and the parent decides when the run ends. The shutdown sets `SIGINT`/`SIGBREAK` to `SIG_IGN` **before** any callback runs — the second Ctrl+C, pressed because the first appeared to do nothing, is the one that prints the chained traceback and can land inside the checkpoint write. `SIGTERM` routes into the same path. Exit code 130 |
| `hostcost` | per-item host cost in a campaign loop — **the tail, not the average** (CLAUDE.md 5k). `HostCost.item(label)` wraps each survivor's (or task's) host step: the heartbeat names the item while it runs, a step over `warn_s` gets one `[WARN]` with its label, duration and the named slow paths it took (`path(name)`), a step slow by design says so (`expect(reason)`), and `status()` puts the slowest step and the paths taken into `[STATUS]`. `price` / `price_line` turn a counted fallback rate and its cost into a fraction of device time for the log. Written after hl-records' first engine-v3 run spent ~90% of an hour in a 30-digit fallback reached once in hundreds of windows while its heartbeat said "sweeping"; `drill()` is for the project's selftest (opt-in, not in `drills.standard()`: what it cannot check is the project's own wiring, which each launcher drills) |
| `drills` | the repo-wide selftest drills every project owes (CONVENTIONS.md rule 6): the graceful shutdown, the 785-NUL checkpoint and its `.bak`, the checkpoint held open by another process (a **real** handle, not a synthetic errno — the failure that killed two live campaigns), the pool ramp, and the evidence upsert — plus `event_kind_drill`, which makes a project exercise all four outcomes of the discovery-once taxonomy rather than only the happy one. `standard()` returns them all as `(ok, msg)` pairs. They mutate process state deliberately and put it back, so a selftest can run them mid-battery |

Design rule: huntlib holds only what is genuinely identical across
projects. Kernels, wheels, and problem mathematics stay in each project —
a reader auditing a hunt should find all of its *mathematics* in one
directory, and only *infrastructure* here. The modules are loaded lazily
(`huntlib.__getattr__`), so a CPU-only project that imports `checkpoint`,
`shutdown`, `hlog`, `evidence`, `pool` and `drills` pulls in no NumPy,
SymPy or CUDA machinery: `primes`, `certificate`, `ceiling`, `gpu`,
`rungs`' model readers and `scoring` are the prime hunts' tools and are
imported only by the projects that need them.

Two deliberate exceptions to sharing. Each project's `*_reference.py`
oracle does **not** use huntlib's Miller–Rabin — oracles stick to sympy so
that the verification legs stay independent. And `event_kind`, the function
that turns a survivor into DISCOVERY / NEAR / CENSUS / nothing, stays in
each project even though the rule it implements is repo-wide: a monotone
ladder settles every shorter run at once, a per-length hunt settles exactly
one, and a hunt that re-sieves per term settles the term it is sieving for.
`huntlib.frontier` gives that function the facts it reasons from;
`huntlib.drills.event_kind_drill` makes each project prove it got them
right.

## Erratum, 2026-09-20 -- the Miller-Rabin bases and their bound

Until this date `primes.mr_is_prime` ran the seven bases (2, 325, 9375,
28178, 450775, 9780504, 1795265022) up to 3.317e24 and called the result
deterministic. That set is proved only below 2^64; 3.317e24 is psi_13, the
bound for the FIRST THIRTEEN PRIMES as bases (Sorenson & Webster 2017). The
test now dispatches: the
seven bases below 2^64, the thirteen primes from there to psi_13, and
`primes.gate_bases` (run inside `certificate.gate_certificates`, so in every
project's battery) pins the joint with psi_12 and psi_13 as tripwires.

What it touched, and what it did not:

* **No published term moved.** Every integer in every project's `evidence/`
  lying in [2^64, 3.317e24) was re-tested the same day with the thirteen
  prime bases by a standalone script (nothing imported from this repo): 734
  `deterministic-mr` and BLS-factor claims, all prime; no integer in any file
  on which the two base sets disagree.
* **No least-ness claim was ever exposed.** Miller-Rabin never rejects a
  prime under any bases, so a wrong base set can only ADMIT a composite: a
  spurious find or census count, never a missed one. "Searched empty below
  a(n)" did not depend on the bases.
* The `note` in the `deterministic-mr` records on disk was rewritten to say
  what is true; `certificate.verify` never read it -- it re-runs the test,
  now with the right bases. Census counts from sweeps between 2^64 and the
  bound were classified with the seven bases and have not been recounted.
