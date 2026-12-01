# RESULTS — balanced-squares (A052099; A052093/A052094, A054212/A054213, A052071/A052072)

> **Authorship disclaimer:** As with the rest of this project, this
> document and the code it describes were authored by **Claude
> (Anthropic's AI)** at the repository owner's direction.

**A052099 is COMPLETE; the same-frequency entries are PAUSED** (2026-12-01).
In the order they were found:

* **A052099's three campaign finds** (2026-11-29). With them the entry is
  complete.
* **Three free terms** (2026-11-29), each the power of a published root.
* **The published same-frequency terms, reproduced** from their starts by
  the engine.
* **Fifteen same-frequency finds** (2026-11-29 to 2026-12-01), each a term
  of a root entry and the same term of its power entry: A052093/A052094
  a(8)..a(13), A054212/A054213 a(11)..a(14) and A052071/A052072
  a(10)..a(14).

"Final state" at the end says where each campaign stopped.

## A052099: verified finds

The owner's campaign found all three open terms on 2026-11-29, in 29
seconds of clock, and with them **the entry is complete**: A052099 can hold
no term past a(10). These are the first new terms since Donovan Johnson's
a(6) and a(7) in 2011.

| n | a(n) | its root | roots past the start | found (UTC) | evidence |
|---|---|---|---|---|---|
| 8 | 1000000001111111222788494845584579929858297484797725598257475249 | 31622776619252004304041017951943 | 8,953,538,758,935 | 2026-11-29 15:41:29 | [balanced_a8.json](evidence/balanced_a8.json) |
| 9 | 100000000011111111222222227697595837737953856898867385536939837636956376752596889 | 10000000000555555561095679285806575134917 | 268,213,125,199,774 | 2026-11-29 15:41:38 | [balanced_a9.json](evidence/balanced_a9.json) |
| 10 | 1000000000011111111122222222223333485646948756375954885397695978948674456796453664378784739878939556 | 31622776601859475412395706160319098990058507128666 | 2,408,287,960,124,526 | 2026-11-29 15:41:52 | [balanced_a10.json](evidence/balanced_a10.json) |

a(8) has 64 digits, eight each of 0, 1, 2, 4, 5, 7, 8 and 9; a(9) has 81
digits, nine each of every digit but 4; a(10) has 100 digits, ten of each.
"Roots past the start" counts from the root of the least admissible value,
rounded up (README, "Where the search starts"). Each evidence file's
`oeis_terms` says which integer goes under which index, and
[evidence/b052099.txt](evidence/b052099.txt) is the entry's b-file, n = 1..10.

### The confirmations at the find

Each find was confirmed three ways before its record was written, and any
disagreement would have halted the campaign:

1. **The engine**: listed at distance 0, every one of its n^2 digits counted
   on the device.
2. **The definition**: the oracle on the square itself — `math.isqrt` of it
   squared gives it back, it has n^2 digits, n distinct digits each n times,
   and distance 0 over every n-subset of the digits.
3. **A re-derivation**: the census block holding the find re-swept by the GPU
   engine at wheel depth 8 instead of 9 (identical census, the same least
   term), and the CPU engine's independent sweep of the two million roots
   below it (this root its only term, its digit counts by divmod agreeing).

### The record check (2026-11-29)

Every record was re-read from disk and checked against the entry's `%N`
line by a script that imports nothing from the project. Each value is a
nonzero perfect square of the recorded root, with n^2 digits, n distinct
digits each used exactly n times, and digit counts as recorded. It lies at or
above the least admissible value, which the script derives by its own
argument and checks by brute force for n = 2, 3. The recorded root offset is
right, `oeis_terms` is {n: a(n)}, and the checkpoint holds the same value
with its cursor at the root plus one. There were no failures. (The record
check of 2026-12-01 below checked the three values, their `oeis_terms` and
the b-file again, with no failures.)

### The least-claim basis, and an independent re-sweep

**The campaign's claim.** Every root from the start's root to the find was
examined in order by the GPU engine, each square judged by the census block
holding it. A root it did not list was dropped only for one of three reasons,
each a necessary condition proved in the README (items 1–3) and gated
(P1–P8):

* an exhausted digit, or a second one-left digit, below its block's common
  prefix;
* a residue mod 3 that no digit set allows;
* a block whose prefix was already infeasible.

**The independent re-sweep (2026-11-29, after the campaign).** To answer
"how do we know nothing smaller was missed?" with something other than the
engine's own word, a second sweeper was written from the definition. It
shares no code with the engines and imports none of them. It is a scratch
harness, not committed (CLAUDE.md rule 9), so its method is set out here in
enough detail to rewrite. It is built differently from the production engine
on purpose:

* **No shortcut but one.** It examines every root of each line, from the
  start of the census block holding the start's root to the claimed root
  inclusive: all residues mod 3, every block, none skipped as infeasible. Its
  only pruning is this: every square of the line shares the line's leading
  digits, and those already use some digits n times (0 and 1 on a(8)'s and
  a(9)'s lines, 0, 1 and 2 on a(10)'s). A root is set aside unsquared only if
  one of its square's 40 lowest digits is such a digit. That square would hold
  n + 1 of it, so it cannot be a term.
* **A different decomposition.** Each root is split into its last eight digits
  (not nine) and the rest. The wheel is every residue mod 10^8 whose square's
  last eight digits avoid the line's exhausted digits: 14,266,332 residues
  when 0 and 1 are exhausted, 4,622,656 when 0, 1 and 2 are. Each GPU thread
  takes one residue and steps through every value of the rest.
* **Digits 8 to 39, kept incrementally.** The square's digits 8 to 39 come
  from two quantities kept in base-10^8 limbs and carried exactly: twice the
  rest times the residue, plus the high half of the residue's square, kept mod
  10^32; and the square of the rest, kept mod 10^24.
* **The test.** A root whose square's 40 lowest digits all pass is squared in
  full (base-10^8 schoolbook), its digits are counted, and it is tested
  against the definition. So is every root whose 24 lowest digits pass and
  which is a census candidate.
* **The census, rebuilt.** For those candidates the census is computed again
  from this code's own implementation of the README's census definition, for
  comparison with the campaign's checkpoint.

**Validated before it was trusted:**

* it agreed with the oracle on 30 windows of 60,000 to 1,500,000 roots at
  n = 7..10. Those windows sat around the terms, at the line starts, on and
  across 10^8 and 10^10 boundaries in feasible blocks, and at random. The
  comparison covered census by depth, fully clean count, distances, NEARs and
  terms, root for root;
* its 40-digit filter equalled a plain-Python computation root for root on
  nine windows of 600,001 roots;
* run on the lines of a(5), a(6) and a(7) from their starts, it found exactly
  the published term, at the line's last root.

**Result, on all three lines:**

| line | roots swept | squared in full | terms found | census squares (depth ≥ 24) | fully clean | NEARs | GPU time |
|---|---|---|---|---|---|---|---|
| a(8) | 8.96·10^12 | 26,136,627,660 | one: the claimed a(8) | 24,740,775,381 | 369,950,794 | 211 | 18 s |
| a(9) | 2.68·10^14 | 211,220,950,984 | one: the claimed a(9) | 22,225,893,937 | 2,235,050 | 0 | 231 s |
| a(10) | 2.41·10^15 | 32,722,594,585 | one: the claimed a(10) | 31,586,656,339 | 63,800 | 0 | 433 s |

**No square below any of the three terms qualifies**, and every number in the
census — each clean-depth bin from 24 up (22, 32 and 42 bins on the three
lines), the fully clean count, the whole distance histogram and the NEAR
count — equals the campaign's checkpoint exactly. A stretch of roots that
either sweep had dropped would show in those counts. Two unrelated programs
therefore examined the same squares, with the same judgments, and both found
the same least term. What remains is the shared platform: one GPU, CuPy and
its compiler.

### The finds against the model

The model's predictions were stated before the campaign (README, "The
model"). For each find, the table gives the model's probability that the term
lies at or below it, the term's offset over the model's median, and the
exposure E over its line. A correct model draws E from an exponential of mean
1.

| n | model's P(a(n) ≤ it) | offset / median | E |
|---|---|---|---|
| 8 | 0.863 | 2.75 | 1.99 |
| 9 | 0.980 | 3.66 | 3.91 |
| 10 | 0.958 | 4.41 | 3.17 |

**The model ran late.** The three exposures sum to 9.06 (mean 3.02). A
Gamma(3, 1) law, which is what a correct model gives the sum, puts only
0.006 above that. With the six published terms it was validated on, the nine
exposures sum to 15.7, and a Gamma(9, 1) law puts 0.03 above that.

* **Not a missed term.** The independent re-sweep above rules that out.
* **One measured, unmodelled cause.** The model treats a square's lowest
  digits as random, and they are not. Only 14.3% of residues mod 10^8 have a
  square whose last eight digits avoid 0 and 1, against 0.8^8 = 16.8% of
  random numbers. Only 4.6% avoid 0, 1 and 2, against 0.7^8 = 5.8%. This
  makes the model about 1.18x too optimistic on a(8)'s and a(9)'s lines and
  1.25x on a(10)'s. Corrected for it, the exposures sum to about 7.6 and the
  tail is about 0.02.
* **The rest.** The remainder is chance or a correlation not measured here.
  With the entry complete, no re-fit has been made.

### The campaign against its rates

The whole campaign took 29.2 s of clock (the checkpoint's `clock_s`). That
covers 2.69·10^15 roots of line, the canary prelude and the nine
confirmation legs. At the benchmark rates (BENCHMARKS.md) the plan was 28 to
32 s: startup and prelude 1.6 s; a(8) 1.8–5.3 s, its rate bracketed; a(9)
6.2 s; a(10) 15.4 s; about a second of confirmations for each find.

Between the evidence records' write times, which have one-second resolution
and include the confirmations, a(9)'s line took 9 s and a(10)'s 14 s. The
campaign ran at its benchmark rates.

### The census

The census of each line, from the start of the census block holding the
start's root to the term's root inclusive, as the campaign's checkpoint
holds it. It counts roots by clean depth from 24, cumulative (`32:` is every
root clean to depth 32 or more). Then come the fully clean squares, and their
distances from a term. The independent re-sweep reproduced every bin.

| line | 24: | 32: | 40: | 48: | 56: | fully clean | distance 1 (NEAR) | 2 | 3 | 4+ |
|---|---|---|---|---|---|---|---|---|---|---|
| a(8) | 24,740,775,381 | 4,146,310,931 | 695,379,304 | 0 | 0 | 369,950,794 | 211 | 5,949 | 87,382 | 369,857,251 |
| a(9) | 22,225,893,937 | 1,571,815,536 | 107,384,583 | 7,071,411 | 0 | 2,235,050 | 0 | 614 | 5,850 | 2,228,585 |
| a(10) | 31,586,656,339 | 1,820,845,755 | 104,969,408 | 6,049,566 | 347,690 | 63,800 | 0 | 151 | 532 | 63,116 |

Caveats:

* **The census is this engine design's quantity.** It depends on the census
  block size and the census floor, which the checkpoint key names.
* **The tails differ in length.** The 48: and 56: columns are 0 on a(8)'s
  line because its tails are only about 42 digits.
* **No NEAR is possible on a(9)'s and a(10)'s lines.** There only roots
  0 mod 3 are candidates. A square one digit change from a term would then
  need that change to keep its digit sum 0 mod 9, so it would move a 0 to a
  9 or a 9 to a 0. But the prefix already holds all n zeros, so the square
  cannot hold one more, or one fewer, and still be fully clean.

### The published terms, reproduced

The canary prelude of every campaign start rediscovers these from their
starts with the production engine, and did so on 2026-11-29 before a(8). The
gates reproduce them as well (oracle G1, G2, G3; CPU engine C4; GPU engine
P5). The independent re-sweep reproduced a(5), a(6) and a(7) from their
starts.

| n | a(n) | its root | roots past the start | reproduced from scratch by |
|---|---|---|---|---|
| 1 | 1 | 1 | 0 | oracle |
| 2 | 7744 | 88 | 56 | oracle, CPU engine, GPU engine |
| 3 | 100220121 | 10011 | 10 | oracle, CPU engine, GPU engine |
| 4 | 1001481404808481 | 31646191 | 23,238 | oracle, CPU engine, GPU engine |
| 5 | 1000049919014961464966416 | 1000024959196 | 24,403,585 | oracle (16 processes), GPU engine, independent re-sweep |
| 6 | 100000011325773371773233151572525225 | 316227783924457485 | 339,235,134 | GPU engine, independent re-sweep |
| 7 | 1000000011111863263563888125532588566228326235536 | 1000000005555931616347756 | 370,520,668,218 | GPU engine, independent re-sweep |

The CPU engine reaches a(5), a(6) and a(7) as the least term of the
200,000 roots below each, not from their starts (C4).

## Free terms (2026-11-29)

Three terms the OEIS data lack, each the power of a published root. Each was
verified from integers alone (the root raised to the power gives exactly the
value; every digit's count is n; an exact integer root by bisection gives
the root back) and recorded in `evidence/`.

| sequence | a(n) | value | from | evidence |
|---|---|---|---|---|
| A054213 | a(9) | 180478226704404170728722666146008118010614142774868467228082176 (63 digits, seven distinct, nine each) | 2826734132736^5, A054212's a(9) (Stevenson 2024) | [A054213_a9.json](evidence/A054213_a9.json) |
| A054213 | a(10) | 2901028884340293341289422141398144918194908893831439300310212924008032 (70 digits, seven distinct, ten each) | 78074715540102^5, A054212's a(10) (Stevenson 2024) | [A054213_a10.json](evidence/A054213_a10.json) |
| A052070 | a(14) | 405004504555540504005554404554044500544400 (42 digits, three distinct, fourteen each) | 636399642171128584620^2, A052069's a(14) (Dobbelaere 2025) | [A052070_a14.json](evidence/A052070_a14.json) |

**The least-claim.** A054213(n) is A054212(n)^5 and A052070(n) is
A052069(n)^2 by the entries' names. A054212's a(9) and a(10) are not taken
on trust alone: the fifth powers' canary prelude sweeps every length of n = 9
and n = 10 from its start with the GPU engine — each shorter length whole,
the term's own length (63 and 70 digits) to the published root — and lists
the published root as the least term (below). A052069's a(14) is NOT
re-swept here: its 42-digit length holds 3.2·10^20 roots below it.

## The same-frequency terms, reproduced

The canary prelude of each family's campaign start (and gate P5 for the
smaller ones) sweeps every length of each published term's n from its start
and requires exactly the published root as the least term. Measured
2026-11-29 (warm compile cache):

| family | terms reproduced | roots swept for the last | time |
|---|---|---|---|
| A052093 / A052094 (fourth powers) | a(2)..a(7) | 1.7·10^10 | 4.9 s in all |
| A054212 / A054213 (fifth powers) | a(2)..a(10) | 1.5·10^13 (a(10)) | 18.5 s in all |
| A052071 / A052072 (cubes) | a(2)..a(9) | 1.3·10^14 (a(9)) | 7.3 s in all |

So this engine independently confirms, from the definition and the starts,
Michael S. Branicky's A052093 a(7) and A054212 a(7), a(8) (2020), Giovanni
Resta's A052071 a(7) (2018), Mihael Tunik's a(8) (May 2025), Bert
Dobbelaere's a(9) (November 2025) and Frank A. Stevenson's A054212 a(9),
a(10) (2024): no smaller power with the property sits below any of them.
Every campaign start since has repeated it before hunting.

## The same-frequency entries: verified finds (2026-11-29 to 2026-12-01)

The owner's campaigns found fifteen terms, each a term of a root entry (the
root) and the same term of its power entry (the power). They are the first
advance on the fourth powers since Michael S. Branicky's a(7) of December
2020, on A054212 since Frank A. Stevenson's a(9) and a(10) of January 2024
(on A054213, whose data stops at a(8), since 2020), and on the cubes since
Bert Dobbelaere's a(9) of November 2025. "Roots past its length's start"
counts from the root of that length's least admissible value, rounded up
(README, "Where the search starts"). Every length of n shorter than the
term's was swept whole first.

