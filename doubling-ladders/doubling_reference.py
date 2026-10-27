"""The oracle for the doubling ladders -- slow, obviously correct, sympy only.

    A069179(n) = the least number X such that for each k in (0 to n-1),
                 2^k*X - 1 and 2^k*X + 1 are primes: n twin pairs, each the
                 double of the one before -- the least BI-TWIN CHAIN of n
                 twin pairs
    A066081(n) = the smallest m such that m + 2^j and m - 2^j are prime for
                 all 0 < j <= n: n twin pairs of primes placed symmetrically
                 about m at the distances 2, 4, 8, ..., 2^n
    A068635(n) = "Smaller of the first twin pair to yield a twin pair chain
                 of length n" = A069179(n) - 1 (its own %Y line says so): a
                 derived entry that every A069179 find settles

Two DOUBLING LADDERS: one unknown and 2n conditions that are LINEAR forms
in it whose coefficients are powers of two.  A069179 is Don Reble's (April
2002), six terms to a(6) = 73,768,891,456,260 and not one added since --
the longest bi-twin chain anyone has found has nine pairs (Jaroslaw
Wroblewski, 2008: X = 1873321386459914635 * 13# * 2 = 1.125e23), which bounds
a(9) above, and no chain of ten pairs is known.  A066081 is Frank
Ellermann's (December 2001), extended by Don Reble (a(5), a(6)), Jim
Fougeron (a(7)) and Phil Carmody (a(8), February 2002) to a(8) =
64,606,701,602,327,559,675, and untouched since.

Nothing here is optimized and nothing here is clever; that is the point.
Everything the fast engines claim is ultimately checked against this file,
so it may only use trusted library primitives (sympy's isprime, i.e. BPSW;
primerange) and the definition as written.

A FORM is a pair (a, b) of integers: the condition is a*x + b prime, with x
the engines' name for the term (X on A069179, m on A066081).  The forms of
index n, IN RUN ORDER (pair by pair, the minus form of each pair first):

    A069179:   (2^k, -1), (2^k, +1)    for k = 0, 1, ..., n - 1    (2n forms)
    A066081:   (1, -2^j), (1, +2^j)    for j = 1, 2, ..., n        (2n forms)

Both ladders NEST: every condition of index n is one of index n + 1, so
a(n+1) >= a(n), the line of a(n+1) starts AT a(n) inclusive (a term whose
run passes its index would be the next term too; none of the published
terms does -- G1 reads each run exactly), and every find at index n also
settles A068635(n) = A069179(n) - 1.  A RUN is counted in forms; the OEIS
index a run settles is its number of complete PAIRS, run // 2.

Facts PROVED here rather than assumed, because both engines and the odds
model are built on them.

  THE KILLED SET.  For a prime q and a form (a, b) with q not dividing a,
  q | a*x + b exactly when x == -b * a^-1 (mod q): ONE residue per form.
  When q | a (only q = 2 on A069179's forms with k >= 1) the value is
  == b (mod q), never 0 for b = +-1, so the form kills nothing mod q.
  Hence, for odd q,

      K(q, S) = { -(+-1) * 2^-k : 0 <= k < n }   on A069179
              = { -(+-2^j)      : 1 <= j <= n }  on A066081

  and 0 is NEVER killed by an odd prime (a*0 + b = b = +-1 or +-2^j is
  not divisible by q).  Modulo 2: A069179's k = 0 pair kills X odd (X +- 1
  even), so X is EVEN; A066081's pairs m +- 2^j are odd exactly when m is
  odd, so m is ODD -- the classes mod 2 differ between the two entries,
  and nothing else in the kill sets does.

  ITS SIZE, AND A FORMULA FOR IT.  Inversion x -> x^-1 and multiplication by
  2 are bijections of (Z/q)^*, so both kill sets have the size of

      {+-2^k mod q : 0 <= k < n},

  which `w_formula` counts (G2b proves it equal to the walk's size at every
  prime under 120 and a spread of filters).  |K(q, S)| <= 2n (one residue
  per form), the proved bound the GPU tail's residue list must hold
  (maxkills); it saturates at q - 1 for the small primes.

  THE FORCED CLASSES, AND A THEOREM FOR THEM.  A prime q is FORCED (it
  leaves one residue class) exactly when K(q, S) is every nonzero residue:
  for odd q, when {+-2^k : k < n} = (Z/q)^*, i.e. when the subgroup
  <2, -1> of (Z/q)^* is the whole group AND n >= (q - 1) / 2 (the set has
  at most 2n elements; it reaches q - 1 exactly when 2n >= q - 1 and the
  group generated is everything -- G2c checks the walk against both this
  theorem and w_formula).  So 3 is forced from n = 1, 5 from n = 2, 7 from
  n = 3, 11 from n = 5, 13 from n = 6, 19 from n = 9, 23 from n = 11, 29
  from n = 14, 37 from n = 18, 47 from n = 23 -- and 17, 31, 41, 43 are
  NEVER forced (<2, -1> is a proper subgroup there: 2 has order 8 modulo 17
  with -1 among its powers, so the set has 8 elements at most).  2 is
  forced from n = 1 on both.  The forced class is 0 modulo every odd forced
  prime on both entries, 0 modulo 2 on A069179 (X even) and 1 modulo 2 on
  A066081 (m odd): at the day-long filter n = 10 the unit is 2*3*5*7*11*13*19
  = 570,570 on both, X == 0 and m == 285,285 (mod 570,570).

  ADMISSIBLE AT EVERY n: the class above survives every prime (0 survives
  every odd prime; mod 2 one class survives), so no prime covers every
  residue, Dickson's conjecture applies and every index is conjecturally
  attained.

  THE EXCEPTION ZONE.  "q divides the value, so the value is composite"
  needs the value to EXCEED q.  The smallest value of index n is X - 1 on
  A069179 and m - 2^n on A066081, so a sieve to q2 is valid from X - 1 > q2
  (A069179) and from m - 2^n > q2 (A066081); the engines refuse to run at or
  below that floor (doubling_search.k_floor) and the integers below are
  classified one at a time by brute force (prefix_hits).  The definition's
  own floor is X >= 3 (X - 1 >= 2) and m >= 2^n + 2 (m - 2^n >= 2): x_min.

Gates in this file: G1 (every published term satisfies its definition,
both ladders are monotone, each frontier term's run is exactly its index,
and every term lies in the class its forced primes pin it to where the
values exceed them), G1b (this project's own finds), G1c (every index is
the OEIS index: KNOWN rebuilt from the %S/%T and %O lines verbatim), G1d
(A068635 is A069179 less one on every published term, as its %Y line says),
G2 (the small terms re-derived exhaustively from the bare definition: a(1)
to a(4) of both entries), G2b (the killed set by the walk, by the formula
and by direct divisibility of the values; its proved bound; 0 never killed
by an odd prime; the nesting), G2c (admissibility, and the forced primes
equal to the theorem's at every n to 30).
"""

