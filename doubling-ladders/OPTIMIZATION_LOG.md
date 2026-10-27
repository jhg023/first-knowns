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
