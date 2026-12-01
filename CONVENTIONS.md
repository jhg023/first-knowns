# CONVENTIONS — the project template every hunt follows

Every project in this repository is built to the same skeleton. The point
is not uniformity for its own sake: it is that **every claim rests on
machinery that has been made hard to fool**, and that a reader who has
understood one project can audit all of them.

## The five files

| file | role |
|------|------|
| `*_reference.py` | **The oracle.** A slow, obviously-correct implementation of the original definition using only trusted primitives — sympy for primality; plain Python integers and sets for an exact combinatorial count. Holds the frozen table of known values from the literature. Never optimized, never clever, never calling the engine's helpers. Gates G1/G2 live here: the oracle must reproduce every frozen known it can reach from scratch (and say which it cannot). |
| `*_search.py` | **The CPU engine.** An independent fast implementation. In a GPU project (numpy) it is gated against the oracle on windows where both can run (survivor sets must match exactly) and required to re-derive known values end-to-end, and it appears in production only as the fallback. In a **CPU-only project it IS the production engine**: gated against the oracle on every case the oracle can enumerate (whole families, not just totals), category by category against alternative exact decompositions, and required to re-derive known values end-to-end. |
| `*_gpu.py` | **The GPU engine.** CuPy RawKernel(s) implementing the same mathematics a third time. Never trusted alone: a parity gate pins its output stream bit-for-bit against the CPU engine on *populated* windows at multiple heights (an empty-vs-empty comparison is vacuous and does not count), including the numeric-ceiling zone. The GPU proposes; the host verifies. **In a CPU-only project this file is an explicitly unsupported stub**: import-safe without CUDA, `available()` false, every entry point raising rather than quietly running the CPU engine under a GPU label; a gate proves that, and no GPU parity is invented for it. |
| `launch.py` | **The campaign.** Checkpointed (atomic writes, config-keyed cursors, resume redoes at most one work unit), canary-alarmed (a search stream must rediscover designated known values in-flight; a counting campaign must reach designated nodes and close them with the count other machinery established — or halt), with a discovery protocol or an exact-count protocol (below), timestamped dopamine logging, graceful Ctrl+C — and **indefinite by default**: a search runs until the last rung (the enforced ceiling); a count runs term after term until told to stop; neither stops on its own before that (below). |
| `score.py` | **The un-gameable benchmark.** Prints `SCORE` (an end-to-end rate on a frozen workload, in the project's own unit: Mitems/s of line for a sieve, completed frozen tasks/s for an exact count — never "sets represented per second") only if every gate is green AND the run reproduces a frozen work fingerprint — exact result count + checksum, or the exact ordered result vector — whose expectations were established independently of the engine being scored. An engine that skips work or breaks correctness scores 0. Optimize under the score, never around it. |

**Backends (owner directive 2026-10-21).** A project is CPU-only, GPU-
accelerated, or hybrid, and says which in its README. The five roles are
the same in every case; what changes is which file holds the production
engine (`*_gpu.py` for a GPU project, `*_search.py` for a CPU-only one)
and which pair of implementations the parity discipline pins. The
requirements are per backend, never universal: CUDA, CuPy, NVIDIA
hardware, NumPy and SymPy are what a prime hunt needs, and a project that
needs none of them must not import them to look like one.

**Who starts a campaign (repo-wide).** `launch.py`, run as a hunt, is the
**owner's command and nobody else's** — see CLAUDE.md rule 0a. Automation
runs `--selftest`, `--status` and `score.py`, and gets every measurement it
needs by importing the engine modules and calling them on a chosen window;
it does not start the campaign, and bounding the campaign with `--to` does
not change that. A launcher should read as what it is: the thing a person
starts, deliberately, when they have decided to spend days of their machine
on a claim that will carry their name.

Plus documentation: `README.md` (problem, mathematics, model, usage),
`RESULTS.md` (verified finds + evidence pointers), `BENCHMARKS.md`
(score ledger), `OPTIMIZATION_LOG.md` (every attempt → measurement →
kept/rejected, including the failures).

**Independent mathematical review (owner directive 2026-10-20).**
Each new project also includes `codex-reviews/README.md`; existing
projects gain the directory as they are reviewed. Codex writes dated,
always-static mathematical and algorithmic analyses there for Claude to
implement later. **Codex does not use the GPU or execute project code
for these reviews.** The required analysis, report template, disposition
ledger, and reusable invocation are in
[CODEX_REVIEWS.md](CODEX_REVIEWS.md). Reports are explicitly attributed to
Codex and do not constitute implementation, measurements, or discovery
evidence. Documentation-only reviews do not run correctness gates.

**And nothing else (repo-wide, binding; CLAUDE.md rule 9).** A project
directory is the five files, the four main documents, `model_results.json`,
`evidence/` (with `evidence/validation/` for a counting project's
known-term records), and the Markdown-only `codex-reviews/` directory. A
counting campaign's operational artifacts — manifests, receipt batches,
checkpoints — live under an ignored `.runtime/` directory, which is
operational state, not a public surface.
Harnesses — A/B sweeps, timing scripts, model queries,
one-off verifiers — live in the session scratchpad and are never
committed; their *measurements* go into `OPTIMIZATION_LOG.md` with
enough of the method to rewrite them. A script nobody will run again
against a tree that has moved on is clutter that makes the tree stop
being the answer to "what runs from zero".

**Making it fast is a separate discipline with its own document.** See
[OPTIMIZATION.md](OPTIMIZATION.md) for the process (measure the phase
split before touching code; interleaved paired A/B or the numbers are
noise; separate engine changes from benchmark-shape changes; price what
you decline) and for the catalogue of optimizations that have paid here,
with measured numbers and the rejected attempts. Two of its design rules
belong at the *start* of a project rather than the end: carry candidates
as `(k, off)` pairs so one engine spans the whole range instead of
growing a second engine at the machine-word boundary, and choose the
wheel that fits at every parameter the gate battery runs, not just the
production one.

## The gate discipline

- All gates green **before and after every change**. No exceptions for
  "obvious" changes; the log of caught regressions says otherwise.
- **In the ACTIVE project only.** The battery is run where the work is:
  the project whose status in the top-level table is `ACTIVE`. A change to
  `huntlib/` or to a repo-wide convention still edits every project's
  files, but a `PAUSED` or `COMPLETE` project's gates are *not* run for
  it — nobody is advancing that project, and every battery is minutes of a
  GPU that belongs to the owner and may well be busy with the active
  hunt. Say in the
  commit message which projects were edited without being gated.
- **Resuming a paused project runs its full battery first**
  (`python launch.py --selftest`, then `python score.py`), before any new
  work. That is where every shared change made while it slept gets proved
  on it, and it is the first item of picking the project back up.
- **Two independent implementations of the hot path**, never one calling
  the other, pinned by parity gates on populated windows — the CPU and
  GPU engines of a prime hunt; the original-definition oracle and the
  optimized counter of an exact count, pinned on every family the oracle
  can enumerate and, where the oracle cannot reach, by alternative exact
  decompositions of the same quantity (a different tail depth, the
  root-subset fallback against the aggregated kernel, literal recursion
  against the formula).
- **Canaries**: production streams must organically rediscover known
  values placed in their path (and the launcher preludes with dedicated
  rediscovery mini-hunts); a counting campaign forces its workers to
  reach specified production nodes whose exact counts were established
  by different machinery and compares. A stream that cannot find what is
  known is not allowed to report what is unknown.
- **Planted drills**: the comparator is itself tested with deliberately
  corrupted data (it must catch the plant), and the discovery protocol
  is tested with a fake claim (it must reject) and with a genuine known
  (it must accept) — both directions, every selftest. A counting
  project's ledger validator is likewise fed planted faults (a node
  closed twice, a corrupted count, a dropped node, a wrong child list, a
  stale lease) and must reject every one.
- **Resume drill**: a split run must equal the unsplit run — the
  survivor stream of a sieve; the per-task count vector of an exact
  count, which must also be identical across worker counts, quantum
  sizes and tail depths.

## The discovery protocol

A candidate find must survive **three independent confirmations**:

