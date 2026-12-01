# CLAUDE.md

Guidance for AI agents (and humans) working in this repository.

## What this repo is

Published, verified results from computational mathematics hunts and
exact computations — accelerated by CPUs, GPUs or both — for open
problems in number theory and combinatorics, plus the machinery that
produced them. The repository is developed with Claude and with ChatGPT
through Codex, at the repository owner's direction, and the audit trail
of who authored what stays honest: every line of code here was authored
by Claude, and since 2026-10-20 the independent mathematical review
reports and their workflow documentation are Codex's (CODEX_REVIEWS.md).
The disclaimer at the top of each README names the contributions to that
project and stays.

## Rules

0. **No command an agent runs may take longer than 5 minutes**, and
   aim for under two. This is a hard cap, not a guideline. It applies to
   everything — gate batteries, A/B harnesses, sweeps, benchmarks — and
   it applies to the *whole* invocation, not to each step inside it.
   If a measurement does not fit, **cut it up**: fewer rounds, a
   narrower window, one configuration per invocation, results
   accumulated across several short runs rather than one long one.
   Long runs are also bad measurements: a 40-minute A/B in this repo
   straddled a GPU clock-regime change and had to be thrown away
   (OPTIMIZATION.md Rule 3). Short paired runs are both faster to
   supervise and more trustworthy.

   The production hunt itself (`python launch.py`) is outside this cap
   entirely — it is meant to run for days — but that is because of rule
   0a, not because it is a timing exception.

0a. **ONLY THE OWNER RUNS A HUNT. An agent never starts one — ever.**
   `python launch.py` with no arguments, or with `--to`, or with
   `--stop-on-discovery`, is the campaign, and starting it is the owner's
   act alone. This is a rule about OWNERSHIP, not about duration, so none
   of the usual mitigations make it permissible: not bounding it with
   `--to` so it fits the five-minute cap, not "just a few seconds to
   check the loop works", not running it to reproduce a published bound,
   not running it because the expected time to a find happens to be
   short. A hunt produces the discoveries this repository exists to
   publish; the person whose name is on the claim is the person who
   starts the run and watches it land. An agent that launches one has
   taken that from them, spent GPU time nobody authorised, and blurred
   the audit trail of who produced the result.

   What an agent MAY run, freely and without asking:
   - `python launch.py --selftest` — the gate battery (no sweeping)
   - `python launch.py --status` — reads the checkpoint, touches nothing
   - `python score.py` — gates and the frozen benchmark
   - its own short harnesses in the scratchpad that import the ENGINE
     (`*_gpu.py`, `*_search.py`) and call it directly

   That last one is the escape hatch and it is a complete one: every
   throughput, phase-split and A/B number this repo needs is available by
   calling the engine API on a chosen window. There is never a reason to
   reach for the campaign entry point to get a measurement. If a task
   seems to require a real campaign run, the answer is to hand the owner
   the exact command and stop, not to run it.

1. **Read `CONVENTIONS.md` before touching any project.** The five-file
   skeleton (oracle / CPU engine / GPU engine / launcher / score) and
   the gate discipline are binding. A project is CPU-only, GPU or
   hybrid and says which: in a CPU-only project the production engine is
   `*_search.py` and `*_gpu.py` is an explicitly unsupported, import-safe
   stub (CONVENTIONS.md "Backends"); dependencies are per backend, never
   universal.
2. **Gates green before and after every change — for the ACTIVE project
   only.** Run `python score.py` in the project being worked on (the
   ACTIVE row of the top-level README's project table says which — read
   the table, do not trust a count written here, and if every row is
   PAUSED then no battery may be run unasked; a project the owner is
   directing work on in the current session is the exception the last
   line of this rule already makes); commit only with that
   project's SCORE in the
   message. If a deliberate coverage change alters the benchmark
   fingerprint, update the fingerprint in the same commit and log it in
   that project's OPTIMIZATION_LOG.md.

   **Do not run another project's gates or benchmarks**, even when a
   change to `huntlib/` or a repo-wide convention touches its files. A
   paused or complete project (status in the top-level table) is not
   being advanced, its GPU time is the owner's, and every battery run is
   minutes of a GPU that may well be busy with the active hunt. Make the
   shared
   change, edit the paused project's files to match, and say in the
   commit message that its gates were NOT run. **Whoever resumes a paused
   project runs `python launch.py --selftest` and `python score.py`
   there FIRST**, before any new work — that is where a shared change is
   proved on that project, and it is a checklist item of resuming.
   The one exception: the owner asks for it.
3. **Never let the two independent implementations converge.** In a GPU
   project the CPU engine uses plain `%` and the GPU engine Barrett
   arithmetic; one must never call the other; parity gates depend on
   their independence; one engine hunts and the CPU engine only ever
   appears in gates. In a CPU-only project the pair is the
   original-definition oracle and the optimized engine: the oracle never
   calls the engine's canonicalization, arithmetic-generation, support or
   tail helpers, the engine never calls the oracle for a count, and the
   engine's own alternative exact routes (fallback decompositions,
   literal recursion) pin every optimized category besides.

   **Superseded engine versions do NOT stay in the tree.** They are in
   git history, which is where an engine nobody runs belongs; carrying a
   second copy in the working tree bought archaeology, not safety. What
   makes "the fast engine returns the identical stream" a checkable claim
   is the pair that survives an engine change: the CPU parity gate (an
   independent implementation, plain `%` over big ints, still binding
   above) and the FROZEN BENCHMARK FINGERPRINTS in `score.py` — a
   survivor count plus an xor, pinned to a constant rather than to a
   second engine, so they check a new engine against every engine that
   ever reproduced them. A new engine version reproduces the fingerprints
   or it does not ship.
