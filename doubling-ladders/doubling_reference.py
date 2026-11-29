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

and the same two shapes in other bases (added 2026-11-27):

    A341217(k) = the lesser of the first pair of twin primes that starts a
                 chain of k pairs of twin primes (p(1),p(1)+2), ...,
                 (p(k),p(k)+2) where p(j+1) = 5*p(j)+4: since p(j+1) + 1 =
                 5*(p(j) + 1), p(j) = 5^(j-1)*(p(1)+1) - 1, so the chain is
                 A069179's with 5 for 2 -- and EXACT: the chain of a(k) has
                 k pairs and not k + 1 (a(3) = 5 < a(2) = 11)
    A049500(n) = the smallest prime p such that p + 4^k is also prime for
                 all k = 1, ..., n
    A124116(n) = the smallest positive integer a(n) such that a(n) + 10^k
                 is prime for 1 <= k <= n (the name gives the term no
                 letter of its own)
    A354456(n) = the least number k such that k - 5^i is prime for
                 i = 1..n

-- A066081's shape, one-sided, in bases 4, 10 and 5.

Two DOUBLING LADDERS: one unknown and 2n conditions that are LINEAR forms
in it whose coefficients are powers of two.  A069179 is Don Reble's (April
2002), six terms to a(6) = 73,768,891,456,260 and not one added since --
the longest bi-twin chain anyone has found has nine pairs (Jaroslaw
Wroblewski, 2008: X = 1873321386459914635 * 13# * 2 = 1.125e23), which bounds
a(9) above, and no chain of ten pairs is known.  A066081 is Frank
Ellermann's (December 2001), extended by Don Reble (a(5), a(6)), Jim
Fougeron (a(7)) and Phil Carmody (a(8), February 2002) to a(8) =
64,606,701,602,327,559,675, and untouched since.  The four entries of other
bases: A341217 to a(6) (Martin Ehrenstein, February 2021), A049500 to a(15)
(Mikk Heidemaa, May 2025), A124116 to a(16) (Jens Kruse Andersen, September
2022), A354456 to a(14) (David A. Corneth, May 2022).

Nothing here is optimized and nothing here is clever; that is the point.
Everything the fast engines claim is ultimately checked against this file,
so it may only use trusted library primitives (sympy's isprime, i.e. BPSW;
primerange) and the definition as written.

A FORM is a pair (a, b) of integers: the condition is a*x + b prime, with x
the engines' name for the term (X on A069179, m on A066081, p(1) on
A341217, p on A049500, a(n) on A124116, k on A354456).  The forms of index
n, IN RUN ORDER:

    A069179:   (2^k, -1), (2^k, +1)        for k = 0, 1, ..., n - 1   (2n)
    A066081:   (1, -2^j), (1, +2^j)        for j = 1, 2, ..., n       (2n)
    A341217:   (5^(j-1), 5^(j-1) - 1), (5^(j-1), 5^(j-1) + 1)
                                           for j = 1, ..., k          (2k)
               -- the values p(j) and p(j) + 2, written in p(1)
    A049500:   (1, 0), then (1, 4^k)       for k = 1, ..., n          (n+1)
    A124116:   (1, 10^k)                   for k = 1, ..., n          (n)
    A354456:   (1, -5^i)                   for i = 1, ..., n          (n)

-- the PAIR families (the first three) pair by pair, the minus form of each
pair first; the SINGLE families value by value, smallest power first.