1. the engine-side primality chain (huntlib's deterministic Miller-Rabin,
   with its validity bound stated and checked against the value sizes);
2. an independent implementation (sympy's BPSW);
3. a from-scratch re-derivation by different machinery (typically an
   alternate-alignment re-sieve with a different wheel).

plus a **factor witness** for the composite that bounds the claim, so the
evidence JSON is checkable by anyone with a calculator. Verified first
occurrences are recorded in `evidence/` (and nothing else is — see the
census rule below); any disagreement between the three legs is an engine
bug by definition and halts the campaign (exit 2). Discoveries are never
announced from inside the pipeline — a human reviews the evidence first.

**A discovery is a FIRST OCCURRENCE, and it is logged once (repo-wide).**
Every hunt has a *frontier*: the largest run length (or term index)
settled so far, seeded from the literature and from the launcher's table
of terms found in earlier campaigns, and **promoted at runtime** the
moment a longer run is verified — the launcher stores the promotion in
the checkpoint (and saves the checkpoint at the end of that segment, so
the promotion never lives only in memory) and needs no hand edit. Only the
first value beyond the frontier is a `[DISCOVERY]`; it is a(r') for every
unsettled r' up to its run (a run of 12 settles a(11) and a(12) at once,
each logged once). Only discoveries are evidenced.

**The census is counted, not narrated (repo-wide).** Every other value
with a run at or above the project's census floor is a *census* event,
and there are exactly two kinds:

- **One value short of an open term** — a run r with a(r+1) still open
  (in a monotone hunt, r equal to the frontier; in a per-length hunt like
  euler-prime-runs, any r whose successor is unsettled). It gets one
  `[NEAR]` line with its census ordinal (`run 10 at k = K (run-10 #7 of
  the campaign; a(10) settled at K0; verified 3-way) -- ONE value short of
  a(11)!`), is verified by the cheap legs of the protocol as a running
  engine health check, and is **not evidenced**.
- **Everything below that** — a run r with a(r+1) already settled (run-7,
  run-8, and run-9 once a(10) has landed, run-10 once a(11) has landed,
  and so on) — is noise as an individual: it is **counted** in the
  checkpoint's per-length table and appears **only** in the census counts
  of the `[STATUS]` heartbeat and `[MILESTONE]` lines. No log line of its
  own, no evidence file, no near-miss record. The moment a term lands, the
  classification follows: run-9 values stop being logged the instant a(10)
  is verified.

The **evidence directory holds first occurrences only** — one JSON per
verified discovery plus the ledger. Census values are counts, and the
counts live in the checkpoint and the log. (Per-value census files and
near-miss `.jsonl` records written before this convention were retired
from the tree on 2026-08-18; they remain in the git history before commit
`3d01f95` for anyone who wants them.) Where this rule lives in code is one
function per project (`event_kind`), and each selftest drills it: beyond
the frontier → DISCOVERY, one short → NEAR, below → CENSUS, under the
floor → nothing.

### The exact-count protocol (binding for counting projects)

A counting project computes a term exactly or not at all; there is no
early find, no near miss and no census. What replaces the three
confirmations above is **three separate obligations, each recorded on
its own evidence**, because none of them implies another:

1. **Algorithm correctness.** The optimized counter equals the
   original-definition oracle on every family the oracle can enumerate
   (whole families, not only their sizes, and their category vectors);
   every optimized route equals its exact fallback category by category;
   known terms are *recomputed* by the production machinery, never read
   from the frozen table — a published term recomputed end to end is a
   **validation record** (`evidence/validation/`), and a new-term campaign
   may not start without the configured ones.
2. **Partition coverage.** The manifest of work units is immutable,
   digested and regenerated byte-for-byte on every open; a term is final
   only when every unit has exactly one accounted result and no
   unresolved frontier remains. The disjointness proof of the partition
   lives beside the code.
3. **Exact aggregation.** The per-unit result vector is re-summed
   independently from what was saved; the receipt chain of accepted work
   verifies from genesis; the required canaries were seen and matched.

**A checksum proves neither coverage nor the algorithm; a second run in
a different worker order tests the scheduler, not the mathematics.** A
count is labelled "independently reproduced" only when a genuinely
separate full computation is recorded; otherwise its record says
precisely which tests and replays support it. A partial count is
reported as PARTIAL wherever it appears and is never promoted: a
resource-limited run checkpoints an incomplete target and stops. A
discovery is the first complete count of an open term, evidenced once,
never announced, never submitted.

### Naming in an evidence file (binding for every project)

**An evidence file is read by the person who types the term into the
OEIS, not by the engine — so it speaks the OEIS entry's language, and
says outright which integer to submit.** Every record opens with the same
four fields, built by `huntlib.evidence.header` and nothing else:

```json
{
 "sequence": "A177013",
 "forms": "k!*m - 1, k = 1..n",
 "m": 1639203889936938872760,
 "oeis_terms": {"18": 1639203889936938872760},
```

1. **`sequence`** — the A-number the integer belongs to.
2. **`forms`** — the condition, written in the letters the OEIS **name**
   uses. Read the `%N` line before writing it; do not reuse a sibling's.
3. **the published integer, under the letter the OEIS name gives the
   term** — `m` for A177013, `k` for A088250, `p` for A164926, `N` for
   A078502 — and that letter must stand alone in `forms`. **Never the
   engine's sweep variable under the engine's name.**
4. **`oeis_terms`** — `{index: integer}` for every index the find
   settles: `{"13": v, "14": v, "15": v}` when one integer is three terms.
   This is the literal answer to "what do I submit, and where", so nobody
   has to infer it from a filename, a `run`, or the code. Every integer in
   it equals field 3; `settles` lists the same indices. What a find settles
   in a *derived* entry goes in `also_settles` as `{sequence, n, value}`
   with the derived entry's own integer (A226935 is A177014 **plus one**).

An entry whose name gives the term no letter at all — a counting
sequence ("the number of subsets ... of cardinality n") — carries the
integer under `a(n)`, which is the one name the entry does give it, with
`oeis_terms` saying which n; the index letter of the name (`n`) is the
only other letter such a record may use.

An engine whose sweep variable is *not* the published term (lcm-ladders
sweeps x and publishes A078502's N = lcm(1..n)·x, and A074200's m the same
way) carries it as a second field under
the letter it has in `forms` — `"(N - k)/k = (L/k)*x - 1"` names both.
Keys inside `least_claim` that carry a letter carry the OEIS one
(`swept_to_m`). `stopper.i` is the index of the first form that fails,
whatever letter the entry uses for its index. The same letter goes in
every line a person reads — `[DISCOVERY]`, `[NEAR]`, `[STATUS]`, `[STAGE]`,
`--status` — and in RESULTS.md. What the engines, the checkpoint and the
gate messages call their variables is their own business.

**The same holds for every sentence a person reads about a sequence**, not
only for evidence and logs: the top-level README's project table, a
project's README (headline, problem, the engine's mathematics, the model,
the trust notes), RESULTS.md, the rates in BENCHMARKS.md (k/s, m/s — never
x/s), the passages of OPTIMIZATION_LOG.md that state the mathematics, and
commit messages. Each condition, term, exponent and index is written in the
letters of that entry's `%N` line; a letter the `%N` line does not contain
(x, j, y, b, V, …) is not introduced for convenience, and **a project does
not keep a uniform notation of its own across siblings whose entries
disagree** — each entry is described in its own letters, and a statement
about several at once is made in words ("the term", "the exponent",
"ten times A305740(n)"). decimal-ladders' README once declared "this README
calls the swept integer x and the exponent j" for A305740 ("smallest k such
that 10^m*k + 1 is prime for all m in 1..n") and A153431 ("smallest number
m such that all n+1 numbers m*10^k+1 k=0,1,...,n are prime"), and the x and
j reached the top-level table; auditing the table against the `%N` lines
then found invented or borrowed letters in five more rows (2026-09-29).
The engine's names — its sweep variable, `x0`, a wheel mode — stay in the
code and in log passages that describe the code.