from functools import lru_cache as _lru_cache

from sympy import isprime, primerange

# ---------------------------------------------------------------- families

# `term`        the letter the OEIS NAME gives the term (X on A069179, m on
#               A066081), under which the evidence files carry it
#               (CONVENTIONS.md "Naming in an evidence file"); `index` the
#               name's index letter (n); `exp` the letter the name gives the
#               exponent of two (k on A069179, j on A066081).
# `forms`       the condition in the name's own letters, for the evidence.
# `name`, `data`, `offset_line`, `revision`, `keywords`, `author`: the %N,
#               %S/%T, %O, %I, %K and %A lines VERBATIM from the OEIS export
#               of 2026-10-26, which G1c rebuilds every index from.
# `also`        derived entries a find settles for free.
FAMILIES = {
    "A069179": {"term": "X", "index": "n", "exp": "k",
                "forms": "2^k*X - 1 and 2^k*X + 1, k = 0..n-1",
                "name": "Least number X such that for each k in (0 to n-1), "
                        "2^k*X-1 and 2^k*X+1 are primes. That is, there are N "
                        "twin primes, each the \"double\" of the previous.",
                "data": "4,6,211050,253680,41887255410,73768891456260",
                "offset_line": "1,1",
                "revision": "#5 Oct 19 2017 03:14:00",
                "keywords": "nonn",
                "author": "Don Reble, Apr 09 2002",
                "frontier_by": "Don Reble, 2002 (the entry's six terms)",
                "comment": "a(6)=73768891456260 might be called a(6.5), since "
                           "64*a(6)+1 is prime. But 64*a(6)-1 is "
                           "167*1021*44533*621769, alas.",
                "also": ("A068635",)},
    "A066081": {"term": "m", "index": "n", "exp": "j",
                "forms": "m + 2^j and m - 2^j, 0 < j <= n",
                "name": "a(n) = smallest m such that m+2^j and m-2^j are prime "
                        "for all 0 < j <= n.",
                "data": "5,9,15,50943795,40874929095,616517522595975,"
                        "93487500801880185,64606701602327559675",
                "offset_line": "1,1",
                "revision": "#12 Aug 17 2020 01:58:31",
                "keywords": "hard,nonn",
                "author": "Frank Ellermann, Dec 03 2001",
                "frontier_by": "Phil Carmody, Feb 14 2002 (a(8); a(7) Jim "
                               "Fougeron, a(5)-a(6) Don Reble, Dec 2001)",
                "comment": "Is this sequence infinite?",
                "also": ()},
}

