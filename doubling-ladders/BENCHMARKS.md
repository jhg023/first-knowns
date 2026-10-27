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
| 2026-10-27 | v1, round 1 constants (BIT_SURV 0.0043, TAIL_ROUND_DROP 0.5, wide launch 2^38) | **7,775,214,589,057,801** | 12,373,555,043,258 | 94,032,679,690,968 | 1,471,088,745,702,385 | 71,228,811,252,781,392 | 1,308,593,464,241,406 | 7,930,283,448,712,790 | 71,352,321,204,328,384 | `python score.py`, exit 0, 30 gates green, 2 min 50 s; anchors SCORE2L 1,916,125, SCORE1L 10,161,752, SCORE6 1,975,333 (the anchors sit at n = 3 and 4, where the deeper window costs; they are anchors, not campaign filters). The paired ratios behind the row are OPTIMIZATION_LOG.md round 1's: 1.124 at A069179 n = 10 and 1.121 at A066081 n = 10 steady-state, which a shape of sixteen 50 ms launches with the first unpipelined under-reads; 1.179 / 1.045 / 1.031 at A069179 n = 7 / n = 9 / A066081 n = 9 on the window depth alone. The wide shapes' fingerprints re-frozen with the launch size (the stream is unchanged; the window sixteen launches cover doubled) |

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

## Wall clock at the measured rates (engine v1, round 1 constants)

The campaign engine's rate at each filter (score.py's shapes, the
2026-10-27 row above) against the model's median from the filter's floor
(model_results.json). Round 0's rates were 0.86-0.98 of these at the
campaign filters (the ledger), so its clocks were 21 days and 5.7 days at
the two a(10)s.

| term | from | median | rate | clock to the median | Q1 … P90 |
|---|---|---|---|---|---|
| A069179 a(7) | a(6) = 7.4×10¹³ | 3.2×10¹⁷ | 1.24×10¹⁹ X/s | 26 s | 7 s … 2.7 min |
| A069179 a(8) | a(7)'s median | 6.1×10²⁰ | 9.4×10¹⁹ X/s | 6.5 s | 1.7 s … 38 s |
| A069179 a(9) | a(8)'s median | 4.7×10²⁴ | 1.47×10²¹ X/s | 53 min (77 s to Wroblewski's bound 1.125×10²³) | 15 min … 5.1 h |
| A069179 a(10) | a(9)'s median | 1.3×10²⁸ | 7.8×10²¹ X/s | **19 days** | 5.6 d … 110 d |
| A069179 a(11) | a(10)'s median | 1.1×10³² | 7.1×10²² X/s | 49 years | — |
| A066081 a(9) | a(8) = 6.5×10¹⁹ | 1.3×10²⁴ | 1.31×10²¹ m/s | 16 min | 4.3 min … 1.6 h |
| A066081 a(10) | a(9)'s median | 3.3×10²⁷ | 7.9×10²¹ m/s | **4.8 days** | 1.3 d … 28 d |
| A066081 a(11) | a(10)'s median | 2.6×10³¹ | 7.1×10²² m/s | 11.6 years | — |

Absolute rates on this desktop move up to ~10% between processes, so the
ratios in OPTIMIZATION_LOG.md are the record and these clocks are ±10%.