**Siblings do not share letters, and the clash is not cosmetic.** A088250
and A088651 read "smallest k such that r·k ± 1 is prime for r = 1..n";
A173750, A125838, A125839, A164325 and A164326 — the same ladders — read
"smallest m such that k·m ± 1 is prime" for k = 2..n (A173750, A125838)
or k = 3..n (A125839), and "(2k − 1)·m ± 1" for 0 < k < n + 1 (A164325,
A164326). linear-ladders
wrote all seven as `k` with `forms` in r and k, so for five families the
file's `k` was the entry's m and the entry's `k` was the file's r.
factorial-ladders wrote its sixteen finds under `x` beside a `forms` that
said `k!*m - 1`, while `--status` printed the same integer as `k`; and
lcm-ladders carried A074200's term as `N` beside a `forms` that said m.
The three oldest projects had no `sequence` or `forms` at all. The owner
found it, at the moment of submitting, by having to ask which field was
the number. All 156 records in the tree were migrated on 2026-09-18
(names only — a migration check required every value to be unchanged),
and every integer the OEIS already lists was confirmed to sit at exactly
the index its `oeis_terms` gives.

Enforcement: `huntlib.evidence.check_names(ev, letter)` is the rule as
code, `gate_evidence` drills it in both directions (the shapes that
shipped wrong are refused), and `huntlib.evidence.gate_names(dirname,
letter)` reads back every file and ledger row in a project's `evidence/`.
A new project's selftest builds its writer's header for every family and
runs `gate_names` on its own directory (factorial-ladders'
`_evidence_names_drill` is the model). Paused projects had their writers
and files brought over without their batteries being run (the rule
above); adding the drill there is an item of resuming them.

**The 30-second heartbeat is mandatory, and it runs on the wall clock
(repo-wide).** Every launcher logs a `[STATUS]` line every 30 s of wall
clock by default (`--heartbeat`), and that line carries the census counts
per run length from the floor to the frontier in the shared format
produced by `huntlib.hlog.census_str` (`census 7:280 8:71 9:28 10:8`) —
the one place a human reads how many run-7s, run-8s, run-9s the campaign
has met. `--status` prints the same counts from the checkpoint. A
counting campaign's line carries instead the work units closed of the
manifest's total, the unresolved frontier, the committed sum **labelled
PARTIAL**, the pending (staged, not yet durable) work, the committed
core-hours and the checkpoint age — and never a completion percentage
made by dividing the partial sum by a guessed term. What it MAY carry,
beside the unscaled PARTIAL sum, is a share of the WORK from a measured
workload model, named on the line (the per-task vector of the
nearest completed term, each task's share of that count as its share of
this term's time, checked at a(12) against a(11) to within a tenth), and
its rate is in the counted unit per second — never in tasks, which are
not equal: a counting campaign's tasks-per-hour halves along the manifest
while nothing slows.

The heartbeat is emitted by **`huntlib.hlog.Heartbeat` on its own timer
thread — never from inside the segment loop.** A launcher that only
checks the clock between segments goes silent for as long as one
segment, one classification pass, or one verification takes (a 105 s
run-breaker factorization inside a live segment once produced an 86 s
gap between status lines), and silence is indistinguishable from a hang.
The main loop tells the heartbeat where it is (`hb.mark(pos)` at every
segment boundary) and what it is doing (`hb.doing("verifying run-10
k=…")`); the line reports the end-to-end rate over the last ≥ 30 s of
wall clock — stall time included, so a slow segment lowers the number
rather than hiding — and, when no segment has closed since the previous
line, appends `-- no segment closed since the last status: <what> for
<n>s`, so a stall reads as a stall. The checkpoint is never saved from
the heartbeat thread (a mid-segment save would persist counts the redone
segment re-counts); it is saved from the main loop at segment boundaries,
every heartbeat interval and at once when a segment wrote evidence.
Nothing in a verification path may run unbounded: the factor witness is
trial division, a bounded rho, then sympy's ECM; a `[NEAR]` value, which
records nothing, skips the witness and the certificates entirely.

**Campaigns run indefinitely; rungs mark progress (repo-wide).** A
launcher started with no arguments runs until it reaches the end of the
*last rung* and never stops on its own before that. There is no default
depth cap: the only natural end is the engine's enforced ceiling (the
numeric-hygiene constant), which is the last rung. Every launcher carries
a ladder of **rungs** — depths with names, taken from the odds model's
predictions stated before the run (Q1 / median / Q3 / P90 of every open
term) with the ceiling appended — logs a `[RUNG]` line as each is passed
("passed rung 5/17: a(11) median (7.18e16) — next: a(11) Q3 at 1.88e17"),
persists the passed rungs in the checkpoint, and shows the next rung with
its ETA in every `[STATUS]`. Rungs are for reading progress off the log,
not for stopping.

**There is no last term (repo-wide; owner directive 2026-11-30).** The
"indefinitely" above is about TERMS as much as depth: a campaign never stops
because a list of target terms ran out. Every project here is built and
priced at a few open terms, and that is exactly where the trap is: the
terms the design survey priced end up in a tuple, the launcher iterates the
tuple, and the day the last of them lands the campaign declares itself
finished with the entry still open. balanced-squares did this:
`OPEN["A052093"] = (8, ..., 13)`, the owner's campaign found a(13) after
20.7 hours and logged `stopped: every open term of this run is found; no
open line left`, with a(14) open and the engine able to hunt it. What is
required instead:

- **Derive the term from the frontier.** The term hunted is the first n
  not yet found, from the entry's first open n upward without end
  (`for n in itertools.count(first)` or an equivalent generator). A tuple
  of terms appears only in drills, to bound a run over known territory.
