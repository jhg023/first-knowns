# Benchmarks — doubling-ladders

> **Authorship disclaimer:** every line of code and documentation in this
> project was authored by **Claude (Anthropic's AI)** at the repository
> owner's direction.

`python score.py` prints a SCORE only when every gate is green and all
frozen benchmark shapes reproduce their work fingerprint (survivor count
and xor of the surviving terms). The rate is line of the term per second —
X/s on A069179, m/s on A066081, and p(1)/s, p/s, a(n)/s, k/s on the four
entries of other bases (their own section below) — divided by 10⁶. The
shapes are score.py's:
the headline at A069179's day-long filter n = 10 (CLAUDE.md 3b), A066081's
day-long filter n = 10 (B10), both openings (S7, B9), the promotions (S8,
S9) and the filter after a(10) on each (S11, B11) — the n = 10 shapes on
planner p2's three-class wheel (the first sixteen launches of the FIRST
class, the line divided by the three classes a unit of it needs; the first
window of the 7.86×10²⁴ period holds the a(9) median the line opens at),
with planner p1's n = 10 shapes kept beside them as SCORE_P1 and B10_P1
(OPTIMIZATION.md Rule 4) — and three anchors with
no Fermat stage (a two-level and a one-level wheel that must return the
identical fingerprint over the same window, and a filter with many
survivors per unit of line). Each campaign shape is 16 launches of the
segment at the shape's height — or the whole segment where the planned
engine fits it in fewer launches, as at S7 — at a launch decomposition and
width PINNED with the fingerprint (score.py's SHAPE_TCHUNK), so a later
planner cannot move the workload. A shape's rate includes the unpipelined
first launch of its sweep, so it reads a few percent under a steady-state
A/B at the same filter; the paired ratios in OPTIMIZATION_LOG.md are the
engine's record (OPTIMIZATION.md Rule 4).

## The ledger

| date | engine | SCORE | S7 | S8 | S9 | S11 | B9 | B10 | B11 | note |
|---|---|---|---|---|---|---|---|---|---|---|
| 2026-10-26 | v1, planner p1 (round 0) | **7,213,705,529,805,043** | 10,663,754,969,330 | 85,622,831,107,942 | 1,450,659,701,570,451 | 62,652,303,631,119,928 | 1,357,436,645,040,116 | 6,656,564,632,501,637 | 62,667,587,795,030,744 | `python score.py`, exit 0, 30 gates green, every fingerprint reproduced (medians of 3 runs after a warm one), 2 min 19 s; anchors SCORE2L 2,549,390, SCORE1L 11,283,939, SCORE6 1,990,060; `launch.py --selftest` 57/57 green in 148 s. The engine as inherited from cyclotomic-ladders (its v2, planner p2), no constant re-swept here yet |
| 2026-10-27 | v1, round 1 constants (BIT_SURV 0.0043, TAIL_ROUND_DROP 0.5, wide launch 2^38) | **7,775,214,589,057,801** | 12,373,555,043,258 | 94,032,679,690,968 | 1,471,088,745,702,385 | 71,228,811,252,781,392 | 1,308,593,464,241,406 | 7,930,283,448,712,790 | 71,352,321,204,328,384 | `python score.py`, exit 0, 30 gates green, 2 min 50 s; anchors SCORE2L 1,916,125, SCORE1L 10,161,752, SCORE6 1,975,333 (the anchors sit at n = 3 and 4, where the deeper window costs; they are anchors, not campaign filters). The paired ratios behind the row are OPTIMIZATION_LOG.md round 1's: 1.124 at A069179 n = 10 and 1.121 at A066081 n = 10 steady-state, which a shape of sixteen 50 ms launches with the first unpipelined under-reads; 1.179 / 1.045 / 1.031 at A069179 n = 7 / n = 9 / A066081 n = 9 on the window depth alone. The wide shapes' fingerprints re-frozen with the launch size (the stream is unchanged; the window sixteen launches cover doubled) |

| 2026-10-27 | v1, planner p2 (round 3: the three-class wheel with 67 at n = 10 of both families) | **9,426,820,758,855,676** | 11,039,308,870,680 | 89,300,245,586,209 | 1,415,217,402,209,131 | 67,504,642,839,069,056 | 1,307,559,488,208,862 | 9,418,244,819,928,710 | 67,719,882,158,030,704 | `python score.py`, exit 0, 31 gates green, 2 min 42 s; planner p1's n = 10 shapes in the same run, SCORE_P1 7,517,009,183,999,408 and B10_P1 7,504,554,886,013,020 (1.254x and 1.255x in the shapes' own reading, the first launch unpipelined); anchors SCORE2L 1,957,814, SCORE1L 13,059,092, SCORE6 2,183,603; `launch.py --selftest` 58/58 green in 172 s. The paired ratios behind the row are OPTIMIZATION_LOG.md round 2's: 1.29x at 224 periods on both n = 10 filters (1.24x at 256), the A/A arms at 1.00; the other shapes are unchanged and read within the desktop's ±10% |