### The fourth powers: A052093 (the root) and A052094 (the power)

| n | a(n) of A052093 | a(n) of A052094 | digits | roots past its length's start | found (UTC) | evidence |
|---|---|---|---|---|---|---|
| 8 | 56373541371685 | 10099532516653992592156333619992521361506031122003600625 | 56: eight each of 0, 1, 2, 3, 5, 6, 9 | 139,408,837,029 | 2026-11-29 19:22:51 | [A052093_a8.json](evidence/A052093_a8.json), [A052094_a8.json](evidence/A052094_a8.json) |
| 9 | 26718224169144 | 509601100562255020691922165059509216160212129995165696 | 54: nine each of 0, 1, 2, 5, 6, 9 | 8,935,430,068,260 | 2026-11-29 19:23:02 | [A052093_a9.json](evidence/A052093_a9.json), [A052094_a9.json](evidence/A052094_a9.json) |
| 10 | 731727788690030 | 286680526811625261055615508252656105211688682028118520810000 | 60: ten each of 0, 1, 2, 5, 6, 8 | 169,386,463,498,118 | 2026-11-29 19:23:10 | [A052093_a10.json](evidence/A052093_a10.json), [A052094_a10.json](evidence/A052094_a10.json) |
| 11 | 10000415663404828664 | 10001662757287827021622807725685008276551166226555021770876860515871851810816 | 77: eleven each of 0, 1, 2, 5, 6, 7, 8 | 415,663,402,050,886 | 2026-11-29 19:27:42 | [A052093_a11.json](evidence/A052093_a11.json), [A052094_a11.json](evidence/A052094_a11.json) |
| 12 | 562355003806186034199 | 100009730115371919322537597772552533399513259772395021032979001591310272759521703201 | 84: twelve each of 0, 1, 2, 3, 5, 7, 9 | 13,678,615,821,333,211 | 2026-11-29 20:32:09 | [A052093_a12.json](evidence/A052093_a12.json), [A052094_a12.json](evidence/A052094_a12.json) |
| 13 | 31623113186921217400689 | 1000042575718824501247521202517557140804785070242857875185418050140112748478428157282427841 | 91: thirteen each of 0, 1, 2, 4, 5, 7, 8 | 336,585,237,336,239,653 | 2026-11-30 16:04:08 | [A052093_a13.json](evidence/A052093_a13.json), [A052094_a13.json](evidence/A052094_a13.json) |

