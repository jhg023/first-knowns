# BENCHMARKS — balanced-squares (A052099; A052093/A052094, A054212/A054213, A052071/A052072)

> **Authorship disclaimer:** As with the rest of this project, this
> document and the code it describes were authored by **Claude
> (Anthropic's AI)** at the repository owner's direction.

`python score.py` prints a SCORE only if every gate is green and all fifteen
frozen shapes reproduce their fingerprints. The unit is 10^9 roots per
second: roots of the line covered, whether examined or skipped. One RTX 4090,
with the desktop's ordinary background load (15-40% utilization at idle on
the day of these measurements).

## The frozen shapes

No shape can hold a term (CLAUDE.md 0a): every same-frequency shape and
A052099's a(9) and a(10) shapes sweep the benchmark classes — in every pass
(block, digit set), as many classes mod 9 OUTSIDE the set's own; a term with
that set has its root in the set's classes, and no other set's pass can list
it — and A052099's a(8) shape sits below its start (README, "The benchmark
classes").

| shape | line, window (offsets from the line's start root) | frozen | fingerprint (count, checksum) |
|---|---|---|---|
| **SCORE** | A052093 a(14), the 84-digit length, [2·10^20, 2·10^20 + 3·10^15) | 2026-11-30, v3 (K = 8, 7, 6) | 71, 8004666921341762781 |
| SCORE_4L | A052093 a(14), the 98-digit length, [9·10^17, +3·10^13) | 2026-11-30, v3 (K = 8, 7, 6) | 113, 4820814132776970826627587688858092499883935150729009897744823 |
| SCORE_3X | A052071 a(14), the 70-digit length, [9.4·10^21, +3·10^16): its model median | 2026-11-30, v3 (K = 8, 7) | 35, 68988392042324978 |
| SCORE_4P | A052093 a(13), the 78-digit length, [6·10^18, 6·10^18 + 2·10^14): the headline of rounds 14-17 | 2026-11-29, v3 | 69, 4820814132776970826625886277023487807566615896158170507345334 |
| SCORE_5L | A054212 a(14), the 98-digit length, [2·10^18, +3·10^13) | 2026-11-29, v3 | 111, 15404243962984169099 |
| SCORE_5M | A054212 a(13), the 91-digit length, [1.5·10^17, +2·10^13) | 2026-11-29, v3 | 114, 11248566309812931928802581987928082617705474123550885231794548 |
| SCORE_4M | A052093 a(12), the 72-digit length, [2·10^17, +10^14) | 2026-11-29, v3 | 64, 6427752177035961102172272040134622610113841304766120146796648 |
| SCORE_3L | A052071 a(12), the 60-digit length, [7·10^18, +10^15) | 2026-11-29, v3 | 33, 4820814132776970826625886277023487807566619140705732233625315 |
| SCORE_4O | A052093 a(8), the 48-digit length, [10^11, 3·10^11): the fourth powers' opening | 2026-11-29, v3 | 68, 6427752177035961102174994299069990117821544165555050212937915 |
| SCORE_5O | A054212 a(11), the 77-digit length, [3·10^14, +10^13): the fifth powers' opening | 2026-11-29, v3 | 119, 3062541302288446171179085139148814921989 |
| SCORE_3O | A052071 a(10), the 50-digit length, [2·10^15, 2.5·10^15): the cubes' opening | 2026-11-29, v3 | 46, 9641628265553941653256876789550789692085184143475659172175553 |
| SCORE_A10 | A052099 a(10), [2·10^14, 4·10^14), class 1 mod 3 | 2026-11-29, v2 | 104, 8034690221294951377716616109044231781880282554222019250190873 |
| SCORE_A9 | A052099 a(9), [10^12, 2.1·10^13), class 1 mod 3 | 2026-11-29, v2 | 79, 26991962614339 |
| SCORE_A9B | A052099 a(9), [4·10^13, 6·10^13), class 1 mod 3 | 2026-11-29, v2 | 83, 6465364971497830805804118683971146181359 |
| SCORE_A8 | A052099 a(8), [−3·10^12, 0), below the start | 2026-11-29, v2 | 56, 6427752177035961102173973451969227302431171164806914832399558 |

A fingerprint is the window's census as tagged integers: for each clean
depth from the floor up, the count of pairs and the xor of (offset +
mask(set) · XOR_MIX); the fully clean count; the distance histogram; and the
pairs at distance 0 or 1. Every same-frequency shape was reproduced at wheel
depths 8, 7 and 6 before it was frozen (different tables, different launch
geometry): identical. A052099's four were frozen on engine v2 (census blocks
of 10^10, every shape reproduced at wheel depths 9, 8 and 7) and **engine v3
reproduces them bit for bit**.

