# Benchmarks — doubling-ladders

> **Authorship disclaimer:** every line of code and documentation in this
> project was authored by **Claude (Anthropic's AI)** at the repository
> owner's direction.

`python score.py` prints a SCORE only when every gate is green and all
frozen benchmark shapes reproduce their work fingerprint (survivor count
and xor of the surviving terms). The rate is line of the term per second —
X/s on A069179, m/s on A066081 — divided by 10⁶. The shapes are score.py's:
the headline at A069179's day-long filter n = 10 (CLAUDE.md 3b), A066081's
day-long filter n = 10 (B10), both openings (S7, B9), the promotions (S8,
S9) and the filter after a(10) on each (S11, B11), and three anchors with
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

## Wall clock at the measured rates (engine v1, round 0)

The campaign engine's rate at each filter (score.py's shapes, above)
against the model's median from the filter's floor (model_results.json):

| term | from | median | rate | clock to the median | Q1 … P90 |
|---|---|---|---|---|---|
| A069179 a(7) | a(6) = 7.4×10¹³ | 3.2×10¹⁷ | 1.07×10¹⁹ X/s | 30 s | 8 s … 3 min |
| A069179 a(8) | a(7)'s median | 6.1×10²⁰ | 8.6×10¹⁹ X/s | 2 min | 30 s … 12 min |
| A069179 a(9) | a(8)'s median | 4.7×10²⁴ | 1.45×10²¹ X/s | 54 min (16 s to Wroblewski's bound 1.125×10²³) | 15 min … 5 h |
| A069179 a(10) | a(9)'s median | 1.3×10²⁸ | 7.2×10²¹ X/s | **21 days** | 6 d … 118 d |
| A069179 a(11) | a(10)'s median | 1.1×10³² | 6.3×10²² X/s | 57 years | — |
| A066081 a(9) | a(8) = 6.5×10¹⁹ | 1.3×10²⁴ | 1.36×10²¹ m/s | 16 min | 4 min … 1.6 h |
| A066081 a(10) | a(9)'s median | 3.3×10²⁷ | 6.7×10²¹ m/s | **5.7 days** | 1.5 d … 33 d |
| A066081 a(11) | a(10)'s median | 2.6×10³¹ | 6.3×10²² m/s | 13 years | — |

Absolute rates on this desktop move up to ~10% between processes, so the
ratios in OPTIMIZATION_LOG.md are the record and these clocks are ±10%.