- **The model follows.** A model file is written ahead to some horizon
  for speed and for the README's predictions; a line past it gets the
  same table and the same `P(none before)` built on demand by the same
  functions, once per line (never inside the segment loop's hot path).
  The horizon is a cache, not a stop.
- **A finite entry ends where the mathematics says**, with the reason in
  the code and the README (A052099: n distinct digits, so n <= 10).
- **An engine limit is a ceiling only if no one would run to it.** A real
  limit (a 128-entry histogram, a 64-bit word, a fixed limb count) is
  allowed as the enforced ceiling -- the last rung -- when it is far
  enough out that no campaign would be run to it: decades or more at the
  measured rate. Write in the README the term at which it first binds and
  the clock to get there; have the engine refuse work past it rather than
  overrun; make the stop line name it; drill the stop (an engine wrapper
  that reports a low ceiling is enough). A limit a term or two past the
  frontier is not a ceiling: lift it.
- **Drill the open end.** Open a campaign over known territory with no
  term list; it must find the known terms it meets, log that it moves on
  to the next n each time, and stop only because `--to` (or a capped
  ceiling in the ceiling drill) told it to.

A counting campaign has no rungs and no odds: its
ladder is the sequence of terms, it closes one term's partition and
continues to the next unless `--target`, `--through-n` or
`--stop-on-discovery` says otherwise, and an ETA appears only when a
workload model supports it, with its uncertainty.

**A rung retires with its term.** A rung is a prediction of where a term
should appear, so the moment that term is *found* its unreached quartiles
stop being progress markers and leave the ladder, which renumbers around
what is left; the find logs a `[RUNG]` line saying which rungs retired and
what the ladder now aims at. The live odds in `[STATUS]` follow the same
rule — they are always `P(a(next open term) by now)`, never the odds for
something already in the evidence directory. They print as a percentage
with two decimals (`P(a(14) by now) 0.03%`), always through
`huntlib.hlog.fmt_odds`, in every project, and so does any other live
model probability a log line or `--status` shows (owner directive
2026-12-01). A rung's or crossing's own name (`the model's 25% point`) is
a label and stays whole. A drill reads the odds back with
`hlog.odds_in`, never by matching one rendering of them. Getting this wrong is quiet
and lasts for hours: dickson-ladders found a(12) at k = 5.51e19 and then
kept telling the operator `next a(12) P90 at 9.51e+19` while it hunted
a(13), pointing at a depth that had stopped meaning anything the moment
the find landed. Derive the ladder from the LIVE frontier on every use
rather than storing it, and the retirement cannot be forgotten. The two deliberate stops are `--to` (a depth cap the
operator chose) and `--stop-on-discovery`; both are opt-in and neither is
a default. When a find changes what the campaign should be sieving for
(here: the filter follows the frontier, and a wider wheel re-denominates
the cursor by floor so coverage overlaps and never gaps), the launcher
makes that move itself and logs it as a `[STAGE]` line, so an unattended
run keeps hunting the next open term instead of crawling at a stale
setting.

**Sizing a hunt so it leaves the machine usable (repo-wide).** A campaign
runs for days on somebody's desktop, at once the fastest and the least
interruptible thing on it, and it is not the only program that machine has
to run. The load a hunt places is therefore a **design input**, not a
number that falls out of tuning — a launcher is built to a load budget the
same way it is built to a correctness protocol. The procedure, in order:

1. **Measure both sides per unit of the thing the hunt is paid in.**
   Device seconds and host core-seconds per unit of line swept (in the
   term's own letter: k-line for A089761, p-line for A164926),
   at the configuration the campaign will actually run — not at the
   benchmark's. Everything below needs those two numbers and nothing else
   substitutes for them. A CPU-only project has one side: core-seconds
   per work unit, and the parallel efficiency of the pool measured by a
   worker-count sweep of the end-to-end pipeline (commit and durability
   costs included), from which the default pool is chosen.

   **And measure WALL CLOCK per unit alongside them, in the segment
   loop.** Device + host is what the pipeline costs; wall clock is what
   the campaign pays. When they disagree, the difference is a third thing
   that belongs to neither, and nothing else in this repo will show it to
   you: a benchmark measures the engine, a gate measures correctness, and
   neither ever runs a segment. shift-ladders' two campaigns spent 32 ms
   per launch — 71% and 56% of their wall clock — inside a `check_rungs`
   that neither its benchmark nor its battery could see (OPTIMIZATION.md
   2.14). **A per-launch cost that does not scale with the work is the
   signature**: two configurations differing by four orders of magnitude
   in line swept agreed to 1% on that 32 ms, which is not something real
   work does.
2. **Size the host pool from the requirement, with margin — never from
   the core count.** Classification cost per survivor times survivors per
   segment, against the device time for that segment, is how many cores
   must keep up; two or three times that is a sane default, and the duty
   cycle it implies is worth stating in the code next to the constant.
   `cpu_count - k` is not sizing, it is an appetite: it scales with the
   machine rather than with the work, so it is largest exactly where it
   is least needed.
3. **When two settings tie on throughput, take the one that asks for less
   machine.** Knobs that trade device time against host time are often
   remarkably flat end-to-end while differing several-fold in cores
   demanded — in dickson-ladders four sieve depths landed within 3% of
   each other while needing 8, 3, 2 and 1 worker. A knob that flat is not
   a throughput knob at all; spend it on the machine.
4. **Ramp the pool, do not stamp it.** `ProcessPoolExecutor` spawns on
   submit only when no worker is idle, so handing it a segment's worth of
   chunks starts every worker in the same instant — N fresh interpreters
   importing numpy and sympy at once, while the device is flat out on the
   next segment. That is the largest and fastest load step a campaign
   makes, and it buys nothing: the pool has a whole segment of slack.
   Start them one at a time, warm, at below-normal priority, before the
   first segment, and drill in the selftest that they really do come up
   one at a time.
5. **Balance the two sides so the pipeline does not square-wave.** A
   host-bound pipeline leaves the device alternating near-idle and full
   every few seconds — thousands of full-amplitude load transitions an
   hour. A steady load is easier on everything (supply, thermals, the rest
   of the desktop) than an oscillating one of the same mean, and balancing
   is usually free because it makes the hunt faster too.
6. **Ship throttles that cost a few percent, and price them.** A
   `--workers`, a per-segment device idle (`--gpu-yield-ms`), and a
   one-flag `--gentle` preset let the owner trade a little rate for a
   quieter machine without editing anything. Say in the help text what
   each costs.
7. **Never change a machine setting on the owner's behalf.** Clock caps,
   power limits and priorities outside the hunt's own processes are the
   human's call. A program may report the machine's state and name the
   lever; it may not pull it.
8. **Assume the process can stop at any instant** — see the checkpoint
   rule below, and "Stopping a run". A hunt that is cheap to kill is a
   hunt nobody has to think twice about killing.

Two failure modes this exists to prevent, both of which cost this
repository real time: a default sized to the machine rather than to the
work, and a tuning pass that optimizes throughput while quietly raising
the load. The general form belongs in [OPTIMIZATION.md](OPTIMIZATION.md)'s
ledger too: **a tuning sweep that measures only throughput cannot see a
constraint that is not throughput.** A default that leaves the machine
usable, plus a documented knob and a measured statement of what the knob
is worth, beats a default tuned to the last drop of rate.

**The default is the fastest correct configuration at every opening
(repo-wide, binding; CLAUDE.md 5g).** The two rules above say how to
measure and how to keep the machine usable; this one says *where* the
measurement has to be taken, because a launcher is not one program but
several. It has an opening per family, a fresh start and a resume, the
filter it opens at and every filter it promotes itself to on a find, and
each of those is a configuration with its own device rate, survivor
density and host need. The owner runs `python launch.py` with no flags and
must get the fastest correct campaign the engine can run at that opening;
**a flag that makes it faster is a bug in the default.** In order:

1. **Enumerate the openings.** Every (family, filter) the campaign can
   start at or promote itself into, up to the ceiling. Write the list
   in the launcher's docstring; it is the test plan for everything
   below.
2. **Price each one, paired.** A frozen benchmark shape at each family's
   opening filter and at the live filter, with the SCORE headline at the
   filter that runs for days (CLAUDE.md 3b: that is the filter every
   optimization round is measured at; the openings are checked here, not
   optimized); and for every filter in
   between, a paired, interleaved measurement of the campaign's own
   constants against the alternatives (OPTIMIZATION.md rules). A
   constant swept at one filter is re-swept one filter later, because
   the campaign promotes itself there on the next find, and the cliff
   that costs 5x is always at n + 1. Store the per-filter table and
   write the numbers in the log.
3. **Size at runtime what depends on the work.** The pool is sized from
   a measurement at the campaign's own configuration -- sweep the next
   launches, count their survivors, time the classification of a sample,
   take ceil(core-seconds per second x margin), ramp -- at start and
   again at every promotion, where the need falls and a pool that ties
   on throughput should ask for less machine. A constant priced at
   another filter is not a default; it is the fallback for a drill
   without a device.
4. **Bind on the right side, visibly.** Bound how far the device may run
   ahead of the host (back-pressure). A pool that cannot keep up then
   throttles the device where the heartbeat can see it: print the
   fraction of wall clock spent waiting in every `[STATUS]`, and make the
   rate printed the pipeline's rate. An unbounded backlog is not faster;
   it is the same host rate with a memory leak and a lying heartbeat.
5. **The heartbeat reads off the coverage cursor.** `next` and
   `P(a(n) ...)` come from the claim, never from progress through a
   period; at an opening filter every rung can sit inside the first
   period, and a line that reads them off progress reports the ceiling
   as the next rung and the open term as found.
6. **Run the acceptance test before the campaign is offered.** Start each
   family fresh, no flags, and confirm from the first `[STATUS]` lines
   that the pool is not binding, the rate is the benchmark's for that
   filter, and `next` names the right rung. Then Ctrl+C and confirm the
   resume does the same.

The case that wrote this rule: prime-ladders' launcher opened its second
family with a pool priced at the first family's opening filter (2x
short, the device running 300,000 survivors a second ahead of it into
memory, the heartbeat reporting the host's rate as the hunt's), constants
swept at the live filter of the first family (1.2-1.3x slow at the
second family's opening, 0.2x at the filter after the first family's next
find), and a status line reading its rungs off progress. Every gate was
green. The owner found all of it from two `[STATUS]` lines.

**Checkpoints must survive the machine, not just the process
(repo-wide).** `huntlib.checkpoint.save` is the only way a campaign
persists its cursor, and temp-file-plus-`os.replace` is not by itself
enough: the rename is atomic for the directory ENTRY, while the DATA may
still be in the page cache. A process or machine that stops in that
window leaves a file of exactly the right SIZE full of NUL — which is how
this repo once lost a live campaign cursor, 785 bytes of zeroes. So: **flush
and `fsync` before the replace**, and **rotate the previous file to
`.bak`**, so at every instant at least one complete checkpoint is on disk.
And a checkpoint that is present but unreadable is never treated as
absent: `load` falls back to the `.bak`, and failing that raises
`CheckpointCorrupt`. For a live frontier "no checkpoint" and "corrupt
checkpoint" demand opposite responses — start, and stop — and conflating
them silently restarts a sweep that has already covered ground. Drill all
of it in the selftest against a real right-sized-NUL file.

A counting campaign adds the **resumable-partition guarantee** on top:
every work unit's durable state is (subtotal, unresolved frontier,
sequence number, digest) with the invariant that the subtotal plus the
exact counts of the frontier nodes equals the unit's whole count; a
worker returns only complete transitions (a node closed by a complete
exact evaluation, or expanded into all its children) and the whole
frontier; the parent validates each returned quantum against its lease
and replays the ledger on its own copy, writes an immutable receipt batch
(fsynced, content-named, chained to the previous head), then the
checkpoint that references it, and only then releases the lease. A
receipt not referenced by a valid checkpoint is an orphan and never
counts; a checkpoint recovered from its `.bak` makes the receipts past
its head orphans too. Drill the commit protocol interrupted at every
point (before the receipt, after it, before the checkpoint replacement,
after it) and require the identical per-unit vector on resume.