| 2026-11-15 | v1, planner p2, launcher with the window cap (round 5; no kernel changed) | **9,549,778,016,038,040** | 10,318,158,811,668 | 94,472,709,553,260 | 1,430,854,741,365,031 | 72,485,695,982,993,520 | 1,386,445,258,184,875 | 10,068,251,809,646,522 | 72,769,986,910,256,096 | `python score.py`, exit 0, 31 gates green, every fingerprint reproduced; SCORE_P1 7,498,567,628,668,561, B10_P1 7,481,117,978,831,560; anchors SCORE2L 1,896,981, SCORE1L 12,300,088, SCORE6 1,334,815; `launch.py --selftest` 60/60 green in 183 s. The engine is round 3's: these readings are the desktop's ±10% of that row. The change is the launcher's window cap (DBL-010), which moves no rate; it cuts the expected over-sweep at A066081 n = 10 from 22.6 h to 15.1 h |

| 2026-11-15 | v1, planner p2, the small window on the two-period all-quads table (round 6) | **10,521,190,890,147,834** | 11,851,213,024,584 | 99,867,686,710,496 | 1,563,097,781,619,729 | 72,378,446,474,115,360 | 1,457,567,436,500,847 | 10,481,840,335,112,408 | 72,302,634,186,639,952 | `python score.py`, exit 0, 31 gates green, every fingerprint reproduced; SCORE_P1 8,143,253,810,230,259, B10_P1 8,221,479,351,588,863; anchors SCORE2L 1,964,134, SCORE1L 12,901,756, SCORE6 2,153,460; `launch.py --selftest` 60/60 green in 174 s. The paired ratios behind the row are OPTIMIZATION_LOG.md round 6's: 1.051 at A066081 n = 10 and 1.052 at A069179 n = 10 steady-state, 1.04-1.08 at the n = 7, 8, 9 openings, 1.012 at both n = 11; the stream is unchanged |

| 2026-11-21 | v1, planner p2, the folded rounds on the inverse product (round 7: `ROUND_HASH`) | **11,145,909,551,357,014** | 12,922,761,235,658 | 99,900,675,665,487 | 1,566,168,445,359,713 | 76,630,185,674,492,464 | 1,464,041,559,543,518 | 10,664,018,099,206,178 | 77,868,007,455,843,168 | `python score.py`, exit 0, 32 gates green (G25 new), every fingerprint reproduced; SCORE_P1 8,778,867,244,783,196, B10_P1 8,770,474,934,766,184; anchors SCORE2L 1,965,720, SCORE1L 13,033,664, SCORE6 2,141,940; `launch.py --selftest` 61/61 green in 204 s. The round-6 engine read SCORE 10,667,444,059,995,554 the evening before on the same desktop (B10 8,405,927,913,496,614, a low reading: the device was briefly shared). The paired ratios behind the row are OPTIMIZATION_LOG.md round 7's: 1.057 / 1.056 / 1.051 in the three classes at the live A066081 n = 10 window, 1.051 at A069179 n = 10, 1.069 and 1.071 at the two n = 11 filters, 1.00 at the n = 7, 8, 9 openings (narrow record, kernel unchanged); the stream is unchanged |

