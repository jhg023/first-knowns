# OPTIMIZATION_LOG — balanced-squares (A052099; A052093/A052094, A054212/A054213, A052071/A052072)

> **Authorship disclaimer:** As with the rest of this project, this
> document and the code it describes were authored by **Claude
> (Anthropic's AI)** at the repository owner's direction.

Every attempt, its measurement and its verdict, the rejects included, in
the order they were made on 2026-11-29. All timings are on one RTX 4090
with the desktop's ordinary background load; every A/B was paired and
interleaved (OPTIMIZATION.md Rule 3) with the census fingerprint checked on
every run, and every ratio names its window. Harnesses lived in the session
scratchpad (CLAUDE.md rule 9); each is described well enough to rewrite.

Rounds 0 to 13 are engine v1 and v2, written for A052099 (squares with n
distinct digits each n times), which their campaign completed. Rounds 14 to
17 are engine v3, which generalised the engine to the same-frequency powers
(fourth powers A052093/A052094, fifth powers A054212/A054213, cubes
A052071/A052072) with A052099 as one configuration of it. Round 18
(2026-11-30) is engine v4, measured at the a(14) filters after the owner's
campaigns had closed the a(13)s. The campaigns were paused on 2026-12-01,
and the last section records where they stopped and what a resumption owes.

## Round 0 — the target (CLAUDE.md 3b)

At engine v1's first rates the model's medians put a(8) at 3.6 s of sweep,
a(9) at 22 s and a(10) at 21 s. No filter of this campaign runs for a day:
its clock was split between a(9)'s long stretch (the blocks after its first
3.3·10^13 roots, where 0 and 1 are exhausted and one more 2 is allowed) and
a(10)'s whole search (0, 1, 2 exhausted). Both were made targets, weighted by
their clocks; the SCORE shape sits at a(10). Every measurement below names
which of the two it was taken at.

**Where a benchmark may sit.** Never where a term can be (CLAUDE.md 0a).
Engine v1 used windows just below each start, where every square is below
start(n). From engine v2 on (round 2) those windows are nearly all
infeasible blocks, and the a(9) and a(10) shapes moved into the benchmark
class (README, "The benchmark class").

## Round 1 — engine v1: the phase split, Nsight Compute, two fixes

**1.1 The phase split** (CUDA events around each kernel against the wall
clock; a(10), the 4·10^13 roots below its start, census blocks of 10^13):
wall 4.124 s — stage 2 3.795 s (92.0%), stage 3 0.246 s (6.0%), the rest
0.083 s (2.0%); 493 launches, 3.24·10^11 wheel points, 1.31·10^10 stage-3
roots. Stage 2 ran at 8.5·10^10 wheel points a second. At a(8)'s opening
(3·10^12 below its start): stage 2 84.6%, stage 3 9.3%.

**1.2 Warp-aggregated reservations, and recording only from depth 24.** The
first suspect was each survivor's atomic increment of the queue counter.
Aggregating it per warp (one atomic for a warp's survivors of a step) and
leaving depths below the census floor unrecorded: 6.20 s → 5.95 s on a
10^14-root window (1.04x). Not the culprit by itself.

**1.3 One counter for the whole grid.** The arithmetic named it: about 0.73
warp reservations per warp-step, 7.4·10^9 in 3.8 s, all on ONE address —
the single-address atomic rate of this GPU (~2.5·10^9/s). The queue split
into 256 partitions with a counter each (a block's partition is its index
mod 256): **4.124 s → 1.588 s, 2.60x**; stage 2 3.795 → 1.126 s.

**1.4 Nsight Compute on stage 2** (a scratch harness sweeping a(10)'s
window, `--launch-skip 30 --launch-count 1 --set full`): IPC 2.37, issue
slots 56.8% busy, 79 thread-instructions per wheel point and only 51% of
them in the loop; **49% of all warp-stall samples on the SHFL that
broadcast the reservation** — each warp waited a global atomic's round trip
at almost every step — and about 700 warp-instructions per warp of setup,
nearly all 64-bit division and modulo.

**1.5 A per-warp survivor buffer in shared memory, flushed 32 entries at a
time, and the setup in 32-bit arithmetic** (two 64-bit products left):
stage 2 1.128 → 0.598 s (**1.89x**); the window 1.575 → 1.052 s (**1.50x**);
the 0-and-1-exhausted block below a(9)'s start 5.09 → 3.87 s (1.31x).
Engine v1's SCORE, on its own shapes: 25,668.

## Round 2 — the census block size, and engine v2

**2.1 The prefix is information.** A smaller census block has a longer
common prefix, so more blocks are infeasible (the prefix already holds
more than n of a digit) and more digits are exhausted. Measured by deriving
every block's configuration on the host over stretches of each search
(the "work" column weights each feasible block by (1 − exhausted/10)^18,
crude, for comparing sizes only):

| term, stretch (roots from the start) | block | infeasible | work |
|---|---|---|---|
| a(10), [0, 10^14) | 10^9 | 67.6% | 0.000527 |
| | 10^10 | 53.8% | 0.000752 |
| | 10^11 | 34.5% | 0.001067 |
| | 10^12 | 10.9% | 0.001451 |
| | 10^13 | 0.0% | 0.001628 |
| a(9), [4·10^13, 6·10^13) | 10^9 | 62.9% | 0.003705 |
| | 10^10 | 50.7% | 0.005291 |
| | 10^11 | 34.8% | 0.007746 |
| | 10^13 | 0.0% | 0.018010 |
| a(8), [0, 4·10^12) | 10^9 | 36.5% | 0.009184 |
| | 10^10 | 21.2% | 0.013610 |
| | 10^12 | 0.0% | 0.018010 |

At a(9) the finer blocks also turn many 0-and-1-exhausted blocks into
0-1-2-exhausted ones (548 against 439 at 10^10, none at 10^13).

**2.2 But a run has a setup.** Each GPU thread walks the runs of
consecutive feasible blocks with the same configuration, paying a setup at
every run. Mean run lengths, in cells of 10^9 roots: a(10) 6.4 at 10^9
blocks, 66 at 10^10, 680 at 10^11; a(9) 10.5 / 89 / 522; a(8) 3.0 / 44 /
580. At stride 3 a run of 6.4 cells is 2.1 steps a thread — a setup of
~100 instructions against ~40 a step — while 66 cells is 22 steps (8%).
Priced: 10^9 blocks ≈ 3.1x of work at ~1.9x the cost per point, about 1.6x
net at a(10); 10^10 ≈ 2.2x at ~1.08x, about 2.0x net; 10^11 1.5x. **Taken:
census blocks of 10^10 roots at n = 7..10.** (This is a census definition:
the checkpoint key names it.)

**2.3 Engine v2.** A launch became a list of runs; a queue entry
(cell << 30 | residue); stage 3 reads each root's block from a per-block
table of tail lengths and prefix counts; no host synchronisation between a
group's launches; and stage 2.5, which tests digits 18..23 inside stage 2
by tracking the cell's square mod 10^9 and the addition's carry (README
item 4).

**2.4 The benchmark class.** With 10^10 blocks the old shapes measured
nothing: below a start, the first digit that differs from the start must
be an exhausted one, so nearly every block there is infeasible (the old
a(10) window held 1.3·10^9 wheel points instead of 3.2·10^11). At n = 9, 10 a
term's root is 0 mod 3, so the roots 1 mod 3 inside the real search are
term-free and cost the same work: `bench_class`, gated against the CPU
engine (P8). Engine v2's rates there: a(10) [10^14, 1.4·10^14) 1.0·10^14
roots/s and [5·10^14, 5.4·10^14) 5.4·10^13 (the feasible share varies with
the position); a(9)'s opening 4.3·10^13, its long stretch 2.6·10^13 (engine
v1: 1.95·10^12 on the nearest comparable block, below the start). New
shapes frozen (BENCHMARKS.md); **SCORE 65,830**.

## Round 3 — digits with one occurrence left

A digit the block's prefix uses n − 1 times may appear once more. The clean
depth now also ends at the second occurrence of such a digit (oracle,
CPU engine and GPU engine changed together; C3, P3, P4 held); the wheel's
entries carry bits for the one-left digits their low nine digits already
show (bits 30-31 of the residue word), stage 2 counts them per 3-digit
chunk from a 1000-entry table, and stage 3 reads the tail digit by digit
when the block has any.

