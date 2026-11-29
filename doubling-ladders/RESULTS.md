# Results — doubling-ladders

> **Authorship disclaimer:** the implementation and this project's
> documentation were authored by **Claude (Anthropic's AI)** at the
> repository owner's direction; the campaigns that found these terms were
> the owner's. **Codex (OpenAI)** authored the static mathematical reviews
> kept in [codex-reviews/](codex-reviews/README.md).

Every verified term this project has found, the evidence behind it, and the
state of each line. Integers are exact; every value is in the evidence file
named. Letters are each entry's own (CLAUDE.md 5i): X (exponent k) on
A069179, m (exponent j) on A066081, p(1) (index k) on A341217, p (exponent
k) on A049500, a(n) (exponent k) on A124116 and k (exponent i) on A354456;
A068635's name gives its term no letter.

## Verified finds

Twenty-three new terms over six entries, and A068635's three riders, found
by the owner's campaigns between 2026-10-28 and 2026-11-28, in discovery
order:

| entry | a(n) | integer | found | evidence |
|---|---|---|---|---|
| A069179 | a(7) | X = 337,190,719,854,678,690 | 2026-10-28, the campaign's first minutes | [A069179_a7_337190719854678690.json](evidence/A069179_a7_337190719854678690.json) |
| A069179 | a(8) | X = 631,627,448,582,856,455,730 | 2026-10-28, seconds after a(7) | [A069179_a8_631627448582856455730.json](evidence/A069179_a8_631627448582856455730.json) |
| A069179 | a(9) | X = 112,511,682,470,782,472,978,100 | 2026-10-28, about 6 minutes after a(8) | [A069179_a9_112511682470782472978100.json](evidence/A069179_a9_112511682470782472978100.json) |
| A068635 | a(7), a(8), a(9) | 337,190,719,854,678,689; 631,627,448,582,856,455,729; 112,511,682,470,782,472,978,099 | rides: each A069179 term less one | the A069179 records, `also_settles` |
| A066081 | a(9) | m = 338,514,661,985,403,262,133,775 | 2026-10-28, minutes after the start | [A066081_a9_338514661985403262133775.json](evidence/A066081_a9_338514661985403262133775.json) |
| A066081 | a(10) | m = 6,325,811,344,664,118,977,788,183,065 | 2026-11-27, about 168 hours into the n = 10 search | [A066081_a10_6325811344664118977788183065.json](evidence/A066081_a10_6325811344664118977788183065.json) |
| A341217 | a(7) | p(1) = 79,588,603,315,285,217 | 2026-11-27, the campaign's first minute | [A341217_a7_79588603315285217.json](evidence/A341217_a7_79588603315285217.json) |
| A341217 | a(8) | p(1) = 156,848,463,293,764,004,531 | 2026-11-27, with a(7) | [A341217_a8_156848463293764004531.json](evidence/A341217_a8_156848463293764004531.json) |
| A341217 | a(9) | p(1) = 4,896,020,210,122,583,144,416,967 | 2026-11-27, 3.8 hours after a(8) | [A341217_a9_4896020210122583144416967.json](evidence/A341217_a9_4896020210122583144416967.json) |
| A049500 | a(16), a(17) | p = 18,349,228,814,333,047 | 2026-11-27, the campaign's first minute: its run reaches index 17 | [A049500_a16_18349228814333047.json](evidence/A049500_a16_18349228814333047.json) |
| A049500 | a(18) | p = 715,102,992,546,612,937 | 2026-11-27, a minute later | [A049500_a18_715102992546612937.json](evidence/A049500_a18_715102992546612937.json) |
| A049500 | a(19), a(20) | p = 2,458,061,767,305,832,515,367 | 2026-11-28, 6.2 hours after a(18): its run reaches index 20 | [A049500_a19_2458061767305832515367.json](evidence/A049500_a19_2458061767305832515367.json) |
| A124116 | a(17) | 11,015,257,180,309,789,981 | 2026-11-28, the campaign's first minutes | [A124116_a17_11015257180309789981.json](evidence/A124116_a17_11015257180309789981.json) |
| A124116 | a(18) | 539,643,723,302,118,066,331 | 2026-11-28, two minutes after a(17) | [A124116_a18_539643723302118066331.json](evidence/A124116_a18_539643723302118066331.json) |
| A124116 | a(19) | 291,776,180,461,905,539,138,193 | 2026-11-28, 3.9 hours after a(18) | [A124116_a19_291776180461905539138193.json](evidence/A124116_a19_291776180461905539138193.json) |
| A124116 | a(20) | 1,142,867,346,904,105,407,210,829 | 2026-11-28, 5.5 hours after a(19) | [A124116_a20_1142867346904105407210829.json](evidence/A124116_a20_1142867346904105407210829.json) |
| A354456 | a(15) | k = 118,053,618,272,898 | 2026-11-28, the campaign's first minute | [A354456_a15_118053618272898.json](evidence/A354456_a15_118053618272898.json) |
| A354456 | a(16) | k = 452,364,340,949,272,836 | 2026-11-28, seconds later | [A354456_a16_452364340949272836.json](evidence/A354456_a16_452364340949272836.json) |
| A354456 | a(17) | k = 811,428,474,757,283,922 | 2026-11-28, seconds later | [A354456_a17_811428474757283922.json](evidence/A354456_a17_811428474757283922.json) |
| A354456 | a(18) | k = 126,144,692,008,004,201,868 | 2026-11-28, a minute later | [A354456_a18_126144692008004201868.json](evidence/A354456_a18_126144692008004201868.json) |
| A354456 | a(19) | k = 496,399,189,083,512,707,692 | 2026-11-28, two minutes later | [A354456_a19_496399189083512707692.json](evidence/A354456_a19_496399189083512707692.json) |
| A354456 | a(20) | k = 71,069,258,509,363,777,699,344 | 2026-11-28, 2.0 hours after a(19) | [A354456_a20_71069258509363777699344.json](evidence/A354456_a20_71069258509363777699344.json) |

What each entry had before:

* **A069179** had not moved since Don Reble's six terms of April 2002, and
  A068635, its terms less one, since the same year. **Its a(9) is Jaroslaw
  Wroblewski's 2008 chain**: X = 112,511,682,470,782,472,978,100 =
  1873321386459914635 · 13# · 2, the longest bi-twin chain known. The
  campaign proves it is the least X with nine twin pairs, which the
  literature had not claimed. No chain of ten pairs is known, so A069179's
  a(10) would be the first.
* **A066081** had not moved since Phil Carmody's a(8) of February 2002.
* **A341217** had not moved since Martin Ehrenstein's a(5) and a(6) of
  February 2021.
* **A049500** stood at Mikk Heidemaa's a(15) of May 2025, with his bound
  a(16) > 10¹⁴, which a(16) = 1.83×10¹⁶ respects.
* **A124116** had not moved since Jens Kruse Andersen's a(14)–a(16) of
  September 2022.
* **A354456** had not moved since David A. Corneth's a(11)–a(14) of May
  2022, with his bound a(15) > 5×10¹², which a(15) = 1.18×10¹⁴ respects.

**Re-verified from disk (2026-11-29).** Two independent harnesses, sympy
only (no engine, launcher or huntlib code), read all 21 records back. Every
condition was rebuilt from the entry's %N line, never from the record's
`values`, and tested with sympy's isprime. They checked:

* that each index the record settles holds, and that the next fails;
* that each term nests with the published data and with the finds before
  it;
* that A341217's chains are exact;
* each term's factorization: the product, and every factor prime;
* each stopper, rebuilt from the definition, divided by its recorded
  factor;
* that A068635's riders are X − 1.

There were 0 failures. **Every value of every find is proved prime**:
those under 3.317×10²⁴ by the deterministic Miller–Rabin chain, the rest
by certificate (BLS75 Theorem 1 on the value less one, Theorem 15 on the
value plus one). No record carries an unproved value.

### A069179 a(7), a(8), a(9) (and A068635's)

* **a(7)**, X = 2 · 3 · 5 · 7 · 11 · 13 · 19 · 521 · 1134302677: the seven
  pairs 2^k·X ∓ 1, k = 0..6, are prime, and so is 2^7·X − 1 (a run of 15
  forms). 2^7·X + 1 is composite (41 divides it). All 15 values are under
  the deterministic bound.
* **a(8)**, X = 2 · 3² · 5 · 7³ · 11 · 13 · 19 · 29 · 37 · 401 · 1033 ·
  16943: eight pairs (16 forms), and 2^8·X − 1 is composite (293).
* **a(9)**, X = 2² · 3 · 5² · 7 · 11 · 13 · 19 · 37 · 79 · 229 · 389 ·
  75731191: nine pairs (18 forms), and 2^9·X − 1 is composite (23). Ten
  values are under the bound. The other eight are proved by BLS75: Theorem
  1 on the four plus forms (their value less one is 2^k·X, factored by X's
  factorization) and Theorem 15 on the four minus forms.

A068635's a(n) is X − 1 at each index (its %Y line), carried under `a(n)`
in each record's `also_settles`.

### A066081 a(9) and a(10)

* **a(9)**, m = 3 · 5² · 7 · 11 · 13 · 19 · 237316831929756743: m ± 2^j is
  prime for j = 1..9 (18 forms), and m − 2^10 is composite (23). All values
  are under the deterministic bound.
* **a(10)**, m = 3 · 5 · 7 · 11 · 13 · 19 · 281 · 8482449631 · 9302714419:
  m ± 2^j is prime for j = 1..10 (20 forms), and m − 2^11 is composite
  (89909). All 20 values are past the deterministic bound. huntlib's bounded
  route proved each by BLS75 Theorem 1, on a factored part of the value less
  one.

  **The window cap ran here.** The witness reached the launcher mid-window,
  in period 804 of the window of periods 672–896 on planner p2's
  three-class wheel. Every value a(10) asks of it was proved before
  anything was cut, and the window was then capped at period 805. The
  classes still open swept only the periods below the cap, on an engine
  compiled for 160 periods. The claim is that line: every m below
  6,325,948,848,619,614,979,982,667,450 is settled, and the n = 11 filter
  starts there (`least_claim.window_cap`).

### A341217 a(7), a(8), a(9)

Each chain is **exact**: the k pairs (p(j), p(j)+2), j = 1..k, are twin
primes, and p(k+1), the first value of the next pair, is composite.

* **a(7)**, p(1) = 79,588,603,315,285,217 (prime): p(8) = 78125·p(1) + 78124
  is composite (23). The 14 values are under the deterministic bound.
* **a(8)**, p(1) = 156,848,463,293,764,004,531: p(9) = 390625·p(1) + 390624
  is composite (19). Fourteen values are under the bound; the last pair is
  proved by Theorems 1 and 15.
* **a(9)**, p(1) = 4,896,020,210,122,583,144,416,967: p(10) =
  1953125·p(1) + 1953124 is composite (80209267). All 18 values are proved
  by BLS75 through p(1)+1:
  * Theorem 1 on p(j)+2, whose value less one is 5^(j−1)·(p(1)+1);
  * Theorem 15 on p(j), whose value plus one is the same.

### A049500 a(16) through a(20)

* **a(16) = a(17)**, p = 18,349,228,814,333,047: p and p + 4^k for
  k = 1..17 are prime, and p + 4^18 is composite (311). The run settles
  index 16 and 17 at once, as the published a(13) = a(14) did.
* **a(18)**, p = 715,102,992,546,612,937: k = 1..18, and p + 4^19 is
  composite (97).
* **a(19) = a(20)**, p = 2,458,061,767,305,832,515,367: k = 1..20, and
  p + 4^21 is composite (12287641393).

Every value is under the deterministic bound, and every p ≡ 1 (mod 6), the
forced class.

### A124116 a(17) through a(20)

* **a(17)** = 11,015,257,180,309,789,981 = 7 · 17 · 877 · 1103 · 4973 ·
  19242173: a(n) + 10^k is prime for k = 1..17, and a(n) + 10^18 is
  composite (19).
* **a(18)** = 539,643,723,302,118,066,331 = 7 · 17² · 19 · 83 · 1426457 ·
  118582573: k = 1..18, and + 10^19 is composite (43).
* **a(19)** = 291,776,180,461,905,539,138,193 = 3⁴ · 7² · 13 · 17 · 19 · 103 ·
  169975229623201: k = 1..19, and + 10^20 is composite (23).
* **a(20)** = 1,142,867,346,904,105,407,210,829 = 7² · 17² · 19 · 37 · 331 ·
  18341 · 18910176053: k = 1..20, and + 10^21 is composite (227).

The forcing theorem shows in the factorizations:
* 7 divides every term, as the entry's %F line says it must for n > 5;
* 17 divides every term from n = 16;
* 19 divides every term from n = 18.

Every value is under the deterministic bound.

### A354456 a(15) through a(20)

| a(n) | k | k − 5^i prime for | stopper |
|---|---|---|---|
| a(15) | 118,053,618,272,898 = 2 · 3 · 7 · 11 · 53 · 4821270043 | i = 1..15 | k − 5^16 (17) |
| a(16) | 452,364,340,949,272,836 = 2² · 3³ · 7² · 17 · 257 · 953 · 20530219 | i = 1..16 | k − 5^17 (23) |
| a(17) | 811,428,474,757,283,922 = 2 · 3 · 7² · 11 · 17 · 41 · 359979235489 | i = 1..17 | k − 5^18 (419755003) |
| a(18) | 126,144,692,008,004,201,868 = 2² · 3² · 7 · 17 · 78395327 · 375603251 | i = 1..18 | k − 5^19 (61) |
| a(19) | 496,399,189,083,512,707,692 = 2² · 3⁵ · 7 · 17 · 6101441 · 703372559 | i = 1..19 | k − 5^20 (29879) |
| a(20) | 71,069,258,509,363,777,699,344 = 2⁴ · 3 · 7 · 11 · 17 · 23 · 89 · 552564599101561 | i = 1..20 | k − 5^21 (47) |

Every term is divisible by 2, 3 and 7, and from n = 16 by 17: the forcing
theorem's class k ≡ 0. Every value is under the deterministic bound.

### The least-claim basis

Each campaign swept its line from the published frontier term, inclusive
(the conditions nest), or, on A341217, whose chains are exact, from the
definition's floor p(1) = 3. Each record names that floor. When a filter
promoted on a find, it started the next filter's sweep where the previous
filter's segment closed (`least_claim.swept_from`). The line below was
already classified, with runs read to the filter plus six conditions (six
pairs on the pair families), so every value of the next index there had
been seen. On A341217 the first filter covered the exception zone, p(1) = 3
to 8192, on the host.

Every candidate of every swept line was in the stream of a GPU engine pinned
bit for bit to the independent CPU engine on populated windows to the 10⁴⁰
ceiling (G9). That includes planner p2's three classes at A066081 n = 10,
whose union is gated equal to the one-class engine's stream (G24). Every
candidate whose run reached the census floor was classified on the host. A
find was published only at the close of the window holding it (or at the
cap, above), so nothing below it was still in flight.

Two kinds of term are re-derived here rather than taken from the
literature: the published terms the canaries rediscover on the GPU as first
occurrences (A069179's a(5) and a(6), A066081's a(7) and a(8), A341217's
a(5) and a(6), A049500's and A354456's a(12), A124116's a(13)), and those
the oracle re-derives from the bare definition. The frontier terms the
campaigns started from (A069179's a(6), A066081's a(8), A049500's a(15),
A124116's a(16) and A354456's a(14)) are the literature's.

## The finds against the model

The model's predictions were stated before any campaign (README.md and
`model_results.json`). The table gives, for each find:

* the model's probability that the term lies at or below it;
* the term over the model's median;
* the exposure E over that stretch, which a correct model draws from an
  exponential of mean 1.

Each is searched from the term before (A341217's from the definition's
floor, its chains being exact). The two equal terms of A049500 (a(17) and
a(20)) came with their predecessors and carry no draw.

| entry | n | a(n) | model's P(a(n) ≤ it) | a(n) / median | E |
|---|---|---|---|---|---|
| A069179 | 7 | 3.372×10¹⁷ | 0.51 | 1.04 | 0.71 |
| A069179 | 8 | 6.316×10²⁰ | 0.50 | 1.02 | 0.70 |
| A069179 | 9 | 1.125×10²³ | 0.05 | 0.02 | 0.05 |
| A066081 | 9 | 3.385×10²³ | 0.25 | 0.26 | 0.29 |
| A066081 | 10 | 6.326×10²⁷ | 0.66 | 1.92 | 1.08 |
| A341217 | 7 | 7.959×10¹⁶ | 0.74 | 2.67 | 1.33 |
| A341217 | 8 | 1.568×10²⁰ | 0.36 | 0.52 | 0.45 |
| A341217 | 9 | 4.896×10²⁴ | 0.70 | 2.20 | 1.21 |
| A049500 | 16 | 1.835×10¹⁶ | 0.75 | 3.54 | 1.38 |
| A049500 | 18 | 7.151×10¹⁷ | 0.22 | 0.17 | 0.24 |
| A049500 | 19 | 2.458×10²¹ | 0.98 | 20.1 | 3.99 |
| A124116 | 17 | 1.102×10¹⁹ | 0.74 | 2.45 | 1.35 |
| A124116 | 18 | 5.396×10²⁰ | 0.58 | 1.41 | 0.88 |
| A124116 | 19 | 2.918×10²³ | 0.99 | 18.1 | 4.79 |
| A124116 | 20 | 1.143×10²⁴ | 0.43 | 0.82 | 0.56 |
| A354456 | 15 | 1.181×10¹⁴ | 0.28 | 0.26 | 0.33 |
| A354456 | 16 | 4.524×10¹⁷ | 0.92 | 8.73 | 2.49 |
| A354456 | 17 | 8.114×10¹⁷ | 0.12 | 0.25 | 0.13 |
| A354456 | 18 | 1.261×10²⁰ | 0.61 | 1.62 | 0.94 |
| A354456 | 19 | 4.964×10²⁰ | 0.12 | 0.12 | 0.13 |
| A354456 | 20 | 7.107×10²² | 0.31 | 0.37 | 0.37 |

**The model held.** The 21 exposures sum to 23.4 (mean 1.11) against a
Gamma(21, 1) law, which puts 0.28 above it. The per-entry means are:

| entry | mean E | draws |
|---|---|---|
| A069179 | 0.49 | 3 |
| A066081 | 0.68 | 2 |
| A341217 | 0.99 | 3 |
| A049500 | 1.87 | 3 |
| A124116 | 1.90 | 4 |
| A354456 | 0.73 | 6 |

Three draws stand out:

* A069179's a(9) came early (P = 0.05). It is Wroblewski's chain, as the
  README's validation section had foreseen as one of two possibilities.
* A049500's a(19) and A124116's a(19) came late (P = 0.98 and 0.99), each
  about twenty times its median.

Two draws past 0.98 in 21 is more than the 0.4 a correct model expects, but
it is not enough to re-fit on. No re-fit has been made, and the forecasts
below are the model's as built.

## The campaigns against their rates

Line swept over clock, between the write times of the two evidence records
that bound each stretch, against the planned engine's rate at that filter
(OPTIMIZATION_LOG.md round 8). The line runs from the filter's
`swept_from` to the end of the window holding the find. The low end of
each range counts only to the find; the high end adds a whole window. The
clocks include the promotion, the pool's sizing and the find's
certificates.

| filter | line | clock | rate | benchmark | ratio |
|---|---|---|---|---|---|
| A341217 k = 9 | 1.68×10²⁰ → a(9) = 4.90×10²⁴ | 3.81 h | 3.6–4.3×10²⁰ p(1)/s | 3.7×10²⁰ | 0.96–1.16 |
| A049500 n = 19 | 5.63×10¹⁸ → a(19) = 2.46×10²¹ | 6.21 h | 1.10×10¹⁷ p/s | 1.0×10¹⁷ | 1.10 |
| A124116 n = 19 | 7.12×10²⁰ → a(19) = 2.92×10²³ | 3.89 h | 2.08–2.26×10¹⁹ a(n)/s | 2.1×10¹⁹ | 0.99–1.08 |
| A124116 n = 20 | 2.98×10²³ → a(20) = 1.14×10²⁴ | 5.53 h | 4.24–4.37×10¹⁹ a(n)/s | 4.2×10¹⁹ | 1.01–1.04 |
| A354456 n = 20 | 6.69×10²⁰ → a(20) = 7.11×10²² | 2.02 h | 0.97–1.19×10¹⁹ k/s | 1.1×10¹⁹ | 0.88–1.08 |

* **A354456 n = 20.** The owner's `[STATUS]` lines at this filter read
  1.02–1.06×10¹⁹ k/s, or 0.93–0.96.
* **A066081 n = 10** was measured from its own checkpoints (OPTIMIZATION_LOG.md
  rounds 4 and 7):
  * 1.08×10²² m/s on round 3's engine and 1.12×10²² on round 6's, 1.15x
    the B10 shape, which reads sixteen launches with the first unpipelined;
  * 6.3×10²¹ m/s for the days in November when another application shared
    the device.
* **The short filters** (A069179 all three, A066081 a(9), and the openings
  of the other four) closed in seconds to minutes, too short to read a rate
  from.

The campaigns ran at their benchmark rates.

## The census

The host's counts of the values it classified, per run length, from the
census floor to the frontier: three pairs on the pair families (A069179,
A066081, A341217), index 5 on A049500 and 6 on A124116 and A354456. Each
length is counted from the moment it entered the census window, so the
lower lengths cover part of the line only, and the finds are among them.
Near misses are values met one short of the open term at the time.

| entry | census (run: values) | near misses | device survivors |
|---|---|---|---|
| A069179 | 3: 644,008 · 4: 54,452 · 5: 4,661 · 6: 423 · 7: 40 · 8: 3 · 9: 1 | 13 | 703,588 |
| A066081 | 3: 207,988,395 · 4: 13,553,022 · 5: 884,306 · 6: 58,031 · 7: 3,709 · 8: 223 · 9: 15 · 10: 1 | 15 | 222,487,706 |
| A341217 | 3: 21,326,453 · 4: 1,503,137 · 5: 101,167 · 6: 6,440 · 7: 423 · 8: 24 · 9: 1 | 37 | 22,937,645 |
| A049500 | 5: 17,080,239 · 6: 5,602,078 · 7: 1,841,260 · 8: 605,017 · 9: 200,157 · 10: 66,087 · 11: 21,425 · 12: 7,274 · 13: 2,362 · 14: 765 · 15: 287 · 16: 71 · 17: 30 · 18: 7 · 19: 0 · 20: 1 | 9 | 25,427,060 |
| A124116 | 6: 30,371,435 · 7: 9,092,297 · 8: 2,722,143 · 9: 814,731 · 10: 245,004 · 11: 73,907 · 12: 22,100 · 13: 6,740 · 14: 2,020 · 15: 625 · 16: 183 · 17: 57 · 18: 15 · 19: 1 · 20: 1 | 12 | 43,351,259 |
| A354456 | 6: 4,727,668 · 7: 1,463,900 · 8: 454,221 · 9: 141,992 · 10: 43,879 · 11: 14,020 · 12: 4,355 · 13: 1,412 · 14: 431 · 15: 153 · 16: 46 · 17: 14 · 18: 6 · 19: 1 · 20: 1 | 8 | 6,852,099 |

A049500's 19: 0 is no gap in the search: the one p whose run reached index
19 also reached 20 (a(19) = a(20)), and it is counted there.

## What is open now

**PAUSED** — nothing is running. The campaign clocks were:

| entry | clock |
|---|---|
| A069179 | 0.14 h |
| A066081 | 169.2 h |
| A341217 | 3.83 h |
| A049500 | 13.6 h |
| A124116 | 10.2 h |
| A354456 | 3.19 h |

That is about 200 hours in all. Each campaign resumes from its checkpoint
(gitignored; the owner's) inside the window it was working. The A069179 and
A066081 checkpoints were written under planner p2 and are read under p3 as
the same line (README "Trust"). Without the checkpoint, a campaign starts
again from its published floor and re-derives every term above on the way.
Coverage advances a window at a time, so "searched empty to" is the start of
the window in progress, and the work beyond it is not yet a claim. From each
coverage cursor, at the measured rates (BENCHMARKS.md), the model's
quantiles are:

| entry | searched empty to | open | Q1 | median | Q3 | P90 |
|---|---|---|---|---|---|---|
| A069179 | X = 4.9223×10²³ | a(10) (and A068635's) | 3.79×10²⁷ (4.2 d) | 1.34×10²⁸ (14.9 d) | 3.59×10²⁸ (40 d) | 7.38×10²⁸ (2.7 months) |
| A066081 | m = 6.3259×10²⁷ | a(11) | 7.33×10³⁰ (3.1 years) | 2.62×10³¹ (11 years) | 7.11×10³¹ (31 years) | 1.47×10³² (63 years) |
| A341217 | p(1) = 5.4482×10²⁴ | a(10) | 1.85×10²⁷ (11 d) | 6.30×10²⁷ (38 d) | 1.65×10²⁸ (3.3 months) | 3.35×10²⁸ (6.7 months) |
| A049500 | p = 2.4644×10²¹ | a(21) | 3.74×10²² (31 h) | 1.38×10²³ (5.0 d) | 4.16×10²³ (15 d) | 9.53×10²³ (36 d) |
| A124116 | a(n) = 1.1485×10²⁴ | a(21) | 1.55×10²⁵ (31 h) | 5.13×10²⁵ (4.5 d) | 1.41×10²⁶ (12 d) | 3.00×10²⁶ (27 d) |
| A354456 | k = 8.0012×10²² | a(21) | 3.56×10²⁴ (27 h) | 1.33×10²⁵ (4.2 d) | 3.85×10²⁵ (12 d) | 8.43×10²⁵ (27 d) |

The rates behind the clocks:

| entry | rate | source |
|---|---|---|
| A069179 a(10) | 1.04×10²² X/s | B10's, with rounds 6 and 7 |
| A066081 a(11) | 7.4×10²² m/s | B11's, with rounds 6 and 7 |
| A341217 | 1.9×10²¹ p(1)/s | C10 |
| A049500 | 3.1×10¹⁷ p/s | E21 |
| A124116 | 1.3×10²⁰ a(n)/s | round 8 |
| A354456 | 3.6×10¹⁹ k/s | F21 |

A find adds the over-sweep of the window holding it: about 15 hours in
expectation at A069179 n = 10 and 9.5 at A049500 n = 21 under the window
cap. A066081's a(11) is out of reach on this engine. The Codex review's
DBL-011 (1.318x at n = 11, OPTIMIZATION_LOG.md round 4) would not change
that, and was not built.

**OEIS submission list (for the owner; nothing is submitted from here):**

* A069179: a(7) = 337190719854678690, a(8) = 631627448582856455730, a(9) =
  112511682470782472978100;
* A068635: a(7) = 337190719854678689, a(8) = 631627448582856455729, a(9) =
  112511682470782472978099;
* A066081: a(9) = 338514661985403262133775, a(10) =
  6325811344664118977788183065;
* A341217: a(7) = 79588603315285217, a(8) = 156848463293764004531, a(9) =
  4896020210122583144416967;
* A049500: a(16) = a(17) = 18349228814333047, a(18) = 715102992546612937,
  a(19) = a(20) = 2458061767305832515367;
* A124116: a(17) = 11015257180309789981, a(18) = 539643723302118066331,
  a(19) = 291776180461905539138193, a(20) = 1142867346904105407210829;
* A354456: a(15) = 118053618272898, a(16) = 452364340949272836, a(17) =
  811428474757283922, a(18) = 126144692008004201868, a(19) =
  496399189083512707692, a(20) = 71069258509363777699344.

Every value behind these terms is proved prime (above). A069179's a(9) is
worth a comment line in the entry: the term is Wroblewski's 2008 chain,
now known to be the least.