# THE DERIVED ENTRY: A068635 (Neil Fernandez, Apr 10 2002; a(3) and a(4)
# found by Rick L. Shepherd and Don Reble, a(5) by David W. Wilson, a(6)
# by Don Reble).  Its name gives the term no letter, so its records carry
# the integer under a(n) (CONVENTIONS.md: "An entry whose name gives the
# term no letter at all carries the integer under a(n)").  Verbatim lines of
# the 2026-10-26 export; its %Y line reads "Equals A069179 - 1."
DERIVED = {
    "A068635": {"of": "A069179", "from_n": 1, "offset_value": -1,
                "term": "a(n)",
                "name": "Smaller of the first twin pair to yield a twin pair "
                        "chain of length n.",
                "data": "3,5,211049,253679,41887255409,73768891456259",
                "offset_line": "1,1",
                "revision": "#15 Oct 19 2017 10:43:03",
                "keywords": "nonn",
                "author": "Neil Fernandez, Apr 10 2002",
                "comment": "If n is in the sequence and n>5 then Mod[n,30]=29. "
                           "- Farideh Firoozbakht, Mar 26 2004"},
}

ALIASES = {}


def _published(fam):
    """{OEIS index: term}, from the %S/%T data and the %O offset, verbatim."""
    f = FAMILIES[fam]
    off = int(f["offset_line"].split(",")[0])
    return {off + i: int(v) for i, v in enumerate(f["data"].split(","))}


# The published terms, keyed by the OEIS INDEX (%O).
KNOWN = {fam: _published(fam) for fam in FAMILIES}

# The indices the %S/%T lines carry (G1c): a(1..6) and a(1..8).
DATA_INDICES = {fam: set(range(int(FAMILIES[fam]["offset_line"].split(",")[0]),
                               int(FAMILIES[fam]["offset_line"].split(",")[0])
                               + len(FAMILIES[fam]["data"].split(","))))
                for fam in FAMILIES}

# A PUBLISHED TERM WHOSE RUN PASSES ITS INDEX: none on either entry (G1
# reads every run exactly; A069179's a(6) has 64*a(6)+1 prime but 64*a(6)-1
# composite, so its run in FORMS is exactly 12 with the minus form read
# first).  Kept for the launcher's drills, which read it.
RUNS_PAST = {fam: {} for fam in FAMILIES}

# FOUND BY THIS PROJECT and not yet in the OEIS.  Kept APART from KNOWN on
# purpose: KNOWN is the literature, which the model is validated against;
# these are the project's own claim, which a campaign carries in its
# checkpoint (`found`).  G1b re-checks whatever lands here.
FOUND = {fam: {} for fam in FAMILIES}

# The exception zone is covered by brute force; the model's validation draws
# are the published terms at or above this (and G2b's divisibility checks
# run their values at heights well above any sieve depth).
K_FLOOR = 10 ** 4


def family(fam):
    """The canonical family key, aliases resolved; raises on an unknown one."""
    fam = str(fam).upper()
    fam = ALIASES.get(fam, fam)
    if fam not in FAMILIES:
        raise KeyError(f"no family {fam!r}; the families are "
                       f"{', '.join(sorted(FAMILIES))}")
    return fam


def letter(fam):
    """The letter the OEIS name gives the term: X on A069179, m on A066081."""
    return FAMILIES[family(fam)]["term"]


def exp_letter(fam):
    """The letter the OEIS name gives the exponent of two: k, j."""
    return FAMILIES[family(fam)]["exp"]


def offset(fam):
    return int(FAMILIES[family(fam)]["offset_line"].split(",")[0])


def term(fam, n, missing=KeyError):
    """a(n) from the literature or this project's finds."""
    fam, n = family(fam), int(n)
    for table in (KNOWN[fam], FOUND[fam]):
        if n in table:
            return int(table[n])
    if missing is None:
        return None
    raise KeyError(f"{fam} a({n}) is not known")


def frontier(fam):
    """The largest n with a(1..n) all known (the literature and the finds)."""
    fam = family(fam)
    n = offset(fam) - 1
    while term(fam, n + 1, missing=None) is not None:
        n += 1
    return n


def forms(fam, n):
    """The forms (a, b) of index n -- the condition a*x + b prime -- in RUN
    ORDER: pair by pair, the minus form of each pair first.  2n of them."""
    fam, n = family(fam), int(n)
    if n < 1:
        raise ValueError(f"index {n} of {fam} imposes no condition")
    if fam == "A069179":
        return tuple((1 << k, s) for k in range(n) for s in (-1, 1))
    return tuple((1, s * (1 << j)) for j in range(1, n + 1) for s in (-1, 1))