| 2026-11-27 | v1, planner p2; the four entries of other bases added (round 8; no kernel changed) | **10,654,427,345,406,388** | 12,118,808,667,092 | 95,603,955,329,427 | 1,485,127,564,223,536 | 74,147,944,542,509,104 | 1,414,157,416,425,304 | 10,630,204,177,212,660 | 74,182,836,590,190,368 | `python score.py`, exit 0, 32 gates green, every fingerprint reproduced, 3 min 31 s; SCORE_P1 8,326,899,769,124,398, B10_P1 8,350,424,657,263,245; anchors SCORE2L 1,860,787, SCORE1L 12,124,610, SCORE6 1,839,792; the other bases' shapes C7 963,647,588,331, C10 1,875,764,312,836,864, E16 32,598,720,858, E21 228,746,279,297, D17 2,050,965,768,746, D21 123,954,181,521,902, F15 62,916,772,503, F21 33,765,959,392,725 (below); `launch.py --selftest` 69/69 green in 253 s. The A069179 and A066081 engine is round 7's, so these readings are the desktop's ±10% of that row (0.96x on SCORE). score.py now freezes the Python heap and frees the device pools after the gates (`gc.freeze`, difference-ladders' finding), which can only raise a reading |
| 2026-11-27 | v1, planner p3 (round 9: the split at A049500 n = 21, the window one prime deeper at A354456 n = 21, the x0 table built on the device; no A069179 or A066081 kernel or plan changed) | **10,789,183,020,850,618** | 12,168,489,598,634 | 97,881,140,368,173 | 1,532,388,998,466,829 | 74,878,741,876,179,408 | 1,436,960,807,225,486 | 10,760,821,099,778,920 | 75,408,618,137,773,344 | `python score.py`, exit 0, 32 gates green, every fingerprint reproduced, **146 s** (from 208 s the same day); SCORE_P1 8,515,712,784,215,035, B10_P1 8,476,027,336,200,843; anchors SCORE2L 1,809,228, SCORE1L 11,010,133, SCORE6 1,709,163; C7 1,007,950,535,671, C10 1,897,917,324,469,160, E16 33,715,492,171, **E21 312,060,935,021** (re-frozen on the split: 1.341x E21_P2 232,742,406,322 in the same run), D17 2,085,856,647,138, D21 125,903,901,600,678, F15 69,330,168,316, **F21 35,816,220,991,407** (1.041x the same day's baseline run, 34,398,797,974,235); `launch.py --selftest` (its timed mirror) 69/69 green in **172.8 s** (from 249.7 s). The baseline run before the changes read SCORE 8,615,275,879,600,658, a desktop low: the A069179 engine did not change |
| 2026-11-29 | v1, planner p3, at the pause (no code changed since round 9; the campaigns ran on it) | **10,123,903,832,020,456** | 10,286,327,038,811 | 90,758,196,800,968 | 1,427,575,919,724,616 | 69,435,607,648,602,248 | 1,361,194,257,634,595 | 10,110,472,100,015,744 | 71,032,165,853,488,064 | `python score.py`, exit 0, 32 gates green, every fingerprint reproduced, about 3 min; SCORE_P1 7,871,543,042,212,894, B10_P1 7,983,952,912,340,768; anchors SCORE2L 1,435,797, SCORE1L 11,295,842, SCORE6 1,797,665; C7 977,861,873,786, C10 1,718,675,476,631,920, E16 31,555,827,833, E21 278,633,811,845 (1.292x E21_P2 215,720,054,981 in the same run), D17 1,926,578,315,453, D21 113,360,085,086,115, F15 57,600,272,896, F21 33,467,331,316,007; `launch.py --selftest` 69/69 green in 187 s. The engine is round 9's, so these readings are the desktop's ±10% of that row (0.94x on SCORE, with other applications open on the device) |

## The other bases (2026-11-27)

The shapes C7/C10 (A341217 k = 7 and 10), E16/E21 (A049500 n = 16 and 21),
D17/D21 (A124116 n = 17 and 21) and F15/F21 (A354456 n = 15 and 21) stand
at each entry's opening and day-long filter, on the planned engine there,
the Fermat stage on six forms. The rate is line of the term a second:
p(1)/s, p/s, a(n)/s, k/s. They were frozen on 2026-11-27 after G9 pinned
each entry's stream to the CPU engine's, and each returned the identical
fingerprint on a repeat.

| shape | entry, filter | class | wheel | fingerprint | rate |
|---|---|---|---|---|---|
| C7 | A341217 k = 7, at a(6) | 461 (mod 462) | (5, 13, 17, 19, 23, 29, 37), (41) | 269 / 4117191171619767 | 9.6×10¹⁷ p(1)/s |
| C10 | A341217 k = 10 | 149,225 (mod 149,226) | (5, 13, 23, 29, 37, 41, 43), (47, 53, 59), (61, 67) | 393 / 28916971154426383867442693 | 1.9×10²¹ p(1)/s |
| E16 | A049500 n = 16, at a(15) | 1 (mod 6) | (5, 7, 11, 13, 17, 19, 23), (29, 37), (47) | 1446 / 1632584558380272 | 3.3×10¹⁶ p/s |
| E21 | A049500 n = 21, planner p3 | 7 (mod 30), the first of the classes 7 and 13 | (7, 11, 13, 23, 29, 37, 47), (17, 19, 53), (59, 61, 67), 224 periods | 198 / 11728899997094236527970 | 3.1×10¹⁷ p/s |
| E21_P2 | A049500 n = 21, planner p2 (kept beside E21) | 1 (mod 6) | (5, 7, 11, 19, 23, 37, 61), (13, 17, 29, 47), (53, 59) | 164 / 9298353779841582636738 | 2.3×10¹⁷ p/s |
| D17 | A124116 n = 17, at a(16) | 119 (mod 238) | (3, 5, 11, 13, 19, 23, 29, 31), (43, 47), (59) | 5105 / 3186052603224361305 | 2.1×10¹⁸ a(n)/s |
| D21 | A124116 n = 21 | 2261 (mod 4522) | (3, 11, 13, 23, 29, 47, 61), (5, 31, 43, 59), (67, 71) | 496 / 1945249033851934011089330 | 1.2×10²⁰ a(n)/s |
| F15 | A354456 n = 15, at a(14) | 0 (mod 42) | (5, 11, 13, 17, 19, 23, 29), (37) | 60 / 45597939831588 | 6.3×10¹⁶ k/s |
| F21 | A354456 n = 21 | 0 (mod 714) | (5, 11, 19, 23, 37, 41, 43), (13, 29, 47), (53, 59, 61) | 281 / 159641413885078991076702 | 3.6×10¹⁹ k/s (round 9: 32 window primes) |

The clocks at these rates, a filter's median from its floor, are in the
README's odds-model section and in OPTIMIZATION_LOG.md round 8, which
measured every filter from each opening to the one after the day-long. In
short: A341217's a(7)–a(9) take seconds to hours (a(9)'s median 1.7 h) and
its a(10) 38 days. A049500, A124116 and A354456 reach their a(20)s within
about 6 hours each to the median (30–44 h at P90), and their a(21)s take
4.5 to 7 days.