### The fifth powers: A054212 (the root) and A054213 (the power)

| n | a(n) of A054212 | a(n) of A054213 | digits | roots past its length's start | found (UTC) | evidence |
|---|---|---|---|---|---|---|
| 11 | 251196840850089148 | 1000163188791497080788764747881173398040438447631879394066069643303969691116047749331968 | 88: eleven each of 0, 1, 3, 4, 6, 7, 8, 9 | 8,197,699,075,317 | 2026-11-30 18:07:00 | [A054212_a11.json](evidence/A054212_a11.json), [A054213_a11.json](evidence/A054213_a11.json) |
| 12 | 42537075632293236 | 139263769792519359579352332322592193366792116293759266515367711766561773755151922176 | 84: twelve each of 1, 2, 3, 5, 6, 7, 9 | 2,726,358,576,942,626 | 2026-11-30 18:11:25 | [A054212_a12.json](evidence/A054212_a12.json), [A054213_a12.json](evidence/A054213_a12.json) |
| 13 | 1000393318281588722 | 1001968139009230110666320030986319839632681692813169080130231982222321662809128998368889632 | 91: thirteen each of 0, 1, 2, 3, 6, 8, 9 | 393,318,281,586,499 | 2026-11-30 18:12:56 | [A054212_a13.json](evidence/A054212_a13.json), [A054213_a13.json](evidence/A054213_a13.json) |
| 14 | 26931509390020059253 | 14167834391871781379911689487698879334136617867866478418464643437664837191939878349796946913371493 | 98: fourteen each of 1, 3, 4, 6, 7, 8, 9 | 1,812,645,074,924,252,560 | 2026-12-01 15:17:48 | [A054212_a14.json](evidence/A054212_a14.json), [A054213_a14.json](evidence/A054213_a14.json) |