* the a(7) canary sweep (a(7)'s second stretch exhausts only 0 and leaves
  one 1): **5.49 s → 2.84 s**, stage-3 roots 2.49·10^10 → 5.76·10^9;
* a(9)'s long stretch ([4·10^13, 5·10^13), benchmark class): stage-3 roots
  2.83·10^8 → 1.79·10^8, wheel points −3.5%, rate unchanged within noise;
* a(10): no block of the SCORE window has a one-left digit; unchanged.

SCORE_A9B re-frozen (91 → 83 entries; identical at wheel depths 9, 8, 7);
the other three shapes did not move.

## Round 4 — stage 2.5 per configuration

Paired, interleaved, four rounds each: at SCORE (0, 1, 2 exhausted, 4% of
wheel points pass stage 2) stage 2.5 on 2.961 s, off 2.782 s — **off is
1.064x**; at SCORE_A9B (0, 1 exhausted, 13% pass) on 1.130 s, off 1.686 s —
**on is 1.49x**. Rule 5g: a per-configuration choice, not one constant.
Stage 2.5 turned on only where stage 2 passes at least C25_MIN_PASS = 0.07
of its roots (revised in round 7).

## Round 5 — the queue, and the second profile

**5.1 The queue capacity.** Launches were capped at ~61 cells by the stage-3
queue (2^26 entries, filled to 40% in expectation), so a thread walked ~20
steps per launch. Paired at SCORE: 2^26 / 0.4: 2.789 s; 2^27: 2.492 s
(1.119x); 2^28: 2.348 s (1.188x); 2^28 filled to 60%: 2.306 s (**1.209x**).
At SCORE_A9B 1.109 → 0.784 s (**1.416x**). Kept: 2^28 entries (2 GiB of a
24 GiB card), 60% — overflow is drilled (P6) and redoes the sweep with half
the launch. 2^29 (4 GiB): extrapolated ~1.02x, declined under the load rule
(CLAUDE.md 5f).

**5.2 Nsight Compute on engine v2's stage 2** (SCORE window, benchmark
class): IPC 2.80, issue slots 69.9% busy, 37 registers, achieved occupancy
95%, 69% of instructions in the loop at ~39 per wheel point: three
multiply-high divisions, three shared loads with their shifts and masks,
the addition, the ballot and the buffer bookkeeping. The reservation stall
of 1.4 was gone.

## Round 6 — the instruction-level pass on stage 2 (INNOVATION.md)

* **The nine digits as a 4-digit and a 5-digit chunk**, against 10^4- and
  10^5-bit bitmaps in shared memory (13.8 KB): one division and two lookups
  instead of two divisions and three lookups, at the price of bank
  conflicts on the larger table and 5 blocks a SM instead of 6. **1.106x**
  at SCORE (2.309 → 2.089 s). Kept wherever no one-left digit is filtered
  (their count tables are per 3-digit chunk).
* **The walk in pairs**: two steps per flush check (a 96-entry buffer), no
  bound predicate while every lane has two steps left, a predicated tail.
  **1.027x** (2.094 → 2.039 s, the two kernel files interleaved).
* Representations priced and not built: BCD with a SWAR "every digit ≥ 3"
  test — about 18 instructions for the BCD addition and 10 for the test,
  against ~15 for today's addition and chunk test: worse on paper; a 10^9-bit
  table in global memory (125 MB, past the 72 MB L2: one DRAM-latency load a
  point) and a 6 + 3 split (a 10^6-bit table does not fit shared memory):
  declined.

## Round 7 — stage 3: a cheap pass and compaction

After round 6, stage 3 was a third of SCORE: with stage 2.5 off there, it
squared 2.94·10^10 roots in full, 88% of which fail before depth 24, and a
warp ran the long path for nearly every root's sake (a 12% pass rate puts a
survivor in 98% of warps).

* **A cheap first pass** — the low three limbs of the square only, the
  digits up to the census floor — and the survivors buffered per warp, the
  full square run on full warps of 32: **1.144x** in-file (on/off),
  1.119x against the previous kernel file.
* **The production cheap pass without division.** At the production wheel
  depth the root's lowest base-10^9 limb is the wheel residue itself and the
  next is the sweep's base limb plus the cell (the base is limb-aligned;
  asserted on the host), so three products and three divisions give digits
  18..23. Round 7 in total: **1.201x** at SCORE (2.034 → 1.694 s).
* **Stage 2.5 re-priced** (Rule 1's corollary: an optimum moves after a
  structural change): at SCORE_A9B on 0.730 s, off 0.695 s — now **off is
  1.05x**; on the a(7) canary sweep (0 exhausted, 39% pass) on 0.998 s, off
  1.320 s — **on is 1.32x**. C25_MIN_PASS = 0.25: on where at least a
  quarter pass, which today is only the canary sweep. The canary prelude is
  now ~1 s (5.5 s at the start of engine v2).

## Round 8 — the host side

* **Block configuration**, 6.2 → 3.3 µs a block: the prefix's digit counts
  by `str.count` instead of a Python loop, and the derivation from them
  (exhausted digits, one-left digits, classes, feasibility) cached on the
  count vector — a segment's thousands of blocks repeat a handful of them.
* **One upload per group.** A small host-to-device copy waits for the
  stream, so six per launch kept launches from queueing back to back; the
  group's run arrays now go up in one copy each and launches take slices.
  **1.044x** (1.693 → 1.621 s, two files interleaved).

## Round 9 — what does not bound stage 2 (negative results)

Two suspects around the loop, priced by cheap variants at SCORE, three
rounds interleaved:

* **Thread-block size.** 13.8 KB of chunk tables a block cap stage 2 at 5
  blocks (40 warps) a SM; 512-thread blocks reach 48 warps. 256: 1.632 s,
  512: 1.639 s — **0.996**.
* **Reloading the tables.** Every one of ~126,000 blocks a launch loads the
  tables into shared memory (~1.7 GB of L2 traffic a launch). A persistent
  grid (each block walking many residues, loading once) with 20 and 40
  blocks a SM: **0.996** and **1.005**.

Neither the occupancy nor the table traffic bounds the walk: its own
instruction stream does (round 5.2). The persistent grid was removed again
(no gain, more code); the block size stays a constant of the engine.

## A randomized differential test

Besides the gates, a scratch harness (`fuzz`) drew random windows of every
shape — whole census blocks, windows straddling a block boundary, windows
inside one block, a few roots to 1.5 million — at every n from 3 to 10, in
both recording modes (every depth, or from the census floor) and, at n = 9,
10, in the production class and both benchmark classes, and compared the
GPU engine's census with the CPU engine's root for root. First run: 453
agree, 7 disagree — all at n = 4, 5, all spanning blocks whose tails differ
in length below 24, and all with identical fully clean squares: the engine
reported its comparison floor as the shortest tail of the window while it
records the shallower depths only from the census floor. The reported floor
is now the census floor (the fully clean squares of short tails are
compared through their own count, distances and list). Then two more seeds:
**876 windows, 0 disagreements, 50.7 million fully clean and 3.4 million
depth-24-or-deeper squares compared.**

## Round 10 — the last host cost, and the full phase

* **The host's block configuration overlapped with the device.** A sweep
  now runs in chunks of 1,024 census blocks: the host derives chunk i+1's
  configurations while the device runs chunk i (the chunk's first small
  upload waits for the stream, which is the hand-off), and the squares
  listed at distance 0 or 1 carry a group id, decoded once at the end.
  **1.047x** at SCORE (1.610 → 1.538 s, two files interleaved); the host's
  share fell from 6% to 0.9%. P6 now also sweeps its window in chunks of 7
  blocks and requires the identical census.
* **The full phase without division.** At the production wheel depth the
  root's limbs come from the residue and the cell directly: **1.000x** at
  SCORE, **1.017x** at SCORE_A9B (as priced, ≤ 2%); kept, the arithmetic is
  simpler.

## Round 11 — the queue was a DRAM round trip