**Round 9 (2026-11-27)** measured the four day-long filters
(OPTIMIZATION_LOG.md round 9) and moved two of them. **A049500 n = 21**
runs planner p3's split: 5 in the unit 30 (the classes p ≡ 7 and 13 mod
30), 67 in the wheel, 224 periods. That is 1.335x on the line paired at the
floor, and E21 reads 1.341x E21_P2 in the same score.py run. The shape is
the first class's 16 launches, the line divided by the two classes. Its
clock to the median is 5.3 days (P90 36 days), from 7.2 (48), plus the
over-sweep: a window of both classes is 3.22×10²² of p, 29 h at the
shape's rate, 14 h in expectation, about 9.5 h under the window cap.
**A354456 n = 21** takes 32 window primes for 31 (a sixth block a SM):
1.030 paired, F21 1.041x, the stream and fingerprint unchanged; 4.5 days
to the median. A341217 k = 10 and A124116 n = 21 are unchanged (their
constants flat, their split options measured and declined).

## The frozen fingerprints

score.py's `FROZEN` holds them, one (count, xor) per campaign shape, with
`SHAPE_TCHUNK` the (tchunk, nu, pb) each was frozen at, and the anchors' in
`SHAPES`. Frozen 2026-10-26 on engine v1 / planner p1, after G9 pinned the
engine's stream to the CPU engine's on 27 populated windows and every
shape returned the identical stream on a repeat run. SCORE2L and SCORE1L
(36 survivors, xor 994435974) are the same window swept by a two-level and
a one-level wheel and must agree. A changed fingerprint is a changed
stream: an engine that does not reproduce them does not ship (CLAUDE.md
rule 3).

## Wall clock at the measured rates (engine v1, planner p2)