### The cubes: A052071 (the root) and A052072 (the cube)

| n | a(n) of A052071 | a(n) of A052072 | digits | roots past its length's start | found (UTC) | evidence |
|---|---|---|---|---|---|---|
| 10 | 22450756760658139 | 11316000391361693311966330090996096103696010339619 | 50: ten each of 0, 1, 3, 6, 9 | 906,409,860,259,507 | 2026-11-30 18:25:34 | [A052071_a10.json](evidence/A052071_a10.json), [A052072_a10.json](evidence/A052072_a10.json) |
| 11 | 1097319154482192958 | 1321292228381182289998311821398332889389993331391281912 | 55: eleven each of 1, 2, 3, 8, 9 | 97,319,154,481,822,587 | 2026-11-30 18:26:24 | [A052071_a11.json](evidence/A052071_a11.json), [A052072_a11.json](evidence/A052072_a11.json) |
| 12 | 64890207217047951897 | 273235725771352337525353525227175512111717171337553231211273 | 60: twelve each of 1, 2, 3, 5, 7 | 18,474,318,880,918,443,865 | 2026-11-30 19:34:46 | [A052071_a12.json](evidence/A052071_a12.json), [A052072_a12.json](evidence/A052072_a12.json) |
| 13 | 2249965022884337329997 | 11390093793313771093913019309011371779771709933000371117007909973 | 65: thirteen each of 0, 1, 3, 7, 9 | 95,530,332,852,445,628,849 | 2026-11-30 23:30:03 | [A052071_a13.json](evidence/A052071_a13.json), [A052072_a13.json](evidence/A052072_a13.json) |
| 14 | 100389487615093462444570 | 1011730197719003033711797797331990713939013370317097931377090911993000 | 70: fourteen each of 0, 1, 3, 7, 9 | 389,487,615,093,425,407,532 | 2026-12-01 18:08:01 | [A052071_a14.json](evidence/A052071_a14.json), [A052072_a14.json](evidence/A052072_a14.json) |