After round 10 the headline was 22% stage 3, and stage 3 read 2.9·10^10
queue entries of 8 bytes a window — 235 GB in 0.33 s, ~0.7 TB/s: it was
bound by DRAM, not by its arithmetic (two products and a few divisions a
root in the cheap pass). The cheap pass moved INTO stage 2: each flush of a
warp's 32 buffered survivors runs the digits-18..23 test on all 32 lanes at
once, and only the roots that pass (about one in eight) go to a second
per-warp buffer and through the queue to stage 3, which then runs only the
full phase. Launches also grew (the expected queue per cell is now 0.7^6 of
what it was), 194 → 34 a window. **1.191x at SCORE (1.535 → 1.288 s) and
1.232x at SCORE_A9B (0.612 → 0.496 s)**, fingerprints identical.

## Round 12 — the constants re-swept (OPTIMIZATION.md 3.4)

* **Queue capacity**, with a sixth of the traffic: 2^28 / 2^27 / 2^26 /
  2^25 entries at SCORE: 1.000 / 0.992 / 0.963 / 0.914; at SCORE_A9B 2^27:
  0.907, 2^26: 0.790. 2^28 (2 GiB) stays.
* **Thread-block size**, after round 11 raised shared memory to ~24 KB a
  block (4 blocks, 66% occupancy, Nsight Compute): 256 / 384 / 512 / 192
  threads: 1.000 / 0.983 / 0.961 / 0.987. Occupancy is not the limit; 256
  stays.
* **Stage 2.5** on the a(7) canary sweep (0 exhausted, 39% pass): on 0.984 s,
  off 1.297 s — still on there, as C25_MIN_PASS = 0.25 has it.

## Round 13 — startup, and the per-run cost (one win, one negative)

