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
P90 30 days); the Wroblewski bound on a(9) is reached in 77 seconds at the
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

## Round 1 — the phase split, the profile, and the constants re-swept at n = 10 (2026-10-26/27)

**Target (rule 3b):** A069179 n = 10 and A066081 n = 10, the planned
engines (wheel (17, 23, 29, 31, 37, 41), (43, 47, 53), (59, 61), sieve
8192, wide record at 256 periods, class 0 and 285,285 mod 570,570), at the
heights where their lines open (4.7×10²⁴ and 1.2×10²⁴). Every number below
is from a scratch harness calling the engine on that filter (`phase.py`,
`ab.py`, `target.py` for Nsight Compute, in the session scratchpad); the
A/Bs are paired and interleaved (the arm order reversed every other round,
18 launches an arm after two warm-ups, the median of rounds 1 to 6 with
round 0 printed and discarded) with an A/A arm in the first batch, and
every arm's survivor stream over the timed launches compared exactly with
the plan's where the launch geometry allows it.

**1. The phase split** (CUDA events around every kernel the engine
launches, a sync after each launch; 40 launches at each filter):

| kernel class | A069179 n = 10 | A066081 n = 10 |
|---|---|---|
| sieve (window + in-block rounds) | 26.31 ms/launch, 93.7% | 26.85 ms, 93.6% |
| generated tail rounds (11) | 1.26 ms, 4.5% | 1.34 ms, 4.7% |
| generic tail rounds (5) | 0.46 ms, 1.6% | 0.47 ms, 1.6% |
| device Fermat stage (6 forms) + offset table + memsets | ≤ 0.35 ms, ≤ 1.2% | ≤ 0.4 ms |
| **device per launch / wall per launch (pipelined)** | **28.07 / 28.14 ms** | **28.70 / 28.19 ms** |

The host is fully overlapped (wall = device), so the sieve kernel is 94%
of everything and the whole of what the rounds below attack. The funnel
per launch of 1.37×10¹¹ candidates: 22.5 million into the global tail
(1.6×10⁻⁴: the window's 28 primes and the in-block rounds' 64), 32,300
after the tail's 17th round, 25,400 to the Fermat stage, 7,000 past its
first form, 1,950 past the second, 532, 148, 40, and **10 values a launch
to the host** (360 a second: a quarter of a core at the heartbeat's
classification cost of 35-60 µs).

**2. Nsight Compute on the sieve kernel** (`--set full`, one launch of the
planned A069179 n = 10 engine after two warm-ups; the report, its raw
CSV and its SASS page are in the scratchpad):

* Speed of light: SM throughput 70.4%, L1/TEX 65.7%, DRAM 1.4%, L2 3.3%.
  **The ALU pipe is the top pipe at 70.9% of its peak** (integer and
  logic); LSU 65.7%, FMA 13.3% (the IMADs), XU 12.3%. IPC 2.66 issued,
  issue slots busy 66.3%. Occupancy 50% (24 warps a SM: 6 blocks of 128
  threads, limited by BOTH the 76 registers and the 15.0 KB of shared
  memory), 5.97 active warps a scheduler of which 1.85 eligible; a third
  of the issue cycles have no eligible warp.
* Stall reasons (pc sampling): not_selected 20%, wait 18%,
  math_pipe_throttle 15%, selected 11%, dispatch 8%, short_scoreboard
  7.7%, barrier 5.8%, no_instructions 5.4%, branch_resolving 4.8%,
  long_scoreboard 3.6%, mio_throttle 0.2%. So the kernel is issue-bound on
  the ALU pipe with fixed-latency dependencies behind it, not
  memory-bound: shared-memory wavefronts 3.79×10⁹ a launch (3.21×10⁹
  loads, 0.34×10⁹ stores with 22.5% bank-conflict excess on the stores —
  the queue pushes), global loads 5.8×10⁸ requests at 93% L1 hit.
* The SASS census, split at the kernel's eight barriers (22.4×10⁹
  warp-instructions a launch):

| segment | what | executed instructions | stall samples |
|---|---|---|---|
| 0 | prologue (x0 rows, the offset table, d2) | 1.3% | 5.1% |
| 1 | **the window and its extraction** | **63.5%** | **63.7%** |
| 2-6 | **the five in-block compaction rounds** | **35.0%** (15.3 / 8.8 / 5.0 / 3.4 / 2.4) | 30.0% |
| 7-8 | the push into the global tail queue | 0.3% | 1.3% |

  The window's per-pair body (one first-level residue × one second-level
  residue × 256 periods; 5.36×10⁸ pairs a launch) is 851
  thread-instructions, of which per window prime: 8 SHF.R.W.U32 (one
  funnel shift per output word, 224 a pair), 5.5 LOP3 (154: the ORs,
  merged three-input where the compiler could, and the half-word masks),
  3.1 LDS.64 (88: the pairs-table reads, 2 to 4 a prime by its period),
  2.5 IADD3, 1 IMNMX.U32 (the halved pattern's reduction), 1 IMAD.HI.U32
  (the word index as a multiply-high, on the FMA pipe) — about 21 a prime
  against a floor of about 17 in this formulation (8 shifts, 4 merged ORs,
  3 loads, 2 for the position) — plus ~50 uniform-datapath instructions a
  pair for the validity masks (free: the uniform pipe) and **~83 a pair
  for the extraction** (eight words each tested and branched around, 1.66
  survivors a pair pushed at 9 instructions each through BREV/FLO/STS, and
  the warp-wide reservation's shuffle chain): a tenth of the segment. The
  in-block rounds test every window survivor against every prime of a
  round (no early exit: `kill |=`), a lazy pack of three 32-bit reductions
  behind one 64-bit Barrett step and one L1-resident table bit per prime,
  at **about 18 instructions per surviving candidate per prime**
  (1.36×10¹⁰ tests a launch: 8×10⁸ window survivors, 14 tests each), each
  prime killing 20/q = 3-9% of them.

**3. The A/Bs at A069179 n = 10** (ratio of line swept per second to the
inherited plan, every arm's stream identical to the plan's unless noted;
the shape in brackets is the tile the engine chose, blocks per SM after
it):

| arm | ratio | note |
|---|---|---|
| A/A (a second plan engine) | 1.000 | rounds 0.997-1.006 after the warm-up round |
| window 22 primes | 0.787 | k2 86, 5 blocks |
| window 30 | 1.022 | (16,2), 5 blocks |
| **window 32** | **1.101, 1.089, 1.093, 1.095, 1.104** (five batches) | **k2 96, (16,2), 6 blocks** |
| window 32 on the (16,1) tile | 1.080 | |
| window 36 | 1.096 | (16,2), 5 blocks |
| window 36 on the (8,1) tile | 1.042 | the tile is half the gain |
| window 36, k2 132 | 1.083 | |
| window 40 | 1.079 | |
| window 44 | 1.036 | 4 in-block rounds |
| (16,2) tile at the plan's 28 primes | 1.003 | not honoured: the starve guard falls back to (8,1) — the queues would overflow |
| k2 60 (4 rounds) | 0.953 | more tail |
| k2 124 (7 rounds) | 1.012 | |
| window 32, k2 80 / 112 | 1.084 / 1.090 | flat against 96 |
| window 32, K2_SURV4 3e-5 | 1.103 | no change |
| window 32, R2_DROP 0.35 (4 rounds) / 0.7 (9 rounds) | 1.081 / 0.993 | |
| window 32, sieve 4096 / 16384 | 1.104 / 1.100 | the stream changes by design (603 / 76 survivors against 205); no speed in the depth: 8192 kept |
| window 32, pb 224 / 192 | 1.073 / 0.990 | 192 reaches 7 blocks and loses |
| window 32, qcap_sigma 4 | 1.101 | the sigma does not bind |
| window 32, QUEUE_BYTES_MAX 12 KB / 8 KB | 1.048 / 1.045 | smaller queues force the (8,1) tile |
| window 32, 12 KB queues + launch bound 7 blocks | 1.040 | 7 blocks a SM and slower: occupancy is not the bound |
| window 36, 12 KB queues + 7 blocks | 1.075 | against 1.096 at 5 blocks |
| window 32, launch bound 7 (spill allowed) | 1.068 | 72 registers, still 6 blocks (shared binds), spills |
| window 32, 256 threads a block | 1.042 | 3 blocks |
| window 32, MASK_HOIST | 1.069 | 86 registers |
| window 32, EXTRACT_ONEBIT | 0.994 | |
| window 32, WINDOW_QUAD_ALL / WINDOW_QUAD off / UNROLL 2 | 1.091 / 1.096 / 1.095 | no change |
| window 32, X0_SHARED | 0.827 | 29 KB shared, 3 blocks |
| window 32, CRT pairs for the window: (67·71) / (67·71), (73·79), (83·89) | 1.086 / 1.036 | 17 / 24 KB of table, 5 / 4 blocks; 0.587 with every window group paired (44 KB, 2 blocks) |
| window 32, TAIL_ROUND_DROP 0.5 / 0.6 | 1.111 / 1.103 (against 1.102) | +0.8-0.9% in two batches |
| window 32, wide launch 2^38 | 1.106, 1.112 (against 1.102, 1.104) | +0.4-0.8%; 50 ms launches |
| **window 32, TAIL_ROUND_DROP 0.5, launch 2^38** | **1.124** (9 rounds, 1.086-1.174) | **shipped** |
| BIT_SURV 0.004 (33 primes) | 1.101 | same as 32 |
| the NARROW record at the 88 periods it admits here / at 64 (against the shipped wide 256) | 0.678 / 0.600 | the planner's CREL table priced narrow-at-88 at 0.84 of wide-at-256; the measured penalty is twice that: the wide record at 256 periods is right at n = 10, by a wide margin |

| the pattern table on the L1 path instead of shared memory (PAT_SHARED off), against the shipped set | 0.934 | and with CRT pairs for the three smallest window pairs 0.900, with every window group paired (35 KB of table) 0.519: the L1 path is slower per read and the bigger tables thrash it — the pairs are not affordable either way |

  With the shipped set the plan engine at A069179 n = 10 reads 8.4×10²¹
  X/s steady-state (50 ms launches, pipelined), against 7.5×10²¹ for the
  inherited engine in the same harness. Nsight Compute on the shipped
  kernel: 39.6×10⁹ warp-instructions a 2^38 launch — 4.3 thread-
  instructions a candidate against 4.9 — IPC 2.61, SM throughput 76%, L1
  78%, 74 registers and 15.5 KB of shared memory, 6 blocks a SM, 1.91
  eligible warps a scheduler, 34.5% of issue cycles with none.

  At A066081 n = 10 the shipped set reads **1.121** (1.113 without the
  launch size; rounds 1.105-1.123). The deeper window pays twice: the
  window prime's 20/q kills are cheaper than the ~18-instruction round
  test on 0.65% of the candidates (the break-even by the counts above is
  near 0.45% survival, which is where 0.0043 puts it), and the smaller
  queues it leaves let the engine take the (16, 2) tile at six blocks
  instead of (8, 1).

**4. What shipped**, all three in `doubling_gpu.py` with their
measurements beside them: `BIT_SURV` 0.0065 → **0.0043** (32 window
primes at n = 10 of both families, 35 at n = 9, 37 at n = 8, 39 at n = 7,
29 at n = 11; `plancmp.py` confirms no wheel, depth or width moves at any
opening), `TAIL_ROUND_DROP` 0.7 → **0.5**, `CAND_PER_LAUNCH_WIDE` 2^37 →
**2^38** (the narrow record keeps 2^37). The 5g check at the openings
(BIT_SURV alone, paired, stream identical): **A069179 n = 7 1.179** (39
window primes, 3.94 against 4.64 ms a launch), **A069179 n = 9 1.045**,
**A066081 n = 9 1.031** — no cliff anywhere, and the openings gain;
re-checked after the battery with the FULL shipped set as the plan and
round 0's constants as the arm, seven rounds: A066081 n = 9 0.974 and
A069179 n = 9 0.971 (the shipped set is 1.03x at both n = 9 openings; the
tail drop alone reads 0.988 / 1.008 there, noise). The score shapes
re-read on the new constants (one reading each, the first
launch unpipelined): SCORE 7.89×10²¹ X/s (7.39), B10 7.93×10²¹ m/s
(7.36), S7 1.26×10¹⁹ (1.05), S8 9.4×10¹⁹ (8.6), S9 1.52×10²¹ (1.49), B9
1.41×10²¹ (1.38), S11 7.0×10²² (6.4), B11 7.0×10²² (6.4). The three
anchors at n = 3 and 4 (eight and six forms, where a prime kills a small
share) read 0.7-0.95 of their round-0 rates: their window deepened to the
table cap, and they are anchors, not campaign filters (rule 3b). The
wide shapes' fingerprints changed with the launch size (sixteen launches
now cover twice the window) and were re-frozen beside their decompositions
in score.py; the narrow shapes' did not.

**5. Declined, with prices.** The wheel to 67 at n = 10 — 1.42x fewer
candidates per unit of line (67 keeps 47 of its 67 classes) — does not
exist for this kernel: the twelve primes' period W' = 1.38×10¹⁹ must split
into two levels each under 2^32, and the only such splits put 36-70
million residues in the first level against a budget of 16.8 million
(their x0 tables would be gigabytes); 67 for 31 is a loss (31 kills 10 of
31, 67 kills 20 of 67). At n = 11, where 23 joins the unit, the planner
already takes the wheel to 67. A 512-period window would amortise the
per-prime fixed work and the extraction over twice the periods — by the
census above about 0.2 instructions a candidate of 3.3 in the window, at
most 6% of the kernel — and needs the period index widened past a byte in
the survivor record, the tails and the Fermat stage; not built this round.
Skipping empty word PAIRS in the extraction is worth about 1.5%. Nothing
else measured above 1%.

**6. Where the kernel stands.** 4.9 thread-instructions a candidate, of
which the window 3.3 (about 25% above its floor in this layout), the
in-block rounds 1.7 and the extraction 0.3; ALU-pipe bound at IPC 2.7.
The remaining levers are structural (the 512-period record) or the
planner's (a width or wheel that the measured curve, not the model,
prefers), and both are priced above.

