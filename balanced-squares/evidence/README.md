# evidence — balanced-squares (A052099)

First occurrences only: one JSON per verified new term, plus the ledger
`balanced_discoveries.json`. **Three records, a(8), a(9) and a(10)**, found
by the owner's campaign on 2026-11-29 and verified the same day
([RESULTS.md](../RESULTS.md)). With them the entry is complete: it can hold
no term past a(10).

Each record opens with the four fields of `huntlib.evidence.header`
(`sequence`, `forms` in the entry's own words, the integer under `a(n)`, and
`oeis_terms` {index: integer}), then carries the square's root and digit
counts, the three confirmations (the engine's digit counts, the oracle on the
square itself, and the re-derivation: the alternate-wheel GPU re-sweep of the
census block holding the find, and the CPU engine's sweep of the two million
roots below it), the least-claim basis with the span of the sweep, the census
at the moment of the find, and the model's probability of the term by then.
The ledger holds the same records in discovery order, each with its `label`
and the time `t` it was written.

## b-file

`b052099.txt` is the OEIS b-file for A052099, n = 1..10, ready to upload as
it stands: one `n a(n)` pair per line, ASCII, no header. a(1)..a(7) are the
entry's published terms; a(8)..a(10) are taken from the `oeis_terms` of the
files here. Every line was checked against the definition when the file was
written (a nonzero square, n^2 digits, n distinct digits each used n times).
It is derived from the JSONs rather than being evidence in its own right, and
the gates read only `*.json`.
