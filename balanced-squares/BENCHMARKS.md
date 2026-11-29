# BENCHMARKS — balanced-squares (A052099)

> **Authorship disclaimer:** As with the rest of this project, this
> document and the code it describes were authored by **Claude
> (Anthropic's AI)** at the repository owner's direction.

`python score.py` prints a SCORE only if every gate is green and all four
frozen shapes reproduce their fingerprints. The unit is 10^9 roots per
second: roots of the line covered, whether examined or skipped (so a skipped
infeasible block counts at its full width, as it does in the campaign). One
RTX 4090.

## The frozen shapes

No shape can hold a term (CLAUDE.md 0a): a(9) and a(10)'s shapes sweep the
benchmark class — the roots 1 mod 3 of a window inside the real search,
which cannot square to a term because a term's root is 0 mod 3 there — and
a(8)'s sits below its start (README, "The benchmark class").

| shape | window (offsets from the start's root) | configuration | fingerprint (frozen 2026-11-29, engine v2) |
|---|---|---|---|
| **SCORE** | a(10), [2·10^14, 4·10^14), class 1 | 0, 1, 2 exhausted, tails of 60-65 digits: a(10)'s whole search | count 104, checksum 8034690221294951377716616109044231781880282554222019250190873 |
| SCORE_A9 | a(9), [10^12, 2.1·10^13), class 1 | 0, 1, 2 exhausted: a(9)'s first 3.3·10^13 roots | count 79, checksum 26991962614339 |
| SCORE_A9B | a(9), [4·10^13, 6·10^13), class 1 | mostly 0 and 1 exhausted with one more 2 allowed, some blocks 0, 1, 2: a(9)'s long stretch | count 83, checksum 6465364971497830805804118683971146181359 |
| SCORE_A8 | a(8), [−3·10^12, 0), class 0 | below the start: mostly infeasible blocks (a check of the opening) | count 56, checksum 6427752177035961102173973451969227302431171164806914832399558 |

A fingerprint is the window's census as tagged integers: for each clean
depth from 24 up, the count and the xor of the root offsets; the fully clean
count; the distance histogram; and the squares at distance 0 or 1. Before
each freeze every shape was reproduced at wheel depths 9, 8 and 7 (different
tables, different launch geometry): identical. SCORE_A9B was re-frozen when
the clean depth began to end at a second one-left digit (OPTIMIZATION_LOG.md
round 3); the other three shapes hold no block with a one-left digit and did
not move.

## Ledger

| date | engine | change | SCORE | A9 | A9B | A8 |
|---|---|---|---|---|---|---|
| 2026-11-29 | v1 | first gated engine; shapes below the starts, census blocks 10^12-10^13 (retired with them) | 25,668 | 18,846 | 1,951 | 902 |
| 2026-11-29 | v2 | census blocks 10^10, runs of feasible blocks, stage 2.5, no host sync between launches; new shapes in the benchmark class | 65,830 | 43,069 | 12,509 | 67,632 |
| 2026-11-29 | v2 | one-left digits in the clean depth and the filters (A9B re-frozen) | (unchanged) | (unchanged) | +37% fewer stage-3 roots | (unchanged) |
| 2026-11-29 | v2 | stage 2.5 per configuration; queue 2^28 entries, guard 0.6; 4+5-digit chunk test; paired walk | 98,152 | 67,629 | 27,021 | 90,543 |
| 2026-11-29 | v2 | stage 3's cheap pass and warp compaction; block configuration cached and uploads batched; host chunks overlapped with the device; the cheap pass moved into stage 2's flushes | **156,193** | 101,786 | 39,797 | 124,444 |

The v1 and v2 rows are on different shapes and different census
definitions, so they cannot be compared by one paired run (Rule 4); the
components were each measured paired and interleaved, and multiply to the
v2 engine's figures (OPTIMIZATION_LOG.md: 2.6x and 1.5x in round 1 on the v1
shapes; the block size priced at 2.2x and 3.4x of work in round 2; 1.064x,
1.21x, 1.106x and 1.027x at SCORE in rounds 4-6; 1.20x, 1.044x, 1.047x and
1.191x in rounds 7, 8, 10 and 11).

## Wall clock at the scored rates

At the model's quantiles (README, "The model"), sweep time only:

| term | rate (roots/s) | median | P90 |
|---|---|---|---|
| a(8) | 1.7·10^12 to 5·10^12 (estimated: no term-free window; OPTIMIZATION_LOG.md) | 0.6-1.9 s | 2-6 s |
| a(9) | 1.0·10^14 for its first 3.3·10^13 roots, then 4.0·10^13 | 1.3 s | 3.8 s |
| a(10) | 1.56·10^14 | 3.5 s | 12.8 s |

Plus the canary prelude (a(2)..a(7) from their starts: about 1 s) at every
campaign start, the kernels' first compile (once per machine, cached by
CuPy; a(10)'s whole P90 range meets two kernel configurations, a(9)'s
three); the model's tables are precomputed in model_results.json (startup
1.6 s in all, the prelude included).

## The campaign against these rates (2026-11-29)

The owner's campaign found a(8), a(9) and a(10) in 29.2 s of clock in all.
That covers 2.69·10^15 roots of line, the canary prelude and the nine
confirmation legs. At the rates above the plan was 28 to 32 s, made up of:

* the startup with the prelude, 1.6 s;
* a(8), 1.8–5.3 s, its rate bracketed;
* a(9), 6.2 s;
* a(10), 15.4 s;
* about a second of confirmations for each find.

Between the evidence records' write times, which have one-second resolution
and include each find's confirmations, a(9)'s line took 9 s and a(10)'s
14 s. **The campaign ran at its benchmark rates.** The method and the clocks
are in RESULTS.md, "The campaign against its rates". The engine is final:
the entry is complete, so nothing further will be optimized or scored here.

## The host side

The device is the only side that sweeps: the host derives each census
block's prefix configuration (3.3 µs a block, overlapped with the device in
chunks of 1,024 blocks), packs the launches, and handles the squares listed
at distance 0 or 1 — a few dozen a term, each verified by the oracle in
microseconds. Measured at SCORE: 99.1% of wall clock in the two kernels
(OPTIMIZATION_LOG.md round 11). There is no classification pool to size
(CONVENTIONS.md, "Sizing a hunt"): a find's confirmations take about a
second, once per term, and run in-process.