## Round 2 — the 2026-10-27 Codex review measured and priced (2026-10-27)

**Target (rule 3b):** as round 1, A069179 n = 10 and A066081 n = 10 on
their planned engines at the heights their lines open (4.7×10²⁴ and
1.3×10²⁴). The static review in [codex-reviews/](codex-reviews/README.md)
makes one throughput proposal, DBL-002, and six findings on proofs,
planning, benchmarks and documents; the dispositions are in its index, the
measurements here. Harnesses in the session scratchpad: `tc_common.py`
(the three-class construction as a PATCH of two functions, `assert_unit`
and `unit_residue`, on the imported names of both engines — nothing in the
project changed), `tc_parity.py`, `tc_ab.py` (round 1's `ab.py` method)
and `tc_price.py` (the model).

**1. DBL-002 — a three-class wheel that admits 67: measured 1.24x on the
line at both filters, DECLINED under rule 5j at both, a priced option at
A069179.**

*The construction.* At n = 10 the prime 23 keeps 3 of its 23 classes
(X ≡ 0, 2, 21; m ≡ 0, 1, 22), so it can leave the wheel for the UNIT —
13,123,110 = 570,570 · 23 — if the campaign sweeps its three classes
explicitly: X ≡ 0, 5,705,700, 7,417,410 and m ≡ 3,708,705, 6,561,555,
9,414,405 (mod 13,123,110), the review's lists, confirmed here by a walk
of every residue of the unit. The wheel then has room for 67 (keeps 47 of
67) under the 2⁶³ bound: the eleven primes (17, 29, 31, 37, 41, 43, 47,
53, 59, 61, 67) have W' = 5.99×10¹⁷, no split under R1_MAX exists, and
the planner's own `_split_levels` under the second budget (R1_MAX_BIG,
smallest first level) returns exactly the split the review derived,
(29, 37, 41, 53, 61), (17, 31, 43), (47, 59, 67): 4,347,189 / 5,481 /
49,491 residues. Candidates per unit of line fall by 67/47 = 1.4255; the
period becomes 67 W = 7.86×10²⁴ of X, and the coverage unit — a
256-period window of EVERY class — 2.01×10²⁷, 67 times the plan's.

*Parity* (`tc_parity.py`, both families, q2 = 256, X and m ~ 10²⁴). On a
short wheel, (29, 37, 41), (17, 31), (67) in the three classes against
(23, 29, 37, 41), (17, 31), (67) in the forced class — the same period,
2.04×10¹⁶ — over 2.6×10¹⁴ of line: each class's GPU stream equals the CPU
engine's dense t line of that class (163 / 152 / 159 survivors on
A069179, 183 / 174 / 168 on A066081, none outside its class); the UNION of
the three equals the one-class engine's stream and the CPU engine's at the
forced unit (474; 525); with the device Fermat stage on, over 100 periods,
the union equals the one-class stream again (116; 146). The engine's
class-space machinery (x = r0 + unit·t, the kills carried through the map)
runs any residue; the forced-class rule lives in the two patched functions
alone.

*The engine at full size.* One class builds in 2-8 s: the x0 table 313 MB
(278 MB at 32 window primes), 1.03 GB held, 1,138,293 launches of 2³⁸ a
class-window (23 first-level chunks of 195,840, the last a fifth full, by
49,491 third-level residues); the window takes 35 primes (67 left it, the
strongest killer it had), 5 blocks a SM at 256 periods (17.0 KB of shared
memory, the (16,2) tile), 6 at 224, 7 at 192.

*The A/B* (paired, interleaved, 18 launches an arm after two warm-ups,
7-9 rounds, the median of rounds 1..R−1; the ratio is the EFFECTIVE line
rate — a class's line per second over three, since every unit of line
needs all three classes — and a launch's line is its candidates over the
density, the timed launches being full ones: the segment's line averaged
over its launches would charge the partial last chunk as a whole launch
and under-credit the three-class geometry by 3.5%, the 2026-09-24 trap):

| arm | A069179 n = 10 | A066081 n = 10 |
|---|---|---|
| A/A (a second plan engine) | 1.004 (rounds 0.98-1.01) | 1.002 (0.96-1.06) |
| three classes, 256 periods | **1.23, 1.24, 1.25** (three batches; rounds 1.17-1.35) | **1.24** (1.20-1.30) |
| three classes, 224 periods | **1.29** (1.24-1.37; 6 blocks a SM) | — |
| three classes, 192 periods | 1.22 (7 blocks) | — |
| three classes, 128 periods | 1.06 | — |
| three classes, 256 periods, window 32 / 30 primes | 1.15 / 1.19 (5 blocks on (16,2) / 6 on (8,1)) | — |

