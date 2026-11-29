# doubling-ladders — A069179, A066081 and A068635; A341217, A049500, A124116 and A354456

> **Authorship disclaimer:** the implementation and original project
> documentation were authored by **Claude (Anthropic's AI)** at the
> repository owner's direction, including the four entries of other bases
> added on 2026-11-27. **Codex (OpenAI)** authored the independent
> static mathematical review and its review documentation on 2026-10-27,
> preserved in [codex-reviews/](codex-reviews/README.md); those reviews
> predate the four added entries, which have not been reviewed.

**Independent mathematical review:** Codex (OpenAI) maintains static
analysis and implementation proposals in [codex-reviews/](codex-reviews/README.md).
These reports follow the repository's [review workflow](../CODEX_REVIEWS.md);
Claude's original implementation and historical records retain their authorship.
The [2026-10-27 review](codex-reviews/2026-10-27-static-review.md) and
[finding ledger](codex-reviews/README.md) contain the mathematical proposals
and validation handoff; no implementation or runtime validation was
performed as part of that review.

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
and Phil Carmody in February 2002 and had not moved since. The longest
bi-twin chain anyone has found has nine pairs (Jaroslaw Wroblewski, 2008:
X = 1873321386459914635 · 13# · 2 = 1.125×10²³); no chain of ten pairs is
known, so A069179's a(10) — the filter this project's clock sits at —
would be the longest bi-twin chain ever found. **Results** (the owner's
campaigns, 2026-10-28 to 2026-11-27): A069179's a(7), a(8) and a(9), and
with them A068635's, and A066081's a(9) and a(10), the first advance on
all three since 2002. **A069179's a(9) is Wroblewski's chain itself, now
proved the least X with nine twin pairs** ([RESULTS.md](RESULTS.md)).

**The same two shapes in other bases (added 2026-11-27).** **A341217** asks
for the lesser of the first pair of twin primes that starts a chain of k
pairs of twin primes (p(1),p(1)+2), ..., (p(k),p(k)+2) where p(j+1) =
5·p(j)+4. Since p(j+1) + 1 = 5·(p(j) + 1), the chain is p(j) = 5^(j−1)·(p(1)+1)
− 1: A069179's bi-twin chain with 5 for 2, written in p(1). Its chains are
**exact**: a(k)'s chain has k pairs and not k + 1, so a(3) = 5 lies below
a(2) = 11 (the entry's %e lines). It has six terms (J. M. Bergot and Robert
Israel, February 2021; a(5) and a(6) by Martin Ehrenstein the same month).
**A049500** asks for the smallest prime p such that p + 4^k is also prime
for all k = 1, ..., n (to a(15), Mikk Heidemaa, May 2025, who also reports
a(16) > 10¹⁴); **A124116** for the smallest positive integer a(n) such that
a(n) + 10^k is prime for 1 ≤ k ≤ n (to a(16), Jens Kruse Andersen,
September 2022); **A354456** for the least number k such that k − 5^i is
prime for i = 1..n (to a(14), David A. Corneth, May 2022, who reports
a(15) > 5·10¹²). These three are A066081's shape on one side, in bases 4,
10 and 5. The engine, the gates and the launcher are shared: only the forms,
their kill sets and the forcing theorems differ (below). **Results** (the
owner's campaigns, 2026-11-27/28): A341217's a(7), a(8) and a(9), A049500's
a(16) through a(20), A124116's a(17) through a(20) and A354456's a(15)
through a(20) — the first advance on A341217 since 2021, on A124116 and
A354456 since 2022 and on A049500 since May 2025.

**Status: PAUSED — open to others** — nothing is running. Built and gated
2026-10-26, the four entries of other bases added 2026-11-27, nine
optimization rounds at the day-long filters
([OPTIMIZATION_LOG.md](OPTIMIZATION_LOG.md)). The owner's campaigns
(2026-10-28 to 2026-11-28, about 200 hours over the six) found the 23
terms and 3 riders above. All were verified and re-verified from disk, and
the campaigns ran at their benchmark rates. Each campaign was then stopped
at the filter where the next term costs days or more:

| entry | searched empty to | open | median clock |
|---|---|---|---|
| A069179 | X = 4.92×10²³ | a(10) (and A068635's) | 15 days |
| A066081 | m = 6.33×10²⁷ | a(11) | 11 years |
| A341217 | p(1) = 5.45×10²⁴ | a(10) | 38 days |
| A049500 | p = 2.46×10²¹ | a(21) | 5.0 days |
| A124116 | a(n) = 1.15×10²⁴ | a(21) | 4.5 days |
| A354456 | k = 8.00×10²² | a(21) | 4.2 days |

The clocks are to the median at the measured rates, each plus the
over-sweep of the window holding a find. The quantiles are in
[RESULTS.md](RESULTS.md) "What is open now". Whoever resumes a campaign runs
`python launch.py --selftest` and `python score.py` first (CLAUDE.md rule
2); the campaigns themselves are the owner's to start (rule 0a).

## The problem

| entry | name (%N), verbatim | published | frontier | last moved |
|---|---|---|---|---|
| [A069179](https://oeis.org/A069179) | Least number X such that for each k in (0 to n-1), 2^k*X-1 and 2^k*X+1 are primes. That is, there are N twin primes, each the "double" of the previous. | a(1)–a(6) | a(6) = 73,768,891,456,260 | Don Reble, Apr 2002 |
| [A066081](https://oeis.org/A066081) `hard` | a(n) = smallest m such that m+2^j and m-2^j are prime for all 0 < j <= n. | a(1)–a(8) | a(8) = 64,606,701,602,327,559,675 | Phil Carmody, Feb 2002 (a(8)); Jim Fougeron (a(7)); Don Reble (a(5), a(6)) |
| [A068635](https://oeis.org/A068635) | Smaller of the first twin pair to yield a twin pair chain of length n. | a(1)–a(6) | a(6) = 73,768,891,456,259 | Don Reble, 2002 (= A069179 − 1, its %Y line) |
| [A341217](https://oeis.org/A341217) | a(k) is the lesser of the first pair of twin primes that starts a chain of k pairs of twin primes (p(1),p(1)+2), ..., (p(k),p(k)+2) where p(j+1) = 5*p(j)+4. | a(1)–a(6) | a(6) = 57,703,877,539,769 | Martin Ehrenstein, Feb 2021 (a(5), a(6)) |
| [A049500](https://oeis.org/A049500) | Smallest prime p such that p + 4^k is also prime for all k = 1, ..., n. | a(1)–a(15) | a(15) = 23,631,302,781,703 | Mikk Heidemaa, May 2025 (a(13)–a(15)) |
| [A124116](https://oeis.org/A124116) `hard` | a(n) is the smallest positive integer such that a(n)+10^k is prime for 1 <= k <= n. | a(1)–a(16) | a(16) = 430,442,854,738,298,199 | Jens Kruse Andersen, Sep 2022 (a(14)–a(16)) |
| [A354456](https://oeis.org/A354456) | a(n) is the least number k such that k - 5^i is prime for i = 1..n. | a(1)–a(14) | a(14) = 394,471,192,794 | David A. Corneth, May 2022 (a(11)–a(14)) |

The four entries of other bases nest the same way, with two differences.
A341217's chains are exact, so its a(k) is searched from the definition's
floor p(1) = 3 (a(k) may lie below a(k − 1)), and a run settles the one
index it reaches exactly, if that is still open. A run is counted in forms
there too, pair by pair (p(1), p(1)+2, p(2), p(2)+2, …). A049500, A124116
and A354456 have one condition an index (p and p + 4, p + 16, …; a(n) + 10,
a(n) + 100, …; k − 5, k − 25, …). Their ladders are at-least ones, and a
published term may run past its index, which is why the data repeat a term:
A049500's a(13) = a(14) and A124116's a(12) = a(13), among others (G1 reads
each). A341217's data are 3, 11, 5, 1720949, 22362444257, 57703877539769;
A049500's run to 23631302781703; A124116's to 430442854738298199; and
A354456's to 394471192794.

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
no letter. The other bases' terms are carried under **p(1)** (A341217, whose
index is k; its record also factors p(1)+1, the integer its certificates
use), **p** (A049500), **a(n)** (A124116, whose name gives the term no
letter) and **k** (A354456).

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
  primes saturate: the primes to 59 keep 6.9×10⁻⁸ of the line at n = 7 and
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
  n = 9..10 and 13,123,110 from n = 11 — and at the day-long filter n = 10
  they put 23, which keeps three classes there, into the unit as well and
  sweep its three classes one after another: X ≡ 0, 5,705,700, 7,417,410
  and m ≡ 3,708,705, 6,561,555, 9,414,405 (mod 13,123,110), the walk of
  every admissible residue of that unit (G24; the engine section below).
* **Every index is attainable** (admissible at every prime: the class
  above survives), so Dickson's conjecture applies to both ladders.

**The other bases.** The same inversion gives each entry's kill set modulo
a prime q that does not divide its base. On A341217 it is p(1) ≡ −1 ±
5^−(j−1) for j = 1..k: the size of {±5^(j−1) : j ≤ k}, with p(1) ≡ −1 never
killed. On
A049500 it is p ≡ 0 together with p ≡ −4ᵏ for k = 1..n. On A124116 it is
a(n) ≡ −10ᵏ for k = 1..n, and on A354456 k ≡ 5ⁱ for i = 1..n. Their forcing
theorems, which G2c proves equal to the residue walk at every n to 30:

* **A341217** is a pair family like the first two, so q is forced when
  ⟨5, −1⟩ is all of (ℤ/q)* and 2k ≥ q − 1. That forces 3 from k = 1, 7
  from 3, 11 from 5, 17 from 8, 19 from 9, 23 from 11 and 37 from 18;
  5, 13 and 31 are never forced. The class is p(1) ≡ −1, so the unit is
  462 at k = 5..7 (p(1) ≡ 461) and 149,226 at k = 9..10.
* **A124116** forces q when 10 is a primitive root mod q and n ≥ q − 1,
  in the class a(n) ≡ 0: 7 from n = 6 (the entry's %F line, "a(n) ≡ 0
  (mod 7) for n > 5"), 17 from 16, 19 from 18 and 23 from 22. With a(n)
  odd the unit is 238 at n = 16..17 (a(n) ≡ 119) and 4,522 from n = 18.
* **A354456** forces q when 5 is a primitive root mod q and n ≥ q − 1,
  in the class k ≡ 0: 3 from n = 2, 7 from 6, 17 from 16 and 23 from 22.
  With k even the unit is 42 at n = 6..15 and 714 from n = 16.
* **A049500** has a short theorem: {0} ∪ {−4ᵏ} has at most 1 + (q − 1)/2
  members, because 4 is a square, so it is every residue but one only at
  q = 3. Only p ≡ 1 (mod 6) is forced, at every n. This matches the
  entry's comment that every term from a(4) is 7 or 13 (mod 30); 5 keeps
  two classes.

The wheels are weaker than the doubling ladders' (the primes to 59 keep
7.4×10⁻⁷ of the line at A341217 k = 7 and 3.7×10⁻⁵ at A049500 n = 16), but
the forms are fewer and the values smaller, and the odds model prices each
from its own kill sets.

**The engine** is cyclotomic-ladders' engine v2 taken whole
([OPTIMIZATION_LOG.md](OPTIMIZATION_LOG.md) round 0): polynomial-runs'
window sieve (a wheel of up to three CRT levels planned per filter, the
strongest sieve primes tested 160–256 periods at a time through bit-pattern
windows on the pairs layout, in-block compaction rounds, generated tail
rounds) with power-ladders' device Fermat stage, which Fermat-tests the
leading six forms (three pairs) of every sieve survivor on the device in
multi-limb Montgomery arithmetic so that only a few thousand values a
second reach the host. On the wide record (n = 10 and 11) the in-block
rounds test a prime by an inverse product: one multiply by the inverse of a
pack's modulus mod 2⁶⁴, whose top bits index a table of verdicts, in place
of a Barrett reduction a prime — 1.05x at n = 10 and 1.07x at n = 11 with
the stream unchanged (`ROUND_HASH`, G25;
[OPTIMIZATION_LOG.md](OPTIMIZATION_LOG.md) round 7, from an idea in Codex's
2026-11-17 experiments). The kernel never sees a form, only the residues each
prime kills, so what is this project's is the kill set above and the
stage's value arithmetic — a multiply of x by the u32 constant a and an
add or subtract of the constant b. The stage tests six forms on every
entry: three pairs on the pair families, p and five shifts on A049500,
six shifts on A124116 and A354456 (whose shifts up to 10⁶ fit the u32
constant; the host reads every longer run). Candidates are carried as (base,
offset) with the base a Python integer, so the 10⁴⁰ ceiling and the 2⁶⁴
boundary cost nothing (G9 pins the GPU stream to the CPU engine's bit for
bit on 43 populated windows at heights 23 to 10⁴⁰, every entry, x space
and class space). The wheel, the class, the sieve depth and the window are
PLANNED per filter and never stored (`doubling_gpu.plan`, by expected clock
to a confirmed find) — except at n = 10 of A069179 and A066081 and n = 21
of A049500 (below), where the plan is a MEASURED one
(planner p2, `doubling_gpu.SPLIT_PLANS`; the Codex review's DBL-002,
[OPTIMIZATION_LOG.md](OPTIMIZATION_LOG.md) rounds 2 and 3): 23 keeps only
three of its classes there, so it leaves the wheel for the unit —
13,123,110 = 570,570 · 23, the classes X ≡ 0, 5,705,700, 7,417,410 and
m ≡ 3,708,705, 6,561,555, 9,414,405 — and 67 takes its place in the wheel,
(29, 37, 41, 53, 61), (17, 31, 43), (47, 59, 67), on the wide survivor
record at 224 periods. The campaign sweeps the three classes one after
another inside every window (`doubling_gpu.ClassEngine`, each class a
complete engine on its own residue, the `[STATUS]` line naming the class
being worked): 1.4255x fewer candidates per unit of line, measured 1.29x
on the line at both families' n = 10. The period is W = 13,123,110 ·
5.99×10¹⁷ = 7.86×10²⁴ of X and the coverage unit — a window of all three
classes — 1.76×10²⁷, 13% of a(10)'s median search on A069179 and 53% on
A066081, so a find is confirmed about a day after it is passed (24 hours
in expectation; CLAUDE.md rule 5j weighs that against the 1.29x and takes
it). Every other filter is planned; at n = 11, where 23 is forced, the
planner takes the wheel to 67 by itself.

**A049500's day-long filter is split the same way** (planner p3,
[OPTIMIZATION_LOG.md](OPTIMIZATION_LOG.md) round 9). At n = 21 the prime 5
keeps only two of its classes, p ≡ 2 and 3 (mod 5), because 4^k alternates
between −1 and 1 modulo 5. So 5 leaves the wheel for the unit — 30, the
classes p ≡ 7 and 13 — and 67 takes its room: (7, 11, 13, 23, 29, 37,
47), (17, 19, 53), (59, 61, 67) at 224 periods. That is 1.489x fewer
candidates, measured 1.335x on the line. The coverage unit, a window of
both classes, is 3.22×10²² of p, a fifth of a(21)'s median search: about
14 hours of expected over-sweep, against 100 hours saved on the mean search
and 39 to the median. The same lever was measured and declined at the other
day-long filters: at A341217 k = 10 no wheel with a new prime admits the
kernel's level split; at A124116 and A354456 n = 21 the windows that hold
the rate are one to five medians long, and the narrow ones lose it. At
A354456 n = 21 the window sieve takes one prime more than the global
survival target gives (`doubling_gpu.BIT_SURV_BY_FILTER`): its queues then
fit a sixth block a SM, 1.03x with the stream unchanged.

**The window cap** (the Codex review's DBL-010,
[OPTIMIZATION_LOG.md](OPTIMIZATION_LOG.md) round 5). A find is the least
only once every candidate below it has been tested, and the classes are
swept residue by residue across all 224 periods of the window, so a find
comes out at a random moment of its window's sweep with half of it, on
average, still to go — 22 hours of expected over-sweep at A066081 n = 10.
When a value meeting a(n)'s conditions reaches the launcher mid-window,
the launcher stops launching, finishes classifying what is in flight and
PROVES every value a(n) asks of it (a probable prime caps nothing). It
then caps the window at the period holding it: nothing above a proved
witness can be a(n), so the unfinished launches need only the periods up
to it. They run on an engine compiled for the smallest multiple of 32
periods that covers the cap (0.31–0.88 of a full window's cost by the
measured widths). The classes already closed covered every period; the
active class resumes at its first unfinished third-level residue, and the
later classes run whole. A smaller witness found later tightens the cap.
The cap is in the checkpoint, and a resume rebuilds the narrow engine from
it. At the window's close the claim is the cap: only values below it are
settled there, and the next filter's sweep starts at it. Expected
over-sweep at A066081 n = 10: about 15 hours instead of 22. The cap drill
compares capped against uncapped sweeps at every kind of cursor seam, and
a second drill runs a capped and an interrupted-then-resumed campaign end
to end on published ground.

**The exception zone.** A kill by q proves nothing unless the value exceeds
q, and the smallest value is X − 1 or m − 2ⁿ, so the engines refuse to run
at or below X = q2 + 1 and m = q2 + 2ⁿ and the integers below are classified
one at a time on the host. Both campaigns open far above it; the drill
campaigns (opened at a(5) and a(7)) do too; a(1), a(2) of A069179 and
a(1)–a(3) of A066081 live in it and the zone drill finds them. On the other
bases the smallest value is p(1), p, a(n) + 10 or k − 5ⁿ. A341217's
campaign starts at p(1) = 3, so its first filter covers the zone on the host
before the device starts. A354456's floor 5ⁿ + 2 grows with the index: at
n = 10 it lies above the line its n = 9 drill carries, and the promotion
starts the new filter there (the promotion drill checks both cases).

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
measurement rule 5h asks for. A341217 has A069179's route with 5 for 2: the
value plus one of p(j), and less one of p(j)+2, is 5^(j−1)·(p(1)+1), so one
factorization of p(1)+1 proves a run. The drill proves p(1)+2 (Theorem 1)
and p(2) (Theorem 15) at p(1) ≈ 10³⁵, where p(1)+1 = 462·P with P a
33-digit prime past the deterministic bound carried as a subproof that
cannot be stripped. The values of A049500, A124116 and A354456 are
structureless and take the bounded route, which proved 2 of 2 sampled
values at each one's day-long height (5×10²⁵ for A124116 and 10²⁵ for
A354456). A049500's a(21) median, 1.5×10²³, lies under the deterministic
bound, where classification is itself the proof, so it was sampled just
past the bound. A value that bounded search cannot prove is
left UNPROVED in the evidence file (`certificates_verified: false`, the
forms listed, the `[DISCOVERY]` banner saying so) and the find stands on
the protocol's three legs and the stopper's witness: the launcher promotes
the frontier on those, not on the certificates, and a stopper above 10³⁰
whose bounded factoring finds nothing is recorded without a factor (the
Codex review's DBL-001; whether a proof barrier replaces that is the
owner's call).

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
| A069179 a(8) | a(6), the frontier | 1.6×10²⁰ | 6.1×10²⁰ | 1.7×10²¹ | 3.6×10²¹ |
| A069179 a(9) | a(6), the frontier | 1.3×10²⁴ | 4.7×10²⁴ | 1.3×10²⁵ | 2.7×10²⁵ |
| A069179 a(10) | a(6), the frontier | 3.8×10²⁷ | 1.3×10²⁸ | 3.6×10²⁸ | 7.4×10²⁸ |
| A069179 a(11) | a(6), the frontier | 3.3×10³¹ | 1.1×10³² | 3.0×10³² | 6.1×10³² |
| A066081 a(9) | a(8) = 6.46×10¹⁹ | 3.4×10²³ | 1.3×10²⁴ | 3.6×10²⁴ | 7.7×10²⁴ |
| A066081 a(10) | a(8), the frontier | 8.9×10²⁶ | 3.3×10²⁷ | 9.1×10²⁷ | 1.9×10²⁸ |
| A066081 a(11) | a(8), the frontier | 7.2×10³⁰ | 2.6×10³¹ | 7.1×10³¹ | 1.5×10³² |

Every row integrates from the frontier term, model_results.json's
convention. The planner prices each filter from the previous index's
median instead (`doubling_model.plan_floor`, chained up from the
frontier), which moves the medians by under 1.2% — A069179's a(8) to
6.2×10²⁰, a(9) to 4.74×10²⁴ (where the SCORE shape stands), a(10) to
1.34×10²⁸; A066081's a(10) to 3.32×10²⁷ — and is the floor the clocks in
[BENCHMARKS.md](BENCHMARKS.md) run from (the Codex review's DBL-007,
[OPTIMIZATION_LOG.md](OPTIMIZATION_LOG.md) round 2).
Wroblewski's nine-pair chain bounded A069179's a(9) at or below 1.125×10²³,
under the model's P10 for that index: either he searched exhaustively, or
a(9) is early. The campaign settled it in six minutes: a(9) is his chain,
an early draw (P = 0.05; below). The clock to
each median at the engine's measured rates is in
[BENCHMARKS.md](BENCHMARKS.md); at round 3's rates a(7), a(8) and a(9) of
A069179 and a(9) of A066081 are milliseconds to an hour, A066081's a(10) about
four days and A069179's a(10) about sixteen days to the median, each plus
the over-sweep before the find is confirmed (the three-class wheel's
window: about 15 hours in expectation under the window cap, 22 without
it), and the a(11)s are decades. The model has run early and late elsewhere in this
repository (mean E 0.70 to 1.62): read the quantile table, not the median.

**The other bases** (added 2026-11-27). G11 now scores all six entries:
E at the 35 published terms searched above the exception zone sums to
30.4 against a Gamma(35, 1) law (P = 0.22). The per-family means are 1.14
over A341217's a(4)–a(6) (each from the definition's floor, its runs being
exact), 0.73 over six terms of A049500, 0.83 over eight of A124116 and 1.01
over nine of A354456. The model's intensity is the at-least one on A341217
as well; the exact intensity is that less one more pair's, under a
thousandth of it at these heights. Predictions, each from the frontier
term (A341217's from its floor), and the clock to the median at the rate of
the planned engine at each filter (measured 2026-11-27,
[OPTIMIZATION_LOG.md](OPTIMIZATION_LOG.md) round 8):

| term | median | P90 | rate | clock to the median (P90) |
|---|---|---|---|---|
| A341217 a(7) | 3.0×10¹⁶ | 1.8×10¹⁷ | 8.4×10¹⁷ p(1)/s | under a second |
| A341217 a(8) | 3.0×10²⁰ | 1.7×10²¹ | 2.7×10¹⁹ p(1)/s | 11 s (63 s) |
| A341217 a(9) | 2.2×10²⁴ | 1.2×10²⁵ | 3.7×10²⁰ p(1)/s | 1.7 h (9.2 h) |
| A341217 a(10) | 6.2×10²⁷ | 3.3×10²⁸ | 1.9×10²¹ p(1)/s | **38 days** (204 days) |
| A049500 a(16)–a(19) | 5.2×10¹⁵ … 1.1×10²⁰ | — | 3.2×10¹⁶ … 1.0×10¹⁷ p/s | seconds to 0.4 h (2.7 h) |
| A049500 a(20) | 3.4×10²¹ | 2.8×10²² | 1.9×10¹⁷ p/s | 6.4 h (44 h) |
| A049500 a(21) | 1.1×10²³ | 9.0×10²³ | 3.1×10¹⁷ p/s (planner p3's split) | **5.3 days** (36 days), plus about 14 h of over-sweep |
| A124116 a(17)–a(19) | 4.5×10¹⁸ … 1.3×10²² | — | 2.2×10¹⁸ … 2.1×10¹⁹ a(n)/s | seconds to 0.2 h (1.3 h) |
| A124116 a(20) | 6.5×10²³ | 4.4×10²⁴ | 4.2×10¹⁹ a(n)/s | 4.9 h (30 h) |
| A124116 a(21) | 4.4×10²⁵ | 2.9×10²⁶ | 1.3×10²⁰ a(n)/s | **4.5 days** (27 days) |
| A354456 a(15)–a(19) | 4.6×10¹⁴ … 3.2×10²¹ | — | 4.8×10¹⁶ … 4.6×10¹⁸ k/s | seconds to 0.2 h (1.5 h) |
| A354456 a(20) | 1.8×10²³ | 1.3×10²⁴ | 1.1×10¹⁹ k/s | 5.2 h (33 h) |
| A354456 a(21) | 1.4×10²⁵ | 8.6×10²⁵ | 3.6×10¹⁹ k/s | **4.5 days** (28 days) |

The rows for a(10) and a(21) are each family's day-long filter (CLAUDE.md
3b): the benchmark shapes stand there, and round 9 measured each (the
phase split, Nsight Compute, the constants and the split options;
[OPTIMIZATION_LOG.md](OPTIMIZATION_LOG.md)). The filter after each
(A341217 k = 11, the others' n = 22) is months to years and has not been
priced.

**How the finds scored** ([RESULTS.md](RESULTS.md) "The finds against the
model"). The campaigns made 21 independent draws: A049500's a(17) and a(20)
came with a(16) and a(19). Each draw's exposure E was taken from the term
before (A341217's from its floor). They sum to 23.4 against a Gamma(21, 1)
law: mean 1.11, 0.28 of the law above it. **The model held.** The
per-entry means range from 0.49 (A069179, three draws, a(9) early at
P = 0.05) to 1.90 (A124116, four draws). The two late draws are A049500's
and A124116's a(19), at P = 0.98 and 0.99, each about twenty times its
median. No re-fit has been made.

## Running it

Requirements: an NVIDIA GPU with CuPy (developed on an RTX 4090, CUDA 13,
CuPy 14), Python 3.12+, numpy, sympy (gmpy2 recommended).

```
python launch.py                            # the hunt: A069179, indefinite, resumable
python launch.py --family A066081           # another ladder: A066081, A341217,
                                            # A049500, A124116 or A354456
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
canaries that must rediscover published terms in every family (a(5) and
a(6) of A069179, a(7) and a(8) of A066081, a(5) and a(6) of A341217, a(12)
of A049500 and of A354456, a(13) of A124116), a three-way discovery protocol
with a factor witness for the form that stops a run, and certificates for
every value of a discovery, re-verified before they are written. What is
this project's:

* **Every find was re-verified from disk** by two independent sympy
  harnesses that rebuild each condition from the entry's %N line. They
  checked the run (each index settled holds, the next fails), the
  stopper's factor, the term's factorization and the nesting with the
  published data. All 21 records passed (RESULTS.md).
* **The forcing theorem is proved and checked**, not assumed: the walk's
  forced primes equal "2, and the odd q with ⟨2, −1⟩ = (ℤ/q)* and
  n ≥ (q − 1)/2" at every n to 30 on both entries (G2c), and the CPU engine
  raises if its kill sets ever force something else (forced_unit).
* **The class modulo 2 differs between the entries** (X even, m odd), and
  the class-space machinery carries a non-zero class residue for the first
  time in this repository: m ≡ 285,285 (mod 570,570) at n = 9. G7, G9,
  G13, G15 and G17 check the class on both families.
* **The three-class sweep at n = 10 is a coverage claim, and it is gated.**
  The class list is the walk of every admissible residue of the unit
  13,123,110 and the campaign plan's own list (G24); each class's stream
  equals the CPU engine's dense line of that class (G9); the union of the
  three equals the one-class engine's stream with 23 back in its wheel,
  and the CPU engine's at the forced unit, with the Fermat stage off and
  on (G24); the wheel's CRT constants are exact in every class (G13, G8);
  the class cursor loses and repeats nothing at six seams, inside a class,
  at a class boundary and at the last launch (G24); and a cursor written
  under planner p1 at n = 10 is adopted onto the three-class engine, never
  read (the adopt drill). A049500's two classes at n = 21 are gated the
  same way (G9, G24, G8, G13, G18), and planner p3's history is checked
  entry by entry: an older plan's cursor is accepted where none of its
  filters moved since (the live A069179 and A066081 cursors, written under
  p2) and adopted where one did (A049500's). A class residue is admitted only through
  `doubling_search.assert_class` (free at every prime of the unit); the
  forced-unit guard `assert_unit` stays strict.
* **The inverse-product round test is exact, and proved bin by bin.** A
  verdict table is planned by walking the q + 1 intervals its inputs can
  reach and is refused if two residues meet in a bin; G25 runs 611,429
  inputs through the kernel's arithmetic against the residue itself
  (602,213 rebuilt at the intervals' edges), shows that a table one bit
  short misfiles, reads the device's verdicts back against the kill sets
  at three bases, and holds the hashed rounds to the lazy Barrett chain on
  the device (G21 still pins that chain). The frozen fingerprints, taken
  before the change, reproduce.
* **The Fermat stage's arithmetic** (a·x + b in u32 limbs) equals Python's
  pow on every limb count it compiles, for the forms of both families
  through n = 11 at heights to 10³⁹, and its stream equals the CPU sieve
  filtered by a CPU Fermat chain (G23).
* **The derived entry** A068635 is A069179 less one at every index (G1d on
  the data; the rider drill on the rule), carried under a(n).
* **The protocol rejects the near misses that are specific to pairs**: a
  run claimed one form too long (whose stopper would be prime) and a run
  one pair too long are both refused (the protocol drill, on every entry).
* **A341217's exact chains are gated as exact.** G1 reads each published
  chain as exactly its index; G2 re-derives a(1)–a(4) from the bare
  definition as the first chains of exactly that length (a(3) = 5 before
  a(2) = 11); the CPU engine finds a(4) from the floor (G5). The canaries
  re-derive Ehrenstein's a(5) and a(6) on the GPU from p(1) = 3 as the
  first chains of exactly five and six pairs, an independent check of the
  published terms. The taxonomy settles a chain of k + 1 pairs as a(k + 1)
  alone while a(k) stays open. The rediscovery drill runs `Campaign.run`
  from p(1) = 3 through the zone to a(4) and a(5).
* **The other bases' forms reach every mechanism.** G9 pins the GPU stream to
  the CPU engine's on ten more windows: A341217's multipliers 5^(j−1)
  past 2⁶⁴, A049500's form p itself (a zero shift), A124116's shifts past
  2³² and past 2⁶⁴, and A354456's −5ⁱ. Two of those windows have their
  first period clipped at a(n) + 10 and k − 5ⁿ passing the depth. G23 runs
  their forms through the Fermat stage and plants their published terms.
  The canaries, the promotion, wiring and rediscovery drills run on every
  entry. score.py freezes a shape at each one's opening and day-long
  filter.