def nforms(fam, n):
    return 2 * int(n)


def pairs(run):
    """The OEIS index a run of `run` prime FORMS settles: complete pairs."""
    return int(run) // 2


def form_exp(fam, i):
    """The exponent of two of form number i (0-based, run order): k = i // 2
    on A069179, j = i // 2 + 1 on A066081."""
    fam, i = family(fam), int(i)
    return i // 2 if fam == "A069179" else i // 2 + 1


def form_sign(i):
    """-1 for the minus form of a pair, +1 for the plus form."""
    return -1 if int(i) % 2 == 0 else 1


def form_text(fam, i):
    """The condition of form i in the entry's own letters: '2^3*X - 1'
    on A069179, 'm + 2^4' on A066081 (k and j are the names' letters)."""
    fam = family(fam)
    e, s = form_exp(fam, i), form_sign(i)
    t = letter(fam)
    if fam == "A069179":
        return f"2^{e}*{t} {'-' if s < 0 else '+'} 1"
    return f"{t} {'-' if s < 0 else '+'} 2^{e}"


def maxkills(fam, n):
    """The PROVED bound on how many residues one prime can kill at index n:
    one per form, so 2n (module docstring)."""
    return nforms(fam, n)


def value(form, x):
    """a*x + b, in Python ints."""
    a, b = form
    return int(a) * int(x) + int(b)


def values(fam, x, n):
    """Every value the conditions of index n form at x, in run order."""
    return [value(f, x) for f in forms(fam, n)]


def x_min(fam, n):
    """The definition's own least candidate at index n: X >= 3 (X - 1 >= 2)
    on A069179; m >= 2^n + 2 (m - 2^n >= 2) on A066081."""
    fam, n = family(fam), int(n)
    if fam == "A069179":
        return 3
    return (1 << n) + 2


def min_offset(fam, n):
    """x less the SMALLEST value of index n: 1 on A069179 (X - 1), 2^n on
    A066081 (m - 2^n).  A sieve to q2 is a proof from x > q2 + this."""
    fam, n = family(fam), int(n)
    return 1 if fam == "A069179" else (1 << n)


def run_length(fam, x, n):
    """The run of x against index n: the number of LEADING forms of index n
    (in run order) whose value is prime -- 2n when x satisfies the index.
    Read with a larger n to see past an index (the ladders nest)."""
    fam, x = family(fam), int(x)
    r = 0
    for f in forms(fam, n):
        v = value(f, x)
        if v < 2 or not isprime(v):
            break
        r += 1
    return r


def is_term(fam, x, n):
    """x satisfies index n: every form's value is prime.  NOT the
    least-claim: that is a sweep's to make."""
    return run_length(fam, x, n) == nforms(fam, n)


def floor_x(fam, n):
    """The definition's own floor for a(n), INCLUSIVE: a(n - 1) itself when
    it is known (the ladder nests, and a(n - 1) is a(n) when its run reaches
    n pairs), else x_min(fam, n)."""
    fam, n = family(fam), int(n)
    lo = x_min(fam, n)
    if n <= offset(fam):
        return lo
    prev = term(fam, n - 1, missing=None)
    return lo if prev is None else max(lo, prev)


def forbidden_k_residues(q, n, fam):
    """The residues of x mod q at which some condition of index n is
    divisible by q -- by walking every residue and testing divisibility."""
    q = int(q)
    fs = forms(fam, n)
    return [r for r in range(q) if any(value(f, r) % q == 0 for f in fs)]


def w(q, n, fam):
    """|K(q, S)|, from the walk."""
    return len(forbidden_k_residues(q, n, fam))


@_lru_cache(maxsize=None)
def w_formula(q, n):
    """|{+-2^k mod q : 0 <= k < n}| for an odd prime q, which is |K(q, S)| on
    both entries (module docstring); 1 for q = 2."""
    q, n = int(q), int(n)
    if q == 2:
        return 1
    seen = set()
    p = 1
    for _ in range(n):
        seen.add(p)
        seen.add((q - p) % q)
        p = (2 * p) % q
    return len(seen)


def subgroup_two_minus_one(q):
    """The subgroup <2, -1> of (Z/q)^* for an odd prime q, as a set."""
    q = int(q)
    out = {1}
    frontier_ = [1]
    while frontier_:
        nxt = []
        for g in frontier_:
            for h in ((2 * g) % q, (q - g) % q):
                if h not in out:
                    out.add(h)
                    nxt.append(h)
        frontier_ = nxt
    return out


