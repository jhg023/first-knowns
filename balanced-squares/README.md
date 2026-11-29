# balanced-squares

> **Authorship disclaimer:** None of this code was written by me — it was
> entirely authored by **Claude (Anthropic's AI)** at my direction. The
> design handoff it was built from (2026-11-28) was also Claude's. No
> Codex review has been written yet ([codex-reviews](codex-reviews/README.md)).

A GPU hunt that completed [A052099](https://oeis.org/A052099): "Smallest
nonzero square with n distinct digits each occurring exactly n times." The
entry can hold at most ten terms, since there are only ten digits; a(1)
through a(7) were published, the last two by Donovan Johnson in 2011.
**a(8), a(9) and a(10) — a 64-, an 81- and a 100-digit square — were found
on 2026-11-29, and the entry is now complete:**

* a(8) = 1000000001111111222788494845584579929858297484797725598257475249
* a(9) = 100000000011111111222222227697595837737953856898867385536939837636956376752596889
* a(10) = 1000000000011111111122222222223333485646948756375954885397695978948674456796453664378784739878939556

The engine scans the square roots upward from the least value the digits
allow. It prunes them from both ends of the square at once: from the top by
the decimal prefix every square in a block of 10^10 roots shares, and from
the bottom by a wheel on the root's last digits. It confirms every term
three ways. Each term was then re-swept from its start by independent code,
which found no smaller one and reproduced the campaign's census exactly.

**Status: COMPLETE** — a(8), a(9) and a(10) found by the owner's campaign on
2026-11-29, in 29 seconds of clock on an RTX 4090 (engine v2, SCORE
156,193). They are verified three ways at the find, re-checked from disk
against the definition, and independently re-swept
([RESULTS.md](RESULTS.md)). The b-file is
[evidence/b052099.txt](evidence/b052099.txt). There is nothing left to
search: a term past a(10) would need eleven distinct digits.

## The problem

A052099 asks, for each n, for the least nonzero square whose decimal digits
are n distinct digits, each used exactly n times — so a(n) has n^2 digits.
The terms:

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

Before this project a(8), a(9) and a(10) were open. The entry carries the
keyword `more` and says it "can contain at most 10 terms". Patrick De
Geest's linked page on numbers whose digits occur with the same frequency
(last modified October 2024) did not have them either, and no search bound
had been published. The entry had not changed since August 2024 (checked
against the OEIS data on 2026-11-29, before this project was built).

**Where the search starts.** The least n^2-digit number whose digits are n
distinct digits each used n times is "1", then n zeros, then n − 1 ones,
then n each of 2 through n − 1 — for n = 10, `1 0000000000 111111111
2222222222 3333333333 … 9999999999`. Nothing below it qualifies: a smaller
number would need a smaller digit somewhere, and every digit set's sorted
arrangement is digit-for-digit at least this one's (the oracle checks it by
enumeration for n = 2, 3, and the model's exact count finds no admissible
value below it for any n). So a(n) is the first square at or above that
value, and its root is the first root, counting up from the root of that
value rounded up, whose square qualifies. Each n is a search of its own
from its own start; the terms do not nest. The published terms sit 56, 10,
23,238, 24,403,585, 339,235,134 and 370,520,668,218 roots past their starts
for n = 2..7.

**Why it was open.** Nothing more than size. a(10)'s root has 50 digits,
and it turned out to lie 2.4·10^15 roots past its start (the model had
expected about 5·10^14). a(9)'s lay 2.7·10^14 past its start and a(8)'s
9.0·10^12. A program that squared every root and counted its digits at ten
million roots a second would have needed about eight years for a(10).

## The mathematics of the engine

**Backend: GPU.** The GPU engine hunts; the CPU engine is an independent
exact implementation that appears only in the gates and in a find's
confirmations. Everything below is in [balanced_gpu.py](balanced_gpu.py)
(the engine that hunts), with independent implementations of every piece in
[balanced_search.py](balanced_search.py) (the CPU engine) and the
definitions in [balanced_reference.py](balanced_reference.py) (the oracle).

**1. The digit sum fixes the square mod 9.** A term's digit sum is n times
the sum of its digit set, so the square is congruent to that mod 9. At n = 9
and n = 10 every digit set gives 0 mod 9 (ten digits sum to 45; nine digits
times 9 is a multiple of 9), so the square is 0 mod 9 and the root 0 mod 3:
only a third of the roots are examined there. In general a block's possible
digit sets decide which roots mod 3 can square to a term; at n = 8 every
class can.

**2. The prefix of a block of roots, and what it forbids.** Squares
increase with their roots, so every square in a block of consecutive roots
shares the decimal prefix of the block's first and last squares. The engine
works in **census blocks** of 10^10 roots at n = 7..10 (aligned to multiples
of 10^10), and from each block's prefix it derives what the rest of the
square — the tail — may contain:

* a digit the prefix already uses n times is **exhausted**: the tail may not
  hold it. In a(10)'s start region the prefix is `1`, ten 0s, nine 1s, ten
  2s and some 3s, so 0, 1 and 2 are exhausted and a tail digit is allowed
  with probability 0.7;
* a digit the prefix uses n − 1 times has **one occurrence left**: a second
  one in the tail is forbidden;
* a prefix that already holds more than n of some digit, or more than n
  distinct digits, is **infeasible**: no square in the block can be a term,
  and the block is skipped whole. Above a(10)'s start about half of all
  blocks are infeasible this way (54% over its first 10^14 roots), and
  below any start nearly all of them are.

The block size is a trade. A smaller block has a longer prefix, so more
blocks are infeasible and more digits exhausted, but the engine's walk is
interrupted at every change of block configuration. Measured over a(10)'s
and a(9)'s expected searches, 10^10 skips 2.2x and 3.4x of the work that
10^13 blocks would do, while keeping runs of consecutive feasible blocks
long enough (44 to 89 cells of 10^9 roots) that each walk's setup costs
under a tenth (OPTIMIZATION_LOG.md, round 2).

**3. The last digits of the square depend only on the last digits of the
root.** The lowest j digits of a square depend only on the root mod 10^j.
So the root is split into its last nine digits — a **wheel residue** — and
the rest, the **cell** (a cell is 10^9 consecutive roots). The wheel is
every residue mod 10^9 whose square's last nine digits avoid the exhausted
digits (and hold each one-left digit at most once): about 0.80 · 0.7^9 of
all residues, 32 million of a billion, when 0, 1 and 2 are exhausted. It is
grown digit by digit on the device: a residue's next digit d extends it by
d·10^j, and digit j of the new square is (floor(old square / 10^j) + 2·d·old
residue) mod 10.

**4. The next nine digits, by one addition per root.** For a fixed wheel
residue, the square's digits 9..17 are those of (2 · cell · residue +
floor(residue² / 10^9)) mod 10^9 — they depend on the cell only mod 10^9,
and stepping the cell by one adds 2 · residue mod 10^9 (by three, at
n = 9, 10). Stage 2 gives every GPU thread one wheel residue and walks it
across the block's cells: one addition and one table test of nine digits per
root — the nine digits split as a 4-digit and a 5-digit chunk, each looked
up in a bitmap of the chunks that avoid the exhausted digits, held in
shared memory. Where stage 2 lets a quarter or more of its roots through
(only 0 exhausted, as in the a(7) canary sweep), it also tests digits 18..23
the same way, tracking the square of the cell mod 10^9 and the carry of the
addition incrementally (stage 2.5); where fewer pass (0 and 1 exhausted:
13%; 0, 1, 2: 4%) stage 3's first pass does that test more cheaply and
stage 2.5 is off. The survivors are buffered per warp, 32 at a time, and
each full buffer gets that first pass on all 32 lanes at once: the root's
lowest three base-10^9 limbs squared — at the production wheel depth the
lowest limb of the root is its wheel residue and the next is the cell, so no
division is needed — and digits 18..23 tested. Only the roots that pass,
about one in eight, are written to a queue for stage 3; the rest never
leave the chip.

