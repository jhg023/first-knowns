# balanced-squares

> **Authorship disclaimer:** None of this code was written by me — it was
> entirely authored by **Claude (Anthropic's AI)** at my direction. The
> design handoffs it was built from (2026-11-28, A052099; 2026-11-29, the
> same-frequency powers) were also Claude's. No Codex review has been
> written yet ([codex-reviews](codex-reviews/README.md)).

A GPU hunt for the smallest powers whose decimal digits are perfectly
balanced. It completed [A052099](https://oeis.org/A052099), "Smallest nonzero
square with n distinct digits each occurring exactly n times": **a(8), a(9)
and a(10) were found on 2026-11-29, and the entry has no further term.** The
same engine then hunted the "same frequency" entries — the smallest fourth
power ([A052093](https://oeis.org/A052093), whose a(n) is the root, and
[A052094](https://oeis.org/A052094), whose a(n) is the power), fifth power
([A054212](https://oeis.org/A054212), [A054213](https://oeis.org/A054213))
and cube ([A052071](https://oeis.org/A052071),
[A052072](https://oeis.org/A052072)) whose digits all occur with the same
frequency n — and **found fifteen terms of each kind between 2026-11-29 and
2026-12-01**:

* a(8)..a(13) of A052093 and A052094, the first advance since 2020;
* a(11)..a(14) of A054212 and A054213, the first advance since 2024 (since
  2020 for A054213, whose data stops at a(8));
* a(10)..a(14) of A052071 and A052072, the first advance since November
  2025.

Every campaign start first rediscovers the entries' published terms from
the starts of every length below them, an independent confirmation of the
terms of Giovanni Resta (2018), Michael S. Branicky (2020), Frank A.
Stevenson (2024), Mihael Tunik and Bert Dobbelaere (2025). The project also
records three terms the OEIS lacks, A054213's a(9) and a(10) and A052070's
a(14), each the power of a published root.

**Status: COMPLETE** for A052099; **PAUSED — open to others** for
A052093/A052094, A054212/A054213 and A052071/A052072 (2026-12-01). A052099
is complete: a(8), a(9) and a(10) were found on 2026-11-29 and independently
re-swept. The same-frequency campaigns' finds are in RESULTS.md, each
confirmed three ways at its find and every record re-checked on 2026-12-01;
they have not yet been independently re-swept. The campaigns were paused
with every shorter length of the open term swept whole, so each open term
is at least the root its current length was swept to:

* **A052093's a(14)** is at least 562428566166624892979. Its 84-digit length
  is swept 8.72·10^16 roots in, 0.02% of the way.
* **A054212's a(15)** is at least 630958747007099147197, 1.40·10^15 roots
  into its 105-digit length.
* **A052071's a(15)** is at least 4641766168441792765192894, 1.77·10^20 roots
  into its 75-digit length.

Engine v4 (round 18) is the engine at the pause. Its last battery, round
18.8 on 2026-12-01: `launch.py --selftest` 51 checks ALL GREEN, score.py's
27 gates green, SCORE 716,926 at A052093 a(14)'s 84-digit length.

## The problem

**A052099** asks, for each n, for the least nonzero square whose decimal
digits are n distinct digits, each used exactly n times — so a(n) has n^2
digits. It can hold at most ten terms. a(1)..a(7) were published (De Geest
2000, Jon E. Schoenfield 2010, Donovan Johnson 2011), and this project found
the last three:

| n | a(n) | digits | found by |
|---|---|---|---|
| 1 | 1 | 1 | — |
| 2 | 7744 | 4 | De Geest (2000) |
| 3 | 100220121 | 9 | De Geest (2000) |
| 4 | 1001481404808481 | 16 | De Geest (2000) |
| 5 | 1000049919014961464966416 | 25 | Jon E. Schoenfield (2010) |
| 6 | 100000011325773371773233151572525225 | 36 | Donovan Johnson (2011) |
| 7 | 1000000011111863263563888125532588566228326235536 | 49 | Donovan Johnson (2011) |
| 8 | 1000000001111111222788494845584579929858297484797725598257475249 | 64 | this project (2026-11-29) |
| 9 | 100000000011111111222222227697595837737953856898867385536939837636956376752596889 | 81 | this project (2026-11-29) |
| 10 | 1000000000011111111122222222223333485646948756375954885397695978948674456796453664378784739878939556 | 100 | this project (2026-11-29) |

**The same-frequency entries** ask for the least power whose digits all
occur the same number n of times, however many distinct digits it uses:

* **A052093**: "a(n)^4 is the smallest fourth power whose decimal expansion
  digits occur with same frequency n." **A052094** lists the fourth powers
  themselves. Both were known to a(7) (Jeff Heleen; a(6) corrected and a(7)
  added by Michael S. Branicky, 2020): A052093's a(7) = 1002719491659, whose
  fourth power has 49 digits, seven each of seven digits. This project found
  a(8)..a(13).
* **A054212**: "a(n)^5 is the smallest fifth power whose decimal digits
  occur with same frequency n", known to a(10) (a(7), a(8) Branicky 2020;
  a(9), a(10) Stevenson, January 2024). Its comment says the next term is
  above 2.5·10^17 (Stevenson, February 2024). **A054213** lists the fifth
  powers, but only to a(8). This project found a(11)..a(14), and recorded
  A054213's a(9) and a(10) from the published roots.
* **A052071**: "a(n)^3 is the smallest cube whose digits occur with the same
  frequency n", known to a(9) (a(7) Giovanni Resta 2018, a(8) Mihael Tunik
  May 2025, a(9) Bert Dobbelaere November 2025); **A052072** lists the cubes.
  This project found a(10)..a(14).
* **A052069/A052070** (squares) are not hunted here: A052069's a(15) needs a
  length of about 2·10^22 roots. A052070 lacks the square of A052069's
  published a(14), recorded here as a free term.

(Each entry lists a(1) = 0: zero's one digit occurs once.)

The new terms of the root entries (the powers, the census and the evidence
are in RESULTS.md):

| entry | n | a(n) | its power's digits | found (UTC) |
|---|---|---|---|---|
| A052093 | 8 | 56373541371685 | 56, seven digits | 2026-11-29 19:22 |
| A052093 | 9 | 26718224169144 | 54, six digits | 2026-11-29 19:23 |
| A052093 | 10 | 731727788690030 | 60, six digits | 2026-11-29 19:23 |
| A052093 | 11 | 10000415663404828664 | 77, seven digits | 2026-11-29 19:27 |
| A052093 | 12 | 562355003806186034199 | 84, seven digits | 2026-11-29 20:32 |
| A052093 | 13 | 31623113186921217400689 | 91, seven digits | 2026-11-30 16:04 |
| A054212 | 11 | 251196840850089148 | 88, eight digits | 2026-11-30 18:07 |
| A054212 | 12 | 42537075632293236 | 84, seven digits | 2026-11-30 18:11 |
| A054212 | 13 | 1000393318281588722 | 91, seven digits | 2026-11-30 18:12 |
| A054212 | 14 | 26931509390020059253 | 98, seven digits | 2026-12-01 15:17 |
| A052071 | 10 | 22450756760658139 | 50, five digits | 2026-11-30 18:25 |
| A052071 | 11 | 1097319154482192958 | 55, five digits | 2026-11-30 18:26 |
| A052071 | 12 | 64890207217047951897 | 60, five digits | 2026-11-30 19:34 |
| A052071 | 13 | 2249965022884337329997 | 65, five digits | 2026-11-30 23:30 |
| A052071 | 14 | 100389487615093462444570 | 70, five digits | 2026-12-01 18:08 |

**Where the search starts.** A power whose digits each occur n times has
some number of distinct digits, so its length is n times that number; a
shorter power is a smaller one. So for each n the search runs through the
LENGTHS in order — n digits, 2n, 3n, … — and a(n) is the first power found
on the first length that holds one; every shorter length is swept whole.
On each length the least admissible value is "1", then n zeros, then n − 1
ones, then n each of the next digits up (for a length of n digits it is n
ones); no admissible value of that length is smaller (the oracle checks it
by enumeration for nine small cases, and the model's exact count finds none
below it on any line), so each length is swept from the root of its least
admissible value, rounded up. The terms do not nest: A054212's a(8) is
larger than its a(9) (a 64-digit power with eight digits, against a 63-digit
one with seven), and likewise A052093's a(8) than its a(9) (56 digits
against 54) and A054212's a(11) than its a(12) (88 against 84).

**Why they were open.** Size. Before the campaigns, the model said the
fourth powers' a(12) needed its 72-digit length swept whole if the term was
not there (4.4·10^17 roots, a 62% chance). It put the fifth powers' a(13)
and a(14) around 1.5·10^17 and 2.2·10^18 roots into their 91- and 98-digit
lengths. A program that tested ten million roots a second would have needed
centuries. The campaigns swept 1.5·10^19 roots for the fourth powers and
7.4·10^20 for the cubes, at 10^14 to 10^17 roots a second.

## The mathematics of the engine

**Backend: GPU.** The GPU engine hunts; the CPU engine is an independent
exact implementation that appears only in the gates and in a find's
confirmations; the oracle is the definition. A052099 is one configuration of
the engine (engine v3 reproduces its campaign's four frozen fingerprints bit
for bit); everything below holds for every entry.

**1. The digit sum fixes the root's class mod 9.** A balanced power's digit
sum is n times the sum of its digit set, so the set fixes the power mod 9,
and the power fixes the root's class: one class mod 9 at fifth powers (every
unit mod 9 has exactly one fifth root mod 9), two classes (or every class
divisible by 3) at fourth powers and squares, one class mod 3 at cubes. Only
those classes are walked for that set.

**2. Census blocks, their prefixes and their digit sets.** Every power in a
block of consecutive roots shares the decimal prefix of the block's first
and last powers. A prefix that already holds more distinct digits than the
length allows, or more than n of a digit, makes the block infeasible: it is
skipped whole. A prefix that holds fewer leaves several digit sets possible,
and each is a separate PASS over the block, with its own allowed digits and
its own classes mod 9. (A052099's blocks, 10^10 roots, are judged by the
union of their sets, as its campaign defined.) For the same-frequency
entries the blocks are 10^5 roots, smaller than a wheel cell: a fourth or
fifth power's root has only 18 to 21 digits at the lengths that matter, so a
longer prefix needs a smaller block (OPTIMIZATION_LOG.md, round 14).

**3. The last digits of a power depend only on the last digits of the
root.** The root is split into its last nine digits — a WHEEL residue — and
the rest, the cell. The wheel of a pass is every residue whose power's last
nine digits all lie in its allowed set, grown digit by digit on the device (a
residue's next digit changes the power's next digit by the exponent times
that digit times the residue to one power less). A nine-digit wheel of a
seven-digit set holds 3-7·10^7 residues, about 200 MB; the engine keeps the
wheels a stretch of a line uses (6 GB of them), and where a stretch uses more
digit sets than fit — parts of the fifth powers' 98-digit length — it falls
back to eight-digit wheels for a while rather than rebuild them (the
"back-off", OPTIMIZATION_LOG.md 18.4, gate P9). The census does not depend on
the wheel's depth (P7), so the switch changes nothing but the rate.

**4. The next nine digits, by one multiply-add per root.** For a fixed
residue the power's next nine digits are the exponent times the cell times
the residue to one power less, plus the high half of the residue's own power,
all mod 10^9 — one multiply and one remainder per root. A DEVICE PLANNER
tests each cell's own prefix first and lists only the cells that pass (on the
cubes' 70-digit length one in several hundred), then computes every listed
block's prefix from exact base-10^9 powers of its first and last roots and
lays out, for each pass, sub-block and class, the list of cells its warp
walks. It takes as many cells at a time as fill its key budget (up to four
million).

**5. Two more filters, then every survivor in full.** Survivors of eighteen
digits are buffered per warp; each full buffer has its roots' powers taken
mod 10^27 — with a nine-digit wheel, from three products of the cell with
constants of the residue, because every term of the binomial expansion of
(cell·10^9 + residue) to the power past the third is a multiple of 10^27 —
and the digits up to the census floor (27) tested; what passes is
queued, and stage 3 recomputes the root's block prefix, raises the root in
full, reads its CLEAN DEPTH from the units digit (the first digit its pass
forbids: outside its set, used n times already in the prefix, or the second
of a digit the prefix uses n − 1 times) and, for a fully clean tail, its digit
counts and DISTANCE — the fewest digit changes to a term. Distance 0 is a
term; distance 1 a `[NEAR]`.

**The census** of each length: per clean depth from the floor up, how many
(root, digit set) pairs and the xor of their offsets (mixed with the set);
the fully clean pairs; their distances; and the pairs at distance 0 or 1,
listed. It does not depend on how a sweep was cut (gate P6) nor on the wheel
depth (P7), and it is the quantity the frozen benchmarks pin.

**The benchmark classes.** A pass over a block for one digit set can list a
term only if the term's digits are exactly that set, each n times, so its
root lies in the set's own classes mod 9. A benchmark sweeps, in every pass,
as many OTHER classes — the same work, and no term can be listed (gates G7,
P8). A052099's a(9) and a(10) shapes use its old form of the same argument
(roots 1 mod 3 where every term is 0 mod 3).

**Numeric hygiene.** No primality and no certificate: huntlib's ceiling does
not apply. Every quantity is exact integer arithmetic (32-bit residues,
64-bit products, base-10^9 limbs, column sums below 1.3·10^19), and the one
inexact-looking step — the walk's remainder from a multiply-high — is exact
by a derived bound (at most three corrections), emulated with its bounds
asserted (gate P1).

**The ceiling.** There is no last term: a same-frequency campaign hunts
a(n), then a(n + 1), and so on for as long as it runs (CLAUDE.md 5b). Its
only end is the engine's: a pair's clean depth indexes stage 3's 128-entry
histograms, so the GPU engine sweeps lines of at most 127 digits
(`balanced_gpu.MAX_DIGITS`; every other quantity is sized from the line).
It refuses a longer line, and a campaign that reaches one stops saying so
(for the fourth powers, `[STAGE] stopped: the engine's ceiling: a(22)'s
next length is 132 digits, past the 127 the GPU engine sweeps ...`).
No campaign gets there. By the model, the first term whose median length
is past 127 digits, and the roots to reach it (every earlier term's median
added up, starting from the next open term):

| entry | first term past the ceiling | roots to reach it | at the measured rates |
|---|---|---|---|
| A052093 (fourth powers) | a(22), 132 digits (a(19) at the earliest: P 0.10 that it lies past 127 digits) | ~2·10^30 (a(21)'s median, on its 126-digit length); at the earliest ~1.4·10^28 (a(19)'s 114-digit length swept whole) | ~3·10^8 years at the 78-digit length's 2·10^14 roots/s; at the earliest ~2·10^6 years |
| A054212 (fifth powers) | a(19), 133 digits | ~3.6·10^22 (a(15)..a(18); a(18) on its 126-digit length) | 15-36 years at the 98-digit length's 3-7·10^13 roots/s |
| A052071 (cubes) | a(26), 130 digits | ~7·10^38 (a(25)'s median, on its 125-digit length) | ~8·10^15 years at the 60-digit length's 3·10^15 roots/s |

A052099 ends at a(10) because the entry does: it asks for n distinct
digits, so n is at most 10.

## The model

[balanced_model.py](balanced_model.py) writes
[model_results.json](model_results.json).

A digit DP counts exactly how many admissible values of each digit set lie
below any bound; the powers are treated as falling among them at random,
with the mod-9 correction of item 1 (a share of the roots, by class, lands on
each residue), so the expected number of terms on a stretch of roots is the
admissible count times the share of values the powers there cover, summed
along the stretch as the powers' density falls. The first term of each
length is the first event of a Poisson process, the lengths in order.
**Validated on the 23 published same-frequency terms, which it did not help
find: their quantiles scatter** (mean 0.51; A052093 0.48 0.72 0.33 0.98 0.70
0.43; A054212 0.61 0.32 0.81 0.69 0.55 0.52 0.65 0.24 0.23; A052071 0.19 0.17
0.52 0.32 0.47 0.36 0.49 0.84). A052099's model is kept exactly as stated
before its campaign (its a(2)..a(7) at 0.94, 0.01, 0.10, 0.56, 0.18, 0.93;
its finds ran late, RESULTS.md).

**Two corrections to the design survey.** The survey of 2026-11-29 took the
powers' density at the start of each length for the whole length; that is
right for a short stretch and about three times high over a whole length
(the model reproduces the survey's own numbers in its form, gate M4). And
the low-digit factor — how much more often a power's last digits lie in a
set than a random number's — is material (0 to 4.6 by set at fourth powers)
but does not converge with the number of digits, and folded in it made the
model run late on the published terms (mean quantile 0.64): it is measured,
recorded, and not applied (OPTIMIZATION_LOG.md 14.6).

**Predictions** (stated before any campaign), as clocks at round 17's rates
(each line's rate the harmonic mean of three windows along the stretch it
would sweep; rates vary about 2x along a line):

| term | where the model puts it | clock median | clock P90 |
|---|---|---|---|
| A052093 a(8) | 56-digit length (48 swept whole, P 0.23 there) | 4 s | 4 s |
| A052093 a(9) | 54-digit length, median 1.1·10^13 roots in | 5 s | 7 s |
| A052093 a(10) | 70-digit length (60 whole first) | 21 s | 29 s |
| A052093 a(11) | 77-digit length (66 whole first) | 5 min | 7 min |
| A052093 a(12) | 84-digit length (72 whole first, 4.4·10^17 roots) | 2.1 h | 2.4 h |
| A052093 a(13) | 91-digit length (78 whole first, 1.4·10^19 roots) | 41 h | 43 h |
| A054212 a(11) | 77-digit length (P 0.63), else 88 | 2 min | 3 min |
| A054212 a(12) | 84-digit length, median 9.6·10^15 roots in | 17 min | 41 min |
| A054212 a(13) | 91-digit length, median 1.5·10^17 roots in | 3.7 h | 12.5 h |
| A054212 a(14) | 98-digit length, median 2.2·10^18 roots in | 25 h | 3.6 days |
| A052071 a(10) | 50-digit length, median 5.6·10^15 roots in | 9 s | 25 s |
| A052071 a(11) | 55-digit length, median 2.1·10^17 roots in | 2 min | 8 min |
| A052071 a(12) | 60-digit length, median 7.6·10^18 roots in | 33 min | 2.0 h |

Stevenson's bound (no 77-digit fifth power, the next term above 2.5·10^17)
had a model probability of 0.37. The campaign swept that length whole for
its own least-claim and found no term there: the bound holds, and a(11) is
on the 88-digit length (RESULTS.md).

**The terms after those** (added 2026-11-30, before any campaign reached
them; the campaigns have no last term). model_results.json holds one more
term per entry (`TABLE_THROUGH`), and a campaign builds any later term's
tables with the same functions when it gets there, once per line:
A052093 a(14) is on its 84-digit length with P 0.50 (4.4·10^20 roots, about
25 days to sweep whole at the 78-digit length's 2·10^14 roots/s), else
1.3·10^18 roots into its 98-digit length (median); A054212 a(15) sits a
median 2.9·10^19 roots into its 105-digit length; A052071 a(13) a median
2.8·10^20 roots into its 65-digit length.

**The a(14) clocks, measured** (2026-11-30, OPTIMIZATION_LOG.md round 18;
re-measured 2026-12-01 by stretches of the line, 18.7: each line's rate
averaged over hundreds of windows spread along the stretch its campaign still
has to sweep, because one window misled by up to 3x and forty by 25%),
engine v3 → engine v4:

| term | stretch | engine v3 | engine v4 |
|---|---|---|---|
| A052093 a(14) | its 84-digit length swept whole (P 0.50 the term is there) | 215 h | **~104 h** (to Q1 ~42 h) |
| A052093 a(14) | else its 98-digit length, to P90 | 14 h | **8.2 h** |
| A054212 a(14) | its 98-digit length, to the median (P90 7.7·10^18 roots) | ~21 h | **~17 h** |
| A052071 a(14) | its 70-digit length, to the median (P90 3.7·10^22 roots) | 233 h | **~24 h** (Q1 ~12 h, P90 ~87 h) |

A054212's a(14) and A052071's a(14) were found on 2026-12-01, 1.8·10^18 and
3.9·10^20 roots into those lengths. A052093's a(14) is still open
("At the pause", below).

**How the finds scored.** The fifteen finds of the campaigns are each read
at their own point of the model's law, written into their records (RESULTS.md,
"The finds against the model"). Their quantiles average 0.46, and
their exposures sum to 14.6, where a correct model's Gamma(15, 1) law puts
0.50 above. The model held. By family, the fourth powers ran a little late:
their six exposures sum to 9.10, which a correct model exceeds with
probability 0.11. The cubes ran a little early: their five sum to 2.40, which
it falls below with probability 0.10. The earliest find, A054212's a(13), lay
at 0.003 of its law.

**At the pause** (2026-12-01). Each open term's law on the length its
campaign stopped on, as roots past that length's start, and the clock from
the cursor to each point. The clocks are the work profile's (below) at
engine v4's prior of 9.0·10^-9 s a unit, the figure `[STATUS]` prints before
a run has calibrated it. That prior was fitted within 0.89-1.19 on the cubes'
70-digit and the fourth powers' 84-digit lengths, runs 1.33x fast on the
fifth powers' 105-digit length (OPTIMIZATION_LOG.md 18.8), and has not been
measured on the cubes' 75-digit length.

| open term | its length (P the term is there) | cursor | Q1 | median | Q3 | P90 |
|---|---|---|---|---|---|---|
| A052093 a(14) | 84 digits (0.50) | 8.72·10^16 | 1.79·10^20: 40 h | 4.36·10^20, near the length's end: 95 h | on the 98-digit length, 9.2·10^17 roots in | 98 digits, 2.45·10^18: 8.2 h more |
| A054212 a(15) | 105 digits (1.00) | 1.40·10^15 | 1.35·10^19: 35 h | 2.93·10^19: 81 h | 6.49·10^19: 160 h | 1.09·10^20: 266 h |
| A052071 a(15) | 75 digits (1.00) | 1.77·10^20 | 1.67·10^23: 130 h | 3.12·10^23: 312 h | 7.72·10^23: 612 h | 1.37·10^24: 1,052 h |

So A052093's a(14) is about four days of engine v4 from the cursor to the
end of its 84-digit length, where half its law lies. The 18.7 measurement by
strata gave 104 h for the whole length. If the term is not there, its 98-digit
length holds the rest of the law within another 8.2 h to P90.

A054212's a(15) has a median about 4.5 days out with the 1.33x applied, and
a P90 about 15 days out.

A052071's a(15) has a median about 13 days out and a P90 about six weeks
out. That is well past the two-day median the owner set for running the
cubes again (OPTIMIZATION_LOG.md 18.0).

**The start of a line is its slowest stretch.** A line starts at the smallest
balanced power (a 1, then 0s, then 1s, 2s, ...), so for a long way the
powers' leading digits are mostly 0s and 1s, few block prefixes are ruled
out, and the walk examines far more of each block. Further on, the leading
digits soon hold more distinct digits than a term may, and whole stretches
are ruled out with nothing to walk: windows along the cubes' 70-digit length
ran from 5·10^15 to 1.4·10^19 roots/s.

**The ETA in `[STATUS]` comes from the line's work profile** (round 18.8),
not from the current rate, which at the start of a line read 4.4 days to the
cubes' Q1 where ~11 h was the truth. The engine's work in a census block is
fixed by the leading digits its powers share: the walk visits the block's
roots for every digit set those digits still allow, and the planner spends a
thread on every block of a cell whose shorter prefix some set allows. The
model counts both exactly over any stretch with digit DPs on the prefixes
(`balanced_model.work_cost`), and measured against engine v4 on the cubes'
70-digit and the fourth powers' 84-digit lengths it predicts the time of
every stretch within 0.89-1.19 while the rate varies 25x (gate M5; on the
fifth powers' 105-digit length the shape holds and the scale is 1.33x). The
launcher scales the profile by what a unit of it has cost this run's own
sweep of the line (after the first 20 s past the segment ramp; engine v4's
measured cost before that), so the ETA follows the GPU and any engine
change. At the cursors of the pause, before calibration, it reads 40 h to the
84-digit Q1 of A052093's a(14), 35 h to A054212 a(15)'s Q1 and 130 h to
A052071 a(15)'s Q1 ("At the pause", above).

## Running it

Requirements: Python 3.12+, NumPy, CuPy with a CUDA GPU (developed on an RTX
4090, CUDA 13). The oracle and the CPU engine need only the standard
library and NumPy.

```
python launch.py --selftest              # the gate battery: must end ALL GREEN (~2.5 min)
python score.py                          # gates x the fifteen frozen benchmarks (~3 min)
python launch.py --status --family F     # reads a family's checkpoint, writes nothing
python launch.py --family A052093        # THE CAMPAIGN (fourth powers; the default)
python launch.py --family A054212        #   fifth powers
python launch.py --family A052071        #   cubes
python launch.py --family A052099        #   squares: complete, stops at once
```

Each family has its own checkpoint (`campaign_checkpoint_a052093.json`, …;
A052099 keeps `campaign_checkpoint.json`) and its own ledger. A run starts
with the canary prelude — the family's published terms rediscovered over
every length of their n from the starts (fourth powers a(2)..a(7), ~5 s;
fifth powers a(2)..a(10), ~19 s; cubes a(2)..a(9), ~7 s) — then hunts from
the first open term upward, each length of each n in turn, **with no last
term**: a find moves it to n + 1, and it runs until stopped (its only end of
its own is the engine's ceiling, which no campaign reaches: "The ceiling"
above).
Options: `--stop-on-discovery` (stop after THIS run's next term), `--to X`
(stop the current length X roots past its start), `--fresh` (discard the
family's checkpoint), `--heartbeat S`, and the throttles `--gpu-yield-ms N`
(idle N ms after each ~2 s segment, ~0.5% per 10 ms) and `--gentle` (~9%).
Ctrl+C stops cleanly at the last segment boundary (exit 130, no traceback).

**Resuming from the pause.** The three campaigns resume from their
checkpoints with the same commands, at A052093's a(14) and at the a(15)s of
A054212 and A052071 (the cursors in the status line above). The checkpoints
are runtime files kept beside the code, not in the repository. Without them
a family starts fresh and finds every term in RESULTS.md again before it
reaches the open one. Whoever resumes runs `python launch.py --selftest` and
`python score.py` first (CLAUDE.md rule 2).

**What the first lines should show (the acceptance check).** A `[STAGE]`
line naming the family and the device; the `[CANARY-GOLD]` lines; a
`[STAGE]` "fresh start at a(8), the 8-digit line" (fourth powers); then, as
the short lengths close, `[STAGE]` lines "no term among the 40-digit powers
… moving to the 48-digit length", and `[STATUS]` lines every 30 s of the form `A052093 a(8), the
48-digit length | … of 4.38e+11 roots from the line's start | … roots/s |
census depth 27:… | … | P(a(8) by now) …% | next: …`. The rate should be of the
order of the BENCHMARKS.md rate of the length it is on, `device` near 100%
of wall, and `next` must name the current term's rungs on the current
length. Each term found prints a `[DISCOVERY]` banner and two evidence files
(the root entry's and the power entry's).

**For the OEIS (the owner's).** Each evidence file's `oeis_terms` says what
goes where. The root entries' new terms fit their data sections. The power
entries' do not, so `evidence/` holds b-files ready to upload:
`b052094.txt`, `b054213.txt`, `b052072.txt` and `b052070.txt`, beside
A052099's [b052099.txt](evidence/b052099.txt).
[evidence/README.md](evidence/README.md) has the table.

## Trust

The repository-wide discipline is in [CONVENTIONS.md](../CONVENTIONS.md).
Specific to this project:

* **Three implementations.** The oracle (the definition: an integer root by
  Newton's method, `str()`, digit counts, every subset of the digits for a
  distance) never imports an engine. The CPU engine (a bisection root,
  integer prefixes, wheels by powering every residue, digits by divmod) and
  the GPU engine (a device planner over limb powers, wheels grown on the
  device, chunk tables) share no code; what both read from the oracle's file
  is the census definition. The oracle equals the CPU engine pair by pair on
  464 windows (C3); the GPU engine equals the CPU engine on those (P3), on 26
  populated windows at the campaigns' heights (P4), in the benchmark classes
  (P8), at three wheel depths (P7), and cut, chunked and overflowed (P6); the
  device planner's prefixes equal the CPU engine's on 7,753 blocks (P2); and
  a sweep abandoned at a nine-digit wheel and redone at eight gives the
  census of an ordinary one (P9).
* **Canaries.** Every campaign start rediscovers its family's published terms
  over every length of their n and halts (exit 2) if any differs or anything
  is listed before it.
* **A find's three confirmations**: the engine's digit counts; the oracle on
  the power (an exact root, the digits, distance 0); and a re-derivation —
  its census block re-swept at another wheel depth (identical census, the
  same least term) and the CPU engine's independent sweep of the roots below
  it. Any disagreement halts the campaign.
* **Least-ness.** Every shorter length of n swept whole and the find's own
  length from its start, every root judged by its census block; a root not
  listed was dropped only for a digit its pass forbids below the prefix, a
  class mod 9 its set excludes, or an infeasible prefix — necessary
  conditions, proved above and gated. The evidence names every length.
* **What is not claimed.** The census and the fingerprints are this engine
  design's quantities. The model is a heuristic validated on the published
  terms. The `[STATUS]` ETA is an estimate: its work profile counts exactly
  but is fitted to engine v4's measured rates (gate M5, the ETA drill), and
  it decides nothing.
* **What has been checked independently, and what has not.**
  * A052099's independent re-sweep (RESULTS.md) covers its three finds.
  * The same-frequency finds rest on the campaign's own sweep, the three
    confirmations at each find, the canaries, and the record check of
    2026-12-01. That check is a script importing nothing from the project,
    which rebuilt every condition from the entries' `%N` lines: 36 records,
    no failures.
  * The same-frequency finds have not been independently re-swept. RESULTS.md
    ("Not done: an independent re-sweep") prices it, and names the seven
    finds a generalized version of A052099's harness could check.