def forced_theorem(q, n):
    """Is q forced at index n BY THE THEOREM of the module docstring: q = 2
    (n >= 1); an odd q with <2, -1> the whole of (Z/q)^* and n >= (q-1)/2."""
    q, n = int(q), int(n)
    if q == 2:
        return n >= 1
    return len(subgroup_two_minus_one(q)) == q - 1 and 2 * n >= q - 1


def forced_formula(fam, n, upto=128):
    """The forced primes by w_formula: every q < upto with w_formula(q, n) =
    q - 1 (the same on both entries).  G2c checks the walk and the theorem
    against it."""
    family(fam)
    return [q for q in primerange(2, upto) if w_formula(q, n) == q - 1]


def forced_primes(fam, n, upto=128):
    """The primes that leave exactly one residue class at index n, by the
    walk."""
    return [q for q in primerange(2, upto) if w(q, n, fam) == q - 1]


def forced_residue(q, n, fam):
    """The one class a forced prime leaves (0 for every odd q on both
    entries; 0 mod 2 on A069179, 1 mod 2 on A066081); raises if q is not
    forced."""
    free = sorted(set(range(int(q))) - set(forbidden_k_residues(q, n, fam)))
    if len(free) != 1:
        raise ValueError(f"{q} is not forced at index {n} of {fam}: it leaves "
                         f"{len(free)} classes")
    return free[0]


def admissible(fam, n):
    """(ok, q): ok unless some prime q has every residue killed at index n.
    A theorem here (0 survives every odd prime, and one class survives 2:
    module docstring), checked anyway on every prime up to the kill bound,
    the only ones that could be covered."""
    for q in primerange(2, maxkills(fam, n) + 2):
        if w(q, n, fam) >= q:
            return False, q
    return True, None


def wheel_residues(fam, n, p1):
    """The x mod W(p1) that survive every prime q <= p1, by brute force."""
    qs = list(primerange(2, p1 + 1))
    W = 1
    for q in qs:
        W *= q
    killed = {q: set(forbidden_k_residues(q, n, fam)) for q in qs}
    return W, [r for r in range(W) if all(r % q not in killed[q] for q in qs)]


def first_x(fam, n, lo=None, hi=None):
    """The least x >= lo (default the definition's floor) that satisfies
    index n, by the bare definition, one integer at a time; None if there
    is none below hi.  The slowest thing in this project."""
    fam, n = family(fam), int(n)
    x = floor_x(fam, n) if lo is None else max(int(lo), x_min(fam, n))
    while hi is None or x < hi:
        if is_term(fam, x, n):
            return x
        x += 1
    return None


def prefix_hits(fam, n, lo, hi, floor=1, read_n=None):
    """[(x, run)] for every x in [lo, hi] with a run of at least `floor`
    FORMS against index n (read against `read_n` >= n, to see past the
    index), by the bare definition -- how the exception zone is covered."""
    fam = family(fam)
    read_n = int(n) if read_n is None else max(int(read_n), int(n))
    out = []
    for x in range(max(int(lo), x_min(fam, n)), int(hi) + 1):
        r = run_length(fam, x, read_n)
        if r >= floor:
            out.append((x, r))
    return out


def rider_value(seq, x):
    """The integer a find x of the primary entry settles in a derived entry:
    A068635(n) = A069179(n) - 1."""
    d = DERIVED[str(seq)]
    return int(x) + int(d["offset_value"])


# --------------------------------- gates -----------------------------------

# How far G2 walks each line by brute force: every x below the bound has its
# run read from the bare definition (a prime sieve over the values), and the
# first occurrence of each run length must be the published term of that
# index -- A069179's a(1) to a(4) = 253,680 lie below 3e5; A066081's a(1) to
# a(4) = 50,943,795 below 5.1e7.
REGEN_X = {"A069179": 300_000, "A066081": 51_000_000}


