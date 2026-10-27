# Results — doubling-ladders

> **Authorship disclaimer:** every line of code and documentation in this
> project was authored by **Claude (Anthropic's AI)** at the repository
> owner's direction.

## Verified finds

**None yet.** The project was built and gated on 2026-10-26 and no
campaign has run (a campaign is the owner's to start; CLAUDE.md rule 0a).
The frontiers stand where the literature left them: A069179 at a(6) =
73,768,891,456,260 (Don Reble, 2002), A066081 at a(8) =
64,606,701,602,327,559,675 (Phil Carmody, 2002), A068635 at a(6) = A069179's
a(6) less one.

What a find will carry, when one lands (`evidence/`, one file per first
occurrence, keyed by the term): the integer under the entry's own letter (X
or m), `oeis_terms` saying which index it settles, every value of the run
in form order with its certificate (BLS75 Theorem 1 or 15 on 2^k·X ∓ 1,
or huntlib's bounded route on m ± 2^j), the term's factorization, the three
verification legs, the stopper — the first form after the run, composite,
with a factor — and, on A069179, the A068635 rider X − 1 under `a(n)`.

The rediscovery drills of the selftest find a(5) and a(6) of A069179 from
a(4) and a(7) and a(8) of A066081 from a(6) end to end on scratch files
(`launch.py --selftest`), and the canaries rediscover the same four terms
from the engine's stream; those are checks, not results, and are recorded
nowhere but the log.

## The census

No campaign has run, so there is no census. A campaign's `[STATUS]` line
carries the counts per run length in pairs from the floor (3 pairs) to the
frontier (`census 3:… 4:… 5:…`), and `--status` reads them back from the
checkpoint.

## In progress

Nothing is running. The next open terms are A069179's a(7) — model median
3.2×10¹⁷, seconds at the measured rate — through a(10) (median 1.3×10²⁸,
about nineteen days at round 1's rates), and A066081's a(9) (median
1.3×10²⁴, minutes) and a(10) (median 3.3×10²⁷, about five days). Wroblewski's
nine-pair bi-twin chain bounds A069179's a(9) at or below 1.125×10²³. The
clocks at the engine's measured rates are in [BENCHMARKS.md](BENCHMARKS.md);
the rounds that move them are in [OPTIMIZATION_LOG.md](OPTIMIZATION_LOG.md).