**5. Every survivor squared in full.** Stage 3 squares each queued root in
full, on full warps (only the limbs below the prefix), and reads it from the
units digit: the **clean depth** is the number of digits
before the first exhausted digit or the second occurrence of a one-left
digit. A root clean to depth 24 or more is counted in the census by its
depth; a root whose whole tail is clean has its full digit counts taken
(prefix plus tail), and its **distance** from a term — the fewest digit
changes that would make it one: keep the n most frequent digits, pay
|count − n| on each and the whole count on the rest, halve. Distance 0 is a
term; distance 1 is a `[NEAR]`.

**The census** is therefore: per clean depth from 24 up, how many roots and
the xor of their offsets from the start; the number of fully clean squares;
their distances; and the squares at distance 0 or 1, listed. Each root is
judged by the census block holding it, never by how a sweep was cut into
launches, so the census of a stretch is the same however it was swept (gate
P6) and at any wheel depth (P7). It is the populated quantity the frozen
benchmark fingerprints pin, and the one the `[STATUS]` line reports.

**The benchmark class.** A benchmark must not be able to find a term
(CLAUDE.md 0a). Below a start no square can be one, but with blocks of 10^10
the prefix there is almost always infeasible (below the least admissible
value, the first digit that differs from it must be an exhausted one), so
those windows measure skipping, not sweeping. At n = 9 and 10, though, a
term's root is 0 mod 3 (item 1), so the roots that are 1 mod 3 of a window
INSIDE the real search region cannot square to a term, and the engine does
identical work on them. score.py's a(9) and a(10) shapes sweep that class;
gate P8 holds it to the CPU engine. a(8) has no such class (every residue
mod 9 is some digit set's), so its shape stays below the start, as a check
of the opening rather than a price of it.

**Numeric hygiene.** There is no primality and no certificate here, and
huntlib's ceiling (K_CEIL, 10^40) is a prime hunt's: it does not apply. The
ceiling of each term's search is the last root whose square has n^2 digits,
and the campaign's ceiling is a(10): the entry ends there. Every engine
quantity is exact integer arithmetic — 32-bit residues and steps, 64-bit
products, base-10^9 limbs in stage 3 (column sums below 7·10^18) — and every
root is carried as (cell, residue), never as a 50-digit number on the
device.

## The model

[balanced_model.py](balanced_model.py) writes
[model_results.json](model_results.json).

**What it counts.** A digit DP counts exactly how many admissible n^2-digit
numbers (n distinct digits, each n times) lie below any bound: for every
position of the bound and every smaller digit there, the ways to finish the
remaining positions with the remaining counts — a multinomial — summed over
the digit sets still possible. The squares between two consecutive roots'
squares are treated as falling among the admissible numbers at random, with
one correction that is not random: a square hits a value whose digit sum is
c mod 9 with nine times f(c) the uniform chance, f(0) = 1/3 and f(1) = f(4)
= f(7) = 2/9 (the residues of squares mod 9), because the digit sum of an
admissible number with digit set S is n · sum(S). The expected number of
terms among the roots of a stretch is the sum over digit sets of that
factor times the admissible count between the stretch's first and last
squares, divided by twice the root; the first term is the first event of a
Poisson process.

**Validation, on terms it did not help find.** The published a(2)..a(7) sit
at model quantiles 0.94, 0.01, 0.10, 0.56, 0.18 and 0.93 (mean 0.45): they
scatter (gate M2). The design handoff's cruder model, without the mod-9
factor, ran three times high on these same terms; this one does not.

**Predictions** (stated before the run), in roots past each start, and the
clock at the rates measured 2026-11-29 (BENCHMARKS.md):

| term | Q1 | median | Q3 | P90 | clock median (P90) |
|---|---|---|---|---|---|
| a(8) | 1.13·10^12 | 3.25·10^12 | 6.43·10^12 | 1.02·10^13 | 0.6-1.9 s (2-6 s), estimated* |
| a(9) | 5.62·10^13 | 7.33·10^13 | 1.18·10^14 | 1.72·10^14 | 1.3 s (3.8 s) |
| a(10) | 2.46·10^14 | 5.46·10^14 | 1.04·10^15 | 2.00·10^15 | 3.5 s (12.8 s) |

a(9)'s clock is its first 3.3·10^13 roots (0, 1, 2 exhausted) at 1.0·10^14
roots/s and the rest (0 and 1 exhausted, one more 2 allowed) at 4.0·10^13.
a(10)'s whole search is in one configuration (0, 1, 2 exhausted, for 10^20
roots), measured at 1.56·10^14 roots/s. *a(8) has no term-free window with
its configuration (see "The benchmark class"), so its rate is bracketed
rather than measured: 1.7·10^12 roots/s from the term-free part of the block
holding its start (a lower bound: that window is too short for the engine's
walk), about 5·10^12 from a(9)'s measured cost per wheel point at a(8)'s
stride (OPTIMIZATION_LOG.md, the termination section). To these add the
canary prelude (about 1 s) and the rest of the startup (about half a
second; the first run on a machine also compiles the kernels, a few
seconds, cached afterwards).