Three things to read off the tables:

* **The terms do not nest.** A052093's a(9) is smaller than its a(8) (a
  54-digit fourth power with six digits against a 56-digit one with seven),
  and A054212's a(12) is smaller than its a(11) (84 digits with seven, against
  88 with eight), as A054212's a(9) is smaller than its a(8).
* **Stevenson's bound holds.** A054212's comment says its next term is above
  2.5·10^17 (Frank A. Stevenson, February 2024), which means no 77-digit fifth
  power has the property. The campaign swept that length whole and found
  none; a(11) is on the 88-digit length, at 2.512·10^17, just above the
  bound. The model had given the bound a probability of 0.37 (README).
* **Where the OEIS integers go.** Each record's `oeis_terms` gives the integer
  for its entry. The root entries' new terms fit their data sections; the
  power entries' need the b-files in `evidence/`
  ([evidence/README.md](evidence/README.md), "What goes where in the OEIS").

### The confirmations at the find

Each find was confirmed three ways before its two records were written, and
any disagreement would have halted the campaign:

1. **The engine**: listed at distance 0, every one of the power's digits
   counted on the device.
2. **The definition**: the oracle on the power itself. Its exact integer
   root (fourth, fifth or cube) gives the root back, its length is n times
   its number of distinct digits, each of them occurs n times, and its
   distance is 0 over every digit set of that size.