* **The odds tables precomputed.** The `[STATUS]` odds come from a table of
  the model built once per term (never in the segment loop); building
  a(8)'s took 0.50 s at every campaign start and a(9)'s and a(10)'s 0.26 s
  more later. They are now written into model_results.json with the
  predictions (a gate, M3, requires both to equal the model's), and the
  launcher builds a table only if the file lacks it. The campaign's startup
  — imports, engine, device report, the canary prelude and a(8)'s ladder —
  measured 2.1 s → **1.6 s**, of a campaign whose sweep is ~6-7 s at the
  model's medians.
* **The per-run cost, priced by ablation.** Capping the runs of feasible
  blocks on the host at 30 and 10 cells (more runs, identical work and
  census) costs 0.84x and 0.56x at SCORE: about 125 µs, ~150 instructions a
  thread, per extra run — which priced the natural ~1,400 runs of the window
  at up to 14%.
* **A run-free walk, built and measured: break-even.** Every lane walks
  units of three cells aligned to absolute multiples of three, visiting
  the one cell of its class in each, so all lanes step together across all
  runs; only a run's two edge units are predicated, and a gap is crossed
  with one multiply-mod instead of a setup. With 64-bit bookkeeping:
  **0.935x** at SCORE and at SCORE_A9B; with 32-bit: **0.999x**. Two
  predicated edge steps (each a full test plus its bounds) and a multiply-
  mod per run cost what the setup and the tail step did; the cap ablation
  overstated what a run of natural length pays. Reverted (no gain, more
  code).

## The phase split now, and the termination table (SCORE: a(10), [2·10^14, 4·10^14), benchmark class)

Wall 1.298 s, 1.54·10^14 roots/s: stage 2 1.172 s (90.3%), stage 3 0.114 s
(8.8%), the rest 0.012 s (0.9%); 34 launches, 7.29·10^11 wheel points,
3.46·10^9 roots reaching stage 3. At SCORE_A9B: stage 2 78.9%, stage 3
19.7%, the rest 1.4%.

| phase | share | verdict |
|---|---|---|
| stage 2, the walk | 90% | Nsight Compute (round 12's kernel): IPC 2.96, issue slots 71% busy; the paired loop is 27 instructions a step (four shared loads, one multiply-high division, the addition, the ballot and the buffer bookkeeping) and carries 58% of the instructions; the rest is the per-run setup, the predicated tail step of each run and the flushes with their cheap pass, together ~19 a point. Representation alternatives priced in round 6 (BCD worse on paper; the larger tables do not fit); occupancy and table traffic measured not to bind (rounds 9, 12). Levers left, each priced: the per-run cost measured (round 13: a run-free walk is break-even), so trimming the setup's two 64-bit modulos is worth **≤ 2%**; a deeper wheel or finer census blocks shorten runs to ~2 steps a thread (2.2), and round 13 showed a run's fixed cost does not fall below a setup's, so both are **declined** |
| stage 3 | 9% | the full phase on one root in eight of stage 2's survivors, on full warps; bounded by its 7-8-column square |
| host | 0.9% | overlapped (round 10) |

**Two census-definition levers, priced and declined:**

* *Count limits for digits with two or three occurrences left* (M = 2, 3; at
  a(10) the digit 3 usually has three or four left). Applied in the cheap
  pass they would drop about a quarter more of its survivors, i.e. of a 9%
  phase: **≤ 2%**, for a new census definition.
* *The digit sets a root's residue mod 9 allows* (a(8) only). At n = 8 a
  root's square mod 9 leaves only two or three of the digit sets {0, 1, 2} +
  five of {3..9}, so 18 tail digits fit one of them with probability ~1%: a
  filter of ~50x on stage-2 survivors, worth ~1.4x on a(8)'s sweep (more if
  folded into a per-class wheel) — about **a second a campaign**, for a
  census definition that depends on each root's residue. Declined for this
  version; the strongest lever left for a(8).

**a(8)'s rate.** a(8) has no term-free class, so its line rate is not
measured directly. The 7.5·10^9 roots of the census block holding its start
that lie below the start are term-free and have its opening configuration:
1.3·10^12 roots/s there (a window of 7.5 cells, so each thread walks seven
steps: setup-bound, a lower bound); with the 75.7% of a(8)'s first 1.1·10^13
roots that sit in feasible blocks, ~1.7·10^12 on the line — a median of
1.9 s. From a(9)'s long stretch's measured cost per wheel point (the same
exhausted digits) and a(8)'s stride of one, ~5·10^12 roots/s — 0.6 s. The
README quotes the range.

## Host paths priced (CLAUDE.md 5k)

Counted over the rounds' sweeps (no fallback exists that can run long):

* `[NEAR]` verification: the oracle's distance of one listed square, ~0.1 ms;
  about a hundred listed squares per term (110 before a(5), 6 before a(6) in
  the drills) — under 0.1% of any term's sweep.
* a find's confirmations: the census block re-swept at another wheel depth
  (milliseconds) and the CPU engine over two million roots (~1 s at n = 10),
  once per term, three in the campaign; declared slow by design
  (`hc.expect`), so no `[WARN]`.
* block configuration: 3.3 µs × ~1.5·10^4 blocks a second of sweep at
  a(10)'s rate — ~5% of the host's time, overlapped with the device since
  round 10 (0.9% of wall left), not a rare path.

## Over-sweep (CLAUDE.md 5j)

A term is confirmed when its segment closes; the segment is then re-swept
up to the find, so the census of a term's line ends exactly at its root.
The price is the rest of the segment plus the re-sweep: with segments of
~0.5 s, about 0.75 s per term in expectation, ~2 s over the campaign. Longer
segments save nothing measurable (a segment's own cost is microseconds),
so the short one is taken.

## Bugs the gates caught

* Windows reaching below the first root with n^2-digit squares were judged
  by the next block's region (GPU P5, at a(4)): clamped in all three
  implementations.
* After a find, adaptive segment lengths left different amounts of
  over-swept census in split and unsplit runs (the campaign drill): the
  segment is re-swept up to the find.
* Engine v2 dropped the per-block clamp of the census floor to the tail
  length, so short tails recorded no fully clean square (P4 at n = 5, P5).
* The overflow drill stopped overflowing once stage 2.5 cut the queue load,
  and its window at offset 3·10^14 turned out entirely infeasible (P6):
  moved into the benchmark class at 4·10^14.
* **Round 7's cheap pass read past the end of the root's limb array where
  the root has two base-10^9 limbs (n <= 6)**: it squares three limbs, and
  the third was whatever followed the two-element device array — zero by
  allocator luck in some runs, garbage in others, so about one fully clean
  square in ten was dropped as if its digit 18 were exhausted. It could not
  touch a(8)..a(10) (their roots have four to six limbs, and the production
  branch is separate), but it could have made a canary in the prelude miss
  its term. Every parity window straddled or sat inside a census block and
  happened to pass; the **campaign drill** caught it (a run split by `--to`
  and resumed disagreed with the unsplit run by 11,471 fully clean squares
  in a(5)'s line, and two identical launcher runs agreed with each other but
  not with one direct sweep). Fixed on both sides (at least three limbs
  uploaded, the read guarded) and gated: P4 now also compares WHOLE census
  blocks at n = 4 and 5 with the CPU engine, the comparison the buggy kernel
  failed in every trial.
* **The segment length carried from one term to the next.** A dry run of
  the launcher over known terms (a(4)..a(6) playing the open ones, a 0.3 s
  heartbeat) showed a(6)'s first segment sized on a(5)'s blocks, 100 times
  smaller: ~4·10^11 roots and 7 s swept past a term 3.4·10^8 in, then
  re-swept to it. Harmless to the census (a term's line ends at its root)
  and mild in the real campaign (a(8), a(9), a(10) share a block size), but a
  new term now starts from one block and grows.

## Closed (2026-11-29): the campaign, and the levers left unbuilt

The owner's campaign found a(8), a(9) and a(10) in 29.2 s of clock, against
28 to 32 s planned at BENCHMARKS.md's rates (RESULTS.md, "The campaign
against its rates"). The entry is complete, so the engine is final. The
levers the termination table priced will not be built, since there is no
line left to sweep:

* the a(8) digit-set filter, about a second a campaign;
* the M = 2, 3 count limits, 2% at most;
* trimming the setup's modulos, 2% at most.

The independent re-sweep written after the campaign (RESULTS.md, "The
least-claim basis") swept every root of the three lines, all residues mod 3
and no block skipped, in 18 s, 231 s and 433 s. That is 5.0·10^11,
1.2·10^12 and 5.6·10^12 roots/s, between a third and a thirty-fifth of this
engine's rates on the same lines, and it was written for independence, not
speed.


---

# Engine v3: the same-frequency powers (2026-11-29)

The design handoff of 2026-11-29 asked for one engine for A052099 and for
the "same frequency" entries: the least fourth power (A052093, the root;
A052094, the power), fifth power (A054212, A054213) and cube (A052071,
A052072) whose decimal digits all occur with the same frequency n. A power
whose digits occur n times each has some number of distinct digits, so its
length is n times that number, and each length is a LINE of its own,
searched in order (README, "The problem").

## Round 14 — why a new engine shape, the day-long filters, the census block

**14.1 The prefix carries less at higher powers.** A census block's common
prefix is about the root's digits less the block's, and the root of a
cube, fourth or fifth power has a third to a fifth of the power's digits (18 to 21 at
the lengths that matter, against 50 at A052099's a(10)). Sampled over 2,000
random blocks at each day-long length (a scratch script, exact powers of
each block's first and last root):

| line | block 10^10 | 10^9 | 10^8 | 10^7 | 10^6 | 10^5 |
|---|---|---|---|---|---|---|
| fourth powers, 72 digits: infeasible / sets a block / class-weighted passes | 29% / 2.41 / 0.80 | 45% / 1.39 / 0.46 | 60% / 0.83 / 0.28 | 72% / 0.55 / 0.18 | 81% / 0.29 / 0.10 | 86% / 0.21 / 0.07 |
| fifth powers, 91 digits | 2% / 7.9 / 1.15 | 5% / 5.7 / 0.82 | 12% / 3.9 / 0.57 | 26% / 2.7 / 0.38 | 33% / 2.0 / 0.28 | 43% / 1.4 / 0.20 |
| cubes, 55 digits | 69% / 0.60 / 0.20 | 82% / 0.30 / 0.10 | 89% / 0.18 / 0.06 | 94% / 0.08 / 0.03 | 97% / 0.03 / 0.01 | 99% / 0.02 / 0.006 |

A block whose prefix does not yet hold as many distinct digits as the
power's set allows admits several sets, and the tail filter is then the
union of their digits -- no filter at all. So the engine judges every
(block, set) PAIR (mode "set": one pass per set the block allows, with that
set's digits as the filter and its own classes mod 9), and its blocks are
smaller than a wheel cell. A thread's residue fixes its sub-block in every
cell, so the walk became LIST-DRIVEN: a device planner computes every
block's prefix from exact limb powers, and a counting sort lays out, per
(set, sub-block, class), the list of cells that warp walks. A052099's
census (blocks of 10^10, the union of its n-sets, classes mod 3) is the
same machinery with one configuration per block, and its four frozen
fingerprints reproduce bit for bit (BENCHMARKS.md).

**14.2 The class mod 9 is per set.** At fifth powers one set pins the root to
one class mod 9 (the map x -> x^5 is a bijection on the units mod 9); at
fourth powers to two (or to 0 mod 3); at cubes to one class mod 3.

**14.3 The model, corrected.** The design survey's whole-length expectations
used the density of the powers at the start of each length for the whole
length; the density falls as the root to the minus (exponent - 1), and
integrated over the length the expectations are about a third of the
survey's (fourth powers' 72-digit length 0.48, not 1.39; fifth powers'
77-digit length 1.00, not 3.08; their 91-digit length 2.62, not 8.04).
Gate M4 reproduces the survey's numbers in its own form and the
calibration quantiles it quoted (0.27, 0.91, 0.34). The low-digit factor
(14.6) is measured and NOT applied.

**14.4 The day-long filters (CLAUDE.md 3b), named from the model's clocks at
the rates measured on the engine's first form (benchmark classes, blocks
of 10^6 to 10^7):**

| term | line | rate (roots/s) | clock |
|---|---|---|---|
| A052093 a(12) | 72 digits | 7.2·10^13 | 1.7 h to sweep the whole length (P(term on it) 0.38) |
| A052093 a(13) | 78 digits | 7.2·10^13 | **2.2 days** for the whole length (P 0.43) |
| A054212 a(13) | 91 digits | 8.7·10^12 | 4.8 h median, 16 h P90 |
| A054212 a(14) | 98 digits | 1.3·10^13 | **1.9 days median** |
| A052071 a(11) | 55 digits | 1.3·10^15 | 3 minutes median |
| A052071 a(12) | 60 digits | 7.7·10^14 | 2.7 h median |

The first filters whose median clock is a day or more: **A052093 a(13)'s
78-digit length** and **A054212 a(14)'s 98-digit length**. Every
measurement from here on names one of them. After round 17, on rates
averaged over three windows of each line (they vary about 2x along a
line), their clocks are ~41 h (the 78-digit length swept whole, P 0.57) and
25 h median / 3.6 days P90: weighted by clock, the fourth powers' carries
the most, and the SCORE headline sits there (SCORE_5L holds the other).

**14.5 The census block size** (a census definition, so settled before any
fingerprint froze), paired and interleaved, three rounds each, benchmark
classes, K = 8:

| block | fifth powers, 98 digits | fourth powers, 78 digits | fifth, 91 | fourth, 72 |
|---|---|---|---|---|
| 10^8 | 0.72 | 0.66 | | |
| 10^7 | 1.00 (1.57·10^13 roots/s) | 1.00 (7.98·10^13) | | |
| 10^6 | 1.36 | 1.44 | 1.00 | 1.00 |
| 10^5 | 1.69 (1.24 over 10^6) | 1.59 (1.11 over 10^6) | 1.29 | 1.19 |
| 10^4 (wheel held to 7 digits) | 0.82 | 0.39 | | |

Taken: **census blocks of 10^5 roots on every same-frequency line**
(balanced_reference.SET_U). The planner's keys grow tenfold per digit of
block (2.5·10^8 at 3·10^13 roots of the 98-digit length), which round 16
then paid down. The floor stays at 27 digits (three base-10^9 limbs): a
fourth limb in the cheap pass would cost about what it saves at fifth
powers (stage 3 was 5-11% there, the cheap pass already 19% of stage 2's
instructions).

**14.6 The low-digit factor rho** (the share of residues mod 10^K whose
power's lowest K digits lie in a set, over the random share): material
(0 to 4.6 by set at fourth powers' six-digit sets), and it does NOT converge
with K -- 1.30, 1.38, 1.54 (mean over sets) at K = 6, 7, 8 for fourth powers,
because roots with a high 5-adic valuation end in fixed digit patterns.
Folded in at K = 6 it moved the 23 published same-frequency terms' mean
model quantile from 0.51 to 0.64 (a model running late; fourth powers
0.97, 0.86, 0.45, 0.99, 0.83, 0.55). Not applied (balanced_model.RHO_K = 0).

## Round 15 — stage 3 once per queue, not once per configuration

After 14.5 the fourth powers' stage 3 was 25% of the 78-digit sweep while
only 7·10^-5 of the points reached it: each of ~430 configurations a chunk
launched its own stage 3, and each launch scans all 256 queue partitions.
Stage 3 now runs once per queue-full; each entry finds its configuration
by a binary search over the chunk's key ranges (the keys are laid out
configuration by configuration). With round 14's blocks: **1.29x** at the
78-digit line, **1.05x** at the 98-digit line; the cumulative rates 1.64·10^14
and 2.69·10^13 roots/s (2.0x and 1.85x over round 14's start).

## Round 16 — the planner computes each sub-block's powers once

Phase split by ablation (full / no stage 3 / no walk / planner only,
interleaved): the planner was 32% at the 78-digit line, nearly all in its
kernels (two exact powers per sub-block, twice: the count pass and the
scatter pass). Two exact savings: a CELL prefilter (a sub-block's prefix
extends its cell's, so a cell whose prefix no set allows holds only
infeasible sub-blocks -- one test skips 1,000), and pass 0 keeps each
sub-block's present-digit mask for pass 1. **1.21x** at the 78-digit line
(planner 32% -> 19%), **1.04x** at the 98-digit line (9% -> 6%). Gates P2
(the planner's prefixes against the CPU engine on 7,753 blocks) and P3-P8
held.

## Round 17 — Nsight Compute on the walk, and two divisions removed

Stage 2 at the 98-digit line (a scratch harness, `ncu --kernel-name
regex:^stage2 --launch-skip 8 --launch-count 1 --set full`): IPC 2.74, issue
slots 65% busy, the ALU pipe at 68% of peak; 62 registers and 24 KB of
shared memory a block, each limiting it to 4 blocks a SM (67% occupancy);
stalls: wait 23%, not selected 22%, math-pipe throttle 20%, dispatch 13%.
The hot loop was **77 SASS instructions a step** (71% of those executed),
and the flush with its cheap pass 363 per 32 survivors (19%). The census
of the loop showed TWO 64-bit divisions by 10^8 a step (about 14
instructions each): the cell mod 10^K (a compare-subtract only at K = 9)
and the walk's multiply-mod. Now: the cell's is a compare-subtract at every
K >= 4 (the host keeps a chunk under 10^K cells), and the multiply-mod is
one 32-bit multiply-high on the product shifted to 32 bits, with at most
three corrections (the bound -- an undershoot of less than 2^shift/10^K + 2,
under 2.3 at every K -- derived on paper, emulated in Python with every
bound asserted at the extremes and 180,000 random values, gate P1); the
window's edges are two lane flags, and the loop counter 32-bit. **1.14x** at
both day-long lines: 3.20·10^13 roots/s at the 98-digit line, 2.26·10^14 at
the 78-digit line (2.2x and 2.8x over round 14's start).

## The phase split now, and the termination table (SCORE_5L: A054212 a(14), the 98-digit length, benchmark classes)

By ablation at 4·10^13 roots of the 98-digit line: wall 1.25 s, **3.20·10^13
roots/s**; stage 2 86% (the walk and the cheap pass in its flushes), stage 3
7%, the planner 6%, the host's configuration loop 1%. At the 78-digit
fourth-power line: stage 2 64%, stage 3 13%, planner 16%, host 7%.

| phase | share | verdict |
|---|---|---|
| stage 2, the walk | ~67% | Nsight Compute before round 17: ALU-bound at 68% of the pipe, IPC 2.74; round 17 removed ~27 of 77 instructions a step. Left, each priced and unbuilt: (a) a second Nsight pass on the new loop; (b) occupancy -- 62 registers and 24 KB a block hold it to 4 blocks a SM; a smaller survivor buffer or the 3x3-digit chunk table (2 KB) would admit more, untested; (c) a deeper wheel (K = 9): 0.7x of the points at seven-digit sets, but 5.4·10^7 entries a set, 26 GB for the 120 sets -- declined on memory (rebuilding per segment, ~15 ms a set, would cost ~2 s a segment) |
| stage 2, the cheap pass | ~19% | 363 instructions per 32 survivors; at seven-digit sets 5.8% of points survive eight digits. Its three truncated products each divide by 10^9 five times (the compiler's 64-bit sequences); the round-17 multiply-high form would cut those, est. <= 1.1x, unbuilt |
| stage 3 | 7% | one launch per queue-full (round 15); 1.4·10^-3 of points reach it at seven-digit sets, each recomputing its block's prefix (two powers) and its own power; a fourth cheap-pass limb (floor 36) priced as a wash (14.5) |
| planner | 6% (16% at the 78-digit line) | round 16; left: consecutive sub-blocks share boundary roots, so each boundary's power could be computed once (~2x on the planner), unbuilt |
| host | 1% (7%) | per-configuration Python (~430 configurations a chunk at fourth powers); unbuilt: one batched launch description |

**Declined, with prices:** the low-digit factor in the model (14.6);
blocks of 10^4 (0.39-0.82); K = 9 for mode "set" (memory, above). The
termination test is NOT passed: rows (a)-(c) of the walk and the cheap
pass's divisions are named levers, priced but not built in this session.

## Host paths priced (CLAUDE.md 5k)

* `[NEAR]` verification: the oracle's distance over every subset of the
  digits of the length's size (at most 252 subsets), ~1 ms; a few per line.
* a find's confirmations: the census block re-swept at another wheel depth
  (milliseconds) and the CPU engine over the 300,000 roots below it (mode
  "set"; ~1 s), once per term; declared slow by design.
* no rare fallback exists: every path is exact and bounded.

## Over-sweep (CLAUDE.md 5j)

As in rounds 0-13: a find re-sweeps its segment up to its root, so a line's
census ends exactly there; segments aim at 2 s of device time in mode "set"
(0.5 s in A052099's), so a find costs about 3 s of over-sweep.

## Bugs the gates caught (engine v3)

* A planner chunk shorter than a census block started the next chunk
  mid-block, and the device found each cell's block from the chunk's start
  (P6 at A052099's a(10) with chunks of 7 cells; P7 at a(8) with K = 5,
  where a block is 10^5 cells): chunks of mode "union" are whole blocks.
* Capping the wheel by the window's length let A052099's union mode fall to
  K = 1, where a block of 10^10 roots is 10^9 cells; the planner, starting at
  a block boundary, launched a thread for each (47 s for a 2,500-root window,
  and a gate that never finished): K never goes below the block's digits
  less three.
* The queue-overflow drill's queue was made so small that one launch's
  irreducible load overflowed it (every warp flushes at least once), and the
  redo loop halved its guard forever: the loop now raises past 4096 halvings,
  and the mode-"set" drill exercises the planner's key-buffer split instead.


---

# Engine v4: the a(14) filters (2026-11-30)

## Round 18 — the target moved; the planner, K = 9, and stage 2

**18.0 The target (CLAUDE.md 3b), named before anything was measured.** The
owner's campaigns of 2026-11-29/30 found A052093's a(8)..a(13), A054212's
a(11)..a(13) and A052071's a(10)..a(13), closing every filter rounds 14-17
measured at (the 78-digit fourth powers above all). The clock now sits at
the three a(14)s. Their law from model_results.json (and, for A052071 a(14),
past `TABLE_THROUGH`, from the same functions), and engine v3's rate on each,
measured as LINE AVERAGES -- many windows at uniformly random offsets over the
stretch the campaign has still to sweep, benchmark classes, the seconds per
root averaged -- because single windows misled here by up to 3x (the 84-digit
length ran 1.5-1.9·10^15 roots/s at two windows and 5.7·10^14 averaged over
40):

| term | line, stretch | P(term there) | v3 roots/s | v3 clock |
|---|---|---|---|---|
| A052093 a(14) | 84-digit length, swept WHOLE if not there (4.38·10^20 roots) | 0.50 | 5.67·10^14 | **215 h** |
| A052093 a(14) | 98-digit length, to P90 2.45·10^18 | 0.50 | 4.77·10^13 | 14.3 h |
| A054212 a(14) | 98-digit length, to the median 2.23·10^18 (P90 7.7·10^18) | 0.99 | ~2.9·10^13 | ~21 h |
| A052071 a(14) | 70-digit length, to the median 9.44·10^21 (P90 3.71·10^22) | 1.00 | 1.13·10^16 | **233 h** (P90 ~38 days) |

Named: **A052093 a(14)'s 84-digit length** (the largest clock of the
campaigns the owner will run; SCORE moves there) and the 98-digit lengths of
A052093 and A054212 a(14); the cubes' 70-digit length is a target on the
owner's terms -- A052071 is run again only if its median comes under two
days. New frozen shapes, frozen on engine v3 BEFORE this round changed it
and reproduced there at K = 8, 7, 6 (the cubes' at 8, 7): SCORE (the 84-digit
length at 2·10^20), SCORE_4L (A052093's 98-digit length at 9·10^17), SCORE_3X
(the cubes' 70-digit length at its median); the old SCORE is SCORE_4P.

**18.1 The phase split at the new filters (engine v3, ablations).** Single
windows first: the cubes' 70-digit length was **planner-bound, 77-86%**, with
stage 2 at 3-5%; the 84-digit length planner 25-29%, stage 3 24-31%, host
8-11%, stage 2 30-43%; both 98-digit lengths stage 2 87-92%. With CUDA events
around every kernel at the cubes: classify 29-52% and **52% of wall outside
any kernel** (per-chunk host work: four CSR tables, three limb arrays and a
digit table per configuration uploaded every chunk, five readbacks). Only
**0.05-0.5% of cells pass the cell prefilter** there (7.4-7.7% at the 84-digit
length), yet classify launched a thread for every sub-block of every cell:
the same launch with every cell rejected (a "ghost" copy, timing only) took
as long as the real one -- the planner's cost was threads reading a
rejection. Averaged over the 84-digit LINE, though, stage 2 was 80%: its slow
stretches are walk-bound.

**18.2 The planner's chunk, sized by its keys.** `CHUNK_CELLS` = 2^16 was a
constant priced at the 78-digit length. Fixed sizes, census identical on
every run: 2^18 / 2^19 / 2^20 cells = 1.77-1.98x / 2.07-2.35x / **2.27-2.62x**
at the cubes' 70-digit length (not plateaued), 1.34 / 1.46 / **1.54x** at the
84-digit length -- and 0.91-0.98x at the key-bound 98-digit and 78-digit
lengths, where the big first chunk overflowed the key buffer and was redone.
So the size is ADAPTIVE, per (line, wheel depth): it doubles after a whole
chunk with fewer than half of `KEY_TARGET` keys and halves above twice it, up
to `CHUNK_MAX`; an overflow halves it and redoes the chunk. Swept on one
engine (legs toggling the setting, so the wheel tables are shared),
consecutive segments: KEY_TARGET 2^24 / 2^25 / 2^26 = 0.935 / 1 / 1.044 at
the 84-digit length; 2^26 over 2^25 = 1.107 (fifth powers' 98) and 1.061
(fourth powers' 98); 2^27 over 2^26 = 1.069 and 1.034 -- taken, **KEY_TARGET
2^27 with KEYCAP 2^28** (a 1 GiB key buffer; a buffered survivor's key index
widened to 28 bits). CHUNK_MAX 2^24 over 2^22 at the cubes: 1.008 (a
plateau): **2^22**. (Two engines in one process are NOT a valid A/B at K = 9:
their wheel tables together page the card -- one such run read 1.446 for a
setting worth 1.107.)

**18.3 The cell list, and the host's per-chunk work.** `cellok` now LISTS the
cells that pass (and touch the window) with an atomic cursor, and classify
runs over the listed cells' sub-blocks only (codes[] indexed by the listed
thread); a window with none returns before classify. The per-line device
tables are uploaded once (an LRU of 16), a configuration's digit table once
per set, one bins buffer serves every line, and the two readbacks of a chunk
are one. With 18.2, over random windows of the cubes' 70-digit stretch to its
median (two seeds, 60 and 100 windows of 2·10^15): **11.97x and 8.61x**, 241 h
and 239 h to the median at v3 against 20.1 h and 27.7 h. At the 84-digit
length, the same: 1.25x (40 windows of 3·10^14) and 1.22x (24 of 1.5·10^15) --
walk-bound, as 18.1 said.

**18.4 K = 9 at the same-frequency lengths.** Round 14 had declined it on
memory, pricing every seven-digit set's wheel resident at once (26 GB). The
layouts' LRU holds only the sets a stretch of line uses. K ≤ the census
block's digits + 4 (10^4 sub-blocks a cell; the planner's work per root is
unchanged, since its threads are census blocks). Paired, census identical:
**1.265x** at the 84-digit length (12 windows), **1.154x** at the fifth
powers' 98-digit length and **1.275x** at the fourth powers' (2 stretches of
8 consecutive segments). Three things had to be fixed first:

* **Memory.** One engine's CuPy pool reached 15-20 GB of the 24 GB card at the
  98-digit lengths: a wheel build's temporaries (sorts, ranks, scatter
  indices: several times the table) stayed cached, and the kept tables pinned
  the pool's chunks so `free_all_blocks` could not return them. The kept
  tables are now allocated from the device directly (`using_allocator(None)`)
  and every build ends with `free_all_blocks`: the pool holds 3.1 GB (6 GB of
  tables outside it; 13.6 GB of the card free with the desktop's share).
* **Builds.** A K = 9 seven-digit wheel (3-7·10^7 residues) took ~65 ms to
  build: 20 ms to grow, 45 ms to lay out by an argsort with its gathers.
  Laid out instead by two atomic passes (count, then scatter into each
  group's padded run; a group's internal order never reaches the census) and
  grown with one sort rather than one a digit: **~18 ms** (10-28 ms by set).
* **Thrash.** Contiguous runs mostly build nothing (0 builds in 18 of 24
  consecutive segments at 10^18), but where a stretch uses more sets than the
  6 GB budget holds -- the fifth powers' 98-digit length near 1.9·10^18 uses
  ~45-66 sets, ~28 fit at K = 9, all fit at K = 8 (31 MB each) -- every chunk
  rebuilt what it evicted: 100-430 builds a segment and **3.6x SLOWER** than
  K = 8 (6.2·10^12 against 2.26·10^13 roots/s). Hence the **K = 9 back-off**
  (Engine.sweep): a K = 9 sweep is a probe; once its evicting builds pass 10%
  of its wall clock and 0.25 s, `_chunk` abandons it and the sweep is redone
  at K = 8 from its start; the line then runs K = 8 for 4 sweeps, doubling to
  256 while retries keep failing, and a clean K = 9 sweep resets it. In that
  stretch: 2.24·10^13 roots/s (0.99 of K = 8); at 10^18 the clean K = 9 rate
  stands. Gate P9 drills it (a table budget of one wheel: abandoned, redone at
  K = 8, the census of an ordinary sweep, the back-off counting down).

**18.5 Stage 2, profiled and rewritten for K = 9.** Nsight Compute on one
stage-2 launch at the fifth powers' 98-digit length, K = 9: IPC 2.71, issue
slots 68% busy, 58 registers, 24 KB of shared memory, 4 blocks a SM (both
limits), 62% occupancy. The SASS census: the walk's loop 50 instructions a
step plus 18 of loop overhead (the buffer-flush test merged into the loop
with its moves hoisted badly), of which ~6 a point for the window's edge
flags; and **the flush 31% of all instructions: ~758 per 32 survivors**,
because the cheap pass rebuilt each survivor's root in limbs (64-bit
divisions by 10^9) and raised it to the power mod 10^27. Three changes:

* **The binomial cheap pass at K = 9.** r = G·10^9 + l, so r^E mod 10^27 =
  l^E + E·l^(E-1)·G·10^9 + C(E,2)·l^(E-2)·G^2·10^18 (every later binomial term
  is a multiple of 10^27), and digits 18..26 -- all the cheap pass tests at
  K = 9 -- are (A2 + floor((B0·G0 + A1)/10^9) + B0·G1 + B1·G0 + C·G0^2) mod 10^9
  with G = G1·10^9 + G0, from five constants of the residue (A1, A2 the middle
  and top limbs of l^E mod 10^27; B0, B1 the limbs of E·l^(E-1) mod 10^18;
  C = C(E,2)·l^(E-2) mod 10^9). The walker's lane is carried in bits 58..62 of
  a buffered survivor, and the flush takes that lane's constants by shuffle.
  K < 9 keeps the general pass.
* **The window's two edge cells are tested in the flush**, once per survivor,
  not in the walk, once per point; the walk's loop is a plain loop with the
  flush out of line.
* A block none of whose warps has keys leaves before it loads the digit table.

Against v3 (separate stretches of consecutive segments, census identical):
**1.422x** at the fifth powers' 98-digit length (K = 9 alone was 1.154),
**1.593x** at the fourth powers' 98, **1.842x** at the 84-digit length. Then,
from the second profile (47 registers; ~13% of stall samples on the step that
consumed the just-loaded key, ~16% on the remainder's three dependent
corrections): keys loaded a warp at a time (32 per coalesced load, one
shuffle a step), and survivors of the cheap pass enqueued at once rather than
through a second buffer (4 KB less shared memory): 1.00x at SCORE_5L, 1.03x at
SCORE (separate processes, alternated; kept: no loss, less shared memory).

**18.6 The result** (score.py's frozen shapes, every fingerprint reproduced;
paired, interleaved, the baseline a copy of engine v3 in the same process):
SCORE (84-digit length) **1.637x**, SCORE_4L **1.766x**, SCORE_5L **1.809x**,
SCORE_3X **7.207x**. Over the lines (benchmark classes; baseline and v4
alternating per window):

| term, stretch | v3 | v4 | ratio |
|---|---|---|---|
| A052093 a(14), the 84-digit length whole (24 random windows of 1.5·10^15) | 215 h | **111 h** | 1.93 |
| A052093 a(14), the 98-digit length to P90 (16 windows of 7·10^13) | 14.3 h | **8.2 h** | 1.74 |
| A054212 a(14), the 98-digit length to the median (12 consecutive segments of 10^14 at each of 5·10^17, 1.2·10^18, 1.9·10^18, each engine in its own process: 1.33x, 1.69x, 1.14x) | ~21 h | **~16.6 h** | 1.29 |
| A052071 a(14), the 70-digit length to the median (50 random windows of 2·10^16) | 233 h | **19.2 h** (P90 ~76 h) | 12.1 |

The fifth powers' gain is the smallest: their 98-digit length has stretches
whose digit sets outgrow the K = 9 table budget, where the back-off holds them
at K = 8 (over random windows, which start every window cold, 1.185x).

Gates: score.py's 26 gates green and all fifteen fingerprints reproduced,
**SCORE 756,709** (3 min 38 s, the first run after the kernel edits);
`launch.py --selftest` 49 checks ALL GREEN (112 s), P9 the new one. Before
the round, on the same day: SCORE 253,888 on the 78-digit shape (now
SCORE_4P, 410,736 on v4) and 48 checks.

**Not done here (rule 0a):** the no-flags acceptance test of rule 5g -- each
family started fresh, the first `[STATUS]` lines read against these rates --
is the owner's, since it starts a campaign.

**18.7 The clocks re-measured by stretch (2026-12-01).** The owner's first
engine-v4 campaigns read 5.7·10^14 roots/s on A052093's 84-digit length (at
4.3-8.0·10^16 roots from its start) and 1.1·10^16 on A052071's 70-digit
length (at 3.6-3.9·10^18), with `[STATUS]` ETAs of 3.6 and 4.4 days to the
Q1 rungs, against the line averages of 18.6 (1.1·10^15 and 1.4·10^17).
Measured, with no campaign running:

- **The launcher loses nothing.** Replaying the 84-digit stretch the
  campaign had already swept (4.344-7.974·10^16, real classes, the
  launcher's own segment sizing: 2 s of device time, grown at most 4x) ran
  5.52·10^14 roots/s, the device 100% of wall. At the cubes' cursor the
  engine ran 8.3-8.5·10^15 (real classes), the campaign 1.1·10^16.
- **The start of every line is its slowest stretch.** A line starts at the
  smallest balanced power (a 1, a run of 0s, a run of 1s, then 2s, ...), so
  for a long way the powers' leading digits are mostly 0s and 1s, few block
  prefixes are ruled out by the planner, and the walk examines far more of
  each block. Further on the leading digits soon hold more distinct digits
  than a term may (six, for the cubes' five-digit sets), and whole
  stretches are ruled out with nothing to walk. Windows along the cubes'
  70-digit length ran from 5.4·10^15 to 1.4·10^19 roots/s; the median
  window was one of the empty ones, and the slowest tenth of the windows
  carried 51-58% of the time.
- **So 50 uniform windows were too few for the cubes** (18.6's 19.2 h).
  Re-measured by strata, uniform windows within each (benchmark classes;
  windows of 10^16 for the cubes, 5·10^14 for the fourth powers; one
  standard error, the strata's added in quadrature):

| stretch (roots from the line's start) | windows | mean rate | clock |
|---|---|---|---|
| A052071 a(14), 70 digits: 3.73·10^18 (the cursor) to 10^19 | 40 | 2.6·10^16 | 0.1 h |
| 10^19 to 10^20 | 60 | 5.5·10^16 | 0.5 h |
| 10^20 to 10^21 | 150 | 8.7·10^16 | 2.9 h ± 0.4 |
| 10^21 to 4.03·10^21 (Q1) | 400 | 9.9·10^16 | 8.5 h ± 0.9 |
| 4.03·10^21 to 9.44·10^21 (the median) | 400 | 1.25·10^17 | 12.0 h ± 1.3 |
| 9.44·10^21 to 3.71·10^22 (P90) | 400 | 1.22·10^17 | 63.1 h ± 6.2 |
| A052093 a(14), 84 digits: 8.72·10^16 (the cursor) to 10^18 | 60 | 5.7·10^14 | 0.4 h |
| 10^18 to 10^19 | 80 | 1.18·10^15 | 2.1 h ± 0.3 |
| 10^19 to 10^20 | 80 | 1.25·10^15 | 20.1 h ± 2.4 |
| 10^20 to 4.38·10^20 (the length's end) | 200 | 1.15·10^15 | 81.7 h ± 5.5 |

  The cubes: **12.0 h ± 1.0 to Q1, 24.0 h ± 1.7 to the median, 87 h ± 6 to
  P90** (18.6: 19.2 h and ~76 h). The 84-digit length: **104 h ± 6 whole**
  (18.6: 111 h), ~42 h to its Q1 at 1.79·10^20. At the cubes' cursor the
  real classes (one class mod 3 per digit set) ran 1.18x the benchmark
  classes (three classes mod 9), so the cubes' clocks may be that much
  long; on the 84-digit length the two agreed to 3%.
- **`[STATUS]`'s ETA extrapolated the current rate**, so at the start of a
  line it read the slowest stretch as the whole one: 4.4 days to the
  cubes' Q1 against 12 h, 3.6 days to the 84-digit Q1 against ~42 h. Fixed
  in 18.8.
- The launcher's segment sizing through the cubes' next stretch (benchmark
  classes, 3.7-7.0·10^18): 83 segments in 151 s, the longest 6.5 s, so the
  alternation of empty and slow stretches does not grow a segment past
  what one heartbeat interval holds there.

**18.8 The ETA from the line's work profile (2026-12-01; launcher and
model only, the engine untouched).** The owner asked for the `[STATUS]` ETA
to use a measured line average rather than the current rate. A table of
measured averages would go stale with every engine change and would not
exist for the lines the campaigns open next (CLAUDE.md 5b), so the average
is computed instead, from what fixes the engine's work: a census block's
work is set by the leading digits its powers share. The walk visits the
block's roots in the classes of every valid digit set holding those digits
(none more than n times), weighted by the share of their low digits that
are clean; the planner spends a classifier thread on every block of a cell
(10^K roots) whose shorter prefix some valid set allows. Both are counted
exactly over any stretch by digit DPs on the prefixes
(`balanced_model.work_cost`: the blocks per prefix from the stretch's root
density, a block's prefix length from its powers' span, shorter in the
share of blocks that straddle a boundary; pieces of 1% of the root,
memoized per line).

- **Fit** (the 13 strata of 18.7, ten contiguous profile windows, two
  contiguous stretches and the three real-class runs; both lines): the
  walk alone predicts seconds per root within 0.74-1.31 of the measured;
  with the threads, `seconds per root = 9.0e-9 x (walk + 0.0081 x
  threads)` within **0.89-1.19** on every stretch of both lengths, while
  the rate varies 25x. Fitted per line the threads' weight came out 0.0097
  and 0.0099 of the walk, so one constant serves the two. Random windows
  and contiguous segments read the same seconds per unit on the same
  stretch (4.05 vs 4.03 and 6.81 vs 6.65, ·10^-10): the drift from the
  start of a line to its bulk that the walk alone showed is the threads.
- **The fifth powers' 105-digit length** (A054212 a(15), where its campaign
  now is; six contiguous windows from 1.6·10^15 to 1.2·10^19 roots in):
  the rate varies 9x and measured over predicted stays 1.31-1.38 (1.57 at
  1.6·10^15). The shape holds; the scale is 1.33x, which the calibration
  below absorbs.
- **The ETA** (`launch.eta_seconds`): the profile from the cursor to the
  next rung times the seconds a unit of it has cost this run's own sweep of
  the line, from the first segment past the ramp (one at least half the
  2 s segment target) once that sweep has 20 s of wall clock; before that,
  or over a stretch the planner rules out whole (whose time is launch
  overhead, not work), engine v4's 9.0e-9. Mode "union" (A052099,
  complete) keeps the current-rate ETA. The segment loop only records
  (root, time) at each segment's end; the heartbeat's thread asks the
  model, at most 0.34 s for a line's first call and 5-40 ms after.
- **At the campaigns' cursors** (2026-12-01): A052071 a(14) Q1 **11.1 h**
  (was 4.4 d), A052093 a(14) Q1 **40 h** at the prior and 38 h calibrated
  on the replay of 18.7 (was 3.6-3.8 d), A054212 a(15) Q1 34.7 h at the
  prior; calibrated, ~54 h at first (its start runs 1.57x the prior)
  drifting toward ~46 h (1.33x in its bulk).
- **Gates:** M5 (balanced_model) -- the prefix DP and the alive-cell DP
  equal a direct count of every 5-digit string with caps binding (n = 2),
  the cost is additive over the memoized pieces, and the profile predicts 13
  of the measured stretches within 0.65-1.35 (0.89-1.18 on the day); the
  ETA drill (launch.py) -- a campaign at the owner's A052093 cursor prints
  the profile's ETA, the prior uncalibrated, its own seconds per unit after
  66 s, the prior again under 20 s, never the current-rate one. Bug found
  by the drill: a rung's depth reaches the model as a float, whose digits
  are not its value's ("1.79e+20"); `work_cost` takes integers.
  `launch.py --selftest` **51 checks ALL GREEN** (110 s); score.py's 27
  gates green and every fingerprint reproduced, SCORE 716,926 (the engine
  unchanged: the desktop's load, against 756,709 the day before).

## The phase split now, and the termination table (SCORE: A052093 a(14), the 84-digit length; line averages)

| line | planner | host | stage 2 | stage 3 |
|---|---|---|---|---|
| fourth powers, 84 (before 18.2's last step and 18.5's second) | 26% | 9% | 51% | 14% |
| fourth powers, 98 | 8% | 11% | 64% | 16% |
| fifth powers, 98 | 7% | 7% | 71% | 15% |

| lever | price | verdict |
|---|---|---|
| stage 3's block prefix from the planner (pass 0 already computes every listed sub-block's counts and tail: keep them, 8 bytes a sub-block, with a cell -> list-index map) | stage 3 recomputes two exact powers per entry, about half its work: ~1.07-1.08x at every day-long length; ~0.9 GB a chunk at the fifth powers' 98 | unbuilt, the next lever |
| the walk's remainder: a 64-bit multiply-high quotient instead of three dependent corrections | ~16% of stage-2 stall samples; est. <= 1.05x | unbuilt |
| a larger table budget, so the fifth powers' wide stretches stay at K = 9 | ~10-13 GB of tables for their 45-66 sets (half the card) for ~1.2x there | declined (CLAUDE.md 5f) |
| the planner's sub-block powers by forward differences along a cell | 2 exact powers per listed sub-block; parallelism falls to one thread per cell | unbuilt |
| a larger CHUNK_MAX | 1.008 at 2^24 | declined |

The termination test is NOT passed: the first two rows are priced, unbuilt.

## Host paths priced (CLAUDE.md 5k), round 18

* A K = 9 probe the back-off abandons: at most its first 0.25 s plus 10% of
  its time, and probes in a thrashing stretch fall to one in 256 sweeps.
* A wheel build: 10-28 ms (K = 9), run at most once per set while the set
  stays resident; a cold start builds the stretch's sets once.
* No new fallback: every path is exact and bounded.

## Over-sweep (CLAUDE.md 5j)

Unchanged: segments still aim at 2 s of device time and a find re-sweeps its
segment to its root. The chunk is not a coverage unit (the census does not
depend on how a sweep is cut, P6).

## Bugs the gates caught (engine v4)

* P6's small engine had an 8,192-key buffer, which one K = 9 cell (10^4
  sub-blocks) can exceed: the drill raised "one cell exceeds the planner's
  key buffer" where it used to split. Production is safe (a cell holds at
  most 10^4 x 252 sets x 9 classes = 2.3·10^7 keys, under 2.7·10^8); the
  drill's buffer is 2^17.
* P3: the wheel scatter passed a mode-"union" census block (10^10 roots) as a
  32-bit argument; it is unused without sub-blocks and is passed as 1 there.
* A `%` in a kernel comment broke the source's %-formatting (caught on the
  first compile).

## Paused (2026-12-01): the campaigns, and what a resumption starts with

**What the campaigns found.** The owner's campaigns of 2026-11-29 to
2026-12-01 found fifteen terms (RESULTS.md):

* A052093's a(8)..a(13), all on engine v3;
* A054212's a(11)..a(14), the last on engine v4;
* A052071's a(10)..a(14), the last on engine v4.

They were paused at A052093's a(14), 8.72·10^16 roots into its 84-digit
length, and at the a(15)s of A054212 (1.40·10^15 roots into the 105-digit
length) and A052071 (1.77·10^20 into the 75-digit one). The checkpoints'
clocks were 20.8 h, 14.3 h and 7.8 h.

**Engine v4 is the engine at the pause.** Round 18.8's battery stands:
`launch.py --selftest` 51 checks, score.py's 27 gates, SCORE 716,926. No
code changed after it.

**The target has moved again (CLAUDE.md 3b).** At the cursors, the work
profile at engine v4's prior (`balanced_model.work_cost` x `WORK_PRIOR_S`,
measured 2026-12-01 in a scratch harness importing the model and the
oracle) gives:

| term, length | Q1 | median | P90 | to the length's end |
|---|---|---|---|---|
| A052093 a(14), 84 digits (P 0.50 the term is there) | 40 h | 95 h | — (on the 98-digit length: 8.2 h more, 18.6) | 96 h (18.7's strata: 104 h) |
| A054212 a(15), 105 digits | 35 h | 81 h | 266 h | 969 h |
| A052071 a(15), 75 digits | 130 h | 312 h | 1,052 h | 4,711 h |

The fifth powers' 105-digit length ran 1.33x the prior in 18.8, which puts
A054212 a(15)'s median near 108 h. The prior has not been measured on the
cubes' 75-digit length.

So by rule 3b the long filters of a resumption are those three lengths, with
the cubes' 75-digit length carrying the most clock. The owner runs the cubes
again only if their median is under two days (18.0), and at about 13 days it
is not.

**Owed before a resumption hunts there:**

* The headline shape still sits at A052093 a(14)'s 84-digit length.
  Neither a(15) length has a frozen shape, a phase split or a measured line
  average.
* Rule 5g's pricing at the two a(15) lengths, as round 18 did at the a(14)s:
  line averages by strata, and the constants (`KEY_TARGET`, `CHUNK_MAX`, the
  K = 9 table budget) re-swept there.
* Then the two priced levers of round 18's table:
  * stage 3's block prefix from the planner, ~1.07-1.08x at every day-long
    length;
  * the walk's remainder from a 64-bit multiply-high, at most ~1.05x.

  Both remain unbuilt.

**Not done: an independent re-sweep of the same-frequency finds.** RESULTS.md
prices it. A052099's harness would take weeks to years over the
campaigns' 1.5·10^19, 2.2·10^18 and 7.4·10^20 roots. Seven finds lie within
3·10^15 roots of their n's first length, the scale that harness swept in
minutes, so a version generalized to cubes, fourth and fifth powers could
check those.