**How the finds scored: the model ran late.**

| term | model's P(term ≤ find) | offset over the median |
|---|---|---|
| a(8) | 0.86 | 2.75x |
| a(9) | 0.98 | 3.66x |
| a(10) | 0.96 | 4.41x |

The three exposures sum to 9.06. A correct model gives that sum a Gamma(3, 1)
law, which puts only 0.006 above it.

* **Not a missed term.** The independent re-sweep found no term below any of
  the three.
* **One measured, unmodelled cause.** A square's lowest digits are not
  random: only 14.3% of residues mod 10^8 have a square whose last eight
  digits avoid 0 and 1 (16.8% for random numbers), and only 4.6% avoid 0, 1
  and 2 (5.8%). That makes the model about 1.2x optimistic, and corrected
  for it the tail is about 0.02.
* **The rest** is chance or an unmeasured correlation. With the entry
  complete, no re-fit has been made.

RESULTS.md, "The finds against the model", has the details. The campaign's
clock of 29.2 s matched the 28–32 s planned at these rates.

## Running it

Requirements: Python 3.12+, NumPy, CuPy with a CUDA GPU (developed on an RTX
4090, CUDA 13), and nothing else — no SymPy (there is no primality here).
The oracle and the CPU engine need only the standard library and NumPy.

