# OPTIMIZATION_LOG — balanced-squares (A052099)

> **Authorship disclaimer:** As with the rest of this project, this
> document and the code it describes were authored by **Claude
> (Anthropic's AI)** at the repository owner's direction.

Every attempt, its measurement and its verdict, the rejects included, in
the order they were made on 2026-11-29. All timings are on one RTX 4090
with the desktop's ordinary background load; every A/B was paired and
interleaved (OPTIMIZATION.md Rule 3) with the census fingerprint checked on
every run, and every ratio names its window. Harnesses lived in the session
scratchpad (CLAUDE.md rule 9); each is described well enough to rewrite.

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
