# Doubling-ladders: static mathematical review

> **Authorship:** Codex (OpenAI), 2026-10-27, at the repository owner's
> direction. The implementation and historical measurements retain their
> Claude attribution. This is a static analysis and implementation handoff;
> it reports no new term, implementation, benchmark, or executed gate.

| Snapshot | Value |
|---|---|
| Repository HEAD | `305c986a3f7958ce2cb4b20338daa19087889986` |
| Initial working tree | Clean, as reported by `git status --short` before review edits |
| Scope | A069179, A066081, and the derived A068635; all five public Python roles, the separate model, documentation, saved model data, and relevant shared helpers |
| Campaign state available | No checkpoint files in the project and no files in `evidence/`; RESULTS.md records no campaign or discoveries |
| Changes | This report, its local index, the project README's review attribution/link, and the repository review index |
| Method | Source reading, mathematical derivation, primary-source checks, hashes, and lightweight arithmetic on supplied constants |
| Excluded execution | No project imports, engines, oracle, model, tests, benchmarks, profilers, GPU queries, or campaign runs |

Follow the [Codex review workflow](../../CODEX_REVIEWS.md). All executable
validation below is work for a later authorized implementation session.
The owner alone starts campaigns. Absence of a checkpoint is not a process
inspection; this review did not query running processes.

## 1. Executive assessment and target families

**The strongest new search proposal is a three-class wheel at n = 10.**
Move prime 23 out of the within-class wheel, explicitly sweep its three
surviving classes, and put prime 67 into the wheel. A constructive CRT
split fits the existing modulus bounds and the existing enlarged table
budget. The number of candidates generated per unit of line becomes
47/67 of the current number: **29.85% fewer**, before paying for changed
tables, class switching, and window costs. This is a proved work-count
reduction, not a measured speedup. Whole-segment coverage grows by 67 at
the same window width, which makes the decision different for the two
families.

**Proof handling must precede optimization.** The current launcher can
put an incompletely certified probable-prime run into `found`, publish
its settled indices, and strengthen the next filter. This repeats a
previously documented cyclotomic-ladders safeguard issue. There are no
project discoveries to withdraw in the inspected snapshot, and this
review does not exhibit a composite passing the verification legs. The
problem is that the advertised proof guarantee is not enforced.

Other concrete opportunities are to use published chain upper bounds
when planning completion, and to certify successive A069179 primes from
the preceding certified primes. The existing forced-prime theorem,
period-window sieve, in-block compaction, wide records, device Fermat
screen, cached model ladder, and cap-hit reread already implement several
of the earlier projects' principal improvements.

| ID | Priority | Recommendation | Evidence / origin |
|---|---|---|---|
| DBL-001 | P1 | Require complete proofs before promoting a frontier; make stopper evidence truthful | Observed in source; transferred unresolved safeguard |
| DBL-002 | P2 | Evaluate the explicit three-class, prime-67 wheel at n = 10 | Proved partition and counts; donor algorithm, new project-specific construction; runtime unmeasured |
| DBL-003 | P2 | Use verified upper bounds and price complete coverage, including shortened windows | Published witnesses plus proved coverage arithmetic; new planner application |
| DBL-004 | P2 | Reuse certified predecessors along the two A069179 chains | Proved identities; new certificate strategy here; runtime unmeasured |
| DBL-005 | P1 before engine/model changes | Freeze complete benchmark workloads and independently establish their expectations | Observed in source; transferred unresolved safeguard |
| DBL-006 | P2 | Close the final partial period and enforce all fixed-width limits | Observed in source plus integer bounds; numerical contract issue |
| DBL-007 | P2 | Bound the singular-series tail and reconcile forecast labels and clocks | Proved tail bound; observed documentation/data differences |

The day-scale targets remain **a(10) in both primary families**. Existing
2026-10-27 rates and saved model medians imply approximately 19.9 days for
A069179 and 4.80 days for A066081 as fixed-distance scenarios. They do not
include startup or certification, are not fresh campaign measurements,
and are not guarantees of discovery.

## 2. Current mathematics and certified search state

### 2.1 Definitions, indexing, and frontiers

| Entry | Condition and domain | Inspected literature frontier | Next open index |
|---|---|---|---|
| A069179 | Minimize X with both `2^k X - 1` and `2^k X + 1` prime for `0 <= k < n`; definition floor X >= 3 | a(6) = 73,768,891,456,260 | 7 |
| A066081 | Minimize m with both `m - 2^j` and `m + 2^j` prime for `1 <= j <= n`; definition floor m >= 2^n + 2 | a(8) = 64,606,701,602,327,559,675 | 9 |
| A068635 | Lower member of the initial twin pair; A069179(n) - 1 | a(6) = 73,768,891,456,259 | 7, derived from A069179 |