Every ladder NESTS: every condition of index n is one of index n + 1.  A RUN
is counted in forms (the leading forms whose value is prime), and the OEIS
index a run reaches is `index_of`: its complete pairs (run // 2) on the
pair families, run - 1 on A049500 (whose first condition is p itself), the
run on A124116 and A354456.  On the AT-LEAST families (all but A341217)
a(n+1) >= a(n), the line of a(n+1) starts AT a(n) inclusive, and a term
whose run passes its index is the next term too (RUNS_PAST: A049500's
a(13) = a(14), A124116's a(12) = a(13), ...).  A341217 is EXACT: a(k) is the
first p(1) whose chain has exactly k pairs, so a(k) may lie below a(k - 1),
the line of every index starts at the definition's floor, and a run settles
the one index it reaches exactly, if that is still open (`settles`).  An
exact sweep for index k reads runs of AT LEAST k pairs and sorts them by
their exact length, so a sweep that has covered the line for runs of k
pairs or more has covered it for every longer exact index too.

Facts PROVED here rather than assumed, because both engines and the odds
model are built on them.

  THE KILLED SET.  For a prime q and a form (a, b) with q not dividing a,
  q | a*x + b exactly when x == -b * a^-1 (mod q): ONE residue per form.
  When q | a the value is == b (mod q): the form kills nothing mod q when
  q does not divide b, and everything when it does (no form here: a and b
  are never both divisible by q).  Hence, for a prime q not dividing the
  base:

      K(q, S) = { -(+-1) * 2^-k : 0 <= k < n }       on A069179
              = { -(+-2^j)      : 1 <= j <= n }      on A066081
              = { -1 +- 5^-i    : 0 <= i < k }       on A341217
              = { 0 } u { -4^k  : 1 <= k <= n }      on A049500
              = { -10^k         : 1 <= k <= n }      on A124116
              = { 5^i           : 1 <= i <= n }      on A354456

  and the RESIDUE NO ODD PRIME KILLS (other than the base's own): 0 on
  A069179, A066081, A124116 and A354456 (a*0 + b = b is +-1, a power of
  the base or its negative), -1 on A341217 (the values at p(1) = -1 are
  +-1); A049500 has none (its first form is p itself).  Modulo 2 the
  class is X even, m odd, p(1) odd, p odd, a(n) odd and k even; modulo
  the base's own prime (5 on A341217 and A354456, 2 and 5 on A124116) a
  form with q | a kills nothing and one with q | b kills x == 0: A341217
  keeps p(1) == 1, 2 or 4 (mod 5), A124116 a(n) prime to 10, A354456
  k prime to 5.

  ITS SIZE, AND A FORMULA FOR IT.  Inversion, multiplication by a unit and
  translation are bijections of Z/q, so each kill set has the size of a
  set of signed powers of the base: |{+-b^i : i < n}| on the pair families
  (b = 2, 2, 5), 1 + |{4^k : 1 <= k <= n}| on A049500, |{b^i : 1 <= i <=
  n}| on A124116 and A354456 (`w_formula`; G2b proves it equal to the
  walk's size at every prime under 120 and a spread of filters).  |K(q, S)|
  <= nforms (one residue per form), the proved bound the GPU tail's residue
  list must hold (maxkills).

  THE FORCED CLASSES, AND A THEOREM FOR THEM.  A prime q is FORCED (it
  leaves one residue class) exactly when K(q, S) is every residue but one.
  On a pair family with base b and a prime q not dividing b, the set
  {+-b^i : i < n} reaches every nonzero residue exactly when the subgroup
  <b, -1> of (Z/q)^* is the whole group AND 2n >= q - 1 (either b is a
  primitive root, and -b^i = b^(i + (q-1)/2), or <b> has index two without
  -1 and -<b> is the other coset; in both cases i < (q - 1)/2 is enough).
  On A124116 and A354456 the set {b^i : 1 <= i <= n} is every nonzero
  residue exactly when b is a PRIMITIVE ROOT mod q and n >= q - 1.  On
  A049500 |{0} u {-4^k}| <= 1 + ord_q(4) <= 1 + (q - 1)/2 (4 is a square),
  which reaches q - 1 only at q = 3.  With 2 (every family, n >= 1):

      A069179, A066081:  3 from n = 1, 5 from 2, 7 from 3, 11 from 5, 13
                         from 6, 19 from 9, 23 from 11 -- never 17, 31, 41,
                         43 (<2, -1> is a proper subgroup there)
      A341217:           3 from k = 1, 7 from 3, 11 from 5, 17 from 8, 19
                         from 9, 23 from 11, 37 from 18 -- never 5, 13, 31
      A049500:           3, at every n -- and nothing else, ever
      A124116:           7 from n = 6, 17 from 16, 19 from 18, 23 from 22
                         (10 a primitive root) -- never 3, 5, 11, 13
      A354456:           3 from n = 2, 7 from 6, 17 from 16, 23 from 22 (5
                         a primitive root) -- never 5, 11, 13, 19

  The forced class: 0 modulo every odd forced prime on A069179, A066081,
  A124116 and A354456 and -1 on A341217 (p(1) + 1 == 0); modulo 2 the
  classes above; modulo 3 on A049500, p == 1.  At A069179's and A066081's
  day-long filter n = 10 the unit is 2*3*5*7*11*13*19 = 570,570 on both, X
  == 0 and m == 285,285 (mod 570,570); A341217's unit is 462 at k = 5..7
  (p(1) == 461), 7854 at k = 8, 149,226 at k = 9..10; A124116's 238 at
  n = 16..17 (a(n) == 119) and 4522 at n = 18..21; A354456's 42 at n =
  6..15 and 714 at n = 16..21; A049500's 6 at every n (p == 1 mod 6).

  ADMISSIBLE AT EVERY n: the class above survives every prime (G2c walks
  every prime under 400 at every n to 30), so no prime covers every
  residue, Dickson's conjecture applies and every index is conjecturally
  attained.

  THE EXCEPTION ZONE.  "q divides the value, so the value is composite"
  needs the value to EXCEED q.  The smallest value of index n is x less
  min_offset -- X - 1, m - 2^n, p(1), p, a(n) + 10 and k - 5^n -- so a sieve
  to q2 is valid from x - min_offset > q2; the engines refuse to run at or
  below that floor (doubling_search.k_floor) and the integers below are
  classified one at a time by brute force (prefix_hits).  The definition's
  own floor is x_min: X >= 3, m >= 2^n + 2, p(1) >= 3, p >= 2, a(n) >= 1
  and k >= 5^n + 2.

Gates in this file: G1 (every published term satisfies its definition, the
at-least ladders are monotone, each term's run is exactly its index unless
RUNS_PAST says how far past it runs, the frontier term's run stops at its
index, and every term lies in the class its forced primes pin it to where
the values exceed them), G1b (this project's own finds), G1c (every index is
the OEIS index: KNOWN rebuilt from the %S/%T and %O lines verbatim), G1d
(A068635 is A069179 less one on every published term, as its %Y line says),
G2 (the small terms re-derived exhaustively from the bare definition, as
first occurrences -- of at-least runs, or of exact ones on A341217), G2b
(the killed set by the walk, by the formula and by direct divisibility of
the values; its proved bound; the residue no odd prime kills; the nesting),
G2c (admissibility, and the forced primes equal to the theorem's at every n
to 30, every family).
"""

from functools import lru_cache as _lru_cache

from sympy import isprime, primerange

# ---------------------------------------------------------------- families

# `term`        the letter the OEIS NAME gives the term (X on A069179, m on
#               A066081, p(1) on A341217, p on A049500, k on A354456; a(n)
#               on A124116, whose name gives it no letter), under which the
#               evidence files carry it (CONVENTIONS.md "Naming in an
#               evidence file"); `index` the name's index letter (n; k on
#               A341217); `exp` the letter the name gives the exponent, or
#               on A341217 the chain position (k on A069179, j on A066081
#               and A341217, k on A049500 and A124116, i on A354456).
# `forms`       the condition in the name's own letters, for the evidence.
# `name`, `data`, `offset_line`, `revision`, `keywords`, `author`: the %N,
#               %S/%T, %O, %I, %K and %A lines VERBATIM from the OEIS export
#               (2026-10-26 for the first two, 2026-11-27 for the rest; an
#               e-mail address in an %A line is left out), which G1c
#               rebuilds every index from.
# `also`        derived entries a find settles for free.
# `shape`       "pairs" (the conditions come in twin pairs, minus first) or
#               "single" (one value per index).
# `runs`        "at_least" (a(n) satisfies index n; the ladder is monotone)
#               or "exact" (a(n)'s run reaches index n and not n + 1).
# `base`        the base of the powers in the forms.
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
                "also": ("A068635",),
                "shape": "pairs", "runs": "at_least", "base": 2},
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
                "also": (),
                "shape": "pairs", "runs": "at_least", "base": 2},
    "A341217": {"term": "p(1)", "index": "k", "exp": "j",
                "forms": "(p(1),p(1)+2), ..., (p(k),p(k)+2) pairs of twin "
                         "primes, where p(j+1) = 5*p(j)+4",
                "name": "a(k) is the lesser of the first pair of twin primes "
                        "that starts a chain of k pairs of twin primes "
                        "(p(1),p(1)+2), ..., (p(k),p(k)+2) where p(j+1) = "
                        "5*p(j)+4.",
                "data": "3,11,5,1720949,22362444257,57703877539769",
                "offset_line": "1,1",
                "revision": "#17 Jul 30 2022 23:58:23",
                "keywords": "nonn,more",
                "author": "J. M. Bergot and Robert Israel, Feb 06 2021",
                "frontier_by": "Martin Ehrenstein, Feb 2021 (a(5), a(6))",
                "comment": "a(5) > 10^8 if it exists.",
                "also": (),
                "shape": "pairs", "runs": "exact", "base": 5},
    "A049500": {"term": "p", "index": "n", "exp": "k",
                "forms": "p and p + 4^k, k = 1..n",
                "name": "Smallest prime p such that p + 4^k is also prime for "
                        "all k = 1, ..., n.",
                "data": "3,3,3,7,7,37,37,163,671353,13243063,5906322013,"
                        "12087247687,1523351345443,1523351345443,"
                        "23631302781703",
                "offset_line": "1,1",
                "revision": "#33 May 13 2025 00:55:20",
                "keywords": "nonn,more",
                "author": "Labos Elemer",
                "frontier_by": "Mikk Heidemaa, May 12 2025 (a(13)-a(15); "
                               "a(11)-a(12) Donovan Johnson, Dec 2009)",
                "comment": "All terms from a(4) satisfy p == 7 or 13 (mod "
                           "30); a(16) > 10^14. - Mikk Heidemaa, May 12 2025",
                "also": (),
                "shape": "single", "runs": "at_least", "base": 4},
    "A124116": {"term": "a(n)", "index": "n", "exp": "k",
                "forms": "a(n) + 10^k, 1 <= k <= n",
                "name": "a(n) is the smallest positive integer such that "
                        "a(n)+10^k is prime for 1 <= k <= n.",
                "data": "1,1,9,9,559,847,15127,54621,54621,5893321,"
                        "167459299,3595903759,3595903759,1040749968601,"
                        "688840705177051,430442854738298199",
                "offset_line": "1,3",
                "revision": "#23 Feb 12 2026 17:34:20",
                "keywords": "nonn,hard,more",
                "author": "Anton Vrba, Nov 28 2006",
                "frontier_by": "Jens Kruse Andersen, Sep 23 2022 (a(14)-"
                               "a(16); a(12)-a(13) Michael S. Branicky, Sep "
                               "2022)",
                "comment": "a(n) == 0 (mod 7) for n > 5.",
                "also": (),
                "shape": "single", "runs": "at_least", "base": 10},
    "A354456": {"term": "k", "index": "n", "exp": "i",
                "forms": "k - 5^i, i = 1..n",
                "name": "a(n) is the least number k such that k - 5^i is "
                        "prime for i = 1..n.",
                "data": "7,28,132,666,3234,17514,100674,501228,2062662,"
                        "211097334,2597411082,34473310284,214852200444,"
                        "394471192794",
                "offset_line": "1,1",
                "revision": "#23 May 31 2022 06:48:53",
                "keywords": "nonn,more",
                "author": "J. M. Bergot and Robert Israel, May 30 2022",
                "frontier_by": "David A. Corneth, May 30 2022 (a(11)-a(14))",
                "comment": "a(15) > 5*10^12. - David A. Corneth, May 30 2022",
                "also": (),
                "shape": "single", "runs": "at_least", "base": 5},
}

FA, FB = "A069179", "A066081"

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

# The indices the %S/%T lines carry (G1c).
DATA_INDICES = {fam: set(range(int(FAMILIES[fam]["offset_line"].split(",")[0]),
                               int(FAMILIES[fam]["offset_line"].split(",")[0])
                               + len(FAMILIES[fam]["data"].split(","))))
                for fam in FAMILIES}

# A PUBLISHED TERM WHOSE RUN PASSES ITS INDEX: {index: the index its run
# reaches}.  None on A069179 or A066081 (G1 reads every run exactly;
# A069179's a(6) has 64*a(6)+1 prime but 64*a(6)-1 composite, so its run in
# FORMS is exactly 12 with the minus form read first), none on A354456, and
# none on A341217 by its definition (exact runs).  On A049500 and A124116
# the at-least ladder repeats a term exactly where the run passes: A049500's
# a(1) = a(2) = a(3) = 3 (3, 7, 19, 67), a(4) = a(5) = 7, a(6) = a(7) = 37
# and a(13) = a(14) = 1523351345443; A124116's a(1) = a(2) = 1, a(3) = a(4)
# = 9, a(8) = a(9) = 54621 and a(12) = a(13) = 3595903759.  Measured
# 2026-11-27 and checked by G1 on every run.
RUNS_PAST = {fam: {} for fam in FAMILIES}
RUNS_PAST["A049500"] = {1: 3, 2: 3, 4: 5, 6: 7, 13: 14}
RUNS_PAST["A124116"] = {1: 2, 3: 4, 8: 9, 12: 13}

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
    """The letter the OEIS name gives the term: X, m, p(1), p, a(n), k."""
    return FAMILIES[family(fam)]["term"]


def exp_letter(fam):
    """The letter the OEIS name gives the exponent (k, j, i), or on A341217
    the chain position j."""
    return FAMILIES[family(fam)]["exp"]


def index_letter(fam):
    """The letter the OEIS name gives the index: n, or k on A341217."""
    return FAMILIES[family(fam)]["index"]


def shape(fam):
    """'pairs' or 'single'."""
    return FAMILIES[family(fam)]["shape"]


def exact(fam):
    """True on an EXACT-run entry (A341217): a(n)'s run reaches index n and
    not n + 1."""
    return FAMILIES[family(fam)]["runs"] == "exact"


def base(fam):
    return int(FAMILIES[family(fam)]["base"])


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


def _lead(fam):
    """Forms before the first index's: A049500's p itself."""
    return 1 if family(fam) == "A049500" else 0


def _per(fam):
    """Forms per index: two on the pair families, one on the others."""
    return 2 if shape(fam) == "pairs" else 1


def forms(fam, n):
    """The forms (a, b) of index n -- the condition a*x + b prime -- in RUN
    ORDER (module docstring): nforms(fam, n) of them."""
    fam, n = family(fam), int(n)
    if n < 1:
        raise ValueError(f"index {n} of {fam} imposes no condition")
    if fam == "A069179":
        return tuple((1 << k, s) for k in range(n) for s in (-1, 1))
    if fam == "A066081":
        return tuple((1, s * (1 << j)) for j in range(1, n + 1) for s in (-1, 1))
    if fam == "A341217":
        return tuple((5 ** i, 5 ** i + s) for i in range(n) for s in (-1, 1))
    if fam == "A049500":
        return ((1, 0),) + tuple((1, 4 ** k) for k in range(1, n + 1))
    if fam == "A124116":
        return tuple((1, 10 ** k) for k in range(1, n + 1))
    return tuple((1, -(5 ** i)) for i in range(1, n + 1))       # A354456


def nforms(fam, n):
    """How many forms index n has: 2n, n + 1 on A049500, n."""
    return _lead(fam) + _per(fam) * int(n)


def index_of(fam, run):
    """The OEIS index a run of `run` FORMS reaches: complete pairs on the
    pair families, the run less one on A049500, the run itself on A124116
    and A354456.  Below the first index it is 0 or -1 (nothing)."""
    return (int(run) - _lead(fam)) // _per(fam)


def pairs(run):
    """The pair families' index_of: complete pairs, run // 2."""
    return int(run) // 2


def settles(fam, run, known):
    """The OEIS indices a value whose run is `run` FORMS settles, given the
    indices `known` already settled (the literature and the finds): on an
    at-least family every index above the frontier up to the run's index;
    on an exact one the run's index alone, if it is still open."""
    fam = family(fam)
    r = index_of(fam, run)
    known = {int(m) for m in known}
    if exact(fam):
        return [r] if r >= offset(fam) and r not in known else []
    top = offset(fam) - 1
    while top + 1 in known:
        top += 1
    return list(range(top + 1, r + 1))


def form_exp(fam, i):
    """The exponent of form number i (0-based, run order) in the entry's
    letters: k = i // 2 on A069179, j = i // 2 + 1 on A066081 and (the
    chain position) A341217, k = i on A049500 (0 for p itself), k = i + 1
    on A124116 and i + 1 on A354456."""
    fam, i = family(fam), int(i)
    if fam == "A069179":
        return i // 2
    if shape(fam) == "pairs":
        return i // 2 + 1
    if fam == "A049500":
        return i
    return i + 1


def form_sign(fam, i):
    """-1 for the minus form of a pair (or a minus form), +1 otherwise."""
    fam, i = family(fam), int(i)
    if shape(fam) == "pairs":
        return -1 if i % 2 == 0 else 1
    return -1 if fam == "A354456" else 1


def form_text(fam, i):
    """The condition of form i in the entry's own letters: '2^3*X - 1' on
    A069179, 'm + 2^4' on A066081, 'p(3) = 25*p(1)+24' on A341217, 'p + 4^5'
    on A049500, 'a(n) + 10^7' on A124116, 'k - 5^3' on A354456."""
    fam = family(fam)
    e, s = form_exp(fam, i), form_sign(fam, i)
    t = letter(fam)
    if fam == "A069179":
        return f"2^{e}*{t} {'-' if s < 0 else '+'} 1"
    if fam == "A066081":
        return f"{t} {'-' if s < 0 else '+'} 2^{e}"
    if fam == "A341217":
        if e == 1:
            return "p(1)" if s < 0 else "p(1)+2"
        c = 5 ** (e - 1)
        return (f"p({e}) = {c}*p(1)+{c - 1}" if s < 0
                else f"p({e})+2 = {c}*p(1)+{c + 1}")
    if fam == "A049500":
        return "p" if e == 0 else f"p + 4^{e}"
    if fam == "A124116":
        return f"a(n) + 10^{e}"
    return f"k - 5^{e}"


def maxkills(fam, n):
    """The PROVED bound on how many residues one prime can kill at index n:
    one per form (module docstring)."""
    return nforms(fam, n)


def value(form, x):
    """a*x + b, in Python ints."""
    a, b = form
    return int(a) * int(x) + int(b)


def values(fam, x, n):
    """Every value the conditions of index n form at x, in run order."""
    return [value(f, x) for f in forms(fam, n)]


def x_min(fam, n):
    """The definition's own least candidate at index n: X >= 3, m >= 2^n +
    2, p(1) >= 3, p >= 2, a(n) >= 1, k >= 5^n + 2 (the smallest value at
    least 2)."""
    fam, n = family(fam), int(n)
    return {"A069179": 3, "A066081": (1 << n) + 2, "A341217": 3,
            "A049500": 2, "A124116": 1}.get(fam, 5 ** n + 2)


def min_offset(fam, n):
    """x less the SMALLEST value of index n: 1 (X - 1), 2^n (m - 2^n), 0
    (p(1); p), -10 (a(n) + 10), 5^n (k - 5^n).  A sieve to q2 is a proof
    from x > q2 + this."""
    fam, n = family(fam), int(n)
    return {"A069179": 1, "A066081": 1 << n, "A341217": 0, "A049500": 0,
            "A124116": -10}.get(fam, 5 ** n)


def run_length(fam, x, n):
    """The run of x against index n: the number of LEADING forms of index n
    (in run order) whose value is prime -- nforms when x satisfies the
    index.  Read with a larger n to see past an index (the ladders nest)."""
    fam, x = family(fam), int(x)
    r = 0
    for f in forms(fam, n):
        v = value(f, x)
        if v < 2 or not isprime(v):
            break
        r += 1
    return r


def is_term(fam, x, n):
    """x satisfies index n: every form's value is prime (and, on an exact
    family, the run stops there: not every form of index n + 1 is).  NOT
    the least-claim: that is a sweep's to make."""
    fam = family(fam)
    if exact(fam):
        return index_of(fam, run_length(fam, x, int(n) + 1)) == int(n)
    return run_length(fam, x, n) == nforms(fam, n)


def floor_x(fam, n):
    """The definition's own floor for a(n), INCLUSIVE: on an at-least family
    a(n - 1) itself when it is known (the ladder nests, and a(n - 1) is a(n)
    when its run reaches index n), else x_min(fam, n); on an exact family
    x_min always (a(n) may lie below a(n - 1))."""
    fam, n = family(fam), int(n)
    lo = x_min(fam, n)
    if n <= offset(fam) or exact(fam):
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


def _powers(q, b, e0, e1, signed):
    """{+-b^e mod q : e0 <= e < e1} (the + alone unless `signed`)."""
    seen = set()
    p = pow(b, e0, q)
    for _ in range(e0, e1):
        seen.add(p)
        if signed:
            seen.add((q - p) % q)
        p = (p * b) % q
    return seen


@_lru_cache(maxsize=None)
def w_formula(q, n, fam):
    """|K(q, S)| by the formula of the module docstring: the size of a set
    of signed powers of the base -- with the base's own primes counted from
    the forms that see them."""
    q, n, fam = int(q), int(n), family(fam)
    if fam in (FA, FB):
        return 1 if q == 2 else len(_powers(q, 2, 0, n, True))
    if fam == "A341217":
        if q == 2:
            return 1
        if q == 5:
            return 2                  # p(1) and p(1) + 2: the rest are +-1
        return len(_powers(q, 5, 0, n, True))
    if fam == "A049500":
        return 1 if q == 2 else 1 + len(_powers(q, 4, 1, n + 1, False))
    b = base(fam)
    if q == 2 or b % q == 0:
        return 1
    return len(_powers(q, b, 1, n + 1, False))


def subgroup_pm(q, b):
    """The subgroup <b, -1> of (Z/q)^* for a prime q not dividing b."""
    q = int(q)
    out = {1}
    frontier_ = [1]
    while frontier_:
        nxt = []
        for g in frontier_:
            for h in ((b * g) % q, (q - g) % q):
                if h not in out:
                    out.add(h)
                    nxt.append(h)
        frontier_ = nxt
    return out


def subgroup_two_minus_one(q):
    """The subgroup <2, -1> of (Z/q)^* for an odd prime q, as a set."""
    return subgroup_pm(q, 2)


def _order(b, q):
    """The multiplicative order of b mod a prime q not dividing it."""
    k, p = 1, b % q
    while p != 1:
        p = (p * b) % q
        k += 1
    return k


def forced_theorem(q, n, fam):
    """Is q forced at index n BY THE THEOREM of the module docstring."""
    q, n, fam = int(q), int(n), family(fam)
    if n < 1:
        return False
    if q == 2:
        return True
    if fam == "A049500":
        return q == 3
    b = base(fam)
    if b % q == 0:
        return False
    if shape(fam) == "pairs":
        return len(subgroup_pm(q, b)) == q - 1 and 2 * n >= q - 1
    return _order(b, q) == q - 1 and n >= q - 1


def forced_formula(fam, n, upto=128):
    """The forced primes by w_formula: every q < upto with w_formula = q - 1.
    G2c checks the walk and the theorem against it."""
    fam = family(fam)
    return [q for q in primerange(2, upto) if w_formula(q, n, fam) == q - 1]


def forced_primes(fam, n, upto=128):
    """The primes that leave exactly one residue class at index n, by the
    walk."""
    return [q for q in primerange(2, upto) if w(q, n, fam) == q - 1]


def forced_residue(q, n, fam):
    """The one class a forced prime leaves; raises if q is not forced."""
    free = sorted(set(range(int(q))) - set(forbidden_k_residues(q, n, fam)))
    if len(free) != 1:
        raise ValueError(f"{q} is not forced at index {n} of {fam}: it leaves "
                         f"{len(free)} classes")
    return free[0]


def admissible(fam, n):
    """(ok, q): ok unless some prime q has every residue killed at index n.
    A theorem here (module docstring), checked anyway on every prime up to
    the kill bound, the only ones that could be covered."""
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
    index n -- exactly, on an exact family -- by the bare definition, one
    integer at a time; None if there is none below hi.  The slowest thing
    in this project."""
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
# run read from the bare definition (a prime sieve over the values, sympy
# past the sieve), and the first occurrence of each index must be the
# published term -- of an at-least run, or of an exact one on A341217.
REGEN_X = {"A069179": 300_000, "A066081": 51_000_000, "A341217": 1_800_000,
           "A049500": 13_300_000, "A124116": 6_000_000,
           "A354456": 2_100_000}
# The sieve G2 builds stops here; a value past it is read by sympy, which
# only the few x still alive at that form ever reach.
G2_SIEVE = 1 << 26
# ... and the one-integer-at-a-time walk re-derives the terms below this.
G2_WALK = {"A069179": 10 ** 6, "A066081": 10 ** 6}
G2_WALK_DEFAULT = 2 * 10 ** 5


def g1_knowns_reproduce():
    """Every published term satisfies its definition; the at-least ladders
    are monotone; each term's run is exactly its index (or, where RUNS_PAST
    says, exactly the index it passes to); the frontier term's run stops at
    its index; and every term lies in the class its forced primes pin it to
    wherever the smallest value exceeds the prime."""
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
            # the run's index is exactly the term's (a run may carry part of
            # the next pair: a(1) = 4 of A069179 runs 3 forms: 3, 5, 7, then
            # 9), unless RUNS_PAST names how far it passes
            want = RUNS_PAST[fam].get(n, n)
            if index_of(fam, r) != want:
                return False, (f"G1 FAIL: {fam} a({n}) = {x} has run {r} forms "
                               f"= index {index_of(fam, r)}, expected exactly "
                               f"{want}")
            if exact(fam):
                if x < x_min(fam, n):
                    return False, f"G1 FAIL: {fam} a({n}) = {x} under the floor"
            elif x < prev or x < floor_x(fam, n):
                return False, f"G1 FAIL: {fam} a({n}) = {x} < a({n - 1}) = {prev}"
            for q in forced_primes(fam, n):
                # a forced prime pins x only once every value EXCEEDS it (the
                # smallest is x - min_offset): a(1) = 4 of A069179 has X - 1 = 3
                if x - min_offset(fam, n) > q and x % q != forced_residue(q, n, fam):
                    return False, (f"G1 FAIL: {fam} a({n}) = {x} is not in the "
                                   f"class {q} forces")
            prev = x
        top = max(known)
        if index_of(fam, run_length(fam, known[top], top + 1)) != top:
            return False, (f"G1 FAIL: {fam}: the condition after a({top})'s run "
                           f"holds at a({top})")
        nxt = forms(fam, top + 1)[nforms(fam, top):]
        past = sorted(RUNS_PAST[fam])
        parts.append(f"{fam} a(1)-a({top}) (the next "
                     + ("pair, " if len(nxt) == 2 else "condition, ")
                     + " and ".join(form_text(fam, nforms(fam, top) + i)
                                    for i in range(len(nxt)))
                     + f", fails at a({top})"
                     + (f"; runs past their index at a({'), a('.join(map(str, past))})"
                        if past else "")
                     + (", exact runs" if exact(fam) else "") + ")")
    return True, ("G1 ok: " + "; ".join(parts) + " -- every published term "
                  "satisfies its definition, the at-least ladders are "
                  "monotone, and every term lies in the class its forced "
                  "primes pin it to")


def g1b_finds_reproduce():
    """This project's finds, re-checked from the bare definition."""
    parts = []
    for fam in FAMILIES:
        found = FOUND[fam]
        if not found:
            continue
        for n in sorted(found):
            x = found[n]
            prev = term(fam, n - 1, missing=None) if not exact(fam) else None
            if (prev is not None and x < prev) or not is_term(fam, x, n):
                return False, (f"G1b FAIL: {fam} a({n}) = {x} does not "
                               f"satisfy index {n}"
                               + (f" at or above a({n - 1})" if prev else ""))
        parts.append(f"{fam} " + ", ".join(f"a({n})" for n in sorted(found)))
    if not parts:
        return True, ("G1b ok: no finds of this project entered yet -- the "
                      "gate re-checks each against the bare definition the "
                      "moment one is entered in FOUND")
    return True, "G1b ok: this project's finds " + "; ".join(parts)


# The forms of index 2 as each name states them (G1c).
_FORMS_2 = {"A069179": ((1, -1), (1, 1), (2, -1), (2, 1)),
            "A066081": ((1, -2), (1, 2), (1, -4), (1, 4)),
            "A341217": ((1, 0), (1, 2), (5, 4), (5, 6)),
            "A049500": ((1, 0), (1, 4), (1, 16)),
            "A124116": ((1, 10), (1, 100)),
            "A354456": ((1, -5), (1, -25))}


def g1c_every_index_is_the_oeis_index():
    """KNOWN is the %S/%T list keyed by the %O offset and nothing else; the
    frontier is the last datum; the open index has its form count; the forms
    of index 2 are the names'."""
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
        nf = nforms(fam, len(data) + 1)
        if nf != len(forms(fam, len(data) + 1)) or nf != (
                2 * (len(data) + 1) if shape(fam) == "pairs"
                else len(data) + 1 + (1 if fam == "A049500" else 0)):
            return False, f"G1c FAIL: {fam}'s open index has the wrong form count"
        for i, fm in enumerate(forms(fam, 3)):
            if value(fm, 10) != (fm[0] * 10 + fm[1]):
                return False, f"G1c FAIL: {fam}'s form list is out of order"
            if fam in (FA, FB) and form_sign(fam, i) != (1 if fm[1] > 0 else -1):
                return False, f"G1c FAIL: {fam}'s form list is out of order"
        if forms(fam, 2) != _FORMS_2[fam]:
            return False, f"G1c FAIL: {fam}'s forms of index 2 are not the name's"
        if index_of(fam, nf) != len(data) + 1 or index_of(fam, nf - 1) != len(data):
            return False, f"G1c FAIL: {fam}'s index_of is not the form count's inverse"
        rows.append(f"{fam} %O {f['offset_line']}: a(1)..a({len(data)}), open "
                    f"a({len(data) + 1}) with {nf} conditions")
    return True, "G1c ok: " + "; ".join(rows)


def g1d_derived_entry():
    """A068635 is A069179 less one on every published term, as its %Y line
    says: the smaller prime of the first twin pair of the chain."""
    d = DERIVED["A068635"]
    off = int(d["offset_line"].split(",")[0])
    data = {off + i: int(v) for i, v in enumerate(d["data"].split(","))}
    base_ = KNOWN[d["of"]]
    if set(data) != set(base_):
        return False, "G1d FAIL: A068635 and A069179 list different indices"
    for n, v in data.items():
        if rider_value("A068635", base_[n]) != v or not isprime(v) or not isprime(v + 2):
            return False, f"G1d FAIL: A068635 a({n}) = {v} is not A069179 a({n}) - 1"
    if d["from_n"] != 1 or d["offset_value"] != -1:
        return False, "G1d FAIL: the rider's rule is not 'less one from n = 1'"
    if any(FAMILIES[f]["also"] for f in FAMILIES if f != FA):
        return False, "G1d FAIL: a family other than A069179 carries a rider"
    return True, ("G1d ok: A068635's six data are A069179's less one, each the "
                  "smaller prime of a twin pair, so every A069179 find at "
                  "index n settles A068635(n) = X - 1; no other family has a "
                  "rider")


def _primes_below(m):
    """A sieve of the primes below m (bytearray; nothing clever)."""
    s = bytearray([1]) * m
    s[0:2] = b"\x00\x00"
    for p in range(2, int(m ** 0.5) + 1):
        if s[p]:
            s[p * p::p] = bytearray(len(range(p * p, m, p)))
    return s


def _alive(fs, xs, sv, lim):
    """The x in `xs` at which every form of `fs` is prime: the sieve `sv`
    below `lim`, sympy's isprime above it (only on what is still alive)."""
    import numpy as np
    alive = np.ones(xs.size, dtype=bool)
    for a, b in fs:
        idx = np.flatnonzero(alive)
        if not idx.size:
            break
        xa = xs[idx]
        top = a * int(xa[-1]) + b
        if top < lim:
            v = a * xa + b
            ok = v >= 2
            ok[ok] = sv[v[ok]]
        else:
            ok = np.array([isprime(a * int(x) + b) for x in xa.tolist()],
                          dtype=bool)
        alive[idx[~ok]] = False
    return alive


def g2_rederive_small():
    """Walk x from the definition's floor and read its run from the bare
    definition (a prime sieve over the values, sympy past it): the first x
    satisfying index n -- at least, or exactly on A341217 -- must be the
    published a(n) for every n it reaches, and no index occurs below the
    bound with no published term."""
    import numpy as np
    parts = []
    for fam in FAMILIES:
        top_x = REGEN_X[fam]
        want = {n: x for n, x in KNOWN[fam].items() if x < top_x}
        nmax = max(want)
        top_v = min(max(value(f, top_x) for f in forms(fam, nmax + 2)) + 2,
                    G2_SIEVE)
        sv = np.frombuffer(bytes(_primes_below(top_v)), dtype=np.uint8).astype(bool)
        first = {}
        # index by index from ITS OWN floor (x_min grows with n on A066081
        # and A354456: a(1) = 5 lies below the floor of index 5), in blocks:
        # every form of the index prime at x -- and on the exact family the
        # forms of the next index not all prime -- over the whole line
        for n in range(1, nmax + 2):
            fs = forms(fam, n)
            nxt = forms(fam, n + 1)
            lo = x_min(fam, n)
            for c0 in range(lo, top_x, 1 << 22):
                xs = np.arange(c0, min(c0 + (1 << 22), top_x), dtype=np.int64)
                alive = _alive(fs, xs, sv, top_v)
                if exact(fam) and alive.any():
                    idx = np.flatnonzero(alive)
                    more = _alive(nxt, xs[idx], sv, top_v)
                    alive[idx[more]] = False
                idx = np.flatnonzero(alive)
                if idx.size:
                    first[n] = int(xs[idx[0]])
                    break
        if any(first.get(n) != x for n, x in want.items()):
            return False, (f"G2 FAIL: {fam}: the first occurrences below {top_x} "
                           f"are {first}, published {want}")
        if any(n not in KNOWN[fam] for n in first):
            return False, (f"G2 FAIL: {fam}: an index occurs below {top_x} with "
                           f"no published term ({first})")
        walk = G2_WALK.get(fam, G2_WALK_DEFAULT)
        for n, x in want.items():
            # the one-at-a-time walk re-derives the small terms too (the
            # sieve above did the large ones; a 5e7 walk in Python is 90 s)
            if not is_term(fam, x, n) or (
                    x < walk and first_x(fam, n, lo=x_min(fam, n), hi=x + 1) != x):
                return False, f"G2 FAIL: {fam} a({n}) = {x} is not the first solution from x_min"
        parts.append(f"{fam} a(1)-a({nmax}) below {top_x:,} (and no a({nmax + 1}) "
                     f"there{'; exact runs' if exact(fam) else ''})")
    return True, ("G2 ok: " + "; ".join(parts) + " -- read from the definition "
                  "alone (a prime sieve over the values of every form, sympy "
                  "past it), each the first occurrence of its index, and no "
                  "unpublished index below the bound")


def _filters(fam):
    top = frontier(fam)
    return sorted({1, 2, 3, 4, 6, 9, top, top + 1, top + 3, top + 4})


# The residue no odd prime kills (other than the base's own), and the kill
# set mod 2, by the module docstring -- G2b's independent statement.
_SAFE = {"A069179": 0, "A066081": 0, "A341217": -1, "A049500": None,
         "A124116": 0, "A354456": 0}
_KILL2 = {"A069179": {1}, "A066081": {0}, "A341217": {0}, "A049500": {0},
          "A124116": {0}, "A354456": {1}}


def g2b_killed_set_three_ways():
    """K(q, S) by the residue walk, by the formula's size and by direct
    divisibility of the values, at every prime under 120 and a spread of
    filters, every family; the proved bound nforms holds; the safe residue
    is never killed by an odd prime that does not divide the base; K(q, n)
    is a subset of K(q, n + 1); and A069179's and A066081's kill sets have
    the same size at every odd prime."""
    checked = 0
    biggest = (0, 0, 0, "")
    for fam in FAMILIES:
        prev = {}
        b = base(fam)
        for n in _filters(fam):
            for q in primerange(2, 120):
                walk = set(forbidden_k_residues(q, n, fam))
                if len(walk) != w_formula(q, n, fam):
                    return False, (f"G2b FAIL: |K({q},{n},{fam})| is {len(walk)} by "
                                   f"the walk and {w_formula(q, n, fam)} by the formula")
                safe = _SAFE[fam]
                if q > 2 and b % q and safe is not None and safe % q in walk:
                    return False, (f"G2b FAIL: residue {safe % q} killed mod {q} "
                                   f"at {fam} n={n}")
                if q == 2 and walk != _KILL2[fam]:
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
            if w(q, n, FA) != w(q, n, FB):
                return False, f"G2b FAIL: the two entries' kill sets differ in size at q={q} n={n}"
    return True, (f"G2b ok: K(q, S) by the residue walk == direct divisibility "
                  f"of the values at all {checked} (q < 120, index, family), its "
                  f"size the formula's (signed powers of the base) every time, "
                  f"inside the proved bound nforms, the safe residue (0; -1 on "
                  f"A341217) never killed by an odd prime prime to the base, "
                  f"mod 2 the class X even, m odd, p(1) odd, p odd, a(n) odd, "
                  f"k even, K(q, n) a subset of K(q, n+1), and A069179's and "
                  f"A066081's sizes equal at every odd prime; the most a prime "
                  f"under 120 kills is {biggest[0]} residues (q = {biggest[1]}, "
                  f"{biggest[3]} n = {biggest[2]})")


# The class each forced prime leaves, by the module docstring (G2c), and the
# primes the theorem says are NEVER forced.
def _want_residue(fam, q):
    if fam == "A341217":
        return q - 1
    if q == 2:
        return {"A069179": 0, "A354456": 0}.get(fam, 1)
    if fam == "A049500":
        return 1
    return 0


_NEVER = {"A069179": (17, 31, 41, 43), "A066081": (17, 31, 41, 43),
          "A341217": (5, 13, 31), "A049500": (5, 7, 11, 13),
          "A124116": (3, 5, 11, 13), "A354456": (5, 11, 13, 19)}


def g2c_admissible_and_forced():
    """Every filter is admissible (w < q at every prime under 400) and the
    forced primes are EXACTLY the theorem's at every n to 30 on every
    family, equal to the formula's; the forced class is the docstring's
    (0 for the odd forced primes, -1 on A341217, 1 mod 3 on A049500; X
    even, m odd, p(1) odd, p odd, a(n) odd, k even); the primes the theorem
    excludes are never forced."""
    rows = []
    for fam in FAMILIES:
        shown = []
        for n in range(1, 31):
            # the walk of every prime under 400, once for this (family, n)
            walks = {q: forbidden_k_residues(q, n, fam) for q in primerange(2, 400)}
            for q, kq in walks.items():
                if len(kq) >= q:
                    return False, f"G2c FAIL: {fam} n={n}: q={q} kills every residue"
            got = [q for q, kq in walks.items() if len(kq) == q - 1]
            want = forced_formula(fam, n, upto=400)
            thm = [q for q in primerange(2, 400) if forced_theorem(q, n, fam)]
            if got != want or got != thm:
                return False, (f"G2c FAIL: {fam} forces {got} at n = {n}, the "
                               f"formula says {want}, the theorem {thm}")
            for q in got:
                free = sorted(set(range(q)) - set(walks[q]))
                if free != [_want_residue(fam, q)]:
                    return False, f"G2c FAIL: {fam} n={n}: {q} forces class {free}"
            if any(q in got for q in _NEVER[fam]):
                return False, f"G2c FAIL: {fam} n={n}: a never-forced prime is forced"
            ok, q = admissible(fam, n)
            if not ok:
                return False, f"G2c FAIL: {fam} is not admissible at n = {n} ({q})"
            if n in (frontier(fam) + 1, 10, 20):
                shown.append(f"n = {n}: {got}")
        rows.append(f"{fam} " + "; ".join(shown))
    return True, ("G2c ok: every filter is admissible at every prime under 400, "
                  "and the forced primes are exactly the theorem's (q = 2; the "
                  "odd q with <b, -1> the whole group and 2n >= q - 1 on the "
                  "pair families, b a primitive root and n >= q - 1 on A124116 "
                  "and A354456, 3 on A049500) and the formula's at every n to "
                  "30 on every family, each leaving the docstring's class: "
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