**The stop-on-discovery convention (repo-wide).** Every launcher
accepts `--stop-on-discovery`: once the discovery protocol confirms a
*frontier-extending* find — a first occurrence, in the sense above — the
campaign checkpoints, writes the evidence, logs a `[STAGE]` line, and
exits cleanly so a human can react before more GPU time is spent. It is
opt-in; without it the campaign records the find and keeps running.
Rediscoveries of known values (canaries) and census repeats never
trigger the stop.

## Stopping a run

A campaign runs indefinitely by default and stops on its own only at the
end of the last rung (CLAUDE.md rule 5b) -- never because a list of terms
ran out ("There is no last term" above). There are exactly three ways to
end one early, and all three are opt-in: Ctrl+C, `--to`, and
`--stop-on-discovery`. The first is below; the third has a subtlety that
cost a run, so it is specified here rather than left to each project.

### Writing a cursor: a save may not end a run (binding for every project)

**A checkpoint save that cannot land right now is not an error to die of.**
The cursor is rewritten every segment, so the next attempt is seconds away
and the cost of skipping one is exactly the cost the resume path already
absorbs — one segment. A launcher that lets a failed save reach the top of
the stack has converted a one-segment cost into the whole campaign, which
is what CLAUDE.md rule 5d forbids.

The concrete way this happens on Windows, twice in two days to a live
20-hour run:

```
PermissionError: [WinError 5] Access is denied:
  'campaign_checkpoint_b4.json.tmp' -> 'campaign_checkpoint_b4.json'
```

`os.replace` is `MoveFileExW(MOVEFILE_REPLACE_EXISTING)`, and it needs
DELETE access on **both** the file it renames and the file it overwrites.
Every ordinary reader takes a handle that withholds exactly that — a
real-time scanner, a search indexer, an editor, Python's own `open()`. So
any process merely *looking* at the checkpoint makes the save fail, for as
long as it looks. Nothing is corrupt when this happens; the cursor on disk
is intact and one segment old. POSIX `rename(2)` has no equivalent
failure, which is why code that looks obviously correct is not.

`huntlib.checkpoint` handles all of it, so a launcher gets this by calling
`save` and needs no code of its own:

- **`_replace` retries** to a bounded deadline (5 s, 4 ms backoff doubling
  to 250 ms). A scanner's handle lasts milliseconds, so the overwhelming
  majority of locks become invisible.
- **`save` DEFERS** rather than raising when the deadline is exhausted:
  it returns `False`, the campaign keeps sweeping, and the cursor on disk
  stays valid while going stale. **It returns a bool, so an exit line must
  say what LANDED, not what was attempted.**
- **`save_json` still RAISES**, because it also writes evidence, and a
  discovery artefact that is quietly skipped is the exact failure the
  evidence discipline exists to prevent. Only the cursor may be deferred.
- **The `.bak` rotation is best-effort but never silent.** It is the
  leading indicator — of the two renames it is the first to meet the lock
  — and swallowing it wordlessly is why two campaign deaths looked like
  they came out of nowhere.
- **Past `SAVE_GRACE_S` (10 min) it escalates** with `SaveBlocked`. That
  long is not a scanner; it is a full disk, a changed ACL, a file left
  open in an editor, or a second launcher on the same checkpoint, and the
  stale cursor now costs more to redo than the run costs to stop.

`drills.lock_drill` (in `drills.standard`) proves it with a **real** held
handle rather than a synthetic errno, and fails against the old behaviour
in both directions: strip the retry and the ridden-out lock is no longer
invisible; strip the deferral and it reproduces the production traceback
verbatim.

Cadence is the other half. A save is a write, an fsync and two renames, so
a segment short enough to save twice a second offers a scanner ~150,000
chances per campaign to land in the window. Size the checkpoint segment so
resume cost and lock exposure are both small — seconds of re-sweep, not
milliseconds.

### Reading an existing cursor (binding for every project)

**A checkpoint has THREE readers, and every one of them must agree about
which stored keys this configuration may start from.** They are the
campaign's `load`, `--status`, and the refusal in `main()`. The last one
checks the key INDEPENDENTLY of the first, on purpose — `load` ignoring a
foreign checkpoint is right for a stale file and catastrophic for a live
frontier, so a cursor this configuration cannot read has to halt the run
rather than fall through to a fresh sweep at the floor.

That independence is also the trap, and it has now cost this repo two
campaign starts, both at the owner's hand:

> A launcher grows a second class of readable key. The author teaches
> `load` about it — that is where reading obviously happens — and misses
> `refuse_mismatch`. **Every gate stays green**, because no gate battery
> ever writes a checkpoint carrying an OLD key, and the campaign then
> refuses to start the first time it is run for real.

So the list of old keys is **not an argument**. It is a
`huntlib.checkpoint.CursorPolicy`, built once beside `CONFIG_KEY`, and
every reader goes through it:

    CURSOR = checkpoint.CursorPolicy(CKPT, CONFIG_KEY,
                                     accept=INHERITS, adopt=REDENOMINATE)
    ...
    st, kind = CURSOR.load(warn=...)        # the campaign, and --status
    CURSOR.refuse_mismatch(fresh=args.fresh, describe=...)

`load` and `refuse_mismatch` **raise** if handed an `accept=` or `adopt=`
list from anywhere else, so "I only updated two of the three" is no longer
a thing that compiles. A project with exactly one key needs no policy and
nothing changes for it — but the moment it declares a second, the guard
makes it build one.

**Two classes of old key, and they are not interchangeable.**

* `accept` — the old configuration covers the **identical** line: an engine
  version gated to return the same survivor stream, pinned by the CPU
  parity gate and the frozen fingerprints. The cursor carries over whole,
  indices and all.
* `adopt` — the old configuration covers **different** line: a new wheel, a
  new sieve depth. Only the arithmetic claim *"every value of the term
  below this is swept"* carries over, which is true of any correct engine. The launcher
  must re-denominate it into its own units, **flooring** so no gap opens,
  and must not reuse any index from it. See "Re-denominating a cursor
  across a wheel change".

Anything that moves coverage goes in `adopt`. Putting it in `accept` is a
false claim that a fingerprint would have had to back.

**Drilled, because a rule that only a reviewer enforces is not enforced.**
`drills.standard(cursor=CURSOR)` writes a checkpoint under every key the
policy declares and puts both readers in front of each one, requiring the
right classification back; then it writes an unknown key and requires a
refusal, and requires `--fresh` to override it. Pass the policy — the
keyword has a default only so that adding it did not break the launchers
that predate it.