**The headline moved** (CLAUDE.md 3b, OPTIMIZATION.md §2.13): A052099 is
complete, and SCORE now sits at the filter that carries the campaigns'
longest clock, the fourth powers' 78-digit length (OPTIMIZATION_LOG.md 14.4).
A052099's old SCORE shape is SCORE_A10. The two cannot be compared by one
paired run: they are different lines and different census definitions.

**It moved again on 2026-11-30** (round 18): the owner's campaigns found the
a(13)s, and the longest clock of the campaigns to come is A052093 a(14)'s
84-digit length (215 h to sweep whole at engine v3, P 0.50 the term is
there). SCORE sits there now; the 78-digit shape is SCORE_4P. The three new
shapes were frozen on engine v3 before round 18 changed it, and engine v4
reproduces them and every older shape. Paired and interleaved (engine v3 a
copy in the same process, three runs each, every fingerprint checked):

| shape | engine v3 | engine v4 | ratio |
|---|---|---|---|
| SCORE (A052093 a(14), 84 digits) | 4.41·10^14 | 7.22·10^14 | **1.637** |
| SCORE_4L (A052093 a(14), 98 digits) | 2.51·10^13 | 4.43·10^13 | **1.766** |
| SCORE_5L (A054212 a(14), 98 digits) | 3.85·10^13 | 6.97·10^13 | **1.809** |
| SCORE_3X (A052071 a(14), 70 digits) | 8.87·10^15 | 6.39·10^16 | **7.207** |

A shape is one window. The campaigns' clocks come from line averages
(OPTIMIZATION_LOG.md 18.6): 1.93x on the 84-digit length, 1.74x on the fourth
powers' 98, ~1.29x on the fifth powers' 98 (whose wider stretches fall back
to eight-digit wheels) and 12.1x on the cubes' 70.

## Ledger