def g1_knowns_reproduce():
    """Every published term satisfies its definition; both ladders are
    monotone and each term's run is exactly its index (no term runs past
    it: RUNS_PAST is empty); and every term lies in the class its forced
    primes pin it to wherever the smallest value exceeds the prime."""
    parts = []
    for fam in FAMILIES:
        known = KNOWN[fam]
        prev = 0
        for n in sorted(known):
            x = known[n]
            r = run_length(fam, x, n + 3)
            if r < nforms(fam, n):
                return False, (f"G1 FAIL: {fam} a({n}) = {x} has run {r} < "
                               f"{nforms(fam, n)} forms")
            # the run in PAIRS is exactly the index: a run may carry one
            # more prime form (a(1) = 4 of A069179 runs 3 forms: 3, 5, 7,
            # then 9), never a whole extra pair
            want = RUNS_PAST[fam].get(n, n)
            if pairs(r) != want:
                return False, (f"G1 FAIL: {fam} a({n}) = {x} has run {r} forms "
                               f"= {pairs(r)} pairs, expected exactly {want}")
            if x < prev or x < floor_x(fam, n):
                return False, f"G1 FAIL: {fam} a({n}) = {x} < a({n - 1}) = {prev}"
            for q in forced_primes(fam, n):
                # a forced prime pins x only once every value EXCEEDS it (the
                # smallest is x - min_offset): a(1) = 4 of A069179 has X - 1 = 3
                if x - min_offset(fam, n) > q and x % q != forced_residue(q, n, fam):
                    return False, (f"G1 FAIL: {fam} a({n}) = {x} is not in the "
                                   f"class {q} forces")
            prev = x
        top = max(known)
        nxt = forms(fam, top + 1)[nforms(fam, top):]
        if all(isprime(value(f, known[top])) for f in nxt):
            return False, f"G1 FAIL: {fam}: the pair after a({top})'s run is prime"
        parts.append(f"{fam} a(1)-a({top}) (each run exactly its {top} pairs; "
                     f"the next pair, {form_text(fam, nforms(fam, top))} and "
                     f"{form_text(fam, nforms(fam, top) + 1)}, is not both "
                     f"prime at a({top}))")
    return True, ("G1 ok: " + "; ".join(parts) + " -- every published term "
                  "satisfies its definition, both ladders are monotone, and "
                  "every term lies in the class its forced primes pin it to")


def g1b_finds_reproduce():
    """This project's finds, re-checked from the bare definition."""
    parts = []
    for fam in FAMILIES:
        found = FOUND[fam]
        if not found:
            continue
        for n in sorted(found):
            x = found[n]
            prev = term(fam, n - 1)
            if x < prev or not is_term(fam, x, n):
                return False, (f"G1b FAIL: {fam} a({n}) = {x} does not "
                               f"satisfy index {n} at or above a({n - 1})")
        parts.append(f"{fam} " + ", ".join(f"a({n})" for n in sorted(found)))
    if not parts:
        return True, ("G1b ok: no finds of this project yet -- the gate "
                      "re-checks each against the bare definition the moment "
                      "one is entered in FOUND")
    return True, "G1b ok: this project's finds " + "; ".join(parts)


def g1c_every_index_is_the_oeis_index():
    """KNOWN is the %S/%T list keyed by the %O offset and nothing else; the
    frontier is the last datum; the open index has 2(n+1) conditions."""
    rows = []
    for fam, f in FAMILIES.items():
        off = int(f["offset_line"].split(",")[0])
        data = [int(v) for v in f["data"].split(",")]
        want = {off + i: v for i, v in enumerate(data)}
        if off != 1 or offset(fam) != 1 or DATA_INDICES[fam] != set(want):
            return False, f"G1c FAIL: {fam}'s %O or data indices read wrong"
        if KNOWN[fam] != want:
            return False, f"G1c FAIL: {fam}'s KNOWN is not its %S list keyed by %O"
        if frontier(fam) != len(data):
            return False, f"G1c FAIL: {fam}'s frontier is a({frontier(fam)})"
        if [term(fam, i) for i in range(1, frontier(fam) + 1)] != data:
            return False, f"G1c FAIL: {fam}'s terms do not read back as %S"
        if nforms(fam, len(data) + 1) != 2 * (len(data) + 1):
            return False, f"G1c FAIL: {fam}'s open index has the wrong form count"
        for i, fm in enumerate(forms(fam, 3)):
            if value(fm, 10) != (fm[0] * 10 + fm[1]) or form_sign(i) != (1 if fm[1] > 0 else -1):
                return False, f"G1c FAIL: {fam}'s form list is out of order"
        rows.append(f"{fam} %O {f['offset_line']}: a(1)..a({len(data)}), open "
                    f"a({len(data) + 1}) with {2 * (len(data) + 1)} conditions")
    if forms("A069179", 2) != ((1, -1), (1, 1), (2, -1), (2, 1)) or \
            forms("A066081", 2) != ((1, -2), (1, 2), (1, -4), (1, 4)):
        return False, "G1c FAIL: the forms of index 2 are not the names'"
    return True, "G1c ok: " + "; ".join(rows)


def g1d_derived_entry():
    """A068635 is A069179 less one on every published term, as its %Y line
    says: the smaller prime of the first twin pair of the chain."""
    d = DERIVED["A068635"]
    off = int(d["offset_line"].split(",")[0])
    data = {off + i: int(v) for i, v in enumerate(d["data"].split(","))}
    base = KNOWN[d["of"]]
    if set(data) != set(base):
        return False, "G1d FAIL: A068635 and A069179 list different indices"
    for n, v in data.items():
        if rider_value("A068635", base[n]) != v or not isprime(v) or not isprime(v + 2):
            return False, f"G1d FAIL: A068635 a({n}) = {v} is not A069179 a({n}) - 1"
    if d["from_n"] != 1 or d["offset_value"] != -1:
        return False, "G1d FAIL: the rider's rule is not 'less one from n = 1'"
    return True, ("G1d ok: A068635's six data are A069179's less one, each the "
                  "smaller prime of a twin pair, so every A069179 find at "
                  "index n settles A068635(n) = X - 1")