3. **A re-derivation**, in two parts:
   * the census block holding the find (10^5 roots) re-swept by the GPU
     engine at two wheel depths, giving an identical census and the same
     least term. For a window that short the engine's depth rule picks wheel
     depth 2, so the record reads "wheel depth 1 (production 2)". Its
     "production" names the depth of the block's own re-sweep, not the
     nine-digit wheel the campaign swept the line with;
   * the CPU engine's independent sweep of the 300,001 roots up to the find:
     this root is its only term, and its digit counts by divmod agree.

The a(14)s of A054212 and A052071 were found by engine v4 (round 18); the
other thirteen by engine v3. The same three confirmations ran on both.

### The record check (2026-12-01)

A script that imports nothing from the project re-read every record from
disk and rebuilt every condition from the entries' `%N` lines and data in
the OEIS export of 2026-12-01. That export shows no change to any of these
entries since the export of 2026-11-29 the project started from, so every
find is still new. It checked:

* **The published data**: each power entry's terms are its root entry's
  terms to the power (A052094 to a(7), A054213 to a(8), A052072 to a(9)),
  and every published power is balanced.
* **Each find's two records**: the `huntlib.evidence.header` fields first,
  in order; `forms` equal to the root entry's `%N` (the power entry's in its
  "a(n) = ..." form); `oeis_terms` = {n: a(n)}; each record's
  `also_settles` naming the other.
* **The definition**: the root to the power is exactly the recorded power,
  an integer root of the power by bisection gives the root back, and every digit of
  the power occurs exactly n times, with the digit counts as recorded.
* **The new terms extend the published ones by consecutive indices**: no
  gap, no overlap.
* **The least-claim's lengths**: one for each number of distinct digits from
  1 up to the find's, each n digits longer than the last. Each length's
  `start_root` is the root of its least admissible value (fourth, fifth or
  cube), rounded up. The script builds that value its own way and checks
  the construction by enumeration in every case of up to six digits.
  Each shorter length is marked whole, with no terms, and swept to its last
  root (the next root's power is a digit longer). The find's length is swept
  to the find.
* **The checkpoint**: it holds the same root, power, digit-set size, time
  and offset, with the find's length's cursor at the root plus one and every
  shorter length done.
* **The ledgers**: every ledger entry equals its record.
* **The rest**: the three free terms are the published roots to the power;
  A052099's three records and `b052099.txt` were checked again.

36 records, no failures.

### The least-claim basis

Every length of n shorter than the find's was swept whole, and the find's
own length from its start to the find, by the GPU engine. Every root was
judged by the census block holding it, and every start is the least
admissible value of its length (README, "Where the search starts"; checked
by enumeration in the oracle and again by the record check). A root the
engine did not list was dropped only for one of these reasons, each a
necessary condition proved in the README (items 1–5) and gated (P1–P9):

* a digit its pass forbids below the block's common prefix (one outside its
  digit set, one the prefix already uses n times, or the second of a digit
  the prefix uses n − 1 times);
* a class mod 9 its digit set excludes;
* a block whose prefix was already infeasible.

Every campaign start's canary prelude rediscovered the family's published
terms over every length of their n from its start (above), so the same
machinery was seen to find the least term where the answer was known.

**Not done: an independent re-sweep.** A052099's least-claims also rest on a
second sweeper written from the definition (above). The same-frequency finds
have no such check yet. Their lines are far longer: the campaigns swept
1.49·10^19 roots for the fourth powers, 2.21·10^18 for the fifth powers and
7.37·10^20 for the cubes. A052099's harness ran 5·10^11 to 5.6·10^12 roots/s,
which would take weeks to years on lines that long, and it used a pruning
that suits squares starting 1000…0111… rather than these lines. Seven finds
lie within 3·10^15 roots of their n's first length: A052093's a(8)..a(10),
A054212's a(11)..a(13) and A052071's a(10). That is the scale A052099's
re-sweep covered in about seven minutes a line, so a version of that harness
generalized to cubes, fourth and fifth powers and to digit sets of any size could check those
seven. The rest (10^16 to 10^21 roots) need an independent design with
pruning of its own.

### The finds against the model

The model (README, "The model") gave each find a probability that the term
lies at or below it, read off at the find and written into its record. E is
the exposure to that point, −ln(1 − P). For a correct model P is uniform on
[0, 1] and E is exponential with mean 1.