The definitions are in [doubling_reference.py](../doubling_reference.py),
`FAMILIES`, `forms`, `x_min`, `pairs`, and the frozen known tables. The
[A066081 entry](https://oeis.org/A066081) lists eight terms and the
[A068635 entry](https://oeis.org/A068635) explicitly supplies the
minus-one relation. The A069179 web fetch did not succeed; its local
frozen definition and primary historical sources are distinguished in
section 7.

These are **at-least-n-pair** minima, not exact-run sequences. The
conditions nest, so the previous least term is an inclusive lower bound.
The implementation reads minus then plus within each pair and counts
prime **forms**; `run // 2` gives completed pairs. An odd form count may
have one extra prime without settling another index. A longer run at the
same integer must settle every intervening index, including plateaus.

There is no saved campaign coverage beyond the literature floors in this
snapshot. Published least values justify the starting floors; they are
not newly reproduced by this review. The record-table bounds discussed
in DBL-003 are witnesses to existence, not certified least values.

### 2.2 Local restrictions and what they already prove

For an odd prime q the forbidden classes are

```
A069179: K_A(q,n) = { +/-2^(-k) mod q : 0 <= k < n }
A066081: K_B(q,n) = { +/-2^j    mod q : 1 <= j <= n }.
```

The oracle evaluates forms at each residue; the CPU engine independently
inverts their coefficients (`_xkills`, lines 182 onward). Zero is never
forbidden at an odd prime. Modulo 2, X is even and m is odd once the
prime-equality exceptions are removed.

Writing d for the multiplicative order of 2 modulo q, the common number
of forbidden classes is `min(2n,d)` when d is even and `2 min(n,d)` when
d is odd. This follows because -1 belongs to the cyclic subgroup
generated by 2 exactly in the even-order case. Consequently an odd prime
forces the zero class precisely when `<2,-1>` is the whole multiplicative
group and `n >= (q-1)/2`. This is already implemented and gated; proposing
all primes up to 2n+1 as forced would be wrong. In particular 17, 31, 41,
and 43 do not become forced simply by increasing n.

The forced unit is 30,030 at n = 6..8, 570,570 at n = 9..10, and
13,123,110 at n = 11..13. Its residue is zero for X and half the unit for
m. The code's class coordinate is `term = r0 + unit*t`. Do not confuse
this internal coordinate with an OEIS term.

There is a stronger exact relation than equality of counts:

```
K_B(q,n) = 2^n K_A(q,n)  (mod q), for odd q.
```

Multiplication sends the exponents `0,-1,...,-(n-1)` to `n,n-1,...,1`.
It can transfer modular templates and supply an additional test. It
does **not** map prime runs or increasing searched intervals between the
families: the integer forms are different and the parity classes differ.
No A066081 least claim can be carried from an A069179 sweep this way.

Similarly `K = -K` gives reflection of residue tables. In class space it
is `t -> -t` for A069179 and `t -> -t-1` for A066081. Both reflected
candidate branches still have to be enumerated. This is a storage
opportunity, not permission to search half the positive integers.

Admissibility holds at every prime and every n, but it implies existence
only under the relevant prime-tuples conjecture. It gives neither a
finite search bound nor another guaranteed forced prime.

### 2.3 Engine, exceptions, and existing measurements

The GPU enumerates a CRT wheel in class space, tests consecutive periods
as bit windows, compacts survivors through rounds, then applies six
leading-form Fermat tests. The CPU marks dense intervals, with Python
integer reconstruction. GPU tables are built from CPU killed sets
(`engine_kills`, GPU lines 1003-1007), so table mathematics also relies on
the separate oracle/divisibility gates; GPU/CPU arithmetic parity alone
does not independently validate that shared construction.

At n = 10 both families use q2 = 8192, unit 570,570, a wide record and
256 periods. The wheel levels are `(17,23,29,31,37,41)`, `(43,47,53)`,
`(59,61)`. Their class-space period and absolute period are

```
W' = 205563526577645111
W  = 117288381359406970983270
256 W = 30025825628008184571717120.
```

The exception zone is essential: a value divisible by q could equal q.
The bulk sieve is valid only for X > q2+1 or m > q2+2^n; the launcher
covers the small zone separately. The discovery and alternate-sieve
paths also need these exceptions. The term ceiling is **exclusive**
10^40. Classification is deterministic only while the individual form
value is below `MR_VALID_BELOW = 3317044064679887385961981`.

[OPTIMIZATION_LOG.md](../OPTIMIZATION_LOG.md), round 1, measured the
inherited n = 10 configuration at X about 4.7e24 and m about 1.2e24:
93.6-93.7% of device time was the sieve kernel, about 6.1-6.3% the tail,
and at most about 1.2% the device Fermat/associated work. Its accepted
constants changed window depth, tail-round drop, and wide launch size.
These phase shares precede the shipped configuration and must be
remeasured after structural changes. The saved rates in
[BENCHMARKS.md](../BENCHMARKS.md) are historical evidence, not results of
this review.

Coverage advances after all launches in a segment close. Partial work
and pending candidates are saved separately; pending candidates are
handled in numerical order. The launcher already rereads candidates at
the old classification cap before a changing frontier can hide them
(`run`, lines 1285-1300). Preserve that protection.

## 3. Findings

### DBL-001: require a proof barrier before frontier promotion

**P1; observed in source.** This is the doubling-specific instance of
[CYL-004](../../cyclotomic-ladders/codex-reviews/2026-10-23-static-review.md),
not a newly discovered general principle.

`certify_run` in [launch.py](../launch.py), lines 393-406, returns both
certificates and an `unproved` list. `record_discovery`, lines 913-1008,
records `certificates_verified: false` when necessary but still assigns
every settled index into `self.found` at lines 979-980, writes evidence,
increments discoveries, emits the rider, and announces a discovery.
`frontier`/`filter_n` then strengthen the filter, and `follow_frontier`
carries coverage from the old segment.

Below the deterministic bound an accepted bounded certificate supplies
a proof. Above it, agreement between probable-prime tests plus survival
of another sieve does not establish primality. A false-positive run
could promote beyond an actually unsettled length and subsequently
reject its true first occurrence with the stronger filter. A failed
certificate attempt is also not evidence of compositeness: it means
unresolved. No probability estimate changes this logical requirement.

**Implementation sequence.** Separate proposed candidates from settled
terms. Require verified proofs for all values supporting each promoted
pair, and enforce a clear policy for any additional prime form advertised
as part of the exact run. The simplest repair stops at an unresolved
candidate with a durable pending record and leaves `found`, derived
settlements, and the search filter unchanged. If work continues, track
an unresolved-minimum barrier separately from work coverage; no later
candidate may acquire leastness past it. Proof and evidence durability
must precede committed frontier promotion.

There is a second evidence gap. `stopper_witness`, lines 326-337, can
return `None`; its docstring promises a failed Miller-Rabin-base witness
instead, but `verify` only records a boolean and `record_discovery` stores
no such base/residue certificate. Failed MR genuinely proves
compositeness; the problem is the missing promised artifact and the
repository requirement for a factor witness. Require a checked
nontrivial divisor for a completed discovery under the present protocol.
An explicit MR-witness alternative would need a separately justified
protocol change and independently checkable data. Never label `None` a
factor. Values below 2 should retain their direct domain explanation.

**Validation and rejection criteria.** Plant `None` and tampered
certificates while the other legs pass; assert no frontier change, no
settled rider and no completed discovery. Restart at each pending/save
boundary and require the same barrier. Test an odd form count and a
multi-index plateau. Inject missing, unit, and nondividing stopper
factors. A path that can settle an index before the supporting values
are proved fails regardless of throughput. This is correctness work,
not a proposed runtime gain.

### DBL-002: a three-class wheel makes prime 67 attainable

**P2; proved partition and work count, runtime unmeasured.** Transfer
[OPTIMIZATION.md section 2.15](../../OPTIMIZATION.md) and polynomial-runs'
partially forced-prime enumeration. The donor measured 1.306x on a
different family/filter; that number is not a doubling-ladders forecast.
Round 1 here declined the full wheel through 67 because the existing
single forced class cannot accommodate its tables. Its period also
exceeds the current 2^63 constructor bound.

At n = 10 the classes left by q = 23 are exactly

```
A069179: X mod 23 in {0, 2, 21}
A066081: m mod 23 in {0, 1, 22}.
```

For example 2 has order 11 modulo 23. The ten signed powers used by
each family omit one signed pair; inversion gives the first set and
the forward powers give the second. Combining these classes with the
old forced unit U = 570,570 gives **all** allowed classes modulo
U' = 13,123,110:

| Family | Complete class list modulo U' |
|---|---|
| A069179 | 0; 5,705,700; 7,417,410 |
| A066081 | 3,708,705; 6,561,555; 9,414,405 |

Move 23 out of the wheel and add 67. The remaining class-space wheel
has period `598815490465314019 < 2^63`. One explicit admissible split is:

| Level | Primes | Modulus | Residues |
|---|---|---:|---:|
| 1 | 29, 37, 41, 53, 61 | 142,229,369 | 4,347,189 |
| 2 | 17, 31, 43 | 22,661 | 5,481 |
| 3 | 47, 59, 67 | 185,791 | 49,491 |

The last two moduli multiply to 4,210,209,851, below 2^32; both residue
counts are below 65,536. Level 1 exceeds `R1_MAX = 2^21` but fits
`R1_MAX_BIG = 2^24`. These are constructive bounds, not a promise that
the current constructor supports a nonforced unit. It deliberately
does not. With 32 window groups stored in two-byte slots, the level-1 `x0` table alone
would occupy 278,220,096 bytes per class, plus about 34,777,512 bytes
for eight-byte first-level records. Other tables, queues, possible
32-bit entries, a changed window, and concurrent classes add to this.

**Why it preserves every candidate.** The three classes are disjoint
and their union is precisely the old admissible set modulo 23 and U.
CRT with the remaining wheel primes enumerates every allowed residue
exactly once. Prime 67 forbids 20 of its 67 classes, so generation
density becomes 47/67 of the old density. Prime 67 is already in the
post-wheel sieve; with the same entire sieve-prime set and six Fermat
forms, the final survivor predicate over a fixed absolute interval is
unchanged. This permits exact stream comparison, not merely comparison
of discoveries. The oracle must continue evaluating the original
definitions without this partition helper.

**The coverage price.** The absolute period becomes
`7858321551080267055879090`, and a 256-period segment over **all three
classes** spans `2011730317076548366305047040`, 67 times the old segment.
This is about 15.1% of A069179's saved a(10) median and 61.2% of
A066081's. At the ideal unchanged cost per generated candidate, the
rate factor would be 67/47 = 1.42553, while a complete segment would
take **47 times as long**. A class completing by itself advances work,
not the common certified coverage floor.

**Implementation sequence.** Add a separate explicit-class contract:
the class list must be independently derived and certified complete.
Keep `assert_unit` strict for genuinely forced units. Extend table
construction to the supplied class residue, then the launcher to a
class/work cursor with a shared absolute coverage interval. Compare
one resident class/table set with three resident sets; include table
construction and switching costs. Globally sort pending candidates
across classes before settling any index. Explore smaller windows and
bounded-interval enumeration rather than committing to 256 periods.

**Validation and decision.** Compare the union of classes against the
dense CPU engine on populated windows, including equality exceptions,
the nonzero A066081 residue, boundaries and the ceiling. Plant a missing
or duplicated class. Interrupt in every class and require identical
results, census and pending order after resume. Adopt old coverage by
absolute floor with overlap; discard or safely replay partial work and
prevent double census. Keep old absolute benchmark predicates intact.
Measure both n = 10 families independently, including full completion,
and check opening/promoted filters. Reject any plan whose expected
oversweep is not a small fraction of the time it saves under the
repository's completion-cost rule. The additive family is particularly
likely to need a shorter coverage unit. No production change is justified
by the 47/67 count alone.

### DBL-003: use published upper bounds in completion planning

**P2; published witness plus proved arithmetic; runtime unmeasured.**
The [bi-twin record table](https://www.pzktupel.de/BiTwin/BiTwin.php),
dated 9 October 2024, lists a nine-pair chain with

```
B = 3746642772919829270 * 13#
  = 112511682470782472978100.
```

The project already cites the equivalent Wroblewski expression, but
`doubling_model.plan_floor`, `predictions`, `expected_sweep` and the
GPU planner do not condition on this bound. The same table supplies
seven- and eight-pair witnesses. These are **upper bounds**, not evidence
of leastness, and have not been independently primality-tested here.

After all 18 required values at B have been proved, `a(9) <= B` is an
exact bound. It makes a forecast for a(9) beyond B inadmissible as a
live forecast. It also bounds a(7) and a(8) by nesting. Independently
verified shorter witnesses can tighten those bounds. Store witness
provenance separately from first-occurrence discovery evidence; do not
insert an upper bound into `KNOWN` as a least term.

The current S9 wheel has

```
W9 = 1922760350154212639070
256 W9 = 492226649639478435601920.
```

At the stored S9 rate, distance to B represents about **76.5 seconds**,
but a zero-aligned full segment closes after about **334.6 seconds**.
For other starting alignments, recompute the actual containing segment.
The report's point does not depend on the zero alignment: line/rate is
not a confirmed-find time. In the zero-aligned case only 59 whole
periods are needed to include B, with inclusive endpoint B represented
by an exclusive upper bound B+1.

**Do not turn 256/59 into a promised speedup.** In GPU `_sweep`, lines
5224-5235, shortening `nper` below the compiled `pv = 256` still executes
every first-/third-level launch, with one window group and validity
masks. It can reduce survivor work without proportionally shrinking
the dominant window work. To obtain a real benefit, evaluate a narrower
compiled window with its own geometry, or an interval-bounded CRT route.

**Implementation sequence.** Validate and record the witness. Give the
planner an exact bound and a current certified floor. For an explicit
Poisson planning approximation conditioned only on at least one hit
before B, the normalized CDF is

```
(1 - exp(-E(floor, X))) / (1 - exp(-E(floor, B))),  floor <= X <= B.
```

This is a stated modeling choice, not an inference about how the
record-holder searched. A model with a known guaranteed candidate at
B can instead carry endpoint mass. Distinguish these choices, and
minimize actual rounded coverage cost in either case. Never extrapolate
an unconditioned median past a certified existence bound.

Use a special final bounded window without stopping the whole campaign:
after a(9) is settled, the owner's ordinary indefinite run should still
promote and continue. Freeze the changed geometry and shortened extent
in the work cursor so resume cannot reinterpret its launch number.

**Validation.** Test B at the floor, inside a period, and exactly at a
period boundary; preserve inclusive leastness. Require all lower
candidates to be classified before promotion. Corrupt the witness and
require rejection. Compare full sorted survivor streams on identical
intervals, then measure actual closure at the shorter window. Reject a
planner that displays a(9) beyond its verified bound or claims a
proportional speedup from masking unused bits alone.

### DBL-004: reuse proved predecessors when certifying A069179

**P2; proved identities, unmeasured confirmation-time benefit.** The
current `certify_value` uses the factorization of the `2^k X` side of each prime, using
N+1 for a minus form and N-1 for a plus form. The chain supplies a
second factorization for every pair after the first:

```
(2^k X - 1) - 1 = 2 (2^(k-1) X - 1)
(2^k X + 1) + 1 = 2 (2^(k-1) X + 1),   k >= 1.
```

Once the preceding prime on the same sign branch is proved, the
successor has a completely factored N-1 or N+1 side with just 2 and
that prime. The existing BLS Theorem 1 machinery serves the minus
branch, and Theorem 15 serves the plus branch. The full factored parts
meet the size requirements; witnesses and all remaining theorem
hypotheses must still pass the independent verifier. This is the
two-Cunningham-chain structure used as a certificate construction.

Keep the first twin pair's current routes as seeds and fallback. The
evidence schema also records the term's factorization, so this does
not automatically remove the cost of factoring X. With verified subproof
reuse, it can replace repeated factor-proof work and add an alternative route. A066081 has no
corresponding recurrence and retains its bounded general search.

Two repeated costs are visible in [launch.py](../launch.py):
`certify_run` factors the term at line 399, and `record_discovery` does
so again at line 943. The former also factors m on A066081 even though
its certificate route does not use those factors. Compute the evidence
factorization once and pass it where needed; retain proof of each
factor's primality under the existing admission rules.

**API prerequisite.** [huntlib/certificate.py](../../huntlib/certificate.py),
`_admit` at line 423, recursively calls `prove` for a large supplied
factor. Merely passing the preceding prime would reprove it. Add a
supplied-subproof path keyed to the exact integer and validated from
scratch before use. Start with self-contained proof objects and measure
their size; a later DAG can avoid repeated serialization but must include
every dependency in portable evidence. A trust cache cannot replace
independent verification.

**Validation.** Compare both routes on both signs, across the
deterministic crossing and near the term ceiling. Test an odd trailing
minus form, failed seed, absent subproof, wrong-value subproof, altered
witness and stripped dependency. Failure feeds DBL-001's barrier.
Measure complete discovery confirmation, including factoring,
generation, verification and serialization. There is no steady-state
search-rate claim: this work happens only at discoveries.

### DBL-005: freeze the whole scored workload and its independent expectation

**P1 before accepting engine/model changes; observed source/data.**
This transfers still-relevant obligations in
[CYL-008](../../cyclotomic-ladders/codex-reviews/2026-10-23-static-review.md).
The frozen constants and geometry are useful regression controls, but
their recorded provenance does not satisfy the stronger independent
workload requirement in CONVENTIONS.md.

[score.py](../score.py), lines 65-67 and 140-159, says fingerprints came
from the first GPU runs after G9 pinned representative populated windows
to the CPU engine. That supports tested-window parity. It does not
independently establish the complete expected result of each larger
scored workload. Repeating the scored engine's answer cannot exclude
an omission shared by those repeats.

The workload also remains partly mutable. `SHAPE_TCHUNK` fixes three
geometry fields, but `_campaign_row`, lines 186-206, obtains the wheel
and depth from the current plan. `_height`, lines 209-213, gets most
heights from the current model's `plan_floor`. `PAST_PLAN_SHAPES` is
empty. Four doubled wide-launch fingerprints replaced their prior
workloads; the old count/xor values survive as comments, not executable
historical shapes. DBL-003 and DBL-007 could otherwise move benchmarks
as a side effect of correcting planning.

**Implementation.** Freeze a complete manifest: family, filter,
explicit wheel prime lists, class modulus/residue, sieve prime set,
Fermat forms, exact start, period/partial extent, decomposition and
result expectation. Establish the full expectation with a feasible
independent sparse enumerator or exact CPU decomposition, retaining
original-definition checks on accessible windows. Record its provenance;
do not silently substitute a new GPU fingerprint. Add new planner
workloads beside historical shapes and measure engine and workload
changes separately.

Two acceptance details deserve repair. `score.main` prints the headline
SCORE before later shapes finish; delay official success until all
required checks pass. [huntlib/scoring.py](../../huntlib/scoring.py),
`fingerprint_benchmark`, checks the final timed result rather than
every timed repetition. Require each run contributing to a rate to
reproduce the expectation. Retain both public validation steps: the
launcher's campaign drills are broader than score.py's engine battery.

The fractional line assigned to a partial CRT launch is equivalent work
at that wheel density, not a contiguous searched interval. Do not reuse
score.py's printed interval notation as leastness evidence.

**Validation.** Mutate a planner choice or model median and require old
manifests to stay identical. Inject a wrong early timed result and a
failure in a later shape; neither may produce an accepted headline
score. Keep changed predicates and new intervals separate from old
ones. This has no candidate-count reduction; it makes comparisons
meaningful.

### DBL-006: close the terminal interval and audit the full pipeline's widths

**P2; observed source behavior plus exact bounds.** These are latent
numerical-contract limitations, not observed losses in a running hunt.

**The exclusive ceiling leaves a remainder.** `Campaign.segment_end`
at [launch.py](../launch.py) lines 836-838 floors `10^40/W`. The loop
stops when no whole period remains. GPU `_check_window` at line 5163
rejects a crossing period, `_collect` at line 5310 has only a lower
clip, and `survivors_k` rounds its upper endpoint to a whole period.
The final interval `[W floor(10^40/W), 10^40)` is therefore not covered.
For the n = 10 wheel its width is `68913924066655450472680`. It is
nonzero because W contains 3 and 10^40 does not. The launcher reports
its actual saved boundary; this is incomplete coverage to the advertised
ceiling, not a fabricated cursor. A first occurrence in that small
relative remainder would remain unsearched.

Provide an upper-clipped final period with ceiling-safe arithmetic
before device primality work, or a verified bounded fallback. Otherwise
publish the smaller effective ceiling and uncovered remainder. Test
synthetic small ceilings with populated terminal intervals, exact
endpoints and interrupted final work. Rejecting a crossing period is
different from covering its valid prefix.

**The 64-pair residue capacity is not a full pipeline guarantee.**
`doubling_search.n_max` derives 64 from the 128-slot kill list. But GPU
`_prp_enqueue`, lines 4628-4632, converts the forced unit to
`np.uint32`, and the kernel accepts a u32 unit. At n = 18 the forcing
theorem gives

```
U = 2*3*5*7*11*13*19*23*29*37 = 14081097030 > 2^32.
```

Conversion may raise or truncate depending on the numerical API; this
review did not execute it or observe silent corruption. `_linear_src`
at GPU line 1725 also limits individual Fermat-form coefficients and
offsets to u32. G23 exercises relevant forms through n = 11, not full
n = 64 support.

Add up-front support checks, and widen/reconstruct the unit before
claiming higher-filter support. Preserve the mathematical 10^40 ceiling
rather than conflating it with a fixable internal type limit. DBL-002's
unit is only 13,123,110 and fits u32. Validate both sides of every width
boundary and all reconstruction routes against independent CPU values.
An all-forms-passed read at the maximum index is a lower bound on run
length until a real stopper is established. The current stopper check
fails closed on an actually longer run; it does not prove no such run
exists. None of these high-index concerns establishes a current n = 10
arithmetic failure.

### DBL-007: certify model precision and reconcile published clocks

**P2; proved analytic bound plus source/data inconsistencies.** This
does not turn the model's heuristic assumptions into theorems.

**Finite collisions give a normalization interval.** A collision in
`{+/-2^k : 0 <= k < n}` modulo odd q requires q to divide `2^d-1` or
`2^d+1` for `1 <= d < n`. Every collision prime is therefore at most
`2^(n-1)+1`. Beyond that bound the killed-class count is exactly M = 2n.
Every saved forecast has n <= 13, so all collisions lie below 4097,
well inside the model cutoff Q = 200000.

For the omitted primes,

```
f_q = (1 - M/q) / (1 - 1/q)^M < 1
tau = M(M-1) / [2(Q-1)(1-M/Q)(1-1/Q)]
exp(-tau) <= S_infinite / S_<Q <= 1.
```

For a proof, set `g(x) = -log(1-Mx) + M log(1-x)`. Its derivative is
`M(M-1)x / [(1-Mx)(1-x)]`. Integrate to 1/q, bound the denominator
below by its value at 1/Q, and use
`sum_{j >= Q} 1/j^2 <= 1/(Q-1)` for the prime tail as well. Tau is
about 0.00095010451 at n = 10 and 0.00162522753 at n = 13. The
truncated series is high by less than about 0.0951% and 0.1626%,
respectively, on this conservative bound. Quantile displacement must
be solved from the intensity; it is not automatically the same
percentage.

This truncation cannot explain the early A069179 historical draws or
the nine-pair witness. Do not extend the bound blindly to n = 64:
Q must exceed the collision bound or all larger collision primes must
be separately accounted for. Add an independently checked collision/
tail annotation and bracket forecasts where precision matters. The
Bateman-Horn intensity, Poisson approximation and pooled Gamma check
remain heuristic; nine nested historical observations do not establish
independence or predictive calibration.

**Forecast floors have two meanings in source.** `doubling_model.predictions`,
lines 225-244, uses the current frontier as `base` for every future
index. `plan_floor`, lines 198-214, instead chains unknown predecessors'
medians. README labels later prediction rows with the latter scenario,
although saved predictions use the former. Correct labels or compute
separate scenarios, recording the exact lower floor of each integral.
Do not move old benchmark heights while correcting them (DBL-005).
Live forecasts also need verified bounds from DBL-003.

**The a(7) clock has a factor-1000 error.** Saved model depths divided
by the 2026-10-27 S7 rate give about 0.00686 s to Q1, 0.02619 s to
the median and 0.15885 s to P90, before rounding coverage and adding
startup/verification. BENCHMARKS.md prints 7 s, 26 s and 2.7 min.
Correcting the division does not promise a result in 26 milliseconds:
construction and confirmation can dominate. README also assigns
density about 2e-8 to n = 7; the saved values are 6.92024e-8 at n = 7
and 2.01506e-8 at n = 8.

**Validation.** Regenerate documentation from explicit saved inputs
with dimensional checks and separate fixed-distance and completion
columns. Independently compare direct small-prime collision counts,
the order formula and the finite exceptional set. Test the families'
equal series and different integrands. Reject labels describing a
conditioning not computed, or quantiles contradicting a validated
witness. No new model evaluation or model-data change was performed.

## 4. Implementation handoff and future validation obligations

Recommended sequence for Claude:

1. Recheck the snapshot. Address DBL-001 and establish DBL-005's
   independent frozen baseline before accepting performance changes.
   Add explicit numeric guards from DBL-006; scope terminal coverage
   work separately.
2. Validate upper witnesses and correct planning/reporting semantics
   (DBL-003/007). Preserve original measurements as history and append
   dated corrections. These witnesses are not new discoveries.
3. Implement the minimal three-class CPU description and prove its
   union against the original oracle. Then add GPU reconstruction,
   class tables, global coverage, checkpoint state and migration.
   Keep the complete sieve-prime set and Fermat predicate unchanged.
4. Measure n = 10 alternatives per family on matched absolute intervals.
   Include table build, memory, switching, host core cost, complete
   segments and confirmation latency. Interleave A/B and A/A controls,
   checking every timed stream. Reprice widths after the structural
   change; an inherited cost curve is not validation.
5. Investigate DBL-004 separately. Its metric is proof completion
   reliability/latency and evidence size, not sieve throughput.
6. Run the prescribed selftest and score in the active project in the
   later authorized implementation phase, within command limits and
   with the regular Python installation. No virtual environment is
   needed or authorized. Campaign starts and campaign acceptance
   observation remain the owner's actions.

Every enumeration change must preserve a direct independent oracle,
populated parity windows, prime-equality exceptions, the nonzero m
class, checked narrowing, globally sorted pending values, complete-pair
indexing and plateaus. All classes close before coverage advances.
Adopt old coverage by absolute floor without gaps or double census.
A new eligible discovery below a certified empty floor is an alarm,
not a duplicate to suppress.

Do not replay partial work while retaining its already accumulated
census. The current initializer can reset `u` after changed geometry
while retaining pending/census state; predecessor lists are empty here,
so this is a **future migration obligation**, not existing checkpoint
corruption. New class and bounded-window configurations need an exact
enumeration identity and consistent rollback/replay snapshot.

Update the [disposition ledger](README.md) as proposals are implemented,
rejected or deferred, linking tests and measurements. Negative attempts
belong in OPTIMIZATION_LOG.md. Preserve this dated snapshot report.

## 5. Work-count and conditional-time estimates

These are arithmetic from saved rates and model depths, not new
measurements. The project reports about 10% between-process rate
variation. Rates were sampled near planning floors, not across an
entire future campaign.

| Quantity | A069179 n = 10 | A066081 n = 10 |
|---|---:|---:|
| Saved rate | 7.775214589e21 X/s | 7.930283449e21 m/s |
| Saved median depth | 1.335322189e28 | 3.286562025e27 |
| Median depth / rate | 19.877 days | 4.797 days |
| Current 256-period segment / rate | 64.36 min | 63.10 min |
| New three-class segment / old rate | 2.995 days | 2.936 days |
| New segment at ideal 67/47 rate factor | 2.103 days | 2.060 days |
| Fixed-distance median time at ideal factor | 13.944 days | 3.365 days |
| Fixed-distance time saved in that ideal scenario | 5.934 days | 1.432 days |

The last three rows are **ideal fixed-distance scenarios**: unchanged
per-generated-candidate cost, no new construction/class costs, and no
renormalized discovery model. They are neither predicted speedups nor
conditional median completion times. A uniform arrival phase suggests
half a segment of residual work, but that approximation is poor when
the segment is a substantial part of the search. Use the survival
curve, certified floor, exact bounds and rounded endpoints instead.

DBL-002 preserves the final mathematical predicate; its probabilistic
planning issue is the coarser completion unit. The nine-pair witness
adds information relative to the saved model and must alter planning
or supply an explicit deterministic incumbent. For scale, a measured
5% rate improvement at unchanged targets would save about 22.7 hours
of the A069179 fixed-distance median scenario and 5.5 hours of
A066081's. Engineering effort is separate from hunt-time estimates.

## 6. Alternatives, prior rejections, and unresolved questions

| Idea | Disposition and reason |
|---|---|
| Force every small prime or add prime-power forcing | Rejected without a new theorem. The exact order criterion already identifies forced primes; divisibility modulo q does not force a unique lift modulo q squared. |
| Carry least terms or coverage between the families | Rejected. Modular conjugacy preserves neither integer primality nor interval order. |
| Share canonical templates or exploit reflection | Valid setup/storage hypothesis, lower priority. Both reflected branches remain necessary; no rate factor claimed. |
| Add 67 directly to the single-class wheel | Still blocked by 2^63 and table limits. DBL-002 changes the representation. |
| Replace 31 by 67 | Prior density rejection stands: 31 kills 10/31, greater than 20/67. |
| Sparse unusually strong late primes, as in cyclotomic-ladders | No corresponding root-count opportunity at n = 10: beyond 513 each prime kills exactly 20 classes, so strength 20/q decreases. The sieve already sorts by strength. Cost-aware packing can still be measured. |
| Move Fermat earlier or optimize only late tails | Valid conjunction reordering, but small in the saved profile. Deleting all Fermat/auxiliary work gives about a 1.012x Amdahl ceiling; deleting a 6.1% tail about 1.065x. Neither is a realizable forecast, and the profile can change. |
| A 512-period record | Known unfinished idea, priced in round 1 at at most roughly 6% kernel opportunity by its instruction model. Requires widening period fields throughout and doubles completion extent. |
| CRT-combined patterns, shared x0, narrow records, occupancy-only changes | Preserve round 1's measured rejections. New class geometry may justify remeasurement of affected assumptions, not erasure of history. |
| Bigger host pool | No host bottleneck established at saved n = 10 configurations; preserve measured sizing and back-pressure. |
| Avoid repeated model computation | Principal donor failure already addressed by LiveLadder. New bound/coverage inputs must also participate in cache identity. |
| Restore the donor's capped-run fix | Already implemented at launcher lines 1285-1300; extend its fixtures to multiple classes and plateaus. |
| Earliest historical attribution | Recheck before equating the frozen table's 2002 OEIS date with first discovery. A 1989 paper surfaced in source checks; its full bi-twin passage was not inspected. |

Open questions are class-table cost, whether shorter windows make
closure acceptable per family, the price of a bounded S9 route, and
the confirmation-time benefit of certificate reuse. None is settled
by candidate counts or donor measurements. No claim of an optimal
kernel or exhausted optimization potential follows from this review.

## 7. Sources and execution record

Local authorities: [CONVENTIONS.md](../../CONVENTIONS.md),
[CLAUDE.md](../../CLAUDE.md), [CODEX_REVIEWS.md](../../CODEX_REVIEWS.md),
[OPTIMIZATION.md](../../OPTIMIZATION.md), and
[INNOVATION.md](../../INNOVATION.md). The square-ladders report/index
provided the format precedent; cyclotomic and polynomial material
supplied relevant donor comparisons. All reviewers focused on this
project; no sibling review or implementation was started.

Primary external checks on 2026-10-27:

- [OEIS A066081](https://oeis.org/A066081): definition, eight values
  and listed extensions agree with the frozen source.
- [OEIS A068635](https://oeis.org/A068635): six values and the explicit
  A069179-minus-one relation agree with the rider.
- [Bi-twin record table](https://www.pzktupel.de/BiTwin/BiTwin.php):
  dated 9 October 2024, with seven-, eight- and nine-pair witnesses.
  This verifies a source statement, not primality of its values or
  that the worldwide record has not changed since that date.
- Direct [A069179](https://oeis.org/A069179) retrieval failed; its
  definition/known table were read from the frozen export. The original
  Lifchitz records URL also failed. Neither failure is presented as
  fresh primary-source verification.
- Guenter Loeh, [Long Chains of Nearly Doubled Primes](https://doi.org/10.1090/S0025-5718-1989-0979939-8),
  Mathematics of Computation 53(188), October 1989, pp. 751-759:
  bibliographic identity was checked through the indexed original paper.
  An indexed excerpt lists the same six bi-twin centers, but full-PDF
  retrieval was unsuccessful. The precise historical attribution is
  left for page-level source inspection; no correction to the original
  project history was made here.

Material SHA-256 hashes; snapshot line numbers refer to these files:

| File | SHA-256 |
|---|---|
| [doubling_reference.py](../doubling_reference.py) | `7060e6237e1c325d48ddd769255eb5c235249e9ed65cf848e2a2e57d6a8c7d2e` |
| [doubling_search.py](../doubling_search.py) | `130b9ea55cd304cf7bca10055bb4d1bf1d80638a22ff4b61beb863af228b4013` |
| [doubling_gpu.py](../doubling_gpu.py) | `1170cc36633f4da5840b7353998c156e8553ac4b55445f5794cb93ad8aa06ed0` |
| [doubling_model.py](../doubling_model.py) | `62aca3a3c0dfdc8932d9908a167d8718dd3a63b783083e680b1c0fc771a1d5a3` |
| [launch.py](../launch.py) | `f604e335dec126d6dd19350a293d383e3faadb0186aa56a2e51228ad833cefdd` |
| [score.py](../score.py) | `cc98082e76aac0f6786942d67917d83631820d895ace674c7330fdebf14d36c8` |
| [model_results.json](../model_results.json) | `416e19ebb75a02ba9a19295217fe84489540cd3e158447332b300cc4d177fb02` |
| [huntlib/certificate.py](../../huntlib/certificate.py) | `4bd1d6d0e2c56d7aef7cbce17cf45faa514cbcb1c12f7fce790ee5c5a172f813` |
| [huntlib/checkpoint.py](../../huntlib/checkpoint.py) | `5b81f9c1f2322a8790c8c24c769bd6c39e6d4614e8db5f94ba7ac0667f74f02c` |
| [huntlib/evidence.py](../../huntlib/evidence.py) | `a5b2a6d2b573b87772f059ec3660ac298a224e21d944bc364baf3ed681880e3f` |
| [huntlib/primes.py](../../huntlib/primes.py) | `d8cb255728a99c23540bb1af545c0d8d6d88cc400556e470c32fce7e28ea8d3f` |
| [huntlib/scoring.py](../../huntlib/scoring.py) | `6c6c1ac23d368441b201f5bd813ff34de2b67db3de3e257a8b50e516b9751958` |
| [huntlib/rungs.py](../../huntlib/rungs.py) | `f95233c2360016ff8d3313d6d3d0ce8888734c263db6205398868b0d9f14148f` |
| [huntlib/shutdown.py](../../huntlib/shutdown.py) | `88098c9d2fcbc9fbb6a7c5ffacfa894a09d6304ece0092786e367d257cc4523f` |

Executed only read-only file/Git inspection, primary-source web checks,
hashing, documentation edits/checks, and small standalone arithmetic
on recorded constants and the explicitly listed CRT primes. One
reviewer's attempt to launch regular Python for standalone arithmetic
failed before execution; the arithmetic used JavaScript instead.
No virtual environment was created or used. No project code was
imported or executed, no primality experiment or search was run,
and the GPU was not queried or used. No checkpoints, evidence, model
data, engine code or machine settings were changed. Correctness gates
were not run, as required for this documentation-only workflow.