### Two cursors, when coverage is coarser than work

Some engines cannot enumerate candidates in `k` order. A multi-level wheel
generates them in `(t, s, u, ...)` index order, so the line is only
contiguous at the end of a whole wheel period — and a period can be large:
square-ladders' is `6.15e17` of `k` and about ten minutes of device.

When that happens the checkpoint carries **two cursors, and they are two
different claims**. Do not collapse them.

* **COVERAGE.** The `k` below which every value has been swept. It is what
  a least-`k` claim rests on and what `[STATUS]` may call "swept to". It
  advances only at a period boundary.
* **WORK.** Where to resume from. It advances every launch, so a crash
  still costs one checkpoint interval and not one period, which is what
  rule 5d asks for.

Three consequences, all of them load-bearing:

1. **A discovery is only the LEAST `k` once its period closes.** Values
   classified mid-period are held and narrated in `k` order at the period
   end. Holding them in memory is not enough — a crash in that window would
   lose them, so they are held **in the checkpoint**.
2. **`[STATUS]` must not present work progress as coverage.** Report the
   swept `k` explicitly alongside the interpolated one; the rate and the
   ETA want the second, the claim wants the first.
3. **A find costs at most one period of over-sweep.** Price that against
   what the coarser enumeration buys, at the CURRENT frontier — the answer
   changes as the hunt moves. square-ladders' v2 log rejected exactly this
   wheel because the target's modelled median sat inside the first block;
   at the next term the same period was 0.13% of the remaining hunt and the
   same wheel was worth 3.5x. Re-price a rejection like that rather than
   inheriting it. **And the owner's threshold (CLAUDE.md 5j, amended
   2026-10-27): over-sweep is bought when the hours it saves on the
   remaining search to the term in question exceed the hours it adds back,
   and both numbers are written either way** — 25 h against 44 days is
   taken, 27 h against 31 h is a wash and a decline, however good the
   device ratio; state the saving on the mean search and to the median.

### Re-denominating a cursor across a wheel change

A checkpoint's config key must break when coverage moves (a different
wheel, a different sieve depth), and `huntlib.checkpoint`'s `accept` list
is only for changes that cover the IDENTICAL line. That is not the same as
throwing the cursor away. What survives any correct engine is the plain
arithmetic claim "every `k` below this is swept", so a launcher may adopt
the old checkpoint's `k` — **floored** onto the new period, never rounded
up, or a gap opens — and re-sweep the overlap. Two things must be handled
explicitly, and both are cheap:

* the census would be inflated by counting the overlap twice, so record a
  floor below which values are counted no further;
* a DISCOVERY inside the overlap is not a duplicate. It is two engines
  disagreeing about line one of them has already certified as clear.
  **Raise an alarm and stop.** That turns a re-sweep into a free
  cross-check between the old wheel and the new one.

Keep this in a separate, differently named list from the identical-coverage
one, so the two can never be confused for each other.

### `--stop-on-discovery` (binding for every project)

**It means: stop once THIS RUN confirms a frontier-extending discovery.**
Not "once the campaign has ever found something". The distinction is
invisible on a fresh campaign, where the two readings agree, and decides
the behaviour of every resumed one.

- **Only a `DISCOVERY` counts** — a first occurrence that extends the
  frontier. A `NEAR` (one short of the open term) does not stop a run, and
  census values are not even considered. The taxonomy is in "The discovery
  protocol" above and is the same taxonomy this flag reads.
- **Check it where the discovery is CONFIRMED**, inside the branch that
  handles the find, not by polling a counter somewhere else. Discovery
  counters are cumulative and are restored from the checkpoint, so any
  test of the form `if args.stop_on_discovery and self.discoveries:` is
  true *before the first segment runs* on every campaign that has ever
  found anything. square-ladders shipped exactly that and a resumed
  `a(18)` hunt exited on its opening segment having found nothing, with
  two `a(16)`/`a(17)` finds sitting in the checkpoint. If a launcher must
  defer the stop to a segment boundary — which is the right thing to do
  when discoveries are handled inside a segment, so the checkpoint still
  lands on a boundary — then it compares against a baseline captured at
  RUN START, or latches a boolean when the find is recorded. What it must
  never do is read a restored absolute count as if it were a per-run one.
- **Checkpoint before exiting**, on the same terms as every other stop: at
  a segment boundary, with the find recorded. The point of the flag is to
  hand the operator a stopped campaign they can inspect and resume, not to
  save them a Ctrl+C.
- **Say why it stopped** in one `[STAGE]` line naming the flag, so the log
  distinguishes it from a `--to` completion, an interrupt, and a ceiling.

**Drill it on the RESUMED case.** A drill that only exercises a fresh
campaign cannot see the failure this rule exists to prevent — that is
precisely why it shipped. Assert both directions at a few non-zero prior
counts: with N finds already in the checkpoint the run does NOT stop before
finding something, and DOES stop on its own next find.

### Ctrl+C

**Ctrl+C is a normal exit, not a crash (repo-wide).** These campaigns run
for days and a human decides when they end, so the interrupt path is a
*supported* path and gets the same care as any other. Every program in
this repository — launchers, `score.py`, the gate scripts, the oracle —
ends on an interrupt with all four of:

- **a checkpoint at the last COMMITTED WORK UNIT.** For a sieve, the last
  segment boundary and never the live cursor: counters are updated per
  candidate, so writing a part-classified segment persists census that
  the redone segment counts a second time. Keep a copy of the state as of
  the last fully classified segment (`mark_boundary` at the segment
  boundary, after a filter switch, after the prelude) and write *that*.
  For a counting campaign, the last durable commit: staged quanta that
  have not reached disk are discarded (never harvested mid-call) and
  redone. An interrupted run then costs exactly the unit in flight — the
  same guarantee as a crash (rule 5d), and no double count.

  **Every field of the checkpoint is committed where the cursor is
  committed — at the boundary, never at exit.** The snapshot is what
  reaches disk on the exit path the program actually uses, so a field
  folded in later is a field silently dropped. primorial-ap updated its
  campaign clock in the launcher's `finally`, *after* the snapshot had
  been taken and before the interrupt callback wrote that snapshot over
  the top; every Ctrl+C-ended run therefore contributed zero, and a
  three-term campaign recorded 4.95 h of a 23.4 h span. The two halves
  are one rule: commit at the boundary and the field survives the stop
  *and* excludes the segment about to be redone.
- **one `[STAGE]` line** naming what stopped it and where the checkpoint
  ended up.
- **no traceback, ever** — not from the launcher, not from a pool worker,
  and not from a *second* Ctrl+C landing inside the shutdown.
- **exit code 130**, the conventional "terminated by SIGINT", so a
  supervising script can tell a deliberate stop from a failure.

`huntlib.shutdown` is the whole mechanism and it is the ONLY place a
`KeyboardInterrupt` is caught: `graceful(main)` wraps the entry point,
`on_interrupt(cb)` registers what to save (callbacks run LIFO; a returned
string is logged), and every pool initializer calls `ignore_in_worker()`
first. A launcher must not catch `KeyboardInterrupt` itself — one path out
is what makes "no traceback" checkable.