def _primes_below(m):
    """A sieve of the primes below m (bytearray; nothing clever)."""
    s = bytearray([1]) * m
    s[0:2] = b"\x00\x00"
    for p in range(2, int(m ** 0.5) + 1):
        if s[p]:
            s[p * p::p] = bytearray(len(range(p * p, m, p)))
    return s


def g2_rederive_small():
    """Walk x from the definition's floor and read its run from the bare
    definition (a prime sieve over the values): the first x with a run of
    at least 2n forms must be the published a(n) for every n it reaches --
    a(1) to a(4) on both entries -- and no run occurs below the bound with
    no published term."""
    import numpy as np
    parts = []
    for fam in FAMILIES:
        top_x = REGEN_X[fam]
        want = {n: x for n, x in KNOWN[fam].items() if x < top_x}
        nmax = max(want)
        top_v = max(value(f, top_x) for f in forms(fam, nmax + 1)) + 2
        sv = np.frombuffer(bytes(_primes_below(top_v)), dtype=np.uint8).astype(bool)
        first = {}
        # index by index from ITS OWN floor (x_min grows with n on A066081:
        # a(1) = 5 lies below the floor of index 5), in blocks: every form of
        # the index prime at x, read over the whole line at once
        for n in range(1, nmax + 2):
            fs = forms(fam, n)
            lo = x_min(fam, n)
            for c0 in range(lo, top_x, 1 << 22):
                xs = np.arange(c0, min(c0 + (1 << 22), top_x), dtype=np.int64)
                alive = np.ones(xs.size, dtype=bool)
                for a, b in fs:
                    v = a * xs + b
                    ok = v >= 2
                    ok[ok] = sv[v[ok]]
                    alive &= ok
                idx = np.flatnonzero(alive)
                if idx.size:
                    first[n] = int(xs[idx[0]])
                    break
        if any(first.get(n) != x for n, x in want.items()):
            return False, (f"G2 FAIL: {fam}: the first occurrences below {top_x} "
                           f"are {first}, published {want}")
        if any(n not in KNOWN[fam] for n in first):
            return False, (f"G2 FAIL: {fam}: a run occurs below {top_x} with no "
                           f"published term ({first})")
        for n, x in want.items():
            # the one-at-a-time walk re-derives the small terms too (the
            # sieve above did the large ones; a 5e7 walk in Python is 90 s)
            if run_length(fam, x, n) != 2 * n or (
                    x < 10 ** 6 and first_x(fam, n, lo=x_min(fam, n), hi=x + 1) != x):
                return False, f"G2 FAIL: {fam} a({n}) = {x} is not the first solution from x_min"
        parts.append(f"{fam} a(1)-a({nmax}) below {top_x:,} (and no a({nmax + 1}) there)")
    return True, ("G2 ok: " + "; ".join(parts) + " -- read from the definition "
                  "alone (a prime sieve over every value of every form), each "
                  "the first occurrence of its run, and no unpublished run below "
                  "the bound")


def _filters(fam):
    top = frontier(fam)
    return sorted({1, 2, 3, 4, 6, 9, top, top + 1, top + 3, top + 4})


