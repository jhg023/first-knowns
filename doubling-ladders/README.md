# doubling-ladders — A069179, A066081 and A068635

> **Authorship disclaimer:** every line of code and documentation in this
> project was authored by **Claude (Anthropic's AI)** at the repository
> owner's direction.

**Independent mathematical review:** Codex (OpenAI) maintains static
analysis and implementation proposals in [codex-reviews/](codex-reviews/README.md).
These reports follow the repository's [review workflow](../CODEX_REVIEWS.md);
Claude's original implementation and historical records retain their authorship.
Not yet reviewed.

A GPU hunt for the next terms of two **doubling ladders** — one unknown
and 2n conditions that are linear forms in it whose coefficients are powers
of two. **A069179** asks for the least number X such that for each k in
(0 to n−1), 2^k·X − 1 and 2^k·X + 1 are primes: n twin pairs, each the
double of the one before — the least **bi-twin chain** of n twin pairs.
**A066081** asks for the smallest m such that m + 2^j and m − 2^j are prime
for all 0 < j ≤ n: n twin pairs placed symmetrically about m at the
distances 2, 4, ..., 2^n. **A068635**, "smaller of the first twin pair to
yield a twin pair chain of length n", is A069179 less one (its own %Y
line), so every A069179 find settles it too. Don Reble published A069179's
six terms in April 2002 and nothing has moved since; A066081 (Frank
Ellermann, December 2001) was extended to a(8) by Don Reble, Jim Fougeron
and Phil Carmody in February 2002 and has not moved since. The longest
bi-twin chain anyone has found has nine pairs (Jaroslaw Wroblewski, 2008:
X = 1873321386459914635 · 13# · 2 = 1.125×10²³, which bounds a(9) above);
no chain of ten pairs is known, so A069179's a(10) — the filter this
project's clock sits at — would be the longest bi-twin chain ever found.
**No results yet**: the project was built on 2026-10-26 and no campaign
has run ([RESULTS.md](RESULTS.md)).

**Status: ACTIVE** — built and gated 2026-10-26; being optimized at the
day-long filters ([OPTIMIZATION_LOG.md](OPTIMIZATION_LOG.md)). A069179
opens at X = 73,768,891,456,260 = a(6) with a(7) open; A066081 at
m = 64,606,701,602,327,559,675 = a(8) with a(9) open. Whoever runs a
campaign runs `python launch.py --selftest` and `python score.py` first
(CLAUDE.md rule 2); the campaigns themselves are the owner's to start
(rule 0a).

## The problem

| entry | name (%N), verbatim | published | frontier | last moved |
|---|---|---|---|---|
| [A069179](https://oeis.org/A069179) | Least number X such that for each k in (0 to n-1), 2^k*X-1 and 2^k*X+1 are primes. That is, there are N twin primes, each the "double" of the previous. | a(1)–a(6) | a(6) = 73,768,891,456,260 | Don Reble, Apr 2002 |
| [A066081](https://oeis.org/A066081) `hard` | a(n) = smallest m such that m+2^j and m-2^j are prime for all 0 < j <= n. | a(1)–a(8) | a(8) = 64,606,701,602,327,559,675 | Phil Carmody, Feb 2002 (a(8)); Jim Fougeron (a(7)); Don Reble (a(5), a(6)) |
| [A068635](https://oeis.org/A068635) | Smaller of the first twin pair to yield a twin pair chain of length n. | a(1)–a(6) | a(6) = 73,768,891,456,259 | Don Reble, 2002 (= A069179 − 1, its %Y line) |

A069179's a(1) to a(6) are 4, 6, 211050, 253680, 41887255410,
73768891456260; A066081's a(1) to a(8) are 5, 9, 15, 50943795, 40874929095,
616517522595975, 93487500801880185, 64606701602327559675. **Both ladders
nest**: every condition of index n is one of index n + 1, so a(n+1) ≥ a(n)
and the sweep for a(n+1) starts AT a(n) inclusive (G1 reads every
published run as exactly its index in pairs; A069179's comment on a(6) —
64·a(6)+1 is prime but 64·a(6)−1 is not — is the stopper of its run). A
run is counted in **forms**, pair by pair (X − 1, X + 1, 2X − 1, 2X + 1,
…; m − 2, m + 2, m − 4, m + 4, …), and the OEIS index a run settles is its
number of complete pairs: a run may carry one more prime form than its
pairs (a(1) = 4 of A069179 runs 3, 5, 7 then 9), never a whole extra pair.

**Which number goes in the OEIS.** A069179's name gives the term the letter
**X** and the exponent k; A066081's gives **m** and j. An evidence file
carries the integer under that letter, `forms` reads "2^k*X - 1 and
2^k*X + 1, k = 0..n-1" or "m + 2^j and m - 2^j, 0 < j <= n", and
`oeis_terms` is literally what to submit — `{"7": <integer>}` reads "a(7)
is this integer". An A069179 record's `also_settles` lists X − 1 for
A068635 at the same index, under `a(n)`: that entry's name gives the term
no letter.

## The mathematics of the engine

**The killed set.** For a prime q and a form a·x + b with q not dividing
a, q divides the value exactly when x ≡ −b·a⁻¹ (mod q): one residue per
form. Modulo an odd prime the kill set of A069179 at index n is
{∓2⁻ᵏ : k < n} and A066081's is {∓2ʲ : 1 ≤ j ≤ n}; both have the size of
{±2ᵏ : k < n}, which `doubling_reference.w_formula` counts, and 0 is never
killed by an odd prime (the value at 0 is ±1 or ±2ʲ). Modulo 2 the two
entries differ: X is even (X ± 1 are odd) and m is odd (m ± 2ʲ are odd).
The oracle walks every residue and evaluates the forms; the CPU engine
inverts each form; G2b and G3 pin them to each other and to direct
divisibility of the values, at every prime under 300 and on primes to 2²⁰.
Three consequences shape everything:

* **The wheel is STRONG.** A prime kills up to 2n residues and the small
  primes saturate: the primes to 59 keep 2×10⁻⁸ of the line at n = 7 and
  9.6×10⁻¹⁰ at n = 10 (the polynomial runs' regime: the hunt is paid in
  line, and the survivor path is a small share of the device). The kill
  bound 2n is the GPU tail's residue list, so the last expressible filter
  is n = 64.
* **The forced primes have a theorem.** A prime q is forced — it leaves one
  residue class — exactly when {±2ᵏ : k < n} is every nonzero residue: for
  odd q, when the subgroup ⟨2, −1⟩ of (ℤ/q)* is the whole group and
  n ≥ (q − 1)/2. So 3 is forced from n = 1, 5 from 2, 7 from 3, 11 from
  5, 13 from 6, 19 from 9, 23 from 11, 29 from 14 — and 17, 31, 41 and 43
  are never forced (2 and −1 generate a proper subgroup there). 2 is forced
  from n = 1 on both. G2c proves the walk equal to the theorem at every n
  to 30 on both entries. The campaigns run in the forced class: X ≡ 0 and
  m ≡ unit/2 (mod unit), the unit 30030 at n = 6..8, **570,570** at
  n = 9..10 and 13,123,110 from n = 11 (X ≡ 0 and m ≡ 285,285 modulo
  570,570 at the day-long filters).
* **Every index is attainable** (admissible at every prime: the class
  above survives), so Dickson's conjecture applies to both ladders.

**The engine** is cyclotomic-ladders' engine v2 taken whole
([OPTIMIZATION_LOG.md](OPTIMIZATION_LOG.md) round 0): polynomial-runs'
window sieve (a wheel of up to three CRT levels planned per filter, the
strongest sieve primes tested 160–256 periods at a time through bit-pattern
windows on the pairs layout, in-block compaction rounds, generated tail
rounds) with power-ladders' device Fermat stage, which Fermat-tests the
leading six forms (three pairs) of every sieve survivor on the device in
multi-limb Montgomery arithmetic so that only a few thousand values a
second reach the host. The kernel never sees a form, only the residues each
prime kills, so what is this project's is the kill set above and the
stage's value arithmetic — a multiply of x by the u32 constant a and an
add or subtract of the constant b. Candidates are carried as (base,
offset) with the base a Python integer, so the 10⁴⁰ ceiling and the 2⁶⁴
boundary cost nothing (G9 pins the GPU stream to the CPU engine's bit for
bit on 27 populated windows at heights 34 to 10⁴⁰, both families, x space
and class space). The wheel, the class, the sieve depth and the window are
PLANNED per filter and never stored (`doubling_gpu.plan`, by expected clock
to a confirmed find); at n = 10 the planner takes the wheel to 61 in three
levels, (17, 23, 29, 31, 37, 41), (43, 47, 53), (59, 61), on the wide
survivor record at 256 periods — the period W = 570,570 · 2.06×10¹⁷ =
1.18×10²³ of X, a segment of 256 periods 3.0×10²⁵, 0.2% of a(10)'s median
search, so a find is confirmed within minutes of being passed.

**The exception zone.** A kill by q proves nothing unless the value exceeds
q, and the smallest value is X − 1 or m − 2ⁿ, so the engines refuse to run
at or below X = q2 + 1 and m = q2 + 2ⁿ and the integers below are classified
one at a time on the host. Both campaigns open far above it; the drill
campaigns (opened at a(5) and a(7)) do too; a(1), a(2) of A069179 and
a(1)–a(3) of A066081 live in it and the zone drill finds them.

**The ceiling and the proofs.** The term is bounded by huntlib's K_CEIL =
10⁴⁰ on both families. The deterministic Miller–Rabin bound is passed by the
largest value at X = 6.5×10²¹ (A069179, n = 10) and m = 3.3×10²⁴ (A066081),
so the day-long campaigns classify on a strong probable-prime chain and
prove every value of a discovery by certificate: on A069179 the value
less one (plus forms) or plus one (minus forms) is 2ᵏ·X, completely
factored by one factorization of X — BLS75 Theorem 1 and Theorem 15 (a
Lucas sequence per prime) respectively, a prime factor of X past the bound
carried as a subproof; on A066081 the values m ± 2ʲ have no structure and
huntlib's bounded search on the value less and plus one proves them — the
certificate drill proved 8 of 8 sampled prime values at m ~ 10²⁷ (the
day-long filter's height) and 8 of 8 at the 10⁴⁰ ceiling, which is the
measurement rule 5h asks for.

## The odds model

Bateman–Horn over the 2n forms of an index, the singular series computed
from the sieve's own kill sets (doubling_model.py; the two entries share
their series since their kill sets have the same size at every odd prime,
and A069179's medians lie further out because its values are the larger).
**Validation (G11)**: at the nine published terms searched above the
exception zone (a(3) to a(6) of A069179, a(4) to a(8) of A066081, each from
its predecessor), E sums to 6.87 against a Gamma(9, 1) law (P = 0.25, inside
both tails; per family 0.46 over 4 and 1.01 over 5; quantiles 0.01–0.85) —
A069179's terms have come early (a(4) = 253,680 within 20% of a(3)).
Predictions, stated before any run (model_results.json):

| term | from | Q1 | median | Q3 | P90 |
|---|---|---|---|---|---|
| A069179 a(7) | a(6) = 7.38×10¹³ | 8.5×10¹⁶ | 3.2×10¹⁷ | 9.2×10¹⁷ | 2.0×10¹⁸ |
| A069179 a(8) | a(7)'s median | 1.6×10²⁰ | 6.1×10²⁰ | 1.7×10²¹ | 3.6×10²¹ |
| A069179 a(9) | a(8)'s median | 1.3×10²⁴ | 4.7×10²⁴ | 1.3×10²⁵ | 2.7×10²⁵ |
| A069179 a(10) | a(9)'s median | 3.8×10²⁷ | 1.3×10²⁸ | 3.6×10²⁸ | 7.4×10²⁸ |
| A069179 a(11) | a(10)'s median | 3.3×10³¹ | 1.1×10³² | 3.0×10³² | 6.1×10³² |
| A066081 a(9) | a(8) = 6.46×10¹⁹ | 3.4×10²³ | 1.3×10²⁴ | 3.6×10²⁴ | 7.7×10²⁴ |
| A066081 a(10) | a(9)'s median | 8.9×10²⁶ | 3.3×10²⁷ | 9.1×10²⁷ | 1.9×10²⁸ |
| A066081 a(11) | a(10)'s median | 7.2×10³⁰ | 2.6×10³¹ | 7.1×10³¹ | 1.5×10³² |

Wroblewski's nine-pair chain bounds A069179's a(9) at or below 1.125×10²³,
under the model's P10 for that index: either he searched exhaustively, or
a(9) is early; the campaign settles it in a minute either way. The clock to
each median at the engine's measured rates is in
[BENCHMARKS.md](BENCHMARKS.md); at round 1's rates a(7), a(8) and a(9) of
A069179 and a(9) of A066081 are seconds to minutes, A066081's a(10) about
five days and A069179's a(10) about nineteen days at the median, and the
a(11)s are decades. The model has run early and late elsewhere in this
repository (mean E 0.70 to 1.62): read the quantile table, not the median.

## Running it

Requirements: an NVIDIA GPU with CuPy (developed on an RTX 4090, CUDA 13,
CuPy 14), Python 3.12+, numpy, sympy (gmpy2 recommended).

```
python launch.py                            # the hunt: A069179, indefinite, resumable
python launch.py --family A066081           # the other ladder
python launch.py --status [--family F]      # where the cursor is; reads, never writes
python launch.py --selftest                 # the full gate battery
python score.py                             # gates x fingerprinted benchmark
```

One checkpoint and one ledger per family; one campaign runs at a time.
Throttles, each priced in `--help`: `--workers`, `--gpu-yield-ms`,
`--gentle`. **The first battery after a kernel change compiles every
configuration once** (NVRTC) and runs longer than a warm one. The
acceptance test of CLAUDE.md 5g — each family started fresh with no flags,
its first `[STATUS]` lines read for the pool, the rate and the rung — is
the owner's to run, being a campaign start. A068635 is not a `--family`:
it is the derived entry, settled by A069179's finds (`also_settles`).

## Trust

The repository's machinery is described in [CONVENTIONS.md](../CONVENTIONS.md):
an oracle in sympy (doubling_reference.py), a CPU engine marking a dense
line (doubling_search.py; the dense t line of the class where no dense x
line fits), the GPU engine pinned to it bit for bit on populated windows at
every height to the 10⁴⁰ ceiling (G9), frozen benchmark fingerprints,
canaries that must rediscover published terms in both families (a(5) and
a(6) of A069179, a(7) and a(8) of A066081), a three-way discovery protocol
with a factor witness for the form that stops a run, and certificates for
every value of a discovery, re-verified before they are written. What is
this project's:

* **The forcing theorem is proved and checked**, not assumed: the walk's
  forced primes equal "2, and the odd q with ⟨2, −1⟩ = (ℤ/q)* and
  n ≥ (q − 1)/2" at every n to 30 on both entries (G2c), and the CPU engine
  raises if its kill sets ever force something else (forced_unit).
* **The class modulo 2 differs between the entries** (X even, m odd), and
  the class-space machinery carries a non-zero class residue for the first
  time in this repository: m ≡ 285,285 (mod 570,570) at the day-long
  filter. G7, G9, G13, G15 and G17 check the class on both families.
* **The Fermat stage's arithmetic** (a·x + b in u32 limbs) equals Python's
  pow on every limb count it compiles, for the forms of both families
  through n = 11 at heights to 10³⁹, and its stream equals the CPU sieve
  filtered by a CPU Fermat chain (G23).
* **The derived entry** A068635 is A069179 less one at every index (G1d on
  the data; the rider drill on the rule), carried under a(n).
* **The protocol rejects the near misses that are specific to pairs**: a
  run claimed one form too long (whose stopper would be prime) and a run
  one pair too long are both refused (the protocol drill).