**The second Ctrl+C is the one that bites.** The operator presses it, the
launcher takes a second to write its checkpoint and stop its pool, nothing
appears to happen, so they press it again — and that interrupt lands
inside the exception handler, so Python prints both tracebacks ("During
handling of the above exception, another exception occurred") and exits
`0xC000013A`. Worse, it can land *inside the checkpoint write*, in the
window between the `.bak` rotation and the replace, where the campaign
cursor is in neither file. So the first thing the shutdown does is go
deaf: `SIGINT` and `SIGBREAK` are set to `SIG_IGN` before any callback
runs, and every callback is wrapped as well. `SIGTERM` (and `SIGBREAK`)
route into the same path, so a supervisor asking politely also checkpoints.

**Workers stay quiet and let the parent stop the run.** A console Ctrl+C
reaches every process attached to the console on Windows and the whole
foreground process group on POSIX, but only the parent knows what a clean
stop looks like — and it must finish writing its checkpoint before the
pool goes away. Pool workers therefore ignore the signal and end when the
parent shuts the pool down.

Drill it in the selftest (`graceful-shutdown drill`): every registered
save runs, LIFO, with `SIGINT` already ignored; a callback that itself
raises `KeyboardInterrupt` does not escape; the exit code is 130; a normal
return passes through untouched.

## The odds model

Every hunt ships a quantitative expectation model (typically
Bateman-Horn-style with numerically computed singular series), gated by
validation against the known values it did not help find: their model
quantiles must scatter — a model whose knowns all sit at quantile ~0 or
~1 is wrong and may not be used to plan. Predictions (median locations,
probability-by-depth) are stated in the README *before* the run, and the
finds are scored against them after.

**A counting project ships a deterministic workload and runtime model
instead** (`model_results.json`): the exact number of work units per
term, the measured cost per unit at each configuration (with the sample
that measured it and its spread), their product as a projection with its
uncertainty, and the committed core-seconds of any campaign that has
run. It predicts cost, never a find — the count is certain — and it is
not permitted to invent a probability of discovery.

### The model is EXPENSIVE, and the segment loop may not call it (binding)

A campaign's inner loop — the per-segment, per-launch code — **may not
evaluate the odds model**. Not for a rung ladder, not for an ETA, not for
a `[STATUS]` line. Derive what the loop needs once per frontier and cache
it **keyed on the frontier**, with `huntlib.rungs.LiveLadder`.

This is not a micro-optimization, it is a factor of three. A
`predictions(n_ahead=3)` is 12 quantile bisections x 90 steps = **1,080
numerical integrals, ~578 ms**. shift-ladders called it once per segment
from `check_rungs` and spent **about four fifths of a 17-hour campaign**
recomputing an answer that changes only when a term is found; both its
families ran at 29% and 41% of their own kernel, and the fix measured
**3.47x and 2.42x** (OPTIMIZATION.md 2.14).

The reason it was written that way is a *real* rule, which is why this one
has to be stated next to it: **a rung retires with its term**, so a ladder
must never outlive the frontier it was derived from (dickson-ladders
advertised `next a(12) P90` for hours after finding a(12)). `LiveLadder`
keeps that guarantee structurally — the frontier is the first argument of
its `get` by signature, so a stale ladder cannot be served — while paying
for the model once. **Deriving live and deriving repeatedly are different
requirements**; conflating them is the bug.

Both halves are drilled repo-wide in `huntlib.rungs.gate_live_ladder`,
which every project now gets through `drills.standard()`: reads at a
standing frontier must cost **zero** rebuilds, and a find must cost exactly
one and move the aim. A launcher that owns its ladder should assert it on
its own wiring too, the way shift-ladders' campaign-wiring drill does.

The trap generalises past ladders. Anything in a segment loop whose inputs
change only on a find is the same bug: a re-read model file, a re-computed
singular series, a re-derived ETA. **The tell is a cost per launch that
does not scale with the work** — two configurations differing by four
orders of magnitude in line swept agreed to 1% on an absolute 32 ms, and
that is what named the suspect class before it named the suspect.

### A rare host path is priced by its rate, and announced when it runs (binding)

The host side of a segment loop handles survivors one at a time, and almost
every one is cheap. **The cost that matters is the tail**: a fallback that
takes minutes, inside the loop, reached once in a few hundred windows, *is*
the campaign's rate — and nothing a project normally measures can see it. A
benchmark never classifies; a gate checks correctness, not time; a
wall/device measurement of the loop over a few dozen windows is an average,
and the windows it happened to measure can hold none of the rare items.

hl-records (2026-11-11) is the case. Its host classifies each survivor's
constant C into census bins with rigorous intervals, refined through prime
tiers only as far as the decision needs. A survivor that its last tier
(primes to 2^20) could not separate from a bin edge fell through to a
30-digit analytic evaluation — of that k and, needlessly, of the record —
about four minutes each at k = 1.3·10^10 and forty at 10^12. Survivors
within 2.4·10⁻⁶ of the census floor arrive about once in 450 windows, and
the first engine-v3 run met two of them in its first forty windows: it
spent ~90% of its first hour in the fallback while every `[STATUS]` line said
"sweeping from k = …". The same day, a 30-window measurement of the loop
had read 1.057 of device time, and a density argument had put the rate at
one window in 700. Counted over 900 windows, the old tiers sent about seven
times the device time to the fallback; deeper tiers with a sharper tail
bound send about 0.2% (hl-records OPTIMIZATION_LOG.md 2.13).

What every project owes:

1. **Name every host path whose single run can cost more than a few
   windows of device time** — an exact fallback, a deep refinement, a
   verification, a certificate, a factorization — and **price it by its
   COUNTED rate × its cost, at the day-long heights**, before the first
   campaign and after any change that moves either. Count the rate: run the
   cheap classifier over the survivors of at least a thousand windows with
   the fallback stubbed out, and count how often it would be taken. Write
   one `huntlib.hostcost.price_line` per path into the log. Never infer the
   rate from a short loop measurement or a density argument; both were off
   here by more than ten times. **A path over 1% of device time is a bug in
   the classifier**, not a cost of the hunt.
2. **Refine cheaply before you fall back.** Space the tiers of a rigorous
   computation so that each costs no more than a few windows and is
   reached by a small fraction of what reaches the tier before it; the
   expensive exact route is the last resort. Never recompute what a find
   has already paid for (the record's value is in the checkpoint).
3. **A rigorous floating-point interval states an allowance that is true
   for the number of operations it covers** — an allowance that grows with
   them, or an arrangement whose error does not (an exactly rounded sum of
   small terms, `math.fsum`, instead of a product multiplied out) — and a
   bound on a tail is taken over what the tail actually ranges over (the
   primes, not every integer prime to 6). hl-records' fixed allowance of
   10⁻¹¹ could be exceeded by its own 82,025 multiplications, and its tail
   bound was five times looser than the primes allow.
4. **Every per-item host step runs inside `huntlib.hostcost.HostCost.item(label)`.**
   The heartbeat then names the item while it runs (`classifying k = … for
   240s`, not the segment's label); a step over the threshold gets one
   `[WARN]` with its label, its duration and the slow paths it took
   (`hc.path(name)`); a step that is slow by design (a discovery's
   verification) says so with `hc.expect(reason)`; and `[STATUS]` carries
   `hc.status()` — the slowest step of the run and the named paths taken.
   The selftest runs `huntlib.hostcost.drill()` and a launcher drill that
   slows one survivor and checks that the warning names it.

The device-side analogue is OPTIMIZATION.md 2.16 (a fallback priced as rare
must be guarded by the mean); this is the same failure on the host, where
it is worse, because a host fallback is usually an exact computation with
no upper bound on its cost.

## Logging taxonomy

`[STAGE]` phases; `[STATUS]` the 30-second **wall-clock** heartbeat
(`huntlib.hlog.Heartbeat`, its own thread) with position, end-to-end
rate, survivor count, **the census counts per run length from the floor
to the current frontier** (`census 7:280 8:71 9:28 10:8`, via
`huntlib.hlog.census_str`), the number of finds, live model odds, the next
rung and ETA, and what the launcher is busy with whenever no segment has
closed since the previous line; `[MILESTONE]` decade crossings *and* model-odds crossings
(the hunt has passed the point where the model put the next term with
25/50/75/90% probability — "past the median" is worth a line), also
carrying the census counts; `[RUNG]` a rung of the progress ladder passed,
with the next rung named; `[NEAR]` a value **one short of an open term**,
individually logged with its campaign ordinal (`run-10 #7 of the
campaign`), flagged as a new campaign best or the first of its length —
and *nothing shorter*: runs below that are counted in `[STATUS]` and never
get a line; `[CANARY-GOLD]` expected rediscoveries; `[DISCOVERY]` verified
first occurrences, once each; `[ALARM]` halts. The point of the taxonomy
is that a human reading the log while the hunt runs can see every notable
event without a debugger and is not buried under the ones that are not:
add a line for anything a person would want to know happened, keep it in
one of these categories, never let a category fire twice for the same
fact, and never narrate what the census counts already say. Timestamps on
everything; ASCII only.

## Numeric hygiene

State every ceiling (64-bit value caps, primality-test validity bounds)
as an enforced constant, not an assumption. Parity-gate at the ceiling.
Raising a ceiling is a new engine version: new gates, new fingerprint,
log entry.

**An exact arbitrary-precision computation has no ceiling, and must not
be given one.** A counter over Python integers is not bounded by a
machine word or by a primality-certificate cost; no fixed-width limit and
no certificate ceiling may be imposed on it, and no eligible branch may be
dropped because a value outgrew a word. An optional fixed-width fast path
is allowed only with explicit overflow checks on every operation,
promotion to exact integers before any loss, independent boundary tests,
and a measured complete-work gain.

**The ceiling on the term is high by default, and it is measured
(repo-wide, binding; CLAUDE.md 5h).** The deterministic Miller–Rabin bound,
3.317×10²⁴, is where a *classification* stops being a proof — the census
is still counted, a `[NEAR]` is still a health check, and the
searched-empty bound still holds above it (a composite that passes a
probable-prime chain can only lengthen a run, never hide one). A
*discovery* is proved by certificate on the value's own structure: every
multiplicative ladder here has values multiplier × term ± 1, each in its
entry's own letters (`r·k + 1` in A088250, `k·m + 1` in A173750,
`k!·m − 1` in A177013, `10^m·k + 1` in A305740; in A078502 the factored
part is the quotient N/lcm(1..n)), so the value ∓ 1 is completely factored
once the term is, and `huntlib.certificate` proves the whole run on that
one factorization — BLS75 Theorem 1 on the value less one, Theorem 15 (a
Lucas sequence per prime) on the value plus one, with a subproof for any
prime factor of the term past the bound. What bounds the term is
therefore the **cost of one certificate per discovery**, and
`huntlib.ceiling` measures it: the worst case is a term whose hard part is
a balanced semiprime, and to `10⁴⁰` that is factored and proved in seconds
on this repository's machine, so **`huntlib.ceiling.K_CEIL = 10⁴⁰` is the
ceiling a new project starts from, on both signs**. The first six projects
used the deterministic bound as their ceiling and four campaigns ran into
it with the next term probably just above; each paid an engine version to
move it.

What a project owes for its ceiling: `k_ceil` returns `K_CEIL`; the proof
crossing (`k_proof`, the bound rearranged for the largest value) is logged
as a `[MILESTONE]` and never stops the run; a certificate drill at the
height proves the project's own values on every route it uses, exercises
the recursion on a term with a prime factor past the bound and shows the
subproof cannot be stripped nor the proof moved to a neighbouring value;
`huntlib.ceiling.GATES` is in the battery; and a populated parity window
sits against the ceiling. A lower ceiling is allowed only with a
measurement that says why — a value without multiplier × term ± 1
structure leaves the value ∓ 1 structureless, and then `factor_partial`'s success rate at the
height (`huntlib.ceiling.subproof_rate`) is the honest limit. Raising it
past `10⁴⁰` is the same measurement one decade up (ECM's curve count is
the knob), written into `huntlib/ceiling.py`.

## Documentation template (binding for every project)

Four documents per project, with fixed section order, so a reader who
has read one project can navigate all of them.

**`README.md`** — sections in this order:

1. *Authorship disclaimer* (blockquote, first thing on the page): who
   authored what, at the repository owner's direction — the code by
   Claude, and, where ChatGPT through Codex contributed the design, the
   research or a review, that contribution named in the same block with
   its date and where it is kept.
2. *One-paragraph headline*: what is being hunted or counted, and the
   standing result if there is one.
3. *Status line*: one of
   - `Status: ACTIVE` — the hunt is running; expect updates.
   - `Status: COMPLETE` — the stated range is exhausted; results final.
   - `Status: PAUSED — open to others` — not currently running; anyone
     is welcome to extend it (say exactly where the frontier stands).

   A project whose entries stand differently gives each group its own
   word, naming the entries, and the top-level table's status cell
   carries the same words. balanced-squares reads `Status: COMPLETE for
   A052099; PAUSED — open to others for A052093/A052094, A054212/A054213
   and A052071/A052072` (owner directive 2026-12-01: an entry that is
   complete is recorded as COMPLETE even while its siblings are paused).
4. *The problem* — definition, history, why it is open, prior frontier
   with attribution.
5. *The mathematics of the engine* — how the search actually works.
6. *The model* — for a search, the odds model: predictions stated BEFORE
   the run, validation evidence, and (once results exist) how the finds
   scored against it; for an exact count, the deterministic workload and
   runtime model with its measured inputs and its uncertainty.
7. *Running it* — exact commands and requirements.
8. *Trust* — pointer to this file plus anything project-specific.

**`RESULTS.md`** — every verified find in discovery order: the exact
integers, the verification performed, the factor witness, the evidence
file path, and the least-claim basis. The census as **counts per run
length** (from the checkpoint / `[STATUS]`), with caveats — never as
per-value listings. Ends with an "In progress" or "Final state" section.

**`BENCHMARKS.md`** — the SCORE ledger (frozen fingerprint stated) and
wall-clock tables at the scored rate.

**`OPTIMIZATION_LOG.md`** — every optimization attempt: change,
measurement, kept/rejected. Failures included; they are the record that
stops the next person from retrying them.

Repo-wide hygiene: no personal or machine-specific information (names,
paths, hardware serials, local configuration) anywhere; hardware model
names used for performance context are fine.

### The top-level README's project table (binding)

The top-level README carries one table row per project:

`| project | problem (one line, linked OEIS/reference) | status |`

**The rows are in alphabetical order of the project name**, and stay
that way: a new project's row is inserted where its name sorts, never
appended at the bottom (owner directive 2026-09-29). Re-check the order
whenever a row is added or a project renamed.

**The problem cell states each entry's condition in the letters of that
entry's `%N` line** ("Naming in an evidence file" above). Siblings whose
names disagree get one clause each — `the least k such that 10^m·k + 1 is
prime for every m = 1..n (A305740), and the least m such that m·10^k + 1
is prime for every k = 0..n (A153431)` — and no letter the entries do not
use is introduced to fold them into one. The cursor in the status cell
carries the term's own letter too (`m = 5.11×10²⁹ on A074200`, not `N`).

The **status cell is a summary, not a report.** It is three things, in
this order, and nothing else:

1. the **status word**, bold — identical to the project README's status
   line (`ACTIVE` / `COMPLETE` / `PAUSED — open to others`; one bold word
   per group of entries, each naming its entries, where they stand
   differently: `**COMPLETE** for A052099; **PAUSED — open to others** for
   ...`);
2. **what was found** — which terms, the date they were found and
   verified, and the frontier that broke ("the first advance since
   2014"). One sentence;
3. **where it stands now** — the cursor the campaign is paused at and
   the next open term. One short sentence.

Shape, with the problem cell elided:

`| [square-ladders](square-ladders/) | A089761: ... | **PAUSED — open to others** — a(16), a(17) and a(18) found & verified 2026-08-21/23, the first terms anyone has found since 2008 and the first break in a five-term plateau. Paused at k = 1.10×10²⁰, with a(19) open. |`

A project with no results yet says exactly that in slot 2 and names its
next open terms in slot 3. That is the same shape, not an exception to
it.

Everything else belongs in the project's own README: the exact integers,
engine versions and their throughput, SCORE, wheel construction, model
quantiles and optimism factors, resumption ETAs, certificate machinery,
prior-frontier attribution, and every "why". **Nothing in the cell may
be the only copy of a fact** — the row is a pointer to the project
README, so a fact that lives only in the table is misfiled.

The rule exists because the failure mode is incremental and invisible
from inside one row: each publication adds its own news to its own row,
no single edit looks unreasonable, and the column ends up holding one
essay per project at four different lengths — at which point the table
has stopped answering the only question it is there to answer, which is
what this repo has and which parts of it are running. A table is read
*across*, so **re-read the whole column whenever you edit one row**, and
cut yours back to the three slots if it has outgrown its neighbours.
