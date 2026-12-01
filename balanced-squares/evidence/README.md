# evidence — balanced-squares

First occurrences only: one JSON per verified new term, one ledger per
family, and the b-files the OEIS submissions need. Every record was re-read
from disk and checked against its entry's `%N` line on 2026-12-01 by a
script that imports nothing from the project: 36 records, no failures
([RESULTS.md](../RESULTS.md), "The record check").

## The records

**A052099 — COMPLETE.** Three records, a(8), a(9) and a(10)
(`balanced_a8.json`, `balanced_a9.json`, `balanced_a10.json`), found by the
owner's campaign on 2026-11-29 and independently re-swept the same day. With
them the entry is complete. Ledger: `balanced_discoveries.json`.

**The same-frequency entries — PAUSED.** The owner's campaigns of 2026-11-29
to 2026-12-01 found fifteen terms, and each find writes TWO records: the root
entry's (the root under `a(n)`) and the power entry's (the power under
`a(n)`), each naming the other under `also_settles`.

| family | root entry's records | power entry's records | ledger |
|---|---|---|---|
| fourth powers | `A052093_a8.json` … `A052093_a13.json` | `A052094_a8.json` … `A052094_a13.json` | `a052093_discoveries.json` (12 entries) |
| fifth powers | `A054212_a11.json` … `A054212_a14.json` | `A054213_a11.json` … `A054213_a14.json` | `a054212_discoveries.json` (10 entries, with the two free terms below) |
| cubes | `A052071_a10.json` … `A052071_a14.json` | `A052072_a10.json` … `A052072_a14.json` | `a052071_discoveries.json` (10 entries) |

**Free terms, recorded 2026-11-29.** Each is the power of a published root,
verified from integers alone (the power, every digit's count, an exact
integer root by bisection):

* `A054213_a9.json`, `A054213_a10.json` — the fifth powers of A054212's
  published a(9) and a(10). The fifth powers' canary prelude rediscovers both
  roots from the start of every length of their n.
* `A052070_a14.json` — the square of A052069's published a(14). It has not
  been re-swept here. Ledger: `a052070_discoveries.json`.

## What a record holds

Each record opens with the four fields of `huntlib.evidence.header`:
`sequence`, `forms` in the entry's own words, the integer under `a(n)`, and
`oeis_terms` ({index: integer}, which is literally what goes where). A
campaign record then carries:

* the root and the power, with their digit counts;
* the three confirmations: the engine's digit counts, the oracle on the
  power itself, and the re-derivation (`leg3_rederivation`);
* the least-claim basis, naming every length swept;
* the census at the moment of the find;
* the model's probability of the term by then.

The re-derivation has two parts: the census block holding the find re-swept
by the GPU engine at a second wheel depth, and the CPU engine's sweep of the
300,001 roots up to the find. A same-frequency census block is 10^5 roots,
and for a window that short the engine's depth rule picks wheel depth 2. So
the alternate-wheel text reads "wheel depth 1 (production 2)": its
"production" is the depth of the block's own re-sweep, not the nine-digit
wheel the campaign swept the line with. Both re-sweeps must give the same
census and the same least term.

The records of the a(14)s of A054212 and A052071 name engine v4; every other
same-frequency record names engine v3 (README, "The mathematics of the
engine").

## What goes where in the OEIS (the owner's decision)

| entry | new terms | where |
|---|---|---|
| A052099 | a(8)..a(10) | a(8) in the data (211 characters); a(9), a(10) in `b052099.txt` (n = 1..10) |
| A052093 | a(8)..a(13) | the data (169 characters with them) |
| A052094 | a(8)..a(13) | `b052094.txt` (n = 1..13); the data passes 260 characters at a(9) |
| A054212 | a(11)..a(14) | the data (175 characters) |
| A054213 | a(9)..a(14) | `b054213.txt` (n = 1..14); the data is already 294 characters, and the entry's own b-file (n = 1..8) was not read here |
| A052071 | a(10)..a(14) | the data (188 characters) |
| A052072 | a(10)..a(14) | `b052072.txt` (n = 1..14); the data passes 260 characters at a(10) |
| A052070 | a(14) | `b052070.txt` (n = 1..14); the data is already 285 characters |

Each b-file is ready to upload as it stands: one `n a(n)` pair per line,
ASCII, no header. The published terms come from the entry's data in the
OEIS export of 2026-12-01, where none of these entries has changed since
the export of 2026-11-29 that this project started from. The new terms come
from the `oeis_terms` of the files here. Every
value of a power entry's b-file was checked to be the root entry's term to
the power, with every digit occurring n times. The b-files are derived from
the JSONs rather than being evidence in their own right, and the gates read
only `*.json`.