3a. **Before optimizing anything, read `OPTIMIZATION.md` and `INNOVATION.md`.** Throughput
   sets the frontier, so every project here needs it; that file holds the
   process and the catalogue of what has actually paid, with measured
   numbers and the rejected attempts. The rules broken most often, stated
   here so they are unmissable:
   - **Measure the phase split first.** The one time this was skipped,
     work was aimed at a stale comment naming the wrong bottleneck (it
     said 80% cold; it was 83% hot). Two minutes of timers beat it.
   - **Then profile the dominant kernel with Nsight Compute** (`ncu`; it is
     installed) on a scratch harness, never a campaign — what the kernel is
     bound by and the SASS census of the phase that carries it.
     OPTIMIZATION.md Rule 1a has the commands and the ways it misleads.
     That is for GPU code. **CPU code gets Rule 1b instead**: the phase
     split by category with timers on the same inputs, representation
     and allocation measurements (set against bitset, build costs),
     process, IPC and durability costs measured in the end-to-end shape,
     peak memory, and a worker-count sweep with its parallel efficiency.
   - **Interleave every A/B and re-check the fingerprint on every run.**
     Ambient GPU load swings absolute rates ~30%, and sequential sweeps
     invent cliffs that are not there. The ratio is the stable quantity.
   - **Re-sweep tuning constants after any structural change** — optima
     move; a constant tuned against the old design is now wrong.
   - **Never treat the cost model as evidence.** Use it to generate
     candidates and to price what you decline. It has mispredicted by 4x
     in both directions here.
   - **Do not grow a second engine at the machine-word boundary.** Carry
     candidates as `(k, off)` from the start so one engine spans the
     whole range (OPTIMIZATION.md §2.7).
   - **Price what you decline, and record the failures.** The rejects are
     what stop the next agent re-running a dead end.