def g2b_killed_set_three_ways():
    """K(q, S) by the residue walk, by the formula's size and by direct
    divisibility of the values, at every prime under 120 and a spread of
    filters; the proved bound 2n holds; 0 is never killed by an odd prime;
    K(q, n) is a subset of K(q, n + 1); and the two entries' kill sets have
    the same size at every odd prime."""
    checked = 0
    biggest = (0, 0, 0, "")
    for fam in FAMILIES:
        prev = {}
        for n in _filters(fam):
            for q in primerange(2, 120):
                walk = set(forbidden_k_residues(q, n, fam))
                if len(walk) != w_formula(q, n):
                    return False, (f"G2b FAIL: |K({q},{n},{fam})| is {len(walk)} by "
                                   f"the walk and {w_formula(q, n)} by the formula")
                if q > 2 and 0 in walk:
                    return False, f"G2b FAIL: residue 0 killed mod {q} at {fam} n={n}"
                if q == 2 and walk != ({1} if fam == "A069179" else {0}):
                    return False, f"G2b FAIL: the class mod 2 at {fam} n={n} is {walk}"
                for r in range(q):
                    x = K_FLOOR * q * 10 ** 6 + r
                    direct = any(v % q == 0 for v in values(fam, x, n))
                    if direct != (r in walk):
                        return False, (f"G2b FAIL: K({q},{n},{fam}) disagrees "
                                       f"with divisibility at x = {x}")
                if len(walk) > min(q - 1, maxkills(fam, n)) and q > 2:
                    return False, (f"G2b FAIL: w({q},{n},{fam}) = {len(walk)} "
                                   f"passes the proved bound")
                prior = [m for m in prev if m < n]
                if prior and not prev[max(prior)].get(q, set()) <= walk:
                    return False, f"G2b FAIL: K({q},{n},{fam}) lost a residue"
                prev.setdefault(n, {})[q] = walk
                biggest = max(biggest, (len(walk), q, n, fam))
                checked += 1
    for n in (3, 7, 10, 11):
        for q in primerange(3, 120):
            if w(q, n, "A069179") != w(q, n, "A066081"):
                return False, f"G2b FAIL: the two entries' kill sets differ in size at q={q} n={n}"
    return True, (f"G2b ok: K(q, S) by the residue walk == direct divisibility "
                  f"of the values at all {checked} (q < 120, index, family), its "
                  f"size the formula's |{{+-2^k : k < n}}| every time, inside the "
                  f"proved bound 2n, residue 0 never killed by an odd prime (mod "
                  f"2 the class is X even / m odd), K(q, n) a subset of "
                  f"K(q, n+1), and the two entries' sizes equal at every odd "
                  f"prime; the most a prime under 120 kills is {biggest[0]} "
                  f"residues (q = {biggest[1]}, {biggest[3]} n = {biggest[2]})")


def g2c_admissible_and_forced():
    """Every filter is admissible (w < q at every prime under 400) and the
    forced primes are EXACTLY the theorem's -- q = 2, and the odd q with
    <2, -1> = (Z/q)^* and n >= (q - 1)/2 -- at every n to 30 on both
    entries, equal to the formula's; the forced class is 0 for every odd
    prime, 0 mod 2 on A069179 and 1 mod 2 on A066081; 17, 31, 41 and 43 are
    never forced."""
    rows = []
    for fam in FAMILIES:
        shown = []
        for n in range(1, 31):
            for q in primerange(2, 400):
                if w(q, n, fam) >= q:
                    return False, f"G2c FAIL: {fam} n={n}: q={q} kills every residue"
            got = forced_primes(fam, n, upto=400)
            want = forced_formula(fam, n, upto=400)
            thm = [q for q in primerange(2, 400) if forced_theorem(q, n)]
            if got != want or got != thm:
                return False, (f"G2c FAIL: {fam} forces {got} at n = {n}, the "
                               f"formula says {want}, the theorem {thm}")
            for q in got:
                r = forced_residue(q, n, fam)
                want_r = (1 if (q == 2 and fam == "A066081") else 0)
                if r != want_r:
                    return False, f"G2c FAIL: {fam} n={n}: {q} forces class {r}"
            if any(q in got for q in (17, 31, 41, 43)):
                return False, f"G2c FAIL: {fam} n={n}: a never-forced prime is forced"
            ok, q = admissible(fam, n)
            if not ok:
                return False, f"G2c FAIL: {fam} is not admissible at n = {n} ({q})"
            if n in (5, 7, 9, 10, 11, 14):
                shown.append(f"n = {n}: {got}")
        rows.append(f"{fam} " + "; ".join(shown))
    return True, ("G2c ok: every filter is admissible at every prime under 400, "
                  "and the forced primes are exactly the theorem's (q = 2 and "
                  "the odd q with <2, -1> the whole group and n >= (q - 1)/2) "
                  "and the formula's at every n to 30 on both entries, pinning "
                  "the term to 0 mod every odd forced prime, X even and m odd: "
                  + " | ".join(rows))


GATES = [g1_knowns_reproduce, g1b_finds_reproduce,
         g1c_every_index_is_the_oeis_index, g1d_derived_entry,
         g2b_killed_set_three_ways, g2c_admissible_and_forced,
         g2_rederive_small]


if __name__ == "__main__":
    import pathlib as _pathlib
    import sys as _sys
    _sys.path.insert(0, str(_pathlib.Path(__file__).resolve().parents[1]))
    from huntlib import shutdown as _shutdown

    def _main():
        import time as _time
        bad = 0
        for g in GATES:
            t0 = _time.time()
            ok, msg = g()
            print(("PASS " if ok else "FAIL ") + msg + " [%.1fs]" % (_time.time() - t0))
            bad += 0 if ok else 1
        return 1 if bad else 0

    _shutdown.graceful(_main)