```
python launch.py --selftest   # the gate battery: must end ALL GREEN (~80 s)
python score.py               # gates x the four frozen benchmarks (~90 s)
python launch.py --status     # reads the checkpoint, writes nothing
python launch.py              # THE CAMPAIGN -- the owner's command
```

The campaign has been run (2026-11-29) and the entry is complete. With the
campaign checkpoint in place, `--status` lists the three terms. The
checkpoint is a runtime file and is not in the repository, so in a fresh
checkout `python launch.py` repeats the whole campaign from scratch, about
half a minute on an RTX 4090.

`python launch.py` runs the canary prelude (a(2)..a(7) rediscovered from
their starts), then a(8), a(9) and a(10) in order, and stops by itself when
a(10) is found: the entry is then complete. Options: `--stop-on-discovery`
(stop after THIS run's next term), `--to X` (stop the current term's search
X roots past its start), `--fresh` (discard the checkpoint), `--heartbeat S`,
and two throttles: `--gpu-yield-ms N` (idle N ms after each ~0.5 s segment,
~2% per 10 ms) and `--gentle` (idle 10% of each segment, ~9%). Ctrl+C stops
cleanly at the last segment boundary (exit 130, no traceback) and a rerun
resumes there.

**What the first lines should show (the acceptance check).** A `[STAGE]`
line with the device report; six `[CANARY-GOLD]` lines, a(2) through a(7),
the last after about a second; then `[STATUS]` lines every 30 s of the form
`a(8) | … roots from the start | … roots/s | census depth 24:… | dist 1:…
| near … | P(a(8) by now) …% | next: a(8) Q1 at 1.13e+12 (ETA …)`. The
rate should be of the order of 10^12-10^13 roots/s at a(8), 4·10^13-10^14 at
a(9) and 1.5·10^14 at a(10)
(BENCHMARKS.md has each), `device` near 100% of wall, and `next` must name
the current term's rungs. Each term found prints a `[DISCOVERY]` banner and
an evidence file `evidence/balanced_a<n>.json`; the campaign then moves to
the next term without stopping. With a heartbeat of 30 s the whole entry
may well be finished before the first `[STATUS]` line: the log is then the
prelude, the `[NEAR]` lines, three `[DISCOVERY]` banners and the final
`[STAGE]` line. So it went on 2026-11-29: 29.2 s in all, with 211 `[NEAR]`
lines, all before a(8). On a(9)'s and a(10)'s lines no NEAR is possible
(RESULTS.md, "The census").