| date | engine | change | SCORE (78-digit fourth powers) | 5L | A10 |
|---|---|---|---|---|---|
| 2026-11-29 | v1 | first gated engine (A052099 only) | — | — | 25,668 |
| 2026-11-29 | v2 | A052099's campaign engine (rounds 2-13) | — | — | **156,193** (its final) |
| 2026-11-29 | v3 | the same-frequency engine: per-(block, set) passes, the device planner, list-driven walk; census blocks of 10^6-10^7 (round 14's first form) | ~80,000 (8.1·10^13 roots/s, measured, not frozen) | ~14,500 | 68,200 |
| 2026-11-29 | v3 | census blocks of 10^5 (14.5), stage 3 once per queue (15) | ~164,000 | ~26,900 | |
| 2026-11-29 | v3 | the planner's cell prefilter and kept masks (16) | ~198,000 | ~28,000 | |
| 2026-11-29 | v3 | the walk's two 64-bit divisions removed (17); shapes frozen | 205,872 (first scored run) | 31,543 | 72,577 |
| 2026-11-29 | v3 | the headline moved to this shape; final score.py run | **226,703** | 34,249 | 71,146 |
| 2026-11-30 | v3 | the same tree, rerun before round 18 (the baseline of the next rows) | 253,888 | 38,452 | 79,808 |

From round 18 the headline is the 84-digit length (A052093 a(14)); the
78-digit shape keeps its own column as SCORE_4P:

| date | engine | change | SCORE (84-digit fourth powers) | 4P | 5L | 3X | A10 |
|---|---|---|---|---|---|---|---|
| 2026-11-30 | v3 | the a(14) shapes frozen (paired harness's v3 rates) | ~441,000 | 253,888 | 38,452 | ~8,870,000 | 79,808 |
| 2026-11-30 | v4 | round 18: chunks sized by their keys, the cell list, cached tables, K = 9 with its back-off, the binomial cheap pass, the walk's loop; first scored run | **756,709** | 410,736 | 70,537 | 65,309,463 | 101,587 |
| 2026-12-01 | v4 | round 18.8: the `[STATUS]` ETA from the work profile (launcher and model only, the engine unchanged); the last scored run before the pause; only its SCORE was recorded | 716,926 (the desktop's load) | — | — | — | — |

The rows before the freeze are the paired, interleaved ablation harness's
rates on the same windows (OPTIMIZATION_LOG.md rounds 14-17), not score.py
runs. A052099 runs at about half its v2 rate on v3 (one-left digits are
filtered loosely in stage 2 and exactly in stage 3; stage 2.5 is gone); it is
complete, so only score.py's time pays for it.

**Paused 2026-12-01.** The campaigns stopped with engine v4 as it stands
above: A052099 complete, and the same-frequency entries paused at A052093's
a(14) and the a(15)s of A054212 and A052071. The headline shape still sits
at A052093 a(14)'s 84-digit length. At the pause, the work-profile clocks
from the cursors (README, "At the pause") are:

* about 4 days to the end of that length;
* a median of about 4.5 days on A054212 a(15)'s 105-digit length;
* a median of about 13 days on A052071 a(15)'s 75-digit length.

Neither a(15) length has a frozen shape. Where the headline should sit
(CLAUDE.md 3b) and the pricing at those lengths (5g) are the first work of a
resumption (OPTIMIZATION_LOG.md, "Paused").

The scored rates of every shape, 2026-11-30 (score.py, three runs each;
engine v3 the run before round 18, engine v4 after it, both the same day):

| shape | engine v3 | engine v4 |
|---|---|---|
| SCORE (A052093 a(14), 84 digits) | (4.41·10^14, paired) | 7.57·10^14 |
| SCORE_4L (A052093 a(14), 98 digits) | (2.51·10^13, paired) | 4.63·10^13 |
| SCORE_3X (A052071 a(14), 70 digits) | (8.87·10^15, paired) | 6.53·10^16 |
| SCORE_4P (A052093 a(13), 78 digits) | 2.54·10^14 | 4.11·10^14 |
| SCORE_5L (A054212 a(14), 98 digits) | 3.85·10^13 | 7.05·10^13 |
| SCORE_5M (A054212 a(13), 91 digits) | 1.44·10^13 | 1.51·10^13 |
| SCORE_4M (A052093 a(12), 72 digits) | 1.75·10^14 | 2.46·10^14 |
| SCORE_3L (A052071 a(12), 60 digits) | 2.71·10^15 | 7.38·10^15 |
| SCORE_4O (A052093 a(8), 48 digits) | 5.43·10^12 | 6.49·10^12 |
| SCORE_5O (A054212 a(11), 77 digits) | 6.82·10^12 | 7.86·10^12 |
| SCORE_3O (A052071 a(10), 50 digits) | 6.39·10^14 | 1.59·10^15 |
| SCORE_A10 / A9 / A9B / A8 | 7.98·10^13 / 4.56·10^13 / 9.38·10^12 / 5.25·10^13 | 1.02·10^14 / 6.20·10^13 / 1.06·10^13 / 6.21·10^13 |

**Rates vary along a line** by 2-3x (the prefix's digit structure moves
with the leading digits): the 84-digit length ran 1.5-1.9·10^15 roots/s at
two windows and 5.7·10^14 (engine v3) averaged over 40; the cubes' 70-digit
length runs from 5·10^15 roots/s to 1.4·10^19 (stretches the planner rules
out whole), and the start of every line is its slowest stretch. Since round
18 the clocks in the README are line averages: windows at random offsets
over the stretch a campaign still has to sweep, seconds per root averaged --
since 18.7 hundreds of them, by strata of the line (for the fifth powers'
98-digit length, long runs of consecutive segments, since its rate there
depends on which wheels are resident).

## The host side

The device is the only side that sweeps: the planner (block prefixes,
counting sort) runs on the device; the host derives the configurations of a
chunk from one readback, launches a stage 2 per configuration and a stage 3
per queue-full, and verifies the pairs listed at distance 0 or 1 with the
oracle. Averaged over the day-long lengths the host's share is 7-11% of wall
clock (OPTIMIZATION_LOG.md, round 18's phase split), most of it per chunk,
which is why a chunk is now sized by its keys. There is no classification
pool to size.

**Device memory** (CLAUDE.md 5f): a 1 GiB key buffer and a 2 GiB stage-3
queue, at most 6 GiB of laid-out wheels (allocated outside CuPy's pool) and
~0.5 GiB of planner buffers: about 10 GiB at the 98-digit lengths, against
~3.6 GiB at engine v3; 13.6 GiB of the 24 GiB card stayed free with the
desktop's share in round 18's measurements.