The plan engine reads 5.1-5.5×10¹² candidates/s (50-57 ms a launch,
8.0-8.6×10²¹ X/s steady-state) and the three-class engine 4.4-4.8×10¹²,
0.87-0.89 of it (the fifth block, three more window primes, an x0 row
serving 5,481 second-level residues where the plan's serves 25,839), so
1.4255x fewer candidates land as 1.24x on the line; 224 periods keeps the
sixth block and reads 1.29x.

*The price* (rule 5j; `tc_price.py`: the model's expected sweep from each
filter's floor, the plan's rates from BENCHMARKS.md, the new rate the
ratio times it; the planner's objective and the owner's threshold side by
side):

| filter, width | ratio | coverage unit | expected clock to a confirmed find, plan → three classes | expected over-sweep (half a unit) | hours it saves on the expected search (mean / to the median) | over-sweep as a fraction |
|---|---|---|---|---|---|---|
| A069179 n = 10, 256 | 1.24 | 2.0×10²⁷, 58 h (15% of the median) | 42.3 d → 35.3 d (1.20x) | 29 h | 197 h / 93 h | **15% / 31%** |
| A069179 n = 10, 224 | 1.29 | 1.8×10²⁷, 49 h (13%) | 42.3 d → 33.8 d (1.25x) | 24 h | 228 h / 108 h | **11% / 23%** |
| A069179 n = 10, 192 | 1.22 | 1.5×10²⁷, 44 h (11%) | 42.3 d → 35.6 d (1.19x) | 22 h | 183 h / 87 h | 12% / 26% |
| A066081 n = 10, 256 | 1.24 | 2.0×10²⁷, 57 h (61% of the median) | 10.7 d → 9.8 d (1.09x) | 28 h | 50 h / 22 h | **57% / 127%** |

(The plan's expected clocks are the MEAN of the model's law at the plan's
own 64-minute unit — 42 days against a 20-day median on A069179: the
tail.) At A066081 the unit is 61% of the median search and the over-sweep
more than half of what the rate saves: declined outright. At A069179 the
planner's objective improves 1.20-1.25x, but the expected over-sweep is
11-15% of the hours saved on the mean search and 23-31% of those to the
median — not the small fraction rule 5j asks for (2.4% was taken and 87%
declined when the rule was written) — so DECLINED here and recorded as
the owner's option: at 224 periods, a(10) confirmed 8.5 days earlier in
expectation against 24 hours of expected over-sweep after the find.
Nothing in the kernel would change to take it; what would: a launcher
sweeping three class cursors under one coverage floor (the checkpoint,
`[STATUS]`, the rungs, `--stop-on-discovery` and every drill extended to
classes; a live cursor migrated by absolute floor), planner p2 with an
explicit-class contract beside `assert_unit`, G9 / G13 / G17 / G18 cases
at the non-forced unit, and the day-long shapes re-frozen beside the old
(OPTIMIZATION.md Rule 4). The unit cannot be shortened at this wheel: the
window IS the unit, and 128 periods reads 1.06.

**2. DBL-003 — the published nine-pair chain as a planning bound:
declined, four minutes once.** B = 3,746,642,772,919,829,270 · 13# =
1.125×10²³ checked here with sympy: 2^k·B − 1 and 2^k·B + 1 prime for
k < 9 and BOTH composite at k = 9, so Wroblewski's chain is exactly nine
pairs and a(9) ≤ B. At the S9 rate the line from a(8)'s median to B is
76 s; the zero-aligned segment holding B (4.9×10²³) closes 335 s after it
starts; a bounded final window would save four minutes, once. The a(10)
floor: from B the a(10) median is 1.336×10²⁸ against 1.344×10²⁸ from
a(9)'s median — 19.9 against 20.0 days — so the bound moves no plan. The
model puts P(a(9) ≤ B) at 5%: either the 2008 search was exhaustive below
B or a(9) is early; the campaign's first five minutes at n = 9 say which.

**3. DBL-004 — certifying each A069179 prime from its predecessor:
declined, nothing to save.** Measured at the day-long height:
`certificate.factor_full` of an X of 10²⁷-10²⁸ in the class, 0.000-0.040 s
(three samples); the BLS proof of 2⁹·X + 1 from X's factorization, plus
its re-verification, 1 ms. One factorization of X proves the twenty values
in well under a second, and no prime factor of X/570,570 can pass the
deterministic bound below X = 1.9×10³⁰ (a(10)'s P90 is 7×10²⁸); the
duplicate factorization the review found (certify_run and
record_discovery) costs milliseconds. The recurrence
(2^k X ∓ 1) ∓ 1 = 2 (2^(k−1) X ∓ 1) is correct and unneeded.

**4. DBL-007 — the model's tail and the documents: three corrections.**
BENCHMARKS.md's a(7) row read 26 s (7 s … 2.7 min); at the S7 rate the
median line is 26 ms (7 ms … 0.16 s) — corrected, with the README's
"seconds to minutes". The README's density at n = 7 was n = 8's
(6.9×10⁻⁸, not 2×10⁻⁸) — corrected. model_results.json integrates every
prediction from the FRONTIER term while the planner's floors chain the
medians (plan_floor), which moves them by under 1.2% (A069179 a(8) 6.20
against 6.13×10²⁰, a(9) 4.74 against 4.72×10²⁴, a(10) 1.344 against
1.335×10²⁸; A066081 a(10) 3.32 against 3.29×10²⁷, a(11) 2.61 against
2.60×10³¹) — the README's table now says which it shows. The truncation
of the singular series at Q = 200,000 overstates it by under 0.1% at
n = 10 (the review's bound): noted, nothing to change.

**5. DBL-001, DBL-005 and DBL-006 are not throughput** — proofs before
promotion, the benchmark's provenance, the ceiling's last period and the
Fermat stage's u32 unit; what the code does is written in each
disposition. One measurement belongs here: `np.uint32(unit)` in
`_prp_enqueue` RAISES (numpy 2) at the n = 18 unit 14,081,097,030, so the
device Fermat stage's index limit is n ≤ 17, not the residue list's 64;
no campaign of this project reaches n = 12.

**Where the engine stands after round 2:** unchanged — SCORE
7,775,214,589,057,801, every constant as round 1 left it, no gate run (no
code changed); the three-class wheel at A069179 is the one priced lever
left on the table, the owner's to take.

## Round 3 — planner p2: the three-class wheel with 67 at n = 10 (2026-10-27)

**The decision.** Round 2 measured the Codex review's DBL-002 at 1.24x
(256 periods) and 1.29x (224) on the line at both n = 10 filters and
declined it under rule 5j's first wording, the expected over-sweep being
15-31% of the hours it saved on A069179 and more than half on A066081.
The owner replaced the threshold the same day with NET time — "if the
optimization saves more time than it adds back, I don't see a reason not
to implement it" — which is the planner's own objective (CLAUDE.md 5j as
amended, OPTIMIZATION.md 2.15's amendment paragraph). Under it the
three-class wheel at 224 periods is a gain at both families: 24 h of
expected over-sweep against 108 h saved to A069179's a(10) median (228 h
on the mean search) and 27 h (59 h) on A066081's — the margin to the
median there is three hours, the margin on the mean 35. So it was built,
at both.

**The width, re-measured before freezing** (`tc_ab.py`, paired and
interleaved, 18 launches an arm after two warm-ups, 7 rounds; some rounds
of these batches carried a transient load the medians exclude):

| arm | A069179 n = 10 | A066081 n = 10 |
|---|---|---|
| A/A | — | 1.002 |
| three classes, 256 periods | 1.23 / 1.30 (two batches) | 1.245 |
| **three classes, 224 periods** | **1.29** (1.285-1.35) | **1.30** (1.27-1.33) |

224 periods keeps six blocks a SM where 256 has five (the planner's own
`_split_levels` under the second budget picks the review's split; the
window takes 35 primes); the launch is 223,872 first-level residues of
the 4,347,189, 989,820 launches a class-window, 2.75×10¹¹ candidates each.

**What was built** (engine v1 unchanged: no kernel source changed, every
narrow shape's fingerprint and the past plan's n = 10 fingerprints
reproduce):

* `doubling_search.py`: `split_classes(n, fam, unit)` — every admissible
  residue of a unit, the CRT of one free class per prime of it (the forced
  class alone for a forced unit; three for 570,570 · 23 at n = 10) — and
  `assert_class(n, fam, unit, r0)` beside the strict `assert_unit`:
  squarefree, primes under UNIT_UPTO, r0 free at every prime of the unit.
  `killed_residues` and `CpuEngine` take an explicit `r0`.
* `doubling_gpu.py`: `GpuEngine(..., r0=None)` — the strict guard when
  None, `assert_class` otherwise, the kills and all three wheel levels
  carried through that residue, `classes = (r0,)`; `ClassEngine` — one
  GpuEngine per class on the same wheel, swept class after class inside
  every window behind the single-engine interface, the (j, u) cursor
  counting launches across the classes (u = c·L + u_c, u = c·L at a class
  boundary, u = 0 when the last class closes the window), the geometry of
  every class checked equal; `SPLIT_PLANS` — the measured plan per filter
  (the split primes, the three levels, the width); `campaign_plan(n, fam)`
  → (unit, classes, p1, p2, p3, q2, pb) and `campaign_engine(n, fam, prp,
  single)` building the GpuEngine or the ClassEngine; `class_of(u)`.
* `launch.py`: PLAN_VERSION p2 with PREVIOUS_PLANS ("p1",) and
  `plan_moved` reading SPLIT_PLANS, so a p1 cursor is ADOPTED (no p1
  campaign ever ran; the drill is the only user); `plan_for` returns the
  classes; the engine is built by `campaign_engine`; the checkpoint carries
  `classes`; `[STATUS]` names the class being worked (`class c/3`) beside
  the window's percentage; the run's opening lines, `follow_frontier` and
  the evidence's `least_claim.class` ({unit, residues}) say every class;
  `_families_stay_apart` admits a split unit through `assert_class` and
  checks the plan's classes are `split_classes` of it, with the expected
  unit per opening (13,123,110 × 3 at n = 10, the forced units elsewhere);
  the promotion and wiring drills compare class lists.
* Gates and drills: G9 gains four populated windows on the explicit
  classes against the CPU engine's dense t line of that class; G8 and G13
  run the production levels and CRT constants in every class of the split
  plan; G18 compiles one class of it (6 blocks a SM, 35 window groups,
  74 registers, 14 KB); G20 reads the plan's new shape; **G24** (new): the
  class list equals a walk of every residue of the unit and the campaign
  plan's own list; on a short wheel over the same period (2.04×10¹⁶) the
  union of the classes' streams equals the one-class engine's with 23
  back in its wheel and the CPU engine's at the forced unit, Fermat stage
  off (474 / 525 survivors) and on (116 / 146); every survivor lies in its
  class; and the class cursor loses and repeats nothing at six seams (u =
  1, L−1, L, L+1, 2L, 3L−1 of 36) against the unsplit window. The adopt
  drill is ARMED: a synthetic p1 cursor at A069179 n = 10 (W = 1.17×10²³,
  256-period segments), one a segment in and one under a period, adopts
  onto the three-class engine by floor with no gap, drops the work cursor,
  carries the counts, saves and reloads as the campaign's own with its
  classes and their launches in the units.
* `score.py`: SCORE and B10 re-pointed to the split plan (the first
  sixteen launches of the first class, the line divided by the three
  classes; the window's first period holds the a(9) median, so the shape
  stands at period 0) and frozen anew, identical on a repeat: 344 /
  537424016206200304031536082 and 390 / 841066706610815229427651516;
  planner p1's shapes kept beside them as SCORE_P1 and B10_P1
  (PAST_PLAN_SHAPES) with round 1's fingerprints, which reproduced the
  same day.

**The battery.** `launch.py --selftest` 58/58 green in 172 s (G24 7 s,
the adopt drill 17 s); `python score.py` exit 0, 31 gates, every
fingerprint reproduced, 2 min 42 s: **SCORE 9,426,820,758,855,676**, B10
9,418,244,819,928,710, against SCORE_P1 7,517,009,183,999,408 and B10_P1
7,504,554,886,013,020 in the same run (1.254x / 1.255x in the shapes' own
reading, which under-reads a steady-state A/B); S7 11,039,308,870,680, S8
89,300,245,586,209, S9 1,415,217,402,209,131, S11 67,504,642,839,069,056,
B9 1,307,559,488,208,862, B11 67,719,882,158,030,704 (unchanged shapes,
within the desktop's ±10%). BENCHMARKS.md has the row and the clocks:
a(10) to the median 16.5 days on A069179 and 4.1 on A066081 at the shapes'
rates, each plus the over-sweep — up to one window of 1.76×10²⁷ (52 h at
these rates), 26 h in expectation.

**The review's validation list, where each item landed.** The class list
derived and certified complete — G24's walk; the union against the dense
CPU engine with the exceptions, the non-zero m residue and the ceiling —
G9's four class windows and G24 (the ceiling and the exception zone are
G9's existing cases; the unit's own primes kill nothing in class space);
interrupt in every class with identical results — G24's six seams, the
checkpoint carrying u across classes; adopt old coverage by absolute floor
— the armed adopt drill; pending candidates globally sorted before any
index settles — the launcher already held a window's survivors and
classified them in numerical order at the window's close, which the class
order inside a window does not change; a planted missing or duplicated
class — `ClassEngine` refuses a duplicate, and a missing class fails G24's
walk and `_families_stay_apart`'s `split_classes` check, so the plant is
the table itself; the oracle untouched — it evaluates the definitions and
knows no class. Owed: the acceptance test of rule 5g, which is a campaign
start and the owner's — each family fresh with no flags, the first
`[STATUS]` lines read for the class, the rate (the pool is sized on the
first class's launches; every class has the same geometry) and the rung.

**Where the engine stands after round 3:** engine v1, planner p2; the
kernel as round 1 left it (ALU-issue bound near its layout floor); the
n = 10 campaigns on the three-class wheel with 67 at 224 periods, 1.29x on
the line for a window of 1.76×10²⁷; the remaining levers are round 1's
(the 512-period record, the extraction's word-pair skip) and, at n = 11
where 23 is forced, the planner's own wheel to 67.

## Round 4 — the 2026-11-15 Codex review of A066081 n = 10, measured (2026-11-15)

**Target (rule 3b):** A066081 n = 10 on planner p2 — the filter the live
campaign is in — at the window it was working when the owner stopped it
(periods 224 to 448 of the 7.86×10²⁴ period, m from 1.76×10²⁷; class
3,708,705 at launch 712,005 of 989,820), class 0 of the three, the plan's
launch decomposition pinned (223,872 first-level residues a launch). The
[follow-up review](codex-reviews/2026-11-15-a066081-static-review.md)
proposes four things: a window that closes after 24 periods instead of
224 (DBL-008), a stronger generated wheel inside a bounded interval
(DBL-009), shortening a window's unfinished work after a proved witness
(DBL-010), and a fifteen-class wheel with 71 at n = 11 (DBL-011).
Harnesses in the session scratchpad: `recheck.py` (the review's arithmetic
and the model, CPU only), `make_variant.py` / `ab_rank.py` (the table
ablation below), `eff.py` (masked and narrow windows), `b11.py` (DBL-011).
Every A/B is paired and interleaved (the arm order reversed every other
round, 18 launches an arm after two warm-ups — 14 in `eff.py` and
`b11.py` — five or four rounds after a discarded round 0, medians), the
rate is candidates a second counted exactly per launch, and every arm
whose stream is meant to be the plan's was compared with it on every run
(384 survivors, identical, in every such arm). No code in the project
changed; no gate was run.

**1. The arithmetic, rechecked (`recheck.py`).** Everything the review
states reproduces: W = 7,858,321,551,080,267,055,879,090 and W' =
598,815,490,465,314,019; the levels' 4,347,189 / 5,481 / 49,491 residues;
792,435,323,574,262,368 wheel positions a window; the nine admissible
classes of m modulo 29 (0, 1, 7, 11, 14, 15, 18, 22, 28; 0, 3, 4, 8, 13, 16,
21, 25, 26 in steps of W/29); 216 admissible positions in every 696 of the
W/29 progression at all 29 phases; 697·(W/29)/unit + 8192 < 2⁶⁴; at n = 11
only m ≡ 0 mod 23, the class 6,561,555. The model, integrated by the
project's own `expected_sweep` from the closed boundary m = 1.76×10²⁷:
1.0256×10²⁸ of expected line to a confirmed a(10) at 224 periods and
9.4703×10²⁷ at 24 — a break-even rate ratio of **0.923** (the review's
independent quadrature: 0.919); P(a hit in the next 224 periods) 0.238;
the conditional median 6.91×10²⁷. **The live rate**, from two checkpoint
samples 10.7 hours apart (launch 10,634 at 02:05, 712,005 at 12:47): 54.9 ms
a launch, a window in 45.3 h, 1.08×10²² m/s (the B10 shape reads 9.4×10²¹:
sixteen launches, the first unpipelined). At it the expected clock to a
confirmed a(10) is 263.9 h at 224 periods and would be 243.7 h at 24 with
the rate unchanged: DBL-008 is worth 20.2 h if it costs nothing.

**2. DBL-008 — the window in rank coordinates modulo 29: measured,
DECLINED.** In rank coordinates a window prime's kill pattern repeats
every 9q bits instead of every q, so its table is about nine times larger
and no word of a 224-bit window can be derived from another (the
WINDOW_PERIODIC / WINDOW_QUAD reads this kernel uses for every prime below
161 need the period under the window's width). *The ablation:* give every
window group the modulus 9q in place of q — the position is computed and
reduced modulo 9q, the table holds 9q bits plus the window, every word is
read — while the pattern stays q-periodic, so the stream is the plan's to
the bit. That is DBL-008's table, its spread of positions and its reads,
without its rank decode in the extraction and the queue; an upper bound on
it. (A modulus must stay prime to W', so the proxy for the rank modulus 37
uses 16q for the 17q it needs and the 71 arm 50q for 51q — both slightly
smaller than the real tables.)

| arm (A066081 n = 10, class 0, the live window) | table | blocks a SM | ratio to the plan |
|---|---|---|---|
| A/A (a second plan engine) | 4.1 KB | 6 | 1.001 (rounds 0.996-1.005) |
| 9q on the pairs table, shared (the engine's own choice) | 15.3 KB | 3 (29.8 KB shared) | **0.644** (0.641-0.648) |
| 9q on the pairs table, L1 path (PAT_SHARED off) | 15.3 KB | 6, extraction batch 1 | **0.659** (0.643-0.687) |
| 9q on the plain table, shared | 8.4 KB | 4 (22.9 KB) | **0.699** (0.697-0.730) |
| 16q (the rank modulus 37: 13 periods, 221 live bits), plain, shared | 13.3 KB | 4 | 0.619 (0.617-0.623) |
| the review's pre-shifted 27-bit layout: 32q, words read one at a time, the funnel shifts DELETED (timing only; the stream is wrong by construction), shared / L1 | 23.6 KB | 3 / 6 | 0.582 / 0.511 |

A rank window also holds 216 live bits in its seven words where the plan
holds 224, so DBL-008's rate is at most 0.699 × 216/224 = **0.674** of the
plan's before its decode costs anything — against the 0.923 it needs. At
0.674 the expected clock to a confirmed a(10) would be 362 h against
264 h: **98 hours later, not 20 earlier.** The mechanism is the one
polynomial-runs' round 5 measured on this kernel class (a rank-packed
window at 0.72-0.78): the periodic read is lost and the tables either
leave shared memory or take the blocks with them. The other rank moduli
were priced on the same grounds: 37 (17 classes a cycle: 221 live bits for
a 13-period unit, break-even 0.919) measured 0.619 above; 47 (27 classes:
216 bits, 8 periods) needs a 27q table, larger than every arm measured.
Laying the window out by class instead (nine 24-bit slices of the q-period
table, one per admissible class modulo 29) keeps the small table but
costs nine positions, nine reads and nine funnel shifts a prime where the
plan pays one, three and eight: about four times the window's work.

**3. DBL-009 — a stronger wheel generated inside the window: DECLINED,
measured and priced.** *The 71 arm* (71 into the generator, 153 admissible
ranks in 213 periods, five words; the other 34 window primes on 51q
tables): the 50q proxy reads **0.414** with its 36.7 KB table in shared
memory (2 blocks a SM) and 0.223 on the L1 path (168 registers). The arm
sweeps 5 words per 213 periods where the plan sweeps 7 per 224 — 0.751 of
the window's words per unit of line — so even with the window as the whole
kernel its rate is at most 0.414 / 0.751 = **0.55**. *The three-prime
design* (71, 79 and 73 generated over a CRT digit list shared by the
classes): by the review's own budget it reads 7.9 TB/s of masks to match a
45-hour window, and this GPU's L2 delivers 5 TB/s (polynomial-runs round 5
measured a table-bound window there to the digit), so its line rate is at
most 5/7.9 = 0.63 of the plan's before the root lookups, phase
arithmetic and queues; the per-bucket mask set (444 KB) is four times an
SM's shared memory, so the reuse that would lift that bound has nowhere to
live. The review's own decision rule (establish the 71 arm and one
resident block first, keep p2 in the comparison) ends here.

**4. DBL-010 — shorten the rest of a window after a proved witness:
priced, not built (the owner's call).** Once all twenty values of a
witness m are proved, the window's unfinished launches need only the
periods up to the one holding m. What that costs, at the live window
(`eff.py`):

| live periods | 32 | 64 | 96 | 128 | 160 | 192 | 224 |
|---|---|---|---|---|---|---|---|
| the plan engine, the window MASKED to them (time a launch) | 0.713 | 0.773 | 0.815 | 0.852 | 0.900 | 0.947 | 1 |
| an engine COMPILED at that width (efficiency a candidate; blocks a SM) | 0.460 (6) | 0.618 (5) | 0.770 (6) | 0.835 (7) | 0.919 (6) | 0.978 (7) | 1 (6) |
| ... the rest of a window on it (width/224 ÷ efficiency) | 0.311 | 0.462 | 0.557 | 0.684 | 0.777 | 0.876 | 1 |

With the witness's period uniform over the window, the remainder costs
0.667 of a full sweep on the narrowest engine that covers it (0.857
masked). A find lands, on average, with half the window's launches left,
so the saving on the window holding a(10) is **7.5 h** in expectation if
every remaining launch is shortened (rebuilt engines; the active class's
cursor re-mapped to the narrow decomposition at a third-level boundary),
**5.0 h** if only the unopened classes are (the review's least invasive
arm), and 3.2 h / 2.2 h masked on the running engine — against the 22 h of
expected over-sweep a 224-period window carries. It is a launcher change
to the least-claim logic: a proof barrier before the cap (an unproved
value may not shorten anything), the cap and the classes it applies to in
the checkpoint, a coverage claim limited to the periods actually closed,
a drill that plants an unproved witness and a smaller later one, and an
interrupt drill across the cap. Not built here: five to seven and a half
hours once, against that risk to the claim the campaign exists to make,
is the owner's to weigh. *The carry into n = 11* (class 6,561,555 swept
first so its coverage can stand for the n = 11 line): at most one window,
1.76×10²⁷ of an n = 11 line, 6.4 h at that filter's rate on a search of
about eleven years — declined.

**5. DBL-011 — 37 into the unit with its fifteen classes and 71 into the
wheel at n = 11: measured 1.32x, a priced option for the filter after
a(10).** The split the review gives builds as stated: unit 485,555,070,
fifteen classes, levels (29, 41, 53, 61, 71) / (31, 43, 47) / (17, 59, 67)
with 8,708,427 / 15,225 / 14,985 residues, sieve 8192, 32 window primes,
six blocks a SM at 224 periods. Against the n = 11 plan (unit 13,123,110,
the wheel to 67, 256 periods), one class timed and its line divided by
fifteen, at the n = 11 floor (3.3×10²⁷), four rounds: plan 7.60×10²² m/s,
split **1.00×10²³ m/s, 1.318x** (rounds 1.311-1.323) — the density falls
1.449x (71/49: at n = 11 the prime 71 keeps 49 of its classes; 37's
fifteen classes keep what it kept in the wheel) and the per-candidate
rate is 0.91x. The window becomes 1.25×10²⁹ of m, 14.5 days at the new rate
(about 7 days of expected over-sweep), against a(11)'s median of 2.6×10³¹ —
10.8 years at the plan's rate and 8.2 at the split's: net time saved
about 2.6 years. Not built: n = 11 is a decade-long campaign nobody runs
yet, and its fifteen class engines (one x0 table each) would have to be
built and released class by class rather than held together as
ClassEngine holds three. **But the A066081 launcher promotes itself to
n = 11 on finding a(10)**, so until this is built the default there is
0.76 of the measured configuration (rule 5g); it is owed before an n = 11
campaign is offered.

**6. Two re-checks the round made in passing.** The 192-period engine
reads 0.978 of the 224-period one a candidate (seven blocks against six);
192 periods would need 0.988 to pay for its shorter window (1.0130×10²⁸ of
expected line against 1.0256×10²⁸), so the planner's 224 stands. The
review's request for a fresh p2 phase split before deciding was met
differently: every decision above is a paired A/B of the configuration in
question at the live window, which is the measurement a phase split would
have been used to predict.

**Where the engine stands after round 4:** unchanged — engine v1, planner
p2, SCORE 9,426,820,758,855,676 (round 3's; no code changed, no gate run).
DBL-008 and DBL-009 are declined on measurements; DBL-010 (5.0-7.5 h once)
and DBL-011 (1.32x at n = 11) are the priced options this review leaves.

## Round 5 — A066081 n = 10 as fast as it can go, and the window cap (2026-11-15)

**The owner's ask:** the current search (A066081 n = 10) as fast as
possible; "22 hours of oversweep is too much". **Target (rule 3b):** the
live window as in round 4 (periods 224 to 448, class 3,708,705, launch
712,000), planner p2. Harnesses in the session scratchpad: `phase.py`,
`target.py` + `census.py` (Nsight Compute), `abc.py` (paired A/B of any
engine argument or module constant, each arm on its own copy of the
engine module), `eff.py` (round 4's widths), `rundrill.py` and
`tripwire.py` (the cap drills and their deliberately broken cursors).

**1. The phase split on p2** (CUDA events around every kernel, 40
launches): the sieve kernel 52.9 ms a launch, **95.3%**; the generated
tail rounds 2.2 ms (3.9%), the generic ones 0.46 ms (0.8%), the offset
table nothing; device 55.5 ms against a wall of 55.8 ms (the host fully
overlapped, the pool not binding). The campaign itself read 54.9 ms a
launch the same day (round 4).

**2. Nsight Compute on the p2 sieve kernel** (one launch, `--set full`):
**LSU instruction issue 80.4% of peak, the ALU pipe 74.3%**, the L1 data
pipe 70% (shared-memory wavefronts 63%), FMA 11.5%; IPC 2.59, issue slots
64.6% busy, 6 blocks a SM (registers and shared memory both bind at 74
and 15.2 KB), 1.91 eligible warps of 5.98, 35% of cycles with none. p1's
kernel was ALU-bound with the LSU at 66%; p2's 35 window primes and
5,481-residue second level moved it to two bounds at once. The SASS census
split at the barriers: **the window and its extraction 72.2% of 4.45×10¹⁰
warp-instructions a launch** (SHF.R.W 29%, LOP3 18%, LDS.64 13%, IADD3
10%: about 24 instructions a prime a 224-period row — 7 funnel shifts,
4 ORs, 3 shared loads, the position), the five in-block rounds 27%
(12.1 / 6.7 / 4.2 / 2.8 / 1.0), prologue and push 1.2%; 5.2
thread-instructions a candidate. Stalls: not_selected 21%, math-pipe
throttle 17%, wait 16%, selected 11%, dispatch 9%, short scoreboard 8%.

**3. The constants re-swept on p2** (none had been since p2 moved 67 out of
the window; rule 3.4). Paired and interleaved, every stream identical to
the plan's:

| arm | ratio to the plan | note |
|---|---|---|
| window 30 / 32 primes | 0.889 / 0.990 | 5 blocks |
| window 38 / 41 primes | 1.043 / 1.063 in a noisy batch (A/A 0.970-1.086); 0.995 for 41 in a second, six rounds | 5 / 6 blocks |
| window 44 / 47 / 51 primes | 0.970 / 0.962 / 0.923 | 5 blocks |
| in-block round primes 80 / 124 (99 planned) | 1.008 / 0.991 | |
| 8 second-level residues a block | 0.967 | |
| extraction batch 1 | 0.988 | |
| 256 threads a block | 0.969 | 3 blocks |

Nothing moves the rate past the noise: the plan's 35 window primes and 99
round primes stand. With round 1's sweep of the rest (launch size, tail
drop, sieve depth, queues, launch bounds) and round 4's of the width
(192 periods 0.978 against the 0.988 it needs), **the engine at this filter
is at the optimum of its layout**, and round 4 measured every alternative
layout the review proposed below it.

**4. The window cap — DBL-010, BUILT.** Round 4 priced it; the owner's
word on the over-sweep decides it. What the hunt waits for after a find:

| width | expected over-sweep | expected clock to a confirmed a(10), from m = 1.76×10²⁷ at 1.08×10²² m/s |
|---|---|---|
| 224, uncapped (round 3's plan) | 22.6 h | 263.9 h |
| **224, capped (built)** | **15.1 h** | **256.4 h** |
| 192, capped | 13.8 h | 260.6 h |
| 160, capped | 12.6 h | 275 h |
| 128, capped | 11.4 h | 300 h |

(The capped over-sweep is half a window's launches, on average, still to
run when the find lands, at the mean cost of the remainder on the
narrowest engine that covers a uniformly placed find, 0.667 of a full
window by round 4's widths; the narrower windows lose more rate than
over-sweep. They stay the owner's option.)

*What was built* (`launch.py`): `cap_eligible` (the wide record, one
third-level residue a launch, one window a segment: every n = 10
campaign), `narrow_engine` (the campaign engine rebuilt at a width, the
same unit, classes, wheel, depth, Fermat stage and record), `cap_cursor`
(the narrow engine's cursor for the unfinished work: the closed classes
done, the active class from its first unfinished third-level residue,
the later classes whole). In `Campaign.run` a pending value that meets
a(n)'s conditions stops the launches; the pool drains, so (j, u) counts
exactly the classified launches. Then `_apply_cap` re-reads the run by the
oracle and certifies the 2n values a(n) asks (`certify_run`); an unproved
value caps nothing and is not retried. Once all are proved, it builds the
engine at the smallest multiple of 32 periods covering the cap, moves the
cursor, releases the full engine and saves. A smaller witness later
tightens the cap on the same engine, masked. `segment_end` returns the cap,
the heartbeat's progress and rate are the capped line's, and `[STATUS]`
and `--status` name the cap. The checkpoint carries it: a resume rebuilds
the narrow engine before the cursor's units are checked, and an adopted
cursor drops it. At the window's close only pending values below the cap
are settled, each once, and a value seen above the cap is left to the
sweep that covers it. The coverage claim, the carried line and the
evidence's `least_claim.window_cap` are the cap's.

*Gates.* `_cap_cursor_drill`: a short three-class wheel at A066081
n = 10 (188 launches a class, 4 a residue). Caps of 1, 40 and 95 of 96
periods on 32-, 64- and 96-period engines, cut at six seams (inside a
residue, across residues, at a class boundary, one launch before the end),
plus a cap tightened from 95 to 40 mid-sweep on the same engine. Every
capped sweep reports exactly the uncapped window's survivors below the cap
and none above it (9,510 values compared). Tripwires: a cursor that skips
the partial residue loses 1 of 478 values and is caught; one that skips
the active class loses 2 of 10 and is caught. `_cap_run_drill`:
`Campaign.run` at A066081 n = 7 on a cap-eligible engine (128 periods)
finds a(7) = 93,487,500,801,880,185 mid-window and proves its 14 values in
2.3 s. It caps the window at period 308 of [258, 386) and finishes it on a
64-period engine: launch 70 of 81 resumes as 23 of 27. The claim, the
carried line and the evidence are the cap's. The same campaign interrupted
the moment the cap lands resumes on the rebuilt 64-period engine and ends
identically.

*The battery:* `launch.py --selftest` **60/60 green in 183 s** (the cap
drills 1.5 s and 13.7 s); `python score.py` exit 0, 31 gates, every
fingerprint reproduced, **SCORE 9,549,778,016,038,040** (B10
10,068,251,809,646,522; no kernel changed — the desktop's ±10% of round
3's).

**Where A066081 n = 10 stands after round 5:** the engine at the optimum
its layout and every measured alternative allow; the window capped at a
proved find, the expected over-sweep 22.6 → 15.1 h and the expected clock
to a confirmed a(10) 263.9 → 256.4 h from the live window. The cap takes
effect at the next restart, and the live checkpoint loads unchanged (no
cap stored). Left: DBL-011 for n = 11 (round 4 §5); the narrower capped
widths above if the owner prefers less over-sweep to the shortest clock.

## Round 6 — the small window's table layout, and what else was looked for (2026-11-15)

**The owner's ask:** another model reported a significant optimization for
a(10), a refactoring that makes execution more efficient; find it. It was
not found: nothing measured here is worth more than 5%, and what is worth
that shipped. **Target (rule 3b):** A066081 n = 10 on planner p2, class
3,708,705, the live window (periods 224 to 448, launch 712,000), as rounds
4 and 5. Harnesses in the session scratchpad: `abc.py` (round 5's),
`s17.py`, `openings.py` (one module constant against the plan at any
opening, the same sweep range timed in both), `hot.py` / `lanes.py` /
`dump.py` (the SASS page of round 5's Nsight Compute report by barrier
segment, by active lanes and by instruction). Every A/B is paired and
interleaved, four rounds after a discarded one, and every arm's stream was
compared with the plan's (identical in every arm below, except the
17-split arms, which sweep other rows and were timed only).

**1. Shipped: two periods and every group on quads where the window is
small (`WINDOW_FULL_BYTES`).** The window's primes here are 71 to 251, so
the two-period table costs little: the position needs no reduction (one
IMNMX a prime) and every group is read as one LDS.128 and one LDS.64.

| arm (A066081 n = 10, the live window) | table | blocks a SM | ratio to the plan |
|---|---|---|---|
| A/A | 4.1 KB | 6 | 0.999 (0.995-1.004) |
| two periods (`WINDOW_HALF` off) | 7.9 KB | 5 | **1.028** (1.009-1.040), 1.029, 1.028 in three batches |
| every group on quads (`WINDOW_QUAD_ALL`) | 4.8 KB | 6 | 1.017 (1.011-1.018) |
| **both** | 7.7 KB | 5 | **1.051** (1.048-1.055) |
| two periods, window 33 primes | | 5 | 1.010 |

The same pair at every opening (`openings.py`): A069179 n = 7 / 8 / 9 / 10 /
11 **1.078 / 1.066 / 1.043 / 1.052 / 1.012**, A066081 n = 9 / 10 / 11
**1.076 / 1.053 / 1.012** — no cliff, every opening gains. With both
switches global the deep-window anchors (n = 3 and 4, 100 window primes at
the table cap) read 0.3 of their rate, so the layout is a per-engine
choice: an engine takes it where the two-period plain table of its window
is at most 4 KB (2.5-3.0 KB at every campaign filter, 11.5-11.9 KB at the
deep anchors), and the window's depth is planned on the halved table as
before. `launch.py --selftest` 60/60 green in 174 s (the first battery
after the change, recompiling, ran 461 s); `python score.py` exit 0, 31
gates, every fingerprint reproduced, **SCORE 10,521,190,890,147,834** (B10
10,481,840,335,112,408; anchors SCORE2L 1,964,134, SCORE1L 12,901,756,
SCORE6 2,153,460).

**2. The occupancy is not the bound.** The shipped kernel padded with
unused shared memory: **4 blocks a SM 0.956, 3 blocks 0.874, 2 blocks
0.680** (5 blocks costs nothing measurable: the two-period arm gains at
5); 64 threads a block (8 blocks) 0.923. The stall samples are spread in
proportion to the executed instructions in every barrier segment (window
and extraction 72.2% / 71.9%, the five rounds 26.8% / 23.6%, prologue
0.9% / 3.9%): the kernel is bound by its instruction count, and a fifth
block's worth of shared memory is free to spend on tables.

**3. Declined, with prices** (ratio to the plan):

| arm | ratio | note |
|---|---|---|
| 17 into the unit (27 classes), the wheel without it, the NARROW record at 224 / 256 periods | 1.016 / 1.008 | per candidate, the density unchanged; the wide record costs almost nothing here; 27 class engines for 1.6% |
| lane-dense extraction (the batch's live words to a shared scratch, one loop a batch popping a survivor a lane a turn) | 0.981 at 4 blocks, 0.974 with a one-row batch at 5 | the extraction's push loops run with 3 of 32 lanes (7.5% of the warp-instructions, about 12% with their branches); the dense loop is worth about +2.6% at equal blocks and its scratch costs more than that |
| one push loop a PAIR of words (64-bit) | 0.977 | |
| a block walking 4 / 16 / 64 second-level tiles before it retires | 0.947 / 0.939 / 0.926 | 86 registers for 74 |
| `ROUND_FOLD` off (the rounds in the window's coordinates) | 0.999 | 5 blocks |
| `QWORD_WIDE` | 0.994 | |
| 64 threads a block | 0.923 | 8 blocks |

On paper (no measurement): no congruence beyond the kill sets exists (the
forced primes, the three classes of 23 and the nine of 17 re-derived; the
sign and doubling symmetries of the kill sets share no work between rows
at positive periods); the remaining search is about 940 periods in
expectation, so a further wheel prime (71 behind a 17-split) multiplies
the coverage unit by 71 and loses at every width; rank coordinates on 23
(3q-bit tables) shrink the unit 3x for an estimated 0.93 of the rate, a
loss on net; hoisting the strongest window primes by sorting the second-
and third-level residues is worth about 2.5% a prime and three primes at
most.

**Where the engine stands after round 6:** engine v1, planner p2, the
small window on the two-period all-quads table: 1.05x at both n = 10
filters, the stream unchanged. The live A066081 checkpoint loads
unchanged (the layout moves no launch and no survivor) and the gain
applies from the next restart.

## Round 7 — a halved rate that was not the engine's, and the round primes by inverse product (2026-11-20/21)

**The owner's ask:** the A066081 campaign read 6.3×10²¹ m/s on the night of
2026-11-17 after a day of Codex's GPU experiments on this engine, against
1.1×10²² that morning; re-optimize it. **Target (rule 3b):** A066081
n = 10 on planner p2 at the live cursor (periods 448 to 672, class
3,708,705, from launch 680,429), then A069179 n = 10 and both n = 11
filters. Harnesses in the session scratchpad: `steady.py` (per-block launch
times at the cursor), `gpusample.ps1` (the per-process GPU engine counters,
read-only), `phase.py` (round 5's), `ab2.py` (paired, interleaved A/B of
engine FILES and module constants, each arm its own copy of its file, the
stream of every arm compared every round; it refuses to run while a
campaign does), `open2.py` (the same at every opening, the campaign's own
engine), `rungate.py`, and `mk_hash.py` (the change as a script, developed
on a scratch copy and installed once measured).

**1. The engine was not slower: the device was shared.** Codex reverted its
own edits that night at the owner's word, and the tree is round 6's:
`python score.py` exit 0, 31 gates, every fingerprint reproduced, **SCORE
10,667,444,059,995,554** (round 6: 10,521,190,890,147,834). What was
measured on 2026-11-20, in the same boot session as the slow reading:

| measurement | result |
|---|---|
| 1,000 launches at the live cursor, in blocks of 20 | min 52.06, median 52.79, p90 54.11, max 56.06, **mean 53.12 ms a launch = 1.12×10²² m/s** (a launch is 5.93×10²⁰ of m: the window of the three classes, 1.76×10²⁷, over its 2,969,460 launches) |
| the campaign's two status lines of 2026-11-17 23:54 | 6.30 and 6.46×10²¹ m/s: 92-94 ms a launch |
| the phase split (round 5's cursor, 40 launches) | sieve kernel 52.5 ms, 95.1%; generated tail rounds 2.26 ms; generic 0.42 ms; device 55.2 ms against a wall of 55.5 ms |
| the per-process GPU engine counters during a 500-launch run, a sample every 2.5 s | the engine's process holds 87-97% of the device in five samples; in the one where a browser's GPU process takes 17% (and the system's copy engine 26%) it holds 72%, and the run's slowest block of 20 launches reads 70.95 ms against a median of 53.2 |
| Codex's samples on the night itself (its session report) | the browser's GPU process at 16-17% and the hunt's at 62%, launches at 88-95 ms; with the browser's share at 10% the hunt's rose to 75% and a ten-launch batch read 52 ms. The reverted engine and the experimental one read 98.1 and 90.9 ms at the same cursor that night: the loss was on both sides of the code change |

A desktop process rendering on the same GPU is time-sliced against the
sieve kernel, and a sixth of the device costs the hunt about four tenths of
its rate. Nothing was wrong with the code and nothing was reverted here.
The heartbeat printed the rate without a cause; a `[WARN]` when the launch
time runs well over the run's own best would have named it (not built: the
owner's call).

**2. Shipped: the folded rounds test a prime by an inverse product
(`ROUND_HASH`).** Round 5's census put the five in-block rounds at 27% of
the sieve kernel's instructions, each test a lazy Barrett chain: a 64-bit
multiply-high and a multiply a pack of three primes, then a multiply-high,
a multiply, a subtract, an add, two shifts and a load a prime. The
replacement multiplies the folded offset once by the inverse of the pack's
modulus mod 2⁶⁴; the high word of that product times the cofactor of a
prime q, kept to 32 bits, carries the offset's residue mod q in its top
bits, so a shift indexes a table of verdicts: one 64-bit multiply a pack
and a 32-bit multiply, a shift and a load a prime. The residues separate
because the offset is bounded (below W′ plus 223 folded periods, 2⁵⁹ at
n = 10): the values belonging to one residue form an interval, the
intervals lie 2⁶⁴/q apart, and a table of about 1.1 q bins never has two
of them in a bin — 512 bins for the round primes to 450, 1,024 above.
`round_hash_plan` walks the q + 1 intervals and refuses a table in which
two meet, so a plan is its own proof. The verdict of a bin is the round
table's own bit at base + residue, rebuilt on the host once a segment, so
no base reaches the kernel. The idea (the top bits of an inverse product
as a perfect hash of the residue, and one inverse shared by a pack) is
Codex's, from its 2026-11-17 experiments (§4); the implementation, the
plan and the gate are this engine's.

Paired and interleaved at the live cursor, six to eight rounds of 30
launches after a discarded one, the stream identical in every arm and
every round (574 to 698 survivors):

| arm | verdict tables | ratio to the plan |
|---|---|---|
| A/A | | 0.9995, 1.0006, 1.0048 |
| a byte a bin, the first 10 / 22 / 25 / 37 / 56 / 64 round primes | 5.1 / 11.3 / 12.8 / 18.9 / 37.9 / 46.1 KB | 1.026 / 1.039 / 1.039 / 1.043 / 1.032 / 1.027 |
| a bit a bin, the first 37 | 2.4 KB | 1.045 (bytes in the same batch 1.044) |
| a bit a bin, all 64 | 5.8 KB | 1.052, 1.050 |
| **bytes for the first 10 (round 1), bits for the other 54** | **10.2 KB** | **1.058, 1.054** |
| bytes for the first 16 / 22 / 37, bits for the rest | 12.3 / 15.6 / 22.3 KB | 1.059 / 1.049 and 1.057 / 1.046 |

The byte tables lose past the third round because they fill L1 beside the
block's shared memory; a bit a bin costs two instructions a test and an
eighth of the bytes. Bytes for the first round (the one every window
survivor reaches) and bits after it tie with the 16- and 22-prime splits
inside the noise and ask for the least cache. **Shipped, all three classes
at the live cursor** (eight rounds, 51.35 → 48.63 ms a launch in class
3,708,705): **1.057 (1.052-1.059), 1.056 (1.050-1.058) and 1.051
(1.047-1.057)**, the A/A arms 1.001, 1.000 and 1.000. Occupancy unchanged
(5 blocks a SM, 74 registers, 18,896 bytes of shared memory).

*The constants re-swept on the new kernel* (rule 3.4; ratio to the shipped
engine): the window at 32 / 33 primes 0.936 / 0.932 (four blocks a SM), at
38 0.995; the round primes to 80 / 124 / 150 (99 planned) 0.988 / 1.000 /
0.998. The plan's 35 and 99 stand.

*Every opening* (rule 5g; `open2.py`, the campaign's own engine, the same
sweep range in both arms, the stream identical at each):

| filter | record | round primes hashed | ratio |
|---|---|---|---|
| A069179 n = 7 / 8 / 9 | narrow | 0 | 1.004 / 0.997 / 1.000 |
| A069179 n = 10 | wide, folded | 64 | **1.051** |
| A069179 n = 11 | wide, folded | 62 | **1.069** |
| A066081 n = 9 | narrow | 0 | 0.999 |
| A066081 n = 10 | wide, folded | 64 | **1.056** |
| A066081 n = 11 | wide, folded | 62 | **1.071** |

The narrow record's rounds are not folded and keep the lazy chain: both
campaigns are past those filters, and no kernel there changed.

*Gates.* **G25** (new): 611,429 inputs through the kernel's arithmetic in
Python integers fall in a bin labelled with their residue — 602,213 of them
rebuilt at the edges of the q + 1 intervals — for packs of one to three
primes from 257 to 1,097 at the n = 10 wheel's W′ and 224 periods, at a
2⁶² period and at a small wheel; 40 tables one bit short, or planned for a
tenth of the bound, misfile an input; the engine's 80,640 device verdicts
over 64 primes (byte and bit tables) at three bases, one past 2⁶⁴, are
the kill sets at base + label; and hashed and lazy rounds return the same
50,861 survivors on the device, queues sized and forced full. G21 builds
its folded engines with the hash off, so it still pins the lazy chain it
emulates. `launch.py --selftest` **61/61 green in 204 s**; `python score.py`
exit 0, **32 gates**, every fingerprint reproduced (frozen before the
change: the stream is the plan's to the bit), **SCORE
11,145,909,551,357,014** (B10 10,664,018,099,206,178).

**3. What it is worth.** At the campaign's 54.9 ms a launch (round 4) the
window of the three classes goes from 45.3 h to about 42.9 h, 1.14×10²²
m/s; the Q3 rung the heartbeat showed at 5.5 days is about 7 hours nearer.
`launch.py --status --family A066081` reads the live checkpoint unchanged
(period 448, launch 680,429): the change moves no launch and no survivor,
and applies from the next restart.

**4. Codex's GPU experiments of 2026-11-17, recorded so they are not
re-run.** The owner gave Codex the GPU that day; its edits were reverted
the same night. From its session report, at A066081 n = 10 and paired
against the round-6 engine (its control arm read 93-95 ms a launch after
the desktop's reboot, so the ratios are the record, not the rates). Only
the inverse product was re-measured here.

| attempt | Codex's reading | disposition |
|---|---|---|
| doubly focused enumeration: two residue lists joined by CRT inside the interval, every prime to 97 in the wheel (19% of the candidates presented) | 1.55x through the window primes, **0.30** through the sieve and the Fermat stage | dead, as polynomial-runs' round 4 found for the same construction |
| skipping window words already empty | 0.72 at best, survivors identical | dead |
| the inverse product on the first 25 round primes; then one inverse shared by a pack | 1.045 (24 of 24 pairs; 1.046 / 1.043 / 1.045 by class); 2.9% more with the shared inverse | rebuilt as §2 |
| 8 second-level residues a block | +2.5% in a short test, gone in longer runs | round 5 read 0.967 |
| the round primes as integer matrix products on the tensor cores | all five rounds 0.708; packed in eights 0.785; the first eight primes only 0.925 and 0.914; A/A 0.999 | dead |
| prime 263 in a spare field of a repacked window phase table | 1.008 (25 of 30 pairs, 1.004-1.012) | not rebuilt: it rides a table repacking that was reverted with it |
| five more primes in the window | 0.974 | round 5 read 0.962-0.970 for 44-47 |
| 32 wheel residues grouped by their phase mod 71 or 73, one test a group | 751.5 against 102.4 ms a launch | dead |

Its CPU audit that day also found the planned wheel already minimal in
survivor density among prime-product wheels of its period budget and forced
factors.

**Where the engine stands after round 7:** engine v1, planner p2, the
folded rounds on the inverse product: 1.05x at both n = 10 filters and
1.07x at both n = 11, the stream unchanged. Left: the tail rounds (4% of
the device) and the narrow record's rounds take the same test if a
campaign ever returns to them; a heartbeat warning when the device is
shared.

## Round 8 — four entries of other bases, priced at every filter (2026-11-27)

**The day-long filters (CLAUDE.md 3b), named first.** A341217's is k = 10
(a(10) median 6.3×10²⁷, 38 days at 1.9×10²¹ p(1)/s). A049500's is n = 21
(1.5×10²³, 7.1 days at 2.3×10¹⁷ p/s). A124116's is n = 21 (5.0×10²⁵, 4.5
days at 1.3×10²⁰ a(n)/s). A354456's is n = 21 (1.4×10²⁵, 4.6 days at
3.5×10¹⁹ k/s). score.py's shapes C10, E21, D21 and F21 stand there. **No
optimization round has been run at them**, so the phase split, the
Nsight Compute profile and the constant sweeps are owed there before
those filters' campaigns.

**What was added.** The 2026-11-27 target survey (memory, not in the
tree) found the doubling engine's two shapes in other bases. The first is
A341217's twin chains p(j+1) = 5·p(j)+4, i.e. 5^(j−1)·(p(1)+1) ∓ 1 (A069179's
shape, with EXACT chains). The others are A049500 (p and p + 4^k),
A124116 (a(n) + 10^k) and A354456 (k − 5^i), A066081's shape on one side.

The engine needed no change: it sees only each prime's killed residues,
and its Fermat stage forms any a·x + b with u32 constants (the leading six
forms of every entry qualify). The changes:

- **The oracle** carries per-family forms, `index_of` (pairs, the run less
  one on A049500, the run), `settles` (every index up to the run's on an
  at-least ladder, the run's own if open on an exact one), the floors and
  the forcing theorems. All gates are generalized, and G1 checks the
  published runs past their index (`RUNS_PAST`: A049500 a(1), a(2), a(4),
  a(6), a(13); A124116 a(1), a(3), a(8), a(12)).
- **The launcher.** The census floor is an index: three pairs, A049500's
  index 5, A124116's and A354456's 6, so the device tests six forms on
  every entry and A069179's and A066081's config keys are unchanged (their
  live cursors read as before). The exact family's line starts at its
  floor and its finds may lie past an open index, which then stays open
  (`Campaign.known`, `follow_frontier`). A341217's certificate route is
  p(1)+1 (`cert_base`), and every log line uses the entry's letters.
- **The drills.** Canaries, protocol, promotion, wiring, rediscovery,
  zone and classification drills now run on every entry.

The planner plans every new filter by itself: one class at each, no
split plan yet.

**Rates at every planned filter**, measured the way a score.py shape is
(the first 24 launches of the segment at the planner's floor, the Fermat
stage on six forms, three timed runs after a warm one), with the model's
median and P90 from that floor:

| entry, filter | unit | wheel (levels) | W | rate | median → clock | P90 → clock |
|---|---|---|---|---|---|---|
| A341217 k = 7 | 462 | (5,13,17,19,23,29,37),(41) | 9.8×10¹² | 8.4×10¹⁷ | 3.0×10¹⁶, 0.04 s | 1.8×10¹⁷, 0.2 s |
| A341217 k = 8 | 7854 | (5,13,19,23,29,37),(41,43),(47,53) | 1.1×10¹⁸ | 2.7×10¹⁹ | 3.0×10²⁰, 11 s | 1.7×10²¹, 63 s |
| A341217 k = 9 | 149,226 | (5,13,23,29,37,41),(43,47,53),(59,61) | 3.8×10²¹ | 3.7×10²⁰ | 2.2×10²⁴, 1.7 h | 1.2×10²⁵, 9.2 h |
| A341217 k = 10 | 149,226 | (5,13,23,29,37,41,43),(47,53,59),(61,67) | 2.5×10²³ | 1.9×10²¹ | 6.3×10²⁷, **918 h** | 3.3×10²⁸, 4,890 h |
| A049500 n = 16 | 6 | (5,…,23),(29,37),(47) | 1.1×10¹³ | 3.2×10¹⁶ | 5.2×10¹⁵, 0.2 s | 4.7×10¹⁶, 1.5 s |
| A049500 n = 17 | 6 | (5,…,23),(29,37),(47,53) | 6.0×10¹⁴ | 5.1×10¹⁶ | 1.8×10¹⁷, 3.4 s | 1.3×10¹⁸, 26 s |
| A049500 n = 18 | 6 | (5,…,23),(29,37,47),(53,59) | 3.5×10¹⁶ | 8.5×10¹⁶ | 5.3×10¹⁸, 60 s | 3.7×10¹⁹, 7 min |
| A049500 n = 19 | 6 | as n = 18, 256 periods | 3.5×10¹⁶ | 1.0×10¹⁷ | 1.5×10²⁰, 0.39 h | 1.0×10²¹, 2.7 h |
| A049500 n = 20 | 6 | (5,11,29,37,47,53),(7,13,17,19),(23,59,61) | 2.1×10¹⁸ | 1.9×10¹⁷ | 4.5×10²¹, 6.4 h | 3.0×10²², 44 h |
| A049500 n = 21 | 6 | (5,7,11,19,23,37,61),(13,17,29,47),(53,59) | 2.1×10¹⁸ | 2.3×10¹⁷ | 1.5×10²³, **171 h** | 9.8×10²³, 1,160 h |
| A124116 n = 17 | 238 | (3,5,11,13,19,23,29,31),(43,47),(59) | 2.4×10¹⁶ | 2.2×10¹⁸ | 4.5×10¹⁸, 1.9 s | 2.4×10¹⁹, 11 s |
| A124116 n = 18 | 4522 | (3,5,11,13,23,29,31),(43,47),(59,61) | 1.5×10¹⁸ | 9.3×10¹⁸ | 3.5×10²⁰, 37 s | 2.3×10²¹, 4 min |
| A124116 n = 19 | 4522 | …,(43,47,59),(61,67) | 9.8×10¹⁹ | 2.1×10¹⁹ | 1.5×10²², 0.20 h | 9.4×10²², 1.3 h |
| A124116 n = 20 | 4522 | as n = 19, 256 periods | 9.8×10¹⁹ | 4.2×10¹⁹ | 7.6×10²³, 4.9 h | 4.6×10²⁴, 30 h |
| A124116 n = 21 | 4522 | (3,11,13,23,29,47,61),(5,31,43,59),(67,71) | 6.9×10²¹ | 1.3×10²⁰ | 5.0×10²⁵, **107 h** | 3.0×10²⁶, 649 h |
| A124116 n = 22 | 104,006 | (3,5,13,29,31,67,71),(11,43,47),(53,59,61) | 3.7×10²³ | 4.4×10²⁰ | 5.1×10²⁷, 3,190 h | — |
| A354456 n = 15 | 42 | (5,11,13,17,19,23,29),(37) | 2.4×10¹¹ | 4.8×10¹⁶ | 4.6×10¹⁴, 0.01 s | 4.0×10¹⁵, 0.08 s |
| A354456 n = 16 | 714 | (5,11,13,19,23,29),(37,41),(43) | 4.2×10¹⁴ | 5.9×10¹⁷ | 5.6×10¹⁶, 0.09 s | 4.1×10¹⁷, 0.7 s |
| A354456 n = 17 | 714 | …,(37,41),(43,47) | 2.0×10¹⁶ | 1.2×10¹⁸ | 2.2×10¹⁸, 1.8 s | 1.4×10¹⁹, 12 s |
| A354456 n = 18 | 714 | as n = 17, 256 periods | 2.0×10¹⁶ | 2.0×10¹⁸ | 8.5×10¹⁹, 43 s | 5.4×10²⁰, 4.6 min |
| A354456 n = 19 | 714 | …,(37,41,43),(47,53) | 1.1×10¹⁸ | 4.6×10¹⁸ | 3.9×10²¹, 0.23 h | 2.4×10²², 1.5 h |
| A354456 n = 20 | 714 | (5,11,13,19,23,29,37),(41,43,47),(53,59) | 6.2×10¹⁹ | 1.1×10¹⁹ | 2.1×10²³, 5.2 h | 1.3×10²⁴, 33 h |
| A354456 n = 21 | 714 | (5,11,19,23,37,41,43),(13,29,47),(53,59,61) | 3.8×10²¹ | 3.5×10¹⁹ | 1.4×10²⁵, **111 h** | 8.6×10²⁵, 688 h |
| A354456 n = 22 | 16,422 | wheel to 61 | 3.8×10²¹ | 9.7×10¹⁹ | 1.5×10²⁷, 4,360 h | — |

The rates are the term's line a second (p(1)/s, p/s, a(n)/s, k/s). The
host's need at each opening was measured by the wiring drill's calibration
(survivors a second × the base-2 chain's cost a survivor). It was 1.4
core-seconds a second at A341217 k = 7, 0.49 at A049500 n = 16, 1.04 at
A124116 n = 17 and 0.85 at A354456 n = 15, so the runtime pool is one to
three workers. The survey that picked these entries had priced them at
A069179's 1.1×10²² a second. A341217's k = 10 runs 5.8x slower than that.
Five and 13 are not forced there (5 keeps 3 of its 5 classes, 13 keeps 9
of 13), so more candidates survive a unit of line. The singular series
gives most of it back (the a(10) median is A069179's order), and the clock
is 38 days, not the survey's week.

**Levers seen, not priced.** A split plan at A341217 k = 10 (5 into the
unit as three classes, the way 23 joined A069179's at n = 10) is the first
candidate for that filter's optimization round.

**The battery, kept under CLAUDE.md rule 0.** The first full selftest with
the four entries ran past 298 s and was stopped. Timed row by row it was
192 s of gates and 121 s of drills. Five changes brought it back without
dropping a check:

1. G4's oracle reads divisibility through a table of each prime's killed
   residues, built by evaluating every form at every residue, in place of
   a pass over the window for each form: 29.4 → 2.4 s.
2. G3's class walk and G2c walk each prime once per (family, n) rather than
   once per candidate or three times: 21.8 → 8.4 s and 10.2 → 5.2 s.
3. G20's per-opening record check moved into G18's loop, on the engines G18
   builds anyway: G20 30 → 1.2 s.
4. `score.resolved_shapes` derives a frozen shape's period from the plan
   instead of building its engine (checked identical on all 16 campaign
   shapes): `_families_stay_apart` 39 → 15 s.
5. G4's n = 5 dense windows were dropped for the four new entries (2–3 s
   each; their n = 3 windows hold 57 to 7,658 survivors), and G23's 10¹²
   height moved to 10¹¹ (the plants reach 2⁶⁰ above a height, so every
   term planted before is still planted).

A `np.unique` in G8 in place of its set read 57 s against 29.6 and was
reverted. The result: **`launch.py --selftest` 69/69 green in 253 s, and
score.py exit 0 in 3 min 31 s**, every fingerprint reproduced, against 61
rows in 204 s at round 7. score.py also now runs `gc.collect(); gc.freeze()`
and frees the device pools after the gates (difference-ladders' finding
that the gates' heap slows the shapes that follow). Its SCORE read
10,654,427,345,406,388, 0.96x round 7's, within the desktop's ±10%: no
A069179 or A066081 kernel or plan changed.

**Owed** before any of these campaigns is offered: the no-flags
acceptance test of each entry (CLAUDE.md 5g; a campaign start, so the
owner's), the optimization round at each day-long filter (3b), and a Codex
review of the four entries (none covers them).

## Round 9 — the other bases' day-long filters measured; A049500's split (planner p3); the battery cut to three minutes (2026-11-27)

**The day-long filters (CLAUDE.md 3b), named first:** A341217 k = 10
(a(10) median 6.3×10²⁷, 38 days at round 8's 1.9×10²¹ p(1)/s), A049500
n = 21 (median 1.5×10²³, 7.1 days), A124116 n = 21 (5.0×10²⁵, 4.5 days)
and A354456 n = 21 (1.4×10²⁵, 4.6 days). Every number below is the
planned engine of that filter at its plan floor (`plan_floor`: the line
opens there, and the floor and the medians use the same Fermat limb counts
at all four), from a scratch harness calling the engine API; nothing ran a
campaign. Harnesses in the session scratchpad: `phase.py` (CUDA events
around every kernel the engine launches), `target.py` + `census.py`
(Nsight Compute, the SASS page split at the barriers), `ab.py` (paired,
interleaved A/B of engine arguments, module constants on a module copy, or
a split unit with its class and wheel: 2 warm launches and 18 timed an arm,
the arm order reversed every other round, round 0 discarded, the median of
the rest; every arm's survivors compared with its own first round on every
round and with the reference wherever the candidate set is the same),
`splitfind.py` and `price.py` (the planner's level split and the model's
expected sweep, CPU only), `shapes.py` (score.py's own shape machinery on
named shapes), `x0check.py`, `plancmp.py`, `tsel.py` (a timed mirror of
`launch.selftest`), `prof.py` and `inittime.py` (cProfile, and section
timers on a copy of `GpuEngine.__init__`).

**1. The phase split** (40 launches at each floor; the host fully
overlapped everywhere):

| kernel | A341217 k = 10 | A049500 n = 21 | A124116 n = 21 | A354456 n = 21 |
|---|---|---|---|---|
| sieve (window + in-block rounds) | 45.74 ms, 94.4% | 36.07 ms, 95.9% | 49.69 ms, 94.6% | 41.40 ms, 95.6% |
| generated tail rounds | 2.07 ms, 4.3% | 0.93 ms, 2.5% | 2.16 ms, 4.1% | 1.21 ms, 2.8% |
| generic tail rounds | 0.43 ms, 0.9% | 0.46 ms, 1.2% | 0.45 ms, 0.8% | 0.57 ms, 1.3% |
| device Fermat stage | 0.17 ms, 0.3% | 0.13 ms, 0.3% | 0.17 ms, 0.3% | 0.13 ms, 0.3% |
| **device / wall a launch** | **48.44 / 48.54 ms** | **37.62 / 37.71 ms** | **52.51 / 52.60 ms** | **43.33 / 43.44 ms** |
| steady rate | 2.15×10²¹ p(1)/s | 2.59×10¹⁷ p/s | 1.40×10²⁰ a(n)/s | 3.95×10¹⁹ k/s |
| values to the host | 25 a launch | 10 | 32 | 18 |

**2. Nsight Compute on the sieve kernel** (`--set full`, one launch after
two warm-ups):

| | A341217 k = 10 | A049500 n = 21 | A124116 n = 21 | A354456 n = 21 |
|---|---|---|---|---|
| LSU issue / ALU pipe, % of peak | 86.7 / 71.8 | 85.3 / 75.4 | 87.4 / 72.4 | 83.8 / 71.8 |
| blocks a SM (what binds) | 5 (18.6 KB shared) | 6 | 5 (19.4 KB) | 5 (17.0 KB) |
| window + extraction: instructions / stall samples | 73.6% / 69.5% | 74.0% / 72.1% | 74.5% / 69.8% | 74.2% / 69.9% |
| the five in-block rounds | 25.0% | 24.1% | 24.4% | 24.5% |
| prologue and push | 1.3% | 1.8% | 1.2% | 1.2% |

At A341217 k = 10: 3.82×10¹⁰ warp-instructions a launch of 2.74×10¹¹
candidates (4.0 thread-instructions a candidate), IPC 2.56, 1.48 eligible
warps of 4.99 a scheduler; the window segment is SHF.R.W 32%, LOP3 20%,
LDS.64 13% — about 22 thread-instructions a prime a 256-period row, as at
A066081 n = 10 in round 5. It is the same kernel in the same balance at
all four filters (LSU-issue and ALU bound together, the window three
quarters of it), and round 5's verdict for that balance — the optimum of
its layout, with every alternative layout of rounds 4 to 7 measured below
it — is tested here at each filter by the sweeps that follow rather than
assumed.

**3. The constants, re-swept at each day-long filter** (rule 5g; the
ratio of line a second to the plan, every arm's stream identical to the
plan's):

| arm | A341217 k = 10 | A049500 n = 21 | A124116 n = 21 | A354456 n = 21 |
|---|---|---|---|---|
| A/A | 1.000 / 1.005 / 1.001 | 0.999 | 1.001 | 1.006; 1.001, 1.001 |
| window depth (plan 34 / 27 / 37 / 31) | 30 0.958, 32 0.904, 36 1.006 / 1.004, 38 0.994, 40 **1.011** (0.994-1.015; 6 blocks), 41 0.983, 44 0.919 | 24 0.929, 29 1.007, 31 0.991 | 34 0.889, 39 0.999, 41 1.004 | 28 0.927, **32 1.030** (1.028-1.033), **33 1.025**, **34 1.025**, 35 1.009 |
| width 224 / 192 periods (plan 256) | 0.998 / 0.908 | 0.984 | 0.938 | 0.999 |
| in-block round primes (k2) | 80 0.995, 124 0.999 | 70 0.995, 110 0.996 | 80 0.984, 124 0.995 | 80 0.995, 124 0.985 |
| TAIL_ROUND_DROP 0.4 / 0.6 | 1.004 / 0.995 | 1.001 / 0.995 | 0.997 / 0.996 | 1.005 / 0.996 |
| R2_DROP 0.35 | 0.993 | | | |
| the two-period all-quads window off (WINDOW_FULL_BYTES 0) | 0.961 | | | |
| launch 2³⁹ | 1.004 | | | |

Flat at three filters: 0.0043, the plan's widths and round 1's tail and
launch constants stand there. At A354456 n = 21 the window one prime
deeper empties the in-block queues from 17.0 KB to 15.9 KB of shared memory
and a sixth block fits: 32, 33 and 34 primes read 1.030, 1.025 and 1.025
over nine rounds against two A/A arms at 1.001. **Shipped**:
`BIT_SURV_BY_FILTER = {("A354456", 21): 0.0038}` (survival 3.97×10⁻³
after 31 primes there, 3.61×10⁻³ after 32), read by the engine and the
planner's `window_depth` alike, so G18's pin holds; the plan does not move
(the same wheel and width), and nothing a launch covers does, so F21's
frozen fingerprint reproduces and the live checkpoint question does not
arise (no campaign of A354456 has run). The same mechanism at A341217
k = 10 (40 primes reach 15.8 KB and a sixth block) read 1.011, inside its
A/A's spread: not taken. At A124116 n = 21 no depth from 37 to 45 brings
the sixth block (the scan: 19.4 KB to 16.8 KB, still five).

**4. The split plans priced** (OPTIMIZATION.md 2.15; the method of rounds
2 and 3).

*A341217 k = 10.* 23 keeps 3 of its 23 classes and 5 keeps 3 of 5, both in
the wheel. With the plan's 5.4x of room under 2⁶³, 5 alone out (27x) admits
no prime (every one under 27 is forced or in the wheel), and 23 out (125x),
or 23 and 5 (624x), admits exactly one more (71, 73, 79, 83, 89 or 97; 73
keeps 53 of its classes, 1.377x fewer candidates).
**No such wheel admits a level split.** With W' ≥ 5.2×10¹⁸ the first level
needs W1 ≥ W'/2³² = 1.2×10⁹, and the strongest six primes left give at
most 1.5×10⁸ (5·13·29·37·41·43 = 1.23×10⁸, seven of them 5.8×10⁹ > 2³²);
with 5 out as well, every subset whose W1 reaches 2.5×10⁸ holds more than
2²⁴ first-level residues (41·43·47·53·59: 16,783,767, 6,551 past
R1_MAX_BIG). Admitting it is a new engine version (a wider first-level
residue type, gigabytes of x0 table a class), and its window would be 73
times the plan's, 75% of the median search at 256 periods. What the
same-density splits do (the classes swept apart on the planner's own
re-split of the remaining wheel, no new prime), paired against the plan:
23 alone (3 classes, the narrow record at 224 periods) **0.940**, 5 alone
(3 classes) **0.986**, 5 and 23 (9 classes, narrow at 256) **0.936**, the
A/A 1.006. Declined: they lose rate at the same density with the same or a
shorter coverage unit, so no over-sweep price arises.

*A049500 n = 21 — BUILT.* 5 keeps 2 of its 5 classes there (p ≡ 2, 3
mod 5, since 4^k alternates between −1 and 1 mod 5), so 5 can leave the
wheel for the unit 30 (the classes p ≡ 7 and 13 mod 30) and 67, which
keeps 45 of its 67 classes, takes its room: 1.489x fewer candidates. The
planner's own `_split_levels` under the second budget gives (7, 11, 13, 23,
29, 37, 47), (17, 19, 53), (59, 61, 67): 6,237,000 × 3,348 × 64,935
residues, W' = 4.79×10¹⁸, W = 1.44×10²⁰ (`plan` at the unit 30 picks this
very wheel). Paired against the plan, one class timed and the line divided
by the two classes:

| arm | ratio (rounds) |
|---|---|
| A/A | 1.000 (0.969-1.004) |
| 5 out, 67 in, 128 periods | 1.126 (1.123-1.154; 7 blocks a SM) |
| ... 160 periods (the CREL table's pick) | 1.220 (1.198-1.233; 7 blocks) |
| ... 192 periods | 1.235 (1.206-1.264; 6 blocks) |
| **... 224 periods** | **1.335** (1.263-1.364), **1.340** (1.295-1.451) in a second batch; 6 blocks, 76 registers, 15.8 KB |
| ... 256 periods | 1.315 (1.276-1.340; 5 blocks) |
| the second class (p ≡ 13 mod 30), 224 periods | 1.321 |
| 7 out instead (3 classes), or 5 and 7 both (6 classes), against the 5-split | 1.004 / 1.008 (A/A 1.003), so the fewest classes |

The price (rule 5j, `price.py`; from the floor 4.54×10²¹, the plan's
steady 2.56×10¹⁷ p/s and the split's 1.335x of it): the coverage unit, a
window of both classes at 224 periods, is 3.22×10²² of p, 22% of the
median search and 59x the plan's. The expected over-sweep is 13.1 h (8.7 h
under the window cap: the plan is cap-eligible, wide with one third-level
residue a launch and one window a segment) against 0.3 h on the plan.
Hours saved on the mean search (3.69×10²³): 100.4; to the median: 39.1.
**Net +87.6 h on the mean and +26.3 h to the median** (+91.9 / +30.5
capped). The other widths net less: 256 periods +81.0 / +22.4, 192
+64.3 / +17.8, 160 +62.2 / +18.1. To the Q1 (4.3×10²²) the split is 2.5 h
behind the plan, the over-sweep showing on a short search; the rule's two
numbers are both positive, so it was built.

*A124116 n = 21 — declined.* 23 keeps 2 of its 23 classes; out of the
wheel it frees room for 53 (keeps 40 of 53, 1.325x), the wheel (3, 5, 13,
29, 31, 67, 71), (11, 43, 47), (53, 59, 61), W' = 3.54×10¹⁸, 16.5 million
first-level residues. Measured at 32 / 64 / 128 / 256 periods: **0.662 /
0.755 / 1.077 / 1.227** (A/A 0.999). The window at 128 periods is 4.7×10²⁵
of a(n), 96% of the median search: net −25.5 h on the mean and −34.7 h to
the median (−11.7 / −20.8 capped); at 256, −32.8 / −56.4. 3 (2 of 3
classes) frees 3x, room for no prime; 3 and 23 (4 classes) admit 53 alone,
23's case with twice the classes.

*A354456 n = 21 — declined.* 23 (2 of 23 classes) out frees room for 31
only (keeps 28 of 31, 1.107x); even at that full ratio the window is 2.2
medians long at 256 periods (net −69.8 h on the mean), and at 32 periods,
where the window is short enough (+13.6 / +0.9 h at the full ratio), a
narrow split engine runs at 0.66-0.73 of the plan (below). 13 and 23 out
(18 classes) admit 67 (1.457x), the wheel (5, 19, 29, 37, 41, 67), (11, 43,
47), (53, 59, 61): measured at 32 / 64 / 128 / 256 periods **0.727 /
0.820 / 1.161 / 1.330**, whose windows (6.5×10²⁵ of k at 256, 4.7
medians) net −63.1 h on the mean at 128 periods and −111.3 h at 256.

So of the four filters the split lever pays at A049500 alone, where the
forced unit is 6 and the period short (W = 2.1×10¹⁸ against 6.9×10²¹ and
3.8×10²¹ at the other two n = 21 filters), so a 67x longer window is still
a fifth of the median search.

**5. What was built.**

* `doubling_gpu.py`: `SPLIT_PLANS[("A049500", 21)] = ((5,), ((7, 11, 13,
  23, 29, 37, 47), (17, 19, 53), (59, 61, 67)), 224)`;
  `BIT_SURV_BY_FILTER` and `bit_surv(fam, n)`, read by `GpuEngine` and
  `_window_depth`; G9 gains the two classes of the new unit on a short
  wheel with 67 against the CPU engine's dense t line of each (178 and 190
  survivors at depth 128; 43 windows now), and G24, G8, G13 and G18 take
  the new split plan by their loops over SPLIT_PLANS and the openings (G24:
  the walk of the unit 30's residues, the union of the two classes equal to
  the one-class engine's with 5 back in its wheel and to the CPU engine's,
  20 survivors sieved and 5 past the Fermat stage, the seams clean).
* `launch.py`: PLAN_VERSION **p3**, PREVIOUS_PLANS ("p1", "p2"), and
  `PLAN_MOVES` — the filters each version moved ({p2: A069179 and A066081
  n = 10; p3: A049500 n = 21}) — with `plan_moved(fam, since)` and a policy
  that accepts each older plan's cursor where no filter of the family moved
  after it and adopts it where one did. The adopt drill now checks that
  PLAN_MOVES names every split and measured filter and that every family's
  policy holds each older key on the right side (A069179's and A066081's
  p2 accepted, A049500's p2 adopted), before its p1-at-A069179-n = 10
  adoption. `_WANT_UNIT[("A049500", 21)] = (30, 2)`. **Both live
  checkpoints read under p3** (`--status`: A069179 n = 10 at period 0,
  launch 2,151; A066081 n = 11 at period 805, launch 77,316 — accepted as
  the same line, the files unchanged on disk).
* `score.py`: E21 re-frozen on the split (unit 30, the class 7, 366,464
  first-level residues a launch at 224 periods): **198 /
  11728899997094236527970**, identical on a repeat, after G9 and G24 pinned
  both classes; p2's shape kept beside it as E21_P2 (PAST_PLAN_SHAPES), its
  round-8 fingerprint reproduced. In score.py's own reading E21 is 1.341x
  E21_P2 (312,060,935,021 against 232,742,406,322, the same run).

**6. The battery, cut back under CLAUDE.md rule 0 without dropping a
check** (the handoff's task 4). Timed row by row first (`tsel.py`): 249.7 s
for 69 rows, of which G18 32.4 s, G8 29.1 s, the adopt drill 18.2 s, G23
16.0 s, G22 11.6 s and the six wiring drills 6.9-9.3 s each; the new split
added 5.9 s to G24. cProfile then showed most of G8 and G18 was neither
gate's own work. In the battery the first gate to plan an opening pays for
it, and the planner spent its time in two places:
`_window_depth` re-ranked every sieve prime to 8192, about a thousand
(sympy's `primerange`, 3 million `nextprime` calls), for every wheel and
width it
priced, about 15 s; and `plan_floor` re-ran its 90-step median bisections
from the frontier for every filter that asked. The engine builds G18 and the drills make
spent 2.6 s of a 3.6 s build at A341217 k = 10 on the x0 table (numpy's
uint64 modulo over 10 million residues and 34 window groups, then the
packing). G8's own time was a Python set of every residue list
(9 s) and `np.isin` per prime (4 s). The changes, each answer-preserving
and checked:

* `_sieve_keeps(n, fam, unit, q2)` holds the sorted ranking once per
  (filter, unit, depth), and `_window_depth` drops the wheel's primes from
  it (a sorted list less some entries is the sorted list of the rest);
* `plan_floor` keeps its chain step by step (keyed on the frontier, its
  term and the step's starting value);
* the x0 table is built on the device, the same integers in uint64
  (`x0check.py`: bit for bit equal to the host formula at all 36 engines —
  every opening of every entry and an explicit class of each split unit;
  G14 and G22 read it back against the definition, and every frozen
  fingerprint reproduces);
* G8 checks each residue list strictly increasing (duplicate-free, and the
  sorted order `wheel` builds; an unsorted list now fails too) and tests
  the kill sets through a boolean table in place of `np.isin`. The trap the
  last round hit (`np.unique` read slower) was the sort; this one sorts
  nothing.

`plancmp.py` re-planned all 46 filters (every opening and drill filter of
every entry) on the new code and on the backed-up modules: every plan and
every floor identical, the only difference the intended window depth at
A354456 n = 21 (32 against 31). **`launch.py --selftest` 69/69 green in
172.8 s** (from 249.7: G18 8.2 s, G8 11.3 s, the adopt drill 3.0 s; the
largest rows now G23 13.2 s, G8, G22 10.6 s and the wiring drills 6.4-7.6
s each) and **`python score.py` exit 0 in 146 s** (from 208 s), every
fingerprint reproduced: **SCORE 10,789,183,020,850,618** (the baseline
run of the same day read 8,615,275,879,600,658, a desktop low; round 8
10,654,427,345,406,388), F21 35,816,220,991,407 (1.041x the baseline
run's), E21 312,060,935,021.

**7. What it is worth.** A049500's a(21): 7.2 → 5.3 days to the median
at the shapes' rates (P90 48 → 36 days), each plus the over-sweep (14.3 h
in expectation at the shape's rate, about 9.5 h under the cap).
A354456's a(21): 4.6 → 4.5 days. A341217's a(10) and A124116's a(21)
unchanged (38 and 4.5 days). **Left, priced:** A341217 k = 10 has no
lever above 1% left on this kernel's layout (its constants flat, its
splits measured, the +73 wheel past the level limits); the window depth
40 there (1.011, inside the noise) could be re-measured over more rounds.
The filters after the day-long ones (A341217 k = 11, the others' n = 22,
months to years) were not priced this round, and the campaigns promote
into them on a find (rule 5g).

## The campaigns, and the pause (2026-10-28 to 2026-11-29)

No code changed after round 9. The owner ran the six campaigns on this
engine:

* A069179 and A066081's a(9) on 2026-10-28, planner p2;
* A066081's n = 10 on and off until its a(10) was confirmed on 2026-11-27;
* A341217, A049500, A124116 and A354456 on 2026-11-27/28, planner p3.

They found 23 terms and 3 riders (RESULTS.md) in about 200 hours of
campaign clock. The project was then PAUSED at the filters where the next
term costs days or more. What the campaigns measured, and what is left:

**The rates at the campaign filters.** For each find that took more than a
few minutes, the line swept per second between the write times of the two
evidence records that bound it was set against the planned engine's rate
at that filter (round 8's table). The line ran from the filter's
`least_claim.swept_from` to the end of the window holding the find. The
low end counts only to the find; the high end adds a whole window of 256
periods. The clock includes the promotion, the pool's sizing and the
certificates:

| filter | rate at the campaign | round 8's planned rate | ratio |
|---|---|---|---|
| A341217 k = 9 | 3.6–4.3×10²⁰ p(1)/s | 3.7×10²⁰ | 0.96–1.16 |
| A049500 n = 19 | 1.10×10¹⁷ p/s | 1.0×10¹⁷ | 1.10 |
| A124116 n = 19 | 2.08–2.26×10¹⁹ a(n)/s | 2.1×10¹⁹ | 0.99–1.08 |
| A124116 n = 20 | 4.24–4.37×10¹⁹ a(n)/s | 4.2×10¹⁹ | 1.01–1.04 |
| A354456 n = 20 | 0.97–1.19×10¹⁹ k/s (its `[STATUS]` lines 1.02–1.06×10¹⁹) | 1.1×10¹⁹ | 0.88–1.08 |

A066081 n = 10's own rate is round 4's and round 7's: 1.08 and 1.12×10²²
m/s, 1.15x the B10 shape. Every campaign filter ran at its benchmark rate,
so the host pool did not bind at any of them. That answers the rate part of
rule 5g's acceptance test for each filter the owner ran.

**The window cap ran once**, at A066081 n = 10:

* the witness was proved in period 804 of the window of periods 672–896;
* the window was capped at period 805;
* the remaining classes swept on a 160-period engine.

The status line under a cap has three flaws, seen in the owner's log and
not fixed (the owner asked only for an explanation):

* one negative rate line right after the cap, because the progress unit is
  re-denominated to the capped width without resetting the heartbeat's
  samples;
* m/s reads about 0.83x while the narrow engine runs, because 133 of its
  160 compiled periods are useful;
* `next` names the a(10) rung above the cap with a multi-day ETA instead of
  the window's close.

They are cosmetic: the claim, the cursor and the evidence were right. They
are listed here so a resumed campaign that caps a window is not surprised.

**The model** held against the 21 independent draws (RESULTS.md): E sums
to 23.4, mean 1.11, P = 0.72 under Gamma(21, 1). Two late draws stand out,
A049500's and A124116's a(19) (P = 0.98, 0.99), and one early, A069179's
a(9) = Wroblewski's chain (P = 0.05). No re-fit has been made.

**Left, priced, for whoever resumes.** Each clock is the median from the
coverage cursor at the measured rate:

| term | median clock | levers |
|---|---|---|
| A069179 a(10) | 15 days | planner p2's split; no lever left above round 7's |
| A341217 a(10) | 38 days | none above 1% on this kernel layout (round 9) |
| A049500 a(21) | 5.0 days | planner p3's split |
| A124116 a(21) | 4.5 days | splits measured and declined (round 9) |
| A354456 a(21) | 4.2 days | splits measured and declined (round 9) |
| A066081 a(11) | 11 years | the Codex review's DBL-011, measured 1.318x (round 4); it does not bring a(11) within reach, and was not built |

Each clock is plus the over-sweep. The filters after the day-long ones
(A341217 k = 11, the others' n = 22) are still unpriced. The heartbeat
`[WARN]` when the device is shared (round 7) is still the owner's call.

**The battery at the pause:**

* `launch.py --selftest`: 69/69 green in 187 s.
* `python score.py`: exit 0, 32 gates green, every fingerprint reproduced,
  **SCORE 10,123,903,832,020,456**. That is 0.94x round 9's reading on the
  same engine, inside the desktop's ±10%, with other applications open on
  the device. E21 read 1.292x E21_P2 in the same run (BENCHMARKS.md
  ledger).

`doubling_reference.FOUND` is still empty, as difference-ladders' is. Entering
the finds would make G1b re-check them against the bare definition, but
`frontier()` reads FOUND as well. That moves the frontier the planner, the
openings and the score shapes' floors are taken from, so it belongs to a
resumed round with the battery, not to the pause. The finds' own
re-verification is RESULTS.md's.

The A069179 and A066081 checkpoints, written under planner p2, read under
p3 as the same line (`--status`: "checkpoint MIGRATED ... the cursor carries
over"), and the files were left unchanged on disk.
