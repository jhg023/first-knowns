# Optimization log — doubling-ladders

> **Authorship disclaimer:** every line of code and documentation in this
> project was authored by **Claude (Anthropic's AI)** at the repository
> owner's direction.

Every attempt → measurement → kept/rejected, failures included. Read
[OPTIMIZATION.md](../OPTIMIZATION.md) and [INNOVATION.md](../INNOVATION.md)
before adding a round; CLAUDE.md 3b says where a round is measured: at the
filter whose term takes days, never at the opening.

## Round 0 — the engine as built, nothing measured (2026-10-26)

**The target of every later round (rule 3b).** Both families' day-long
filter is n = 10: A069179's a(10) has a model median of 1.3×10²⁸ from
a(9)'s own median (4.7×10²⁴; P10 9×10²⁶, P90 7.4×10²⁸) and A066081's a(10)
a median of 3.3×10²⁷ from a(9)'s (1.3×10²⁴; P10 2×10²⁶, P90 1.9×10²⁸) —
weeks and days at any rate this engine is likely to run; a(7), a(8) and
a(9) of A069179 and a(9) of A066081 are seconds to minutes, and both
a(11)s (medians 1.1×10³² and 2.6×10³¹) are years. So the SCORE shape sits
at A069179 n = 10 (at the a(9) median, where its line opens) with A066081's
n = 10 beside it (B10), and every A/B below is measured at those two
filters with their planned engines; the openings are checked, not
optimized (the 5g table at the end of each round).

**What was built.** cyclotomic-ladders' engine v2 and planner p2 taken
whole: polynomial-runs' window sieve (a wheel of up to three CRT levels
planned per filter, the strongest sieve primes through bit-pattern windows
on the pairs layout with the halved pattern, in-block compaction rounds,
generated tail rounds, the last one included) with power-ladders' device
Fermat stage, every constant as that project left it after its own rounds
(BIT_SURV 0.0065, WINDOW_TABLE_BYTES 12 KB, PAT_BYTES_MAX 24 KB, CREL_WIDTH
with 160 periods 1.06 over 128 and flat past it, PRP_Q2 8192,
K2_ROUND_PRIMES_MAX 64, TAIL_ROUND_DROP 0.7, the queue margins and block
shapes). What changed is the mathematics the kernel is handed: the killed
set of a prime q is one residue per linear form (x ≡ −b·a⁻¹ mod q:
doubling_search.killed_residues), the Fermat stage forms each value as
a·x + b (a multiply of x by a u32 constant and an add or subtract of a u32
constant, in place of a cyclotomic Horner chain), and the forced class is
X ≡ 0 or m ≡ unit/2 modulo the product of 2 and every odd prime q with
⟨2, −1⟩ = (ℤ/q)* and n ≥ (q − 1)/2 — the first non-zero class residue
this machinery has carried.

**What this means for the constants.** Every planner and kernel constant
was swept on another project's filters and is a HYPOTHESIS here. The
regime is the polynomial runs' and stronger: a prime kills one residue per
form and the small primes saturate (23 keeps 3 classes, 29 nine, 17 nine
at n = 10), so the primes to 59 keep 9.6×10⁻¹⁰ of the line at n = 10 and
the hunt is paid in line; the window reaches BIT_SURV after 28 primes at
n = 10 (64 on the cyclotomic ladders), so the per-residue fixed work is a
larger share of a window than it was there; the Fermat stage sees few
survivors per unit of line and is a small share. Nothing has been
measured. In particular:

* the phase split (window / in-block rounds / tail / Fermat stage) at
  A069179 n = 10 and A066081 n = 10 is unknown;
* PRP_Q2 = 8192 was chosen where ten power forms left 10⁻⁵ of the
  candidates at 2²⁰; here twenty linear forms leave 10⁻⁷ of the post-wheel
  candidates at 2¹³, so the depth that balances the tail against the
  Fermat stage is probably shallower;
* the planner's wheel at n = 10 is the wheel to 61 in three levels,
  (17, 23, 29, 31, 37, 41), (43, 47, 53), (59, 61), on the WIDE record at
  256 periods (W' = 2.06×10¹⁷ admits 88 periods of the narrow record,
  under WIDE_MIN_PV); whether the narrow record on a shorter wheel, or a
  wheel with 67 in place of 31 (the weakest prime in the wheel: it keeps
  21 of 31), or the primes above the planner's WHEEL_TOP = 89 (97 keeps
  77 of 97, 101 keeps 81) beat it is a measurement;
* the Fermat stage's form count (PRP_FORMS = 6, three pairs) and the
  census floor were set for a regime with millions of survivors a second;
  here the host sees 2,000 (n = 9) to 28,000 (n = 7) values a second at
  the openings (the wiring drill's live sizing), a quarter of a core.

**What the engine read, as built** (score.py's shapes, one reading each,
16 launches of the segment at the shape's height, the first launch
unpipelined; `freeze.py`, the session scratchpad):

| shape | filter | wheel | record, width | registers, blocks/SM | window primes | rate |
|---|---|---|---|---|---|---|
| SCORE | A069179 n = 10 at 4.7×10²⁴ | (17,23,29,31,37,41),(43,47,53),(59,61) | wide, 256 | 76, 6 | 28 | 7.39×10²¹ X/s |
| B10 | A066081 n = 10 at 1.2×10²⁴ | the same | wide, 256 | 76, 6 | 28 | 7.36×10²¹ m/s |
| S7 | A069179 n = 7 at a(6) | (17,19,23,29,31),(37),(41) | narrow, 160 | 69, 6 | 32 | 1.05×10¹⁹ X/s |
| S8 | A069179 n = 8 | (17,19,23,29,31,37),(41,43),(47) | narrow, 160 | 68, 6 | 31 | 8.6×10¹⁹ X/s |
| S9 | A069179 n = 9 | (17,23,29,31,37),(41,43,47),(53,59) | narrow, 256 | 74, 6 | 30 | 1.49×10²¹ X/s |
| B9 | A066081 n = 9 at a(8) | the same | narrow, 160 | 66, 6 | 30 | 1.38×10²¹ m/s |
| S11 / B11 | n = 11 | (17,29,31,37,41,43),(47,53,59),(61,67) | wide, 256 | 72, 5 | 26 | 6.4×10²² /s |

At 7.4×10²¹ X/s the a(10) line of A069179 reaches its median in 21 days
(Q1 6 days, P90 115 days) and A066081's a(10) in 5.2 days (Q1 1.4 days,
P90 30 days); the Wroblewski bound on a(9) is reached in 16 seconds at the
n = 9 rate. (The 2026-10-26 survey priced these filters at 5×10¹² candidates
a second after the wheel to 59 — 30 and 7 days; the engine as built runs
7.1×10¹² candidates a second at n = 10.)

**What the next rounds owe first** (OPTIMIZATION.md Rule 1a, CLAUDE.md
3b, 5g): the phase split with CUDA events at both n = 10 filters on the
planned engines; Nsight Compute on the sieve kernel there; a paired A/B of
PRP_Q2 (2¹¹ to 2¹⁶), of the Fermat stage's form count, of the record (the
wheel to 59 narrow against the wheel to 61 wide), of the wheel primes
(67 for 31; 97 and 101 above WHEEL_TOP) and of the window width and
depth; the launch size; then the BENCHMARKS.md rates and the acceptance
test of 5g, which is the owner's to run.