3b. **OPTIMIZE THE FILTERS THAT RUN FOR DAYS, NOT THE ONES THAT CLOSE IN
   MINUTES (owner directive 2026-10-16, every project).** A campaign's
   wall clock is spent at its long filters. A filter whose term lands in
   minutes or hours repays no optimization; one whose term is days or
   weeks away repays every percent (5% at a 19-day filter is most of a
   day; 50% at a 44-second one is fifteen seconds). So:
   - **Name the target before measuring anything.** Per family, the
     filter carrying the campaign's expected clock, from the odds model's
     quantiles at the measured rate there (the README's clock column) --
     the first filter whose median clock is a day or more, and where
     several are, each weighted by its clock. Write it at the head of the
     round in the log.
   - **Every optimization measurement is made THERE**, with that filter's
     PLANNED engine (its own window, record width, wheel and sieve depth)
     at a height inside its search: the phase split, the Nsight Compute
     profile, the A/Bs, the constant sweeps and the termination table. A
     ratio measured at a minutes-long filter is a hypothesis for the
     day-long one, and it ships when it reproduces there. Every number in
     a log names its filter.
   - **The SCORE shape sits at the day-long filter**, so that optimizing
     under the score optimizes the hunt. A project whose headline shape is
     a minutes-long opening adds a frozen shape at the day-long filter and
     moves the headline there, with the paired ratio in BENCHMARKS.md.
   - **Short filters keep rule 5g's obligations, as a CHECK**: no cliff,
     the pool not binding, the acceptance test run. Per-filter constants
     still come from the per-filter table, so a short filter loses nothing
     a table can save it; where a structural choice cannot be made per
     filter, the day-long filter decides, and the minutes it costs the
     short one are priced and logged.
   The case that wrote it: power-ladders (2026-10-15) ran all four of its
   optimization rounds, its Nsight Compute profile, its termination table
   and its SCORE shape at the opening filters -- A229626 n = 10, a median
   clock of 44 seconds, with A229627 n = 9 (5 seconds) and A229902 n = 10
   (95 seconds) alongside -- while its campaigns' clock sits at A229626
   a(12) (19 days median), A229902 a(12) (35 days) and the a(11)s of
   A229627 and A229630 (2-3 days): filters with a 256-period window
   rather than 128, a wide record at A229626 n = 12 and an eighth of the
   host load, configurations whose rates were measured and whose phase
   split nobody has. See OPTIMIZATION.md Rule 0a.
3c. **CODEX REVIEWS ARE ALWAYS STATIC AND MATHEMATICAL (owner directive
   2026-10-20).** Codex identifies missed search-space reductions,
   equivalent formulations, stronger bounds, and algorithmic ways to
   avoid redundant work — in the sieves of the prime hunts and equally
   in the CPU algorithms and exact aggregation identities of a counting
   project. Reports live in each project's `codex-reviews/`
   directory; CODEX_REVIEWS.md defines the process and the handoff.
   Codex may also author a complete pre-implementation design and
   research package for a new project; it is
   recorded there as a design, attributed and dated, with a disposition
   table for its proposals — and it is not a review of code that did not
   yet exist.
   Codex never uses the GPU for a review, even when idle, and does not
   import or execute engines, oracles, models, launchers, self-tests,
   benchmarks, or profilers. The implementation measurement rules above
   do not require runtime work during this static phase. Documentation-only
   review changes do not require a SCORE or gate run.

   Claude reads the report and rechecks its assumptions before a later
   implementation. Keep the dated analysis attributable to Codex; record
   implementation attempts and measurements in OPTIMIZATION_LOG.md and
   BENCHMARKS.md, and link them from the local review index. A proposed
   mathematical improvement is not a measured speedup or permission to
   start a campaign. No report replaces independent verification.
4. **Oracles stay slow and boring.** sympy only for primality; plain
   Python integers and sets for an exact count. No optimization, ever,
   and never a call into the engine's helpers.
5. **Discoveries are records, not announcements.** The pipeline writes
   evidence JSONs; humans decide what happens next. Never auto-submit
   to OEIS or anywhere else. Rules 5a and 5b below describe a search; a
   **counting project** has no census, no near miss and no rungs: its
   heartbeat carries the work units closed and the committed sum
   labelled PARTIAL, a term is a discovery only when its whole partition
   closes, a published term recomputed by the production machinery is a
   validation record (never read from the frozen table), and an
   incomplete target is reported as partial and never promoted
   (CONVENTIONS.md "The exact-count protocol").
5a. **A discovery is a first occurrence, logged once; the census is
   counted, not narrated.** The launcher's frontier promotes itself at
   runtime when a longer run is verified and is stored in the checkpoint
   (saved at the end of that segment). Only discoveries are evidenced:
   **the evidence directory holds first occurrences only.** Every other
   value is census, and there are two kinds — a run **one short of an open
   term** (run 10 while a(11) is open) gets one `[NEAR]` line with its
   ordinal, verified but not evidenced; a run whose successor is already
   settled (run-7, run-8, run-9 once a(10) has landed, run-10 once a(11)
   has landed, and so on) is **counted only** — it appears in the census
   counts of the 30-second `[STATUS]` heartbeat and nowhere else: no line,
   no file, no near-miss record. Every launcher's `[STATUS]` carries those
   counts per run length (`census 7:280 8:71 9:28 10:8`, from
   `huntlib.hlog.census_str`). **`[STATUS]` is logged every 30 seconds of
   wall clock, from `huntlib.hlog.Heartbeat` on its own thread — never
   from inside the segment loop**, which goes silent for as long as a
   segment, a classification or a verification takes; when nothing has
   moved the line says what the launcher is doing and for how long, and
   no verification step may run unbounded (bounded rho then ECM for the
   factor witness; `[NEAR]` values skip witness and certificates). Notable
   events (decade and model-odds crossings, one-short values, new bests,
   first-of-a-length) each get a log line in the CONVENTIONS taxonomy so a
   human can follow the hunt from the log alone. See CONVENTIONS.md "The
   discovery protocol".
5b. **Campaigns run indefinitely by default.** No default depth cap; a
   launcher stops on its own only at the end of the last rung (the
   engine's enforced ceiling).

   **THERE IS NO LAST TERM (owner directive 2026-11-30, every project).**
   A campaign never stops because a list of target terms ran out. An
   entry with more terms to find is hunted n, n + 1, n + 2, ... for as
   long as the process runs -- whether or not anyone means to run it that
   far, and however slow the next term is. So:
   - the term being hunted is DERIVED from the frontier (the first n not
     yet found), never read from a tuple of "open terms"; a tuple of
     terms is a drill's device for bounding a run over known territory
     and nothing else;
   - the model's tables for a term past the precomputed ones are built on
     demand, once per line, by the same functions -- a model file's
     horizon is a cache, never a stopping point;
   - an entry that ENDS stops at its last possible term, and the bound is
     stated with its reason (A052099 asks for n distinct digits, so
     n <= 10);
   - where the ENGINE has a real limit (a histogram size, a word width, a
     limb count), that limit is the enforced ceiling -- the last rung --
     and it is a compromise the owner accepts ONLY when it lies so far
     past the frontier that no one would run a campaign to it: state the
     term at which it first binds and the clock to get there (decades or
     more at the measured rate), name it in the stop line, have the
     engine REFUSE work past it rather than overrun, and drill the stop.
     A ceiling a few terms out is the bug this rule exists for, not a
     ceiling.
   Drill it: open a campaign over known territory with NO term list and
   show it finds the terms it meets and moves on past them by itself,
   stopped only by `--to`. The case: balanced-squares hard-coded A052093's
   open terms as (8, ..., 13); the owner's campaign found a(13) after
   20.7 hours and stopped -- "every open term of this run is found; no
   open line left" -- with a(14) open and every engine able to hunt it
   (2026-11-30). See CONVENTIONS.md "There is no last term".

   Progress is read off rungs — named depths
   from the odds model's predictions, logged `[RUNG]` as passed and shown
   with an ETA in `[STATUS]`. `--to` and `--stop-on-discovery` are the
   only stops and both are opt-in. **`--stop-on-discovery` means THIS
   RUN's discovery, not the campaign's** -- discovery counters are
   cumulative and restored from the checkpoint, so testing one directly
   stops a resumed run before it has swept anything; the full rule, and
   the drill that catches it, are CONVENTIONS.md "Stopping a run". If a
   find changes what should be
   sieved for, the launcher moves itself (and logs it) rather than
   crawling at a stale setting. A rung retires with its term: the moment
   a term is found, its unreached quartiles leave the ladder and the
   `[STATUS]` line aims at the next OPEN term -- both the rung and the
   live odds. dickson-ladders found a(12) and then advertised
   `next a(12) P90` for hours while it hunted a(13); derive the ladder
   from the live frontier on every use so the retirement cannot be
   forgotten. See CONVENTIONS.md.
5c. **Optimize the campaign, not just the engine.** A hunt's rate is
   `max(device, host/workers)` over the line it covers, and the biggest
   lever in this repo has never once been the kernel: it was which filter
   the sieve asks for (which sets the wheel, and cost 13x), how deep it
   sieves (which decides *which side binds*, and therefore how many host
   processes the hunt demands), and how much of each survivor's
   classification is actually needed. Before touching a kernel, measure
   **device seconds and host core-seconds per unit of the thing the hunt
   is paid in**, for the configuration the campaign is actually running.
   A 913x engine sitting in a configuration 25x off its own optimum is
   the failure mode this rule exists to prevent.

5d. **A crash must cost one work unit, not the campaign** — one segment of
   a sieve; one uncommitted quantum of a count, whose receipts land
   before the checkpoint that references them and whose unreferenced
   receipts never count (CONVENTIONS.md, the resumable-partition
   guarantee). Checkpoints are
   `fsync`ed before the atomic replace and keep a `.bak` (a rename is
   atomic for the directory entry, not for the data -- a process or
   machine that stops in that window leaves a right-sized file of NUL,
   and once did); a present-but-unreadable checkpoint raises rather than
   reading as absent.

   **A SAVE THAT CANNOT LAND IS NOT AN ERROR TO DIE OF, EITHER.** The
   cursor is rewritten every segment, so a save that fails right now costs
   one segment -- unless it is allowed to reach the top of the stack, which
   costs the campaign. On Windows `os.replace` needs DELETE access on both
   the file it renames and the file it overwrites, and any ordinary reader
   (scanner, indexer, editor, Python's own `open()`) withholds it, so a
   process merely LOOKING at the checkpoint fails the save while it looks.
   That killed a live 20-hour run twice in two days, with nothing corrupt
   and the cursor intact one segment behind. `checkpoint._replace` now
   retries to a bounded deadline, `checkpoint.save` DEFERS (returns False;
   an exit line must report what LANDED) and escalates only after ten
   minutes, `save_json` still RAISES because it also writes evidence, and
   the `.bak` rotation warns instead of swallowing -- it is the leading
   indicator, and swallowing it is why both deaths looked motiveless.
   Drilled by `drills.lock_drill` with a real held handle.
   See CONVENTIONS.md "Writing a cursor".

   **And a cursor has THREE readers, so the keys it may start from live in
   ONE `checkpoint.CursorPolicy` and never in a list passed per call.**
   `load` ignoring a foreign checkpoint is right for a stale file and
   catastrophic for a live frontier, so `refuse_mismatch` checks the key
   independently -- which means a launcher that teaches `load` about its
   predecessor and forgets the other two ships a battery that is entirely
   green and a campaign that refuses to start. That has now happened
   twice, both times discovered by the owner rather than by a gate.
   `load`/`refuse_mismatch` now RAISE if handed old keys outside a policy,
   and `drills.standard(cursor=...)` writes a checkpoint under each
   declared key and puts every reader in front of it. Anything that moves
   COVERAGE is `adopt` (re-denominate it, flooring) and never `accept`.
   See CONVENTIONS.md "Reading an existing cursor".

5e. **Ctrl+C is a normal exit, not a crash.** Every program in this repo
   -- launchers, `score.py`, gate scripts, the oracle -- ends on an
   interrupt with a checkpoint at the LAST COMMITTED WORK UNIT: the last
   segment boundary of a sieve (never the live cursor: counters are per
   candidate, so a mid-segment save double-counts the census when the
   segment is redone), the last durable commit of a count (staged
   quanta are discarded and redone, never harvested mid-call), one `[STAGE]`
   line, exit code 130, and **no traceback -- ever**. `huntlib.shutdown`
   is the only place a `KeyboardInterrupt` is caught: `graceful(main)`
   wraps the entry point, `on_interrupt(cb)` registers what to save, pool
   initializers call `ignore_in_worker()`. The shutdown goes deaf
   (`SIGINT`/`SIGBREAK` to `SIG_IGN`) BEFORE it writes anything, because
   the second Ctrl+C -- pressed when the first appears to do nothing -- is
   the one that prints the chained traceback and can land inside the
   checkpoint write. Drilled in every selftest. See CONVENTIONS.md
   "Stopping a run".

5f. **A hunt is designed not to destabilize the machine it runs on.**
   The load a campaign places is a DESIGN INPUT, budgeted like any other
   requirement -- not a number that falls out of tuning. Measure device
   seconds and host core-seconds per unit of the thing the hunt is paid
   in; size the pool from that requirement with margin, never from
   `cpu_count`; when two settings tie on throughput take the one that
   asks for less machine; ramp the pool instead of stamping it; balance
   the two sides so the pipeline does not square-wave; ship priced
   throttles (`--workers`, `--gpu-yield-ms`, `--gentle`); never change a
   machine setting on the owner's behalf; and assume the process can stop
   at any instant. The full procedure, in order, is CONVENTIONS.md
   "Sizing a hunt so it leaves the machine usable" -- read it before
   choosing any default that scales with the host. The two failure modes
   it exists to prevent are a default sized to the machine rather than to
   the work, and a tuning pass that raises the load while optimizing the
   rate.

5g. **THE DEFAULT CONFIGURATION IS THE FASTEST CORRECT ONE FOR EVERY
   CAMPAIGN THE LAUNCHER CAN OPEN, AND IT IS MEASURED, NOT ASSUMED.** The
   owner starts a hunt with no flags and gets the speed the engine has;
   a flag that makes a campaign faster is a bug in the default, not a
   feature of the flag. A launcher has more than one opening -- two
   families, a fresh start and a resume, the filter it opens at and every
   filter it promotes itself to on a find -- and each is a different
   configuration with its own device rate, survivor density and host
   need. A constant priced at one of them is a guess at the others.
   prime-ladders shipped a pool of 3 priced at A084700's n = 14 and opened
   A084701 at n = 12 with the pool 2x short, the device running ahead into
   an unbounded backlog, and a heartbeat reporting the host's rate as the
   hunt's; its `LIT_SURV`, swept at n = 18, ran the opening filters 1.2-1.3x
   slow and the filter after the next find at 0.2x (2026-09-03). The owner
   found both, from the first two `[STATUS]` lines. What this rule
   requires, in addition to 5c and 5f:
   - **Price every opening before the campaign is offered.** A frozen
     benchmark shape at each family's OPENING filter and at the LIVE
     filter, with the campaign's own constants; and a paired measurement
     at every filter the campaign will promote itself through.
   - **Anything that depends on the work is sized from a measurement at
     the campaign's own configuration, at start and at every promotion.**
     The pool: sweep the next launches, count survivors, time a sample,
     take ceil(need x margin). Never a constant priced elsewhere.
     `--workers` and its kin are throttles the owner may reach for, never
     corrections the owner must reach for.
   - **A constant swept at one filter is re-swept one filter later**,
     because the campaign promotes itself there on the next find, and the
     cliff that costs 5x is always at n + 1. Sweep across every filter the
     campaign will pass through, store the table, and write the
     measurements in the log.
   - **A pipeline that binds on the wrong side must say so.** Bound the
     device's lead over the host (back-pressure), so a starved pool
     throttles the device visibly; print the fraction of wall clock spent
     waiting in every `[STATUS]`; make the rate printed the pipeline's, not
     one side's.
   - **The heartbeat reads rungs and odds off the COVERAGE cursor**, never
     the progress cursor: `next` and `P(a(n))` must be true at the moment
     they are printed, or the line says nothing.
   The acceptance test, run before a campaign is handed to the owner:
   start each family fresh with no flags and confirm from the first
   `[STATUS]` lines that the pool is not binding, the rate is the
   benchmark's for that filter, and `next` names the right rung.

5h. **THE CEILING IS HIGH BY DEFAULT, AND IT COMES FROM `huntlib.ceiling`
   -- AND AN EXACT ARBITRARY-PRECISION COUNTER HAS NO CEILING AT ALL.** A
   counting project over Python integers is given no fixed-width limit
   and no certificate ceiling, drops no branch for outgrowing a word, and
   may carry a fixed-width fast path only with checked promotion
   (CONVENTIONS.md "Numeric hygiene"). For the prime hunts:
   The deterministic Miller-Rabin bound (3.317e24) is where a CLASSIFICATION
   stops being a proof; it is NOT where a hunt stops. A discovery is proved
   by CERTIFICATE on its own structure -- `huntlib.certificate` has BLS75
   Theorem 1 and 5 on the value less one, Theorem 15 (Lucas) on the value
   plus one, and subproofs for any prime factor past the bound -- so for
   every multiplicative ladder here (values multiplier x term +- 1, each
   written in its entry's own letters: r*k + 1 in A088250, k*m + 1 in
   A173750, k!*m - 1 in A177013, 10^m*k + 1 in A305740) one factorization
   of the term proves a whole run at any height. What bounds the term is
   the COST of that certificate per discovery, and `huntlib.ceiling`
   MEASURED it: a worst-case term (a balanced semiprime) is factored and
   proved in seconds to 1e40, so **`huntlib.ceiling.K_CEIL = 1e40` is the
   ceiling every new project starts from, on both signs.**
   Four campaigns ran into the deterministic bound with their next term
   probably just above it (prime-ladders' A084701, linear-ladders' four -1
   families) and each paid an engine version to move it; that was the
   wrong default. A project's `k_ceil` returns `K_CEIL`, states its proof
   crossing separately as a `[MILESTONE]`, drills its own values at the
   height on every route it uses (`certificate_drill` at `K_CEIL`, with
   the recursion exercised and the subproof shown unstrippable), runs the
   repo-wide `huntlib.ceiling.GATES`, and puts a populated parity window
   against the ceiling. A LOWER ceiling is allowed only with a
   measurement that says why (a value with no multiplier x term +- 1
   structure, so that the value -+ 1 is structureless: measure
   `subproof_rate` there). See CONVENTIONS.md "Numeric hygiene".

5i. **AN EVIDENCE FILE SPEAKS THE OEIS ENTRY'S LANGUAGE, AND SAYS WHICH
   INTEGER TO SUBMIT.** The reader of an evidence file is the owner, at the
   moment of typing a term into the OEIS -- not the engine. Every record
   opens with `sequence`, `forms` written in the letters the OEIS **name**
   uses, the published integer under the letter that name gives the term
   (and that letter must stand alone in `forms`), and `oeis_terms`, the
   `{index: integer}` map of literally what goes where. Build it with
   `huntlib.evidence.header`; never write the integer under the engine's
   sweep variable. **Read the `%N` line of each entry before naming
   anything, and read it per entry: siblings do not share letters.**
   A088250 says "smallest k such that r*k + 1"; A173750, the same ladder
   from 2, says "smallest m such that k*m + 1" -- so linear-ladders' uniform
   `k` was, for five of its seven families, the entry's m, with the entry's
   k being the file's index. factorial-ladders wrote `x` beside a `forms`
   that said `k!*m - 1` while `--status` printed the same integer as `k`,
   and the owner had to ASK which field was the number to submit
   (2026-09-18; all 156 records in the tree were migrated that day and
   checked against the OEIS by index). The same letter goes in every line a
   person reads (`[DISCOVERY]`, `[NEAR]`, `[STATUS]`, `[STAGE]`,
   `--status`) and in RESULTS.md; what the engines and the checkpoint call
   their variables is their own business. `huntlib.evidence.check_names`
   is the rule as code and `gate_names` reads a whole `evidence/` back.
   See CONVENTIONS.md "Naming in an evidence file".

   **AND EVERY SENTENCE A PERSON READS ABOUT A SEQUENCE USES THAT ENTRY'S
   OWN LETTERS -- NEVER A NOTATION OF OUR OWN.** Not just evidence and log
   lines: the top-level README's project table, a project's README (the
   headline, the problem, the engine's mathematics, the model, the trust
   notes), RESULTS.md, BENCHMARKS.md's rates (k/s, m/s -- not x/s), the
   OPTIMIZATION_LOG passages that state the mathematics, and commit
   messages. Every condition, term, exponent and index is written in the
   letters of that entry's `%N` line, and a letter the `%N` line does not
   contain (an x, a j, a y, a b, a V) is not introduced for the reader's
   convenience. **There is no "uniform notation across siblings"**:
   siblings that disagree are each described in their own letters, once per
   entry, and a statement about several entries at once is made in words
   ("the term", "the exponent", "ten times A305740(n)") -- never in a
   project variable declared in a notation paragraph. The engine's own
   names (a sweep variable, `x0`, a wheel mode) live in the code and in log
   passages that describe the code, and nowhere else. decimal-ladders
   declared "this README calls the swept integer x and the exponent j" for
   A305740 (smallest **k** with 10^m*k + 1 prime) and A153431 (smallest
   **m** with m*10^k + 1 prime), and that x and j reached the top-level
   table; the audit that followed found invented or borrowed letters in five
   more rows (2026-09-29), and every project's documents were then
   rewritten to the rule. Before writing any description, open each
   entry's `%N` line in the OEIS data and copy its letters; where the name
   gives a quantity no letter, use the letter the entry's own `%C`/`%F`/
   `%e`/program lines use for it, else words or a(n). **Before committing
   any document, list its single-letter variables** (grep the changed text
   for letters standing alone next to `=`, `·`, `^`, `±`, `+`, `/`, `≡`)
   and check each against the `%N` letters of the entry that sentence is
   about; auxiliary notation that is no sequence's variable (a sieve prime
   q, a wheel period W, a killed set K, BLS75's F and R) may stay unless it
   collides with an entry's letter.

5j. **OVER-SWEEP IS BOUGHT WHEN IT SAVES MORE TIME THAN IT ADDS BACK, AND
   IT IS PRICED EITHER WAY (owner directives 2026-10-13 and 2026-10-27,
   every project).** A coarser coverage unit -- a longer wheel period, a
   wider window, residue classes enumerated outside the period -- confirms
   a find only when the whole unit holding it closes, so the campaign
   sweeps past the find for up to one unit and the owner waits for it.
   Before taking any configuration whose coverage unit is longer than the
   one running, price the EXPECTED over-sweep (about half a unit, in hours,
   at the new rate, from the odds model conditional on the cursor) against
   the hours the higher rate saves over the remaining expected search to
   that term, and write both numbers in the log. **The threshold is net
   time: take it when the hours it saves exceed the hours it adds back**
   (owner, 2026-10-27: "if the optimization saves more time than it adds
   back, I don't see a reason not to implement it"); a wash is a decline.
   That is the planner's own objective -- the expected clock to a
   CONFIRMED find already charges the over-sweep -- so a priced option
   that improves it is built, not shelved; the 2026-10-13 wording ("a
   small fraction of what it buys") is superseded. State the saving on the
   mean search AND to the median, because the model's law has a long tail
   and the two can disagree. The cases: polynomial-runs' six-class wheel to
   59, 1.31x on the device for a 59x unit, 27 h of expected over-sweep
   against 31 h saved on A347537's a(21) from the cursor -- a wash,
   declined; 25 h against 44 days on a(22) -- taken when that filter is
   reached (OPTIMIZATION.md 2.15, its log round 3); doubling-ladders'
   three-class wheel with 67 at n = 10, 1.29x on the line for a 67x unit,
   24 h of expected over-sweep against 108 h saved to A069179's a(10)
   median (228 h on the mean search) and 27 h (59 h) on A066081's --
   BUILT at both, planner p2 (its log rounds 2 and 3).

5k. **A RARE HOST PATH IS PRICED BY ITS RATE, AND ANNOUNCED WHEN IT RUNS
   (2026-11-11, every project).** The segment loop's cost is its TAIL: a
   host fallback that takes minutes, reached once in a few hundred windows,
   is the campaign's rate, and no benchmark (it never classifies), gate (it
   never times) or short loop measurement (an average over windows that may
   hold none) can see it. hl-records' first engine-v3 run spent ~90% of its
   first hour in a 30-digit analytic fallback, reached by survivors within
   2.4e-6 of a census bin edge, while its heartbeat said "sweeping"; a
   30-window loop measurement the same day had read 1.057. So:
   - every host path whose single run can cost more than a few windows of
     device time is priced by its COUNTED rate (the cheap classifier over
     >= 1,000 windows' survivors, the fallback stubbed out) x its cost, at
     the day-long heights, one `huntlib.hostcost.price_line` per path in
     the log; **over 1% of device time is a bug**;
   - refine cheaply before falling back (rigorous tiers, each reached by a
     small fraction of the one before), and never recompute what a find
     already paid for;
   - a rigorous floating-point interval's rounding allowance is true for
     the operations it covers (it grows with them, or they are arranged so
     it need not: `math.fsum` of small terms), and a tail bound ranges over
     what the tail ranges over;
   - every per-item host step runs inside
     `huntlib.hostcost.HostCost.item(label)`, so the heartbeat names it, a
     slow one gets a `[WARN]` with its label, and `[STATUS]` carries the
     slowest step.
   See CONVENTIONS.md "A rare host path is priced by its rate" and
   OPTIMIZATION.md 2.18.

6. **New projects** copy the skeleton, import huntlib for
   infrastructure, keep all mathematics in-project, and add a row to the
   top-level README's project table **in alphabetical order of the project
   name** -- the table is kept alphabetized, so a new row goes where its
   name sorts, never at the bottom (owner directive 2026-09-29;
   CONVENTIONS.md "The top-level README's project table"). Only projects
   with verified results get published here.

   Checklist when adding a project (all binding; the items about
   primality, certificates, ceilings, census, rungs and odds describe a
   search, and a counting project satisfies the exact-count items at the
   end of the list in their place):
   - [ ] five-file skeleton per CONVENTIONS.md; huntlib for
         infrastructure only; oracle stays sympy-pure (or pure Python
         integers and sets for a count) and never calls the engine
   - [ ] the backend stated (CPU-only, GPU, hybrid) with its own
         requirements; a CPU-only project's `*_gpu.py` an import-safe
         unsupported stub with a gate proving it
   - [ ] README/RESULTS/BENCHMARKS/OPTIMIZATION_LOG following the
         Documentation template section of CONVENTIONS.md EXACTLY
         (disclaimer first, then headline, status, problem, engine,
         model, usage, trust)
   - [ ] `codex-reviews/README.md` links to CODEX_REVIEWS.md and says
         "Not yet reviewed" until a real static mathematical review is
         written; completed reports have stable finding IDs and a
         disposition index linking subsequent implementation evidence
   - [ ] status word (ACTIVE / COMPLETE / PAUSED — open to others)
         identical in the project README and the top-level table row,
         and that row's status cell in the fixed three-slot shape —
         status word, what was found and when, where the cursor sits and
         what is open next — with the integers, engine, throughput and
         model scoring left to the project README, where a reader can
         find them (CONVENTIONS.md "The top-level README's project
         table"). A row is read across; a status cell that has outgrown
         its neighbours gets cut back, not extended
   - [ ] the row inserted where its project name sorts ALPHABETICALLY,
         and its problem cell stating each entry's condition in the
         letters of that entry's `%N` line (rule 5i) -- one clause per
         entry when siblings disagree, no letter of our own
   - [ ] every document the project publishes (README, RESULTS,
         BENCHMARKS, the log's mathematics) written in each entry's own
         `%N` letters, with no notation paragraph declaring a variable of
         the project's own (rule 5i)
   - [ ] evidence/ directory with verifiable JSONs (exact integers +
         factor witnesses) for FIRST OCCURRENCES ONLY -- census is counts
         in the checkpoint and the log, never files; runtime checkpoints
         gitignored
   - [ ] **every evidence record opens with `huntlib.evidence.header`**
         (rule 5i): `sequence`, `forms` in the OEIS name's own letters, the
         integer under the OEIS letter for the term -- read each entry's
         `%N` line, siblings disagree -- and `oeis_terms` {index: integer};
         the same letter in every log line a person reads and in
         RESULTS.md; the selftest builds the writer's header for every
         family and runs `evidence.gate_names` on the project's own
         `evidence/` (CONVENTIONS.md "Naming in an evidence file")
   - [ ] the day-long filter of each family named (rule 3b), the SCORE
         shape frozen there, and every optimization round measured there
         rather than at the opening the project was built at
   - [ ] campaign configuration priced the way 5c says (device s and
         host core-s per unit of line swept, per candidate setting), not just a
         fast kernel
   - [ ] **the ceiling is `huntlib.ceiling.K_CEIL` (1e40) on every sign**
         (rule 5h), not the deterministic bound: `k_ceil` returns it, the
         proof crossing is a `[MILESTONE]`, the certificate route for each
         sign (the value less one or plus one, from its structure) is drilled AT
         the ceiling with a subproof exercised, `huntlib.ceiling.GATES` is
         in the battery, and a populated parity window sits against it
   - [ ] checkpoints fsynced + `.bak` rotated, corrupt-file path drilled,
         and a save that a file lock defeats DEFERS instead of ending the
         run (`drills.lock_drill`; CONVENTIONS.md "Writing a cursor")
   - [ ] EVERY reader of the cursor goes through one
         `checkpoint.CursorPolicy` -- there are three of them (the
         campaign's load, `--status`, the refusal in `main`) and a list of
         old keys given to only two is a green battery and a campaign that
         will not start; it has cost two campaign starts. Pass the policy
         to `drills.standard(cursor=...)` (CONVENTIONS.md "Reading an
         existing cursor")
   - [ ] every entry point wrapped in `huntlib.shutdown.graceful`, the
         boundary save registered with `on_interrupt`, pool initializers
         calling `ignore_in_worker`, and the graceful-shutdown drill in
         the selftest (Ctrl+C: boundary checkpoint, one line, exit 130,
         no traceback even on a second Ctrl+C)
   - [ ] `--stop-on-discovery` reads THIS RUN's finds, checked where the
         discovery is confirmed (or against a run-start baseline), and
         DRILLED ON THE RESUMED CASE at non-zero prior counts -- a fresh
         campaign cannot see the bug (CONVENTIONS.md "Stopping a run")
   - [ ] **NO LAST TERM** (rule 5b): the next term is derived from the
         frontier and the hunt goes on past every term the project was
         built for; no tuple of open terms in the production path; the
         model builds a later term's tables on demand; an engine limit,
         if any, is a ceiling no campaign could reach (where it binds and
         the clock to it written in the README), refused by the engine
         and named in the stop line; drilled by a campaign opened with no
         term list that finds known terms and moves on by itself
         (CONVENTIONS.md "There is no last term")
   - [ ] host pool sized from the measurement, RAMPED not stamped, and
         the drill proves the workers come up one at a time; the load
         budget followed end to end (CONVENTIONS.md "Sizing a hunt so it
         leaves the machine usable"), with priced throttles and no
         machine setting changed on the owner's behalf
   - [ ] **the DEFAULT is the fastest correct configuration at EVERY
         opening the launcher has** (rule 5g): a benchmark shape at each
         family's opening filter and at the live one, the constants
         swept across every filter the campaign promotes through, the
         pool sized at runtime from a measurement at the campaign's own
         filter and re-sized at every promotion, back-pressure with the
         waited fraction in `[STATUS]`, and the no-flags acceptance test
         run for each family before the campaign is offered
   - [ ] **THE SEGMENT LOOP NEVER CALLS THE ODDS MODEL**, and the loop's
         WALL CLOCK per unit of line is measured against its device time
         before the first campaign. A `predictions()` is ~1,080 numerical
         integrals; shift-ladders ran one per segment and spent four
         fifths of a 17-hour campaign on it, at 29% of its own kernel --
         which neither its benchmark nor its 30 green gates could see,
         because a benchmark measures the engine and a gate measures
         correctness and neither one runs a segment. Cache what the loop
         needs on the FRONTIER (`huntlib.rungs.LiveLadder`: the frontier
         is the first argument of `get` by signature, so a stale ladder
         cannot be served, and a rung still retires with its term). Watch
         for the signature -- a per-launch cost that does not scale with
         the work. CONVENTIONS.md "The model is EXPENSIVE",
         OPTIMIZATION.md 2.14
   - [ ] **every host path whose single run can cost more than a few
         windows is priced by its COUNTED rate x cost** at the day-long
         heights (>= 1,000 windows' survivors, the fallback stubbed out;
         `huntlib.hostcost.price_line` in the log) and is under 1% of
         device time; every per-item host step runs inside
         `huntlib.hostcost.HostCost.item(label)` with `hc.status()` in
         `[STATUS]`; `hostcost.drill()` and a slowed-survivor launcher
         drill in the selftest (rule 5k; CONVENTIONS.md "A rare host path
         is priced by its rate")
   - [ ] a 30-second WALL-CLOCK `[STATUS]` heartbeat on its own thread
         (huntlib.hlog.Heartbeat: mark() at segment boundaries, doing()
         around long steps, checkpoint saves from the main loop only)
         carrying the census counts per run length
         (huntlib.hlog.census_str), and `event_kind` drilled in the
         selftest (DISCOVERY / NEAR one-short / CENSUS counted)
   - [ ] self-contained: no references to unpublished work, no personal
         or machine-specific information (scan before committing:
         usernames, local paths, emails, OS details)
   - [ ] full gate battery green and benchmark fingerprint reproduced
         in the published copy before the first push
   - [ ] **exact-count projects** (CONVENTIONS.md "The exact-count
         protocol"): the disjoint-partition proof beside the code; the
         oracle parity on whole families and category vectors; every
         optimized route pinned to an exact fallback; an immutable
         digested manifest regenerated on every open; the resumable
         quantum invariant with planted ledger faults rejected and the
         commit protocol crash-drilled at every point; an independent
         re-sum of the saved per-unit vector; known terms recomputed into
         validation records before a new term may start; a deterministic
         workload model in `model_results.json`; benchmark expectations
         established independently of the engine, reported as tasks per
         second; no ceiling of any kind on the arithmetic
7. ASCII-only log output (legacy console code pages exist); LF line
   endings in the repo; no references to unpublished work and no
   personal or machine-specific information anywhere in the repo.

8. **Do not feed multi-line Python (or any quoted source) to the shell
   through a heredoc.** On the Windows / Git-Bash setup this repo is
   worked on, a `python - <<'EOF'` block containing quotes reliably dies
   with "unexpected EOF while looking for matching `'`" -- it has happened
   in every session that tried it. Write the script to a file in the
   scratchpad with the Write tool and run `python that_file.py`. A
   one-line `python -c` with simple quoting is fine.

9. **A project directory holds ONLY what the hunt needs.** The five
   files, the four main documents, `model_results.json`, `evidence/`
   (with `evidence/validation/` for a counting project's known-term
   records), and the Markdown-only `codex-reviews/` directory defined in
   CODEX_REVIEWS.md -- and nothing else; a counting campaign's manifests,
   receipts and checkpoints live under an ignored `.runtime/`. Review reports are an explicit
   part of the skeleton; they do not admit executable prototypes or
   harnesses. Every harness an agent writes -- an A/B sweep, a
   certificate-cost timer, a model query that says which family to run
   tonight, a one-off verification script -- is written to the session
   SCRATCHPAD, never into the project, and is not committed. What
   survives of a harness is its MEASUREMENT, written into the project's
   OPTIMIZATION_LOG.md (or RESULTS.md) with enough of the method that the
   next person can rewrite it in ten minutes; the script itself is a
   thing nobody will run again against a tree that has moved on, and a
   tree with stray scripts in it stops being the answer to "what runs if
   someone starts this from zero" (OPTIMIZATION.md rule 0). Before
   committing, `git status` must show only the skeleton, the documents
   (including Codex review reports and indexes) and evidence; anything
   else gets deleted, not explained.

## Quick commands (run them in the ACTIVE project only -- Rule 2)

```
python launch.py --selftest   # full gate battery -- must end ALL GREEN
python launch.py --status     # where the cursor is; reads, never writes
python score.py               # gates x fingerprinted benchmarks

python launch.py              # THE HUNT -- OWNER ONLY, never an agent (rule 0a)
python launch.py --to 1e16    #   ditto: --to does not make it an agent command
```

Wall-clock, so Rule 0 can be planned against: `score.py` ~2.5 min,
`launch.py --selftest` ~3 min. Both are per project, and both are minutes
of the owner's GPU: run them where the work is, not everywhere. Anything you write yourself gets budgeted
the same way — measure one short run first, then size the sweep to fit
under 5 minutes.
