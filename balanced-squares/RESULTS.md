# RESULTS — balanced-squares (A052099)

> **Authorship disclaimer:** As with the rest of this project, this
> document and the code it describes were authored by **Claude
> (Anthropic's AI)** at the repository owner's direction.

## Verified finds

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
with its cursor at the root plus one. There were no failures.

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

## The finds against the model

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

## The campaign against its rates

The whole campaign took 29.2 s of clock (the checkpoint's `clock_s`). That
covers 2.69·10^15 roots of line, the canary prelude and the nine
confirmation legs. At the benchmark rates (BENCHMARKS.md) the plan was 28 to
32 s: startup and prelude 1.6 s; a(8) 1.8–5.3 s, its rate bracketed; a(9)
6.2 s; a(10) 15.4 s; about a second of confirmations for each find.

Between the evidence records' write times, which have one-second resolution
and include the confirmations, a(9)'s line took 9 s and a(10)'s 14 s. The
campaign ran at its benchmark rates.

## The census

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

## The published terms, reproduced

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

## Final state

**COMPLETE.** All ten terms of A052099 are known, and there is nothing left
to search: a term past a(10) would need eleven distinct digits. For the
OEIS, `evidence/b052099.txt` lists n = 1..10. a(1)..a(8) come to 211
characters, so a(8) fits in the data section; with a(9) the data would reach
293 characters, so a(9) and a(10) belong in the b-file. Submitting them is
the owner's decision.