| term | its length | P(a(n) at or below it) | E |
|---|---|---|---|
| A052093 a(8) | 56 digits | 0.687 | 1.16 |
| A052093 a(9) | 54 digits | 0.437 | 0.58 |
| A052093 a(10) | 60 digits | 0.125 | 0.13 |
| A052093 a(11) | 77 digits | 0.718 | 1.26 |
| A052093 a(12) | 84 digits | 0.901 | 2.31 |
| A052093 a(13) | 91 digits | 0.974 | 3.66 |
| A054212 a(11) | 88 digits | 0.904 | 2.34 |
| A054212 a(12) | 84 digits | 0.190 | 0.21 |
| A054212 a(13) | 91 digits | 0.003 | 0.00 |
| A054212 a(14) | 98 digits | 0.435 | 0.57 |
| A052071 a(10) | 50 digits | 0.127 | 0.14 |
| A052071 a(11) | 55 digits | 0.310 | 0.37 |
| A052071 a(12) | 60 digits | 0.794 | 1.58 |
| A052071 a(13) | 65 digits | 0.233 | 0.27 |
| A052071 a(14) | 70 digits | 0.044 | 0.05 |

**The model held.** The fifteen quantiles average 0.46, and the largest gap
between their spread and a uniform one is 0.17, well inside the 0.34 at
which a Kolmogorov-Smirnov test would reject at 5%. The exposures sum to
14.6, and a Gamma(15, 1) law, which is what a correct model gives the sum,
puts 0.50 above that. By family:

* **The fourth powers ran late**: their six exposures sum to 9.10, with 0.11
  of a Gamma(6, 1) above it.
* **The cubes ran early**: five sum to 2.40, with 0.10 below it.
* **The fifth powers sat in between**: four sum to 3.12, with 0.62 above it.