**For the OEIS (the owner's).** With the data section at about 260
characters, a(1)..a(8) come to 211, so a(8) fits in the data; adding a(9)
would make 293, so a(9) and a(10) belong in a b-file. That b-file is
[evidence/b052099.txt](evidence/b052099.txt), n = 1..10, one "n a(n)" pair
per line, ready to upload. Each evidence file's `oeis_terms` says what goes
where.

## Trust

The repository-wide discipline is in [CONVENTIONS.md](../CONVENTIONS.md).
Specific to this project:

* **Three implementations.** The oracle (the definition: `math.isqrt`,
  `str()`, digit counts, every n-subset of the digits for a distance) never
  imports an engine. The CPU engine (integer arithmetic, a wheel built by
  squaring every residue, digits read one divmod at a time) and the GPU
  engine (string prefixes, a wheel grown on the device, chunk tables, limb
  arithmetic) share no code; the only thing both read from the oracle's file
  is the census definition (the block sizes and the census floor). The
  oracle equals the CPU engine root by root on 67 windows (gate C3); the GPU
  engine equals the CPU engine at every recorded depth on those and on
  twelve populated windows at the campaign's heights (P3, P4) and in the
  benchmark class (P8).
* **Canaries.** Every campaign start rediscovers a(2)..a(7) from their
  starts with the production engine and halts (exit 2) if any differs or
  anything is listed before it.
* **A find's three confirmations**: the engine's own digit counts; the
  oracle on the square itself (a square, n^2 digits, n distinct each n
  times, distance 0); and a re-derivation — the census block holding the
  find re-swept at a different wheel depth (identical census, the same least
  term) and the CPU engine's independent sweep of the two million roots
  below it (this root its only term). Any disagreement halts the campaign.
* **Least-ness.** Every root from the start's root to the find was examined
  in order. A root not listed was dropped only for an exhausted digit or a
  repeated one-left digit below its block's common prefix, for a residue mod
  3 no digit set allows, or because its block's prefix was already
  infeasible — each a necessary condition, proved (README items 1–3) and
  gated (P1–P8). The evidence file records the sweep's span.
* **An independent re-sweep of every line** (2026-11-29, after the campaign).
  Code that shares nothing with the engines examined every root from each
  start to its term. It covered all residues mod 3 and skipped no block. It
  set a root aside only when one of its square's 40 lowest digits was a digit
  the line's shared leading digits already use n times, and squared every
  other candidate in full. It found exactly one term on each line, the
  claimed one, and reproduced the campaign's census number for number: every
  clean-depth bin, the fully clean squares, the distance histogram and the
  211 NEARs. RESULTS.md, "The least-claim basis", gives the method and its
  validation.
* **What is not claimed.** The census and the fingerprints are this engine
  design's quantities (they depend on the block size and the census floor,
  which the checkpoint key names). The model is a heuristic: it was
  validated on six published terms, and it ran late on the three found here.