The campaign engine's rate at each filter (score.py's shapes, the planner
p2 row above) against the model's median from the filter's floor
(model_results.json; the planner chains the medians, which moves them by
under 1.2%). Planner p1's n = 10 shapes read 0.80x of these in the same
run (the ledger), so its clocks were 20 and 4.8 days at the two a(10)s,
and round 0's 21 and 5.7. **At n = 10 a find is confirmed only when the
window of all three classes closes**, so the clock to the find adds the
over-sweep: up to one window (1.76×10²⁷ of the term, 52 h at these
rates, 45 h at the live campaign's), 26 h in expectation at these rates
before the window cap. Under the cap (OPTIMIZATION_LOG.md round 5) it is
about 15 h at the live rate: a proved find cuts the rest of its window
short.

| term | from | median | rate | clock to the median | Q1 … P90 |
|---|---|---|---|---|---|
| A069179 a(7) | a(6) = 7.4×10¹³ | 3.2×10¹⁷ | 1.10×10¹⁹ X/s | 29 ms (a launch or two; the first 2026-10-27 row said 26 s, a factor of 1,000 the Codex review's DBL-007 caught) | 8 ms … 0.18 s |
| A069179 a(8) | a(7)'s median | 6.1×10²⁰ | 8.9×10¹⁹ X/s | 6.9 s | 1.8 s … 40 s |
| A069179 a(9) | a(8)'s median | 4.7×10²⁴ | 1.42×10²¹ X/s | 56 min (79 s to Wroblewski's bound 1.125×10²³) | 15 min … 5.2 h |
| A069179 a(10) | a(9)'s median | 1.3×10²⁸ | 9.4×10²¹ X/s | **16.5 days, plus about a day of over-sweep** | 4.7 d … 91 d |
| A069179 a(11) | a(10)'s median | 1.1×10³² | 6.8×10²² X/s | 53 years | — |
| A066081 a(9) | a(8) = 6.5×10¹⁹ | 1.3×10²⁴ | 1.31×10²¹ m/s | 16 min | 4.4 min … 1.6 h |
| A066081 a(10) | a(9)'s median | 3.3×10²⁷ | 9.4×10²¹ m/s | **4.1 days, plus about a day of over-sweep** | 1.1 d … 24 d |
| A066081 a(11) | a(10)'s median | 2.6×10³¹ | 6.8×10²² m/s | 12 years | — |

Absolute rates on this desktop move up to ~10% between processes, so the
ratios in OPTIMIZATION_LOG.md are the record and these clocks are ±10%.
Rounds 6 and 7 have since added 1.05x each at both n = 10 filters, the
stream unchanged: the live A066081 window measured 53.1 ms a launch
(1.12×10²² m/s) on round 6's engine and 48.6 ms on round 7's, so the a(10)
clocks above run about a tenth shorter. **A rate far under these is the
device being shared, not the engine**: another application rendering on the
same GPU at a sixth of its time took the 2026-11-17 campaign to 6.3×10²¹
m/s (round 7 §1).

## The live campaign, and the 2026-11-15 measurements (round 4)

No shape moved and score.py was not run: round 4 changed no code. What it
measured, all at A066081 n = 10 on planner p2 (OPTIMIZATION_LOG.md round 4):

* **The campaign's own rate**, from two checkpoint samples 10.7 hours
  apart in the window m = 1.76×10²⁷ to 3.52×10²⁷: 54.9 ms a launch, a
  window of every class in 45.3 h, **1.08×10²² m/s** — 1.15x the B10
  shape's 9.4×10²¹, which reads sixteen launches with the first unpipelined.
  At it the expected clock to a confirmed a(10) from that window's start is
  264 h, 22 h of it the expected over-sweep: 256 h and 15 h under the
  window cap (round 5).
* **Steady-state candidate rates of class 0 in that window**, paired: the
  plan engine 4.65-4.79×10¹² candidates a second; compiled at 32 / 64 /
  96 / 128 / 160 / 192 periods, 0.460 / 0.618 / 0.770 / 0.835 / 0.919 /
  0.978 of it a candidate.
* **At n = 11** (the floor, 3.3×10²⁷): the plan 7.60×10²² m/s; the review's
  DBL-011 split (37 into the unit, 71 into the wheel, fifteen classes)
  1.00×10²³ m/s on the line all fifteen need — 1.318x, not built.

## The campaigns against these rates (2026-10-28 to 2026-11-28)

The owner's campaigns ran on the rows above: planner p2 for A069179 and
A066081, p3 (round 9) for the other four. Where a find took more than a few
minutes, the line swept between two evidence records' write times reads:

| filter | ratio |
|---|---|
| A341217 k = 9 | 0.96–1.16 |
| A049500 n = 19 | 1.10 |
| A124116 n = 19 | 0.99–1.08 |
| A124116 n = 20 | 1.01–1.04 |
| A354456 n = 20 | 0.88–1.08 (0.93–0.96 by its `[STATUS]` lines) |

Each ratio is against round 8's planned rate at that filter. The range
runs from counting the line only to the find, to adding the whole window
that held it. A066081 n = 10 ran at 1.08 and 1.12×10²² m/s (round 4 above,
and round 7). The method, the line and the clocks are in RESULTS.md "The
campaigns against their rates". **Every campaign ran at its benchmark rate,
within the desktop's ±10%.**
The clocks to the open terms from the paused cursors, at these rates, are
in RESULTS.md "What is open now": A069179 a(10) 15 days, A341217 a(10) 38
days, and the a(21)s of A049500, A124116 and A354456 4.2–5.0 days, each to
the median.