The earliest find, A054212's a(13) at 0.003, is the least of fifteen draws,
and the least of fifteen uniform draws falls that low about one time in 22.
Unlike A052099's (above), the model's same-frequency form left out the
low-digit factor on purpose (README, "Two corrections to the design
survey"). These results give no reason to put it back.

### The campaigns

Each family has its own checkpoint, and each campaign resumes from it.

* **The fourth powers** (A052093) ran in one stretch on engine v3. It
  started on 2026-11-29, found a(8), a(9) and a(10) within 19 seconds of each
  other, a(11) 4.5 minutes later and a(12) 64 minutes after that. a(13) came
  19.5 hours later, on 2026-11-30. Round 17's rates had given 41 h to the
  median of a(13)'s law (README), and the term lay near the law's 0.97 point.
  The line ran faster than those rates said: 2.0·10^14 roots/s over the
  1.38·10^19 roots of the 78-digit length and the 3.4·10^17 of the 91-digit
  one.

  The campaign then stopped, because its launcher held a fixed list of the
  terms to hunt and a(13) was the last on it. That stop became CLAUDE.md
  rule 5b ("There is no last term"). It was later resumed on engine v4 at
  a(14).
* **The fifth powers** (A054212) found a(11), a(12) and a(13) on engine v3 on
  2026-11-30, within six minutes. a(14) came on 2026-12-01 on engine v4, at
  the law's 0.43 point.
* **The cubes** (A052071) found a(10) to a(13) on engine v3 on 2026-11-30:
  a(10), then a(11) 50 seconds later, a(12) 68 minutes after that and a(13)
  3.9 hours after that. a(14) came on 2026-12-01 on engine v4, at the law's
  0.04 point. The model had put its median 9.4·10^21 roots into the 70-digit
  length, and engine v4 measured 24 h to it (README); the term was 3.9·10^20
  roots in.

The checkpoints' totals at the pause:

| family | clock | roots swept | finds |
|---|---|---|---|
| A052093 (fourth powers) | 20.8 h | 1.49·10^19 | a(8)..a(13) |
| A054212 (fifth powers) | 14.3 h | 2.21·10^18 | a(11)..a(14) |
| A052071 (cubes) | 7.8 h | 7.37·10^20 | a(10)..a(14) |

### The census

The census of each find's length, from the start of the census block holding
the start's root to the find inclusive, as the checkpoint holds it and the
record wrote it at the find. It counts (root, digit set) PAIRS by clean depth
from 27, cumulative (`36:` is every pair clean to depth 36 or more), then the
fully clean pairs and their distances from a term. The last three rows are
the lengths open at the pause, to the cursor.

| line | its length | 27: | 36: | 45: | 54: | 63: | fully clean | distance 1 (NEAR) | 2 | 3 | 4+ |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A052093 a(8) | 56 | 15,674,573 | 633,210 | 25,237 | 0 | 0 | 9,171 | 1 | 32 | 151 | 8,986 |
| A052093 a(9) | 54 | 32,767,697 | 352,892 | 3,686 | 0 | 0 | 1,709 | 0 | 12 | 54 | 1,642 |
| A052093 a(10) | 60 | 110,973,593 | 1,193,287 | 12,397 | 1 | 0 | 558 | 0 | 6 | 12 | 539 |
| A052093 a(11) | 77 | 14,628,469,216 | 591,063,708 | 23,856,089 | 963,393 | 39,295 | 32,552 | 0 | 43 | 175 | 32,333 |
| A052093 a(12) | 84 | 286,175,114,776 | 11,563,239,621 | 466,732,290 | 18,833,252 | 761,945 | 94,146 | 0 | 78 | 388 | 93,679 |
| A052093 a(13) | 91 | 4,033,532,072,110 | 162,968,195,991 | 6,577,282,819 | 265,415,084 | 10,708,217 | 199,238 | 5 | 131 | 703 | 198,398 |
| A054212 a(11) | 88 | 15,591,126,071 | 2,093,313,930 | 280,961,824 | 37,717,307 | 5,057,722 | 262,880 | 3 | 83 | 483 | 262,310 |
| A054212 a(12) | 84 | 97,454,223,844 | 4,014,246,346 | 163,207,129 | 6,603,279 | 266,482 | 6,920 | 0 | 12 | 46 | 6,861 |
| A054212 a(13) | 91 | 15,641,850,107 | 646,456,962 | 26,325,332 | 1,067,719 | 43,492 | 293 | 0 | 0 | 1 | 291 |
| A054212 a(14) | 98 | 21,245,721,637,750 | 874,985,589,387 | 35,567,595,824 | 1,438,316,770 | 58,097,434 | 29,348 | 0 | 26 | 123 | 29,198 |
| A052071 a(10) | 50 | 403,565 | 839 | 0 | 0 | 0 | 69 | 0 | 1 | 2 | 65 |
| A052071 a(11) | 55 | 10,213,908 | 21,150 | 1 | 0 | 0 | 563 | 1 | 3 | 10 | 548 |
| A052071 a(12) | 60 | 530,354,309 | 1,077,826 | 2,198 | 0 | 0 | 1,053 | 0 | 15 | 57 | 980 |
| A052071 a(13) | 65 | 1,339,386,459 | 2,741,253 | 5,352 | 0 | 0 | 302 | 0 | 7 | 7 | 287 |
| A052071 a(14) | 70 | 3,061,553,159 | 6,306,331 | 12,963 | 6 | 0 | 140 | 0 | 1 | 2 | 136 |
| A052093 a(14), open | 84 | 10,769,932,693 | 117,206,690 | 1,225,245 | 12,467 | 125 | 7 | 0 | 0 | 0 | 7 |
| A054212 a(15), open | 105 | 48,434,898,857 | 2,001,550,217 | 81,460,564 | 3,292,340 | 133,359 | 8 | 0 | 0 | 0 | 8 |
| A052071 a(15), open | 75 | 1,712,880,264 | 3,525,654 | 7,123 | 12 | 0 | 2 | 0 | 0 | 0 | 2 |

Caveats:

* **The census is this engine design's quantity.** It depends on the census
  block size (10^5 roots), the census floor (27) and the digit-set passes,
  all of which the checkpoint key names. A root judged in two passes (two
  digit sets its block's prefix still allows) counts twice.
* **Only the find's length is shown.** The lengths swept whole before it are
  in the checkpoint too. On them the fully clean pairs number from 0 to
  24,001 a length (A054212 n = 11's 77-digit length), and there were no
  NEARs.
* **Ten NEARs in all**: A052093 a(8)'s length 1 and a(13)'s 5, A054212
  a(11)'s 3, A052071 a(11)'s 1. Each was verified by the oracle at distance
  exactly 1 and logged as `[NEAR]`. None is evidence (CLAUDE.md 5a).

## Final state

**A052099: COMPLETE.** All ten terms of A052099 are known, and there is
nothing left to search: a term past a(10) would need eleven distinct digits.
For the OEIS, `evidence/b052099.txt` lists n = 1..10. a(1)..a(8) come to 211
characters, so a(8) fits in the data section; with a(9) the data would reach
293 characters, so a(9) and a(10) belong in the b-file.

**The same-frequency entries: PAUSED — open to others** (2026-12-01). Each
campaign stopped with every shorter length of its open term swept whole and
the current length swept from its start to the cursor, so the open term is
at least the cursor's root:

| entry | open term | lengths swept whole | the current length, swept to | so the term is |
|---|---|---|---|---|
| A052093 / A052094 | a(14) | 14 to 70 digits | 84 digits: root 562428566166624892979, 8.72·10^16 roots past its start, 0.02% of the length | ≥ 562428566166624892979 |
| A054212 / A054213 | a(15) | 15 to 90 digits | 105 digits: root 630958747007099147197, 1.40·10^15 roots past its start | ≥ 630958747007099147197 |
| A052071 / A052072 | a(15) | 15 to 60 digits | 75 digits: root 4641766168441792765192894, 1.77·10^20 roots past its start | ≥ 4641766168441792765192894 |

The model's law for each open term, and the clock to each of its points at
engine v4's rates, are in the README ("The model", "At the pause").

Submitting the terms to the OEIS is the owner's decision.
[evidence/README.md](evidence/README.md) lists what goes where.
