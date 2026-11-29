"""doubling_search.py -- the CPU engine for the doubling ladders.

An independent fast implementation of the same mathematics as the GPU
engine, and the permanent other half of the parity gate.  It is independent
in three ways that matter:

  * shape: this engine marks arithmetic progressions into a DENSE array over
    the line and uses no wheel at all.  The GPU engine never materialises
    the line: it generates only the residues that survive a wheel and tests
    those against packed forbidden-residue tables, bailing out at the first
    kill.  A wheel bug on the GPU side therefore shows up as a parity
    failure rather than hiding inside a shared table.
  * arithmetic: plain Python `%` and numpy slice-strided kills, never the
    GPU's Barrett magic-multiply reduction.
  * construction: the killed set K(q, S) is built here by INVERTING each
    form -- q | a*x + b exactly when x == -b * a^-1 (mod q), one residue per
    form -- while the oracle walks every residue and evaluates the forms,
    and counts the set by the formula |{+-2^k : k < n}|.  G3 pins the
    construction against the oracle's walk at every prime under 300 and
    against a vectorised evaluation of every form at every residue on
    primes to 2^20.

If both engines agreed because they shared a subroutine, the parity gate
would be theatre.  They share the answer and nothing else.

Representation.  Candidates are Python integers here and (x, off) pairs on
the GPU -- x = base + off with base a host-side big int -- so no machine
word bounds the search (OPTIMIZATION.md 2.7, from the first commit).  x is
the engines' name for the term; the entries call it X (A069179), m
(A066081), p(1) (A341217), p (A049500), a(n) (A124116) and k (A354456), and
every surface a person reads uses those.

WHAT IS SWEPT.  ONE line per family: from the frontier term up on the
at-least ladders, from the definition's floor on the exact one (A341217;
doubling_reference).  The forced primes pin the term to ONE CLASS
x == r0 (mod unit) -- on A069179 and A066081, 2 and every odd prime q with
<2, -1> = (Z/q)^* and n >= (q - 1)/2 (unit 30030 from n = 6, 570,570 from
n = 9, 13,123,110 from n = 11), r0 = 0 on A069179 (X even) and r0 = unit /
2 on A066081 (m odd and 0 mod every odd forced prime); the other families'
units and classes are the reference's theorem (p(1) == -1 mod 462 at k = 7
of A341217, p == 1 mod 6 on A049500, a(n) == 119 mod 238 at n = 17 of
A124116, k == 0 mod 42 at n = 15 of A354456) -- and the machinery sweeps
the class x = r0 + unit*t while this engine marks the dense line knowing
nothing of r0 or unit, which is what makes the parity gate a check of the
forcing as well as of the sieve.  The unit is DERIVED per filter
(`forced_unit`, from the kill sets, and checked against the reference's
formula), and a unit whose primes are not all forced is refused
(`assert_unit`), because a unit is a coverage claim.

THE EXCEPTION ZONE.  A kill by q proves nothing unless the value exceeds q,
and the smallest value is x - min_offset: X - 1 on A069179, m - 2^n on
A066081, p(1) and p themselves, a(n) + 10, k - 5^n.  So the engines refuse
to run at or below x = q2 + min_offset (k_floor) and the integers below are
classified one at a time (prefix_hits).  Every at-least campaign opens far
above it; A341217's starts at its floor and covers the zone first.

Primality note.  huntlib's Miller-Rabin is DETERMINISTIC below
MR_VALID_BELOW = 3.317e24, and the largest value of index n is 2^(n-1)*X + 1
or m + 2^n: the PROOF CROSSING k_proof(n, F) is 6.5e21 at n = 10 of A069179
and 3.3e24 on A066081, so a campaign at the day-long filter classifies on a
thirteen-base strong probable-prime chain past it, which can only lengthen
a run, never hide one, and a discovery is proved by CERTIFICATE: on A069179
every value N = 2^k*X +- 1 has N -+ 1 = 2^k*X, completely factored by one
factorization of X (BLS75 Theorem 1 on the plus forms, Theorem 15 on the
minus forms); on A066081 the values m +- 2^j are structureless and
huntlib's bounded search on N -+ 1 proves them (28 digits at the day-long
filter; the launcher's certificate drill measures the route at the
ceiling).  On A341217 every value N = 5^(j-1)*(p(1)+1) -+ 1 has N +- 1 =
5^(j-1)*(p(1)+1), so one factorization of p(1) + 1 proves a run the way one
of X does on A069179; the values of A049500, A124116 and A354456 are
structureless and go to the bounded search.  The ceiling on the term is
huntlib's K_CEIL = 1e40.  What ends a family is the GPU tail's residue
list, which must hold every residue one prime can kill -- one per form --
through n_max = 64 on the pair families, 127 on A049500 and 128 on A124116
and A354456.

Gates here: G3 (constructed killed set == oracle divisibility, both
directions, every family, in x space and in class space, and == a
vectorised form walk on large primes; a unit that is not forced -- or not
squarefree -- is refused), G4 (CPU survivors == the oracle's definition of a
survivor on populated windows), G5 (the CPU engine finds published terms of
every family end-to-end as FIRST occurrences from their floors, inclusive),
G6 (engine run lengths == sympy BPSW), G10 (numeric hygiene: the crossing
tight to one x at every index, the ceiling from huntlib, the last index the
engine can express).
"""

import math
import pathlib as _pathlib
import sys as _sys
from functools import lru_cache as _lru_cache

import numpy as np
from sympy import primerange

_sys.path.insert(0, str(_pathlib.Path(__file__).resolve().parents[1]))
from huntlib import ceiling as _ceiling                        # noqa: E402
from huntlib import shutdown as _shutdown                      # noqa: E402
from huntlib.primes import MR_VALID_BELOW, mr_is_prime         # noqa: E402
from doubling_reference import (FAMILIES, FOUND, KNOWN, exact,   # noqa: E402
                                family, floor_x, forbidden_k_residues,
                                forced_formula, forms, frontier,
                                index_of, maxkills, min_offset, nforms,
                                run_length as oracle_run_length,
                                value, values, w, w_formula, x_min)

Q2_DEFAULT = 65536           # sieve depth (primes the engines test)

# The largest prime the forcing search runs over.  A forced prime q needs
# n >= (q - 1)/2 on the pair families and n >= q - 1 on the single ones
# (doubling_reference), and the last indices are 64 and 128 (below), so no
# prime past 130 is ever forced here.
UNIT_UPTO = 140

# THE CEILING ON THE TERM: huntlib's, MEASURED for this project's shape (the
# launcher's certificate drill proves values of a term at 1e40 on every
# route the project uses).  EXCLUSIVE.
K_CEIL = _ceiling.K_CEIL

# THE LAST FILTER THE ENGINE CAN EXPRESS.  The GPU tail keeps the killed
# residues of each prime in a list of at most doubling_gpu.NRES_MAX slots,
# and a prime can kill up to maxkills(F, n) = 2n residues, so the last index
# is the largest n with 2n <= NRES_MAX (G10 pins the constants to each
# other).  The engine sizes its list from the primes it actually holds
# (doubling_gpu), so the bound is the guarantee and not the cost.
NRES_MAX = 128


def n_max(fam):
    """The largest index n whose proved kill bound fits NRES_MAX: 64 on the
    pair families, 127 on A049500, 128 on A124116 and A354456."""
    fam = family(fam)
    n = 1
    while maxkills(fam, n + 1) <= NRES_MAX:
        n += 1
    return n


def _max_value(fam, n, x):
    return max(values(fam, x, n))


def k_proof(n, fam):
    """Where the CLASSIFICATION stops being a proof at index n: the least x
    whose largest value reaches the deterministic Miller-Rabin bound.
    EXCLUSIVE: k_proof - 1 is the largest x whose every value stays under
    it (G10 pins both halves).  Every form is increasing in x, so the
    largest value is monotone and a bisection finds the crossing."""
    fam, n = family(fam), max(int(n), 1)
    lo, hi = 2, 2
    while _max_value(fam, n, hi) < MR_VALID_BELOW:
        hi *= 2
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if _max_value(fam, n, mid) < MR_VALID_BELOW:
            lo = mid
        else:
            hi = mid
    return hi


def k_ceil(n, fam):
    """The enforced ceiling on the term, every family: K_CEIL.  EXCLUSIVE."""
    family(fam)
    int(n)
    return K_CEIL


def k_floor(q2, n, fam):
    """The largest x the engines will NOT sweep (EXCLUSIVE floor).

    A kill by q is only a proof of compositeness when the value EXCEEDS q.
    The smallest value at index n is x - min_offset (X - 1; m - 2^n), so a
    sieve to q2 is valid from the first x with x - min_offset > q2: the
    floor is q2 + min_offset.
    """
    return int(q2) + min_offset(fam, n)


def zone(q2, n, fam):
    """(lo, hi) INCLUSIVE: the integers between the definition's floor and
    the engine's that a sweep at depth q2 must cover by brute force."""
    lo, hi = floor_x(fam, n), k_floor(q2, n, fam)
    return (lo, hi) if lo <= hi else None


# ---------------------------------------------- the killed set, by inversion

@_lru_cache(maxsize=None)
def _xkills(q, n, fam):
    """K(q, S): the residue each form kills, by inverting the form -- x ==
    -b * a^-1 (mod q) where q does not divide a; a form with q | a kills
    nothing (its value is == b, never 0 here) or everything (b == 0 mod q,
    which no form here has)."""
    q = int(q)
    out = set()
    for a, b in forms(fam, n):
        if a % q == 0:
            if b % q == 0:
                return frozenset(range(q))
            continue
        out.add((-b * pow(a, -1, q)) % q)
    return frozenset(out)


def w_fast(q, n, fam):
    """|K(q, S)| by the construction (G3 proves it equal to the walk's and to
    the formula's)."""
    return len(_xkills(int(q), int(n), family(fam)))


def killed_residues(q, n, fam, unit=1, r0=None):
    """K(q, S): the residues of x that some form of index n makes
    divisible by q, by inversion (module docstring).

    CLASS SPACE.  The forced primes pin x to ONE class, x == r0 (mod unit)
    (`unit_residue`), so the GPU engine sweeps t with x = r0 + unit*t, and
    the residues of t that q kills are those of x carried through the map:
    t == (k - r0) * unit^-1 (mod q) for each killed k, q not dividing unit.
    A prime OF the unit kills no t at all -- the class was chosen so that it
    cannot -- and returns the empty list.  The map is a bijection of Z/q, so
    the sizes, hence the survival curve and the wheel counts, are unchanged
    (G3 pins this against the x-space set).

    An EXPLICIT class `r0` (one of `split_classes`: the unit then holds a
    prime that keeps several classes, each swept as its own line) is the
    same map at that residue; `assert_class` has checked it is admissible.
    """
    unit = int(unit)
    if unit % q == 0:
        return []
    ks = _xkills(int(q), int(n), family(fam))
    if unit == 1:
        return sorted(ks)
    r = unit_residue(n, fam, unit) if r0 is None else int(r0)
    inv = pow(unit, -1, q)
    return sorted({((k - r) * inv) % q for k in ks})


def _free(q, n, fam):
    """The residues of x mod q that no form kills."""
    return sorted(set(range(q)) - _xkills(int(q), int(n), family(fam)))


def forced_unit(n, fam, upto=UNIT_UPTO):
    """The product of the primes FORCED at index n -- those q that leave x
    exactly one residue class.  Derived per filter from the kill sets and
    never stored (a unit is a coverage claim), and REQUIRED to equal the
    reference's formula: a disagreement is an engine bug and raises."""
    u = 1
    got = []
    for q in primerange(2, upto):
        if len(_free(q, n, fam)) == 1:
            u *= q
            got.append(q)
    if got != forced_formula(fam, n, upto=upto):
        raise ArithmeticError(f"the kill sets force {got} at index {n} of "
                              f"{fam}; the theorem says "
                              f"{forced_formula(fam, n, upto=upto)}")
    return u


def unit_residue(n, fam, unit):
    """r with x == r (mod unit) for every x that survives the primes of
    `unit` -- the CRT of their single free classes.  0 <= r < unit: 0 on
    A069179, unit / 2 on A066081 (odd, and 0 mod every odd forced prime)."""
    return _unit_residue(int(n), family(fam), int(unit))


@_lru_cache(maxsize=None)
def _unit_residue(n, fam, unit):
    unit = assert_unit(n, fam, unit)
    r, m = 0, 1
    for q in primerange(2, UNIT_UPTO):
        if unit % q == 0:
            a = _free(q, n, fam)[0]
            r, m = r + m * (((a - r) * pow(m, -1, q)) % q), m * q
    return r


def forced_class(n, fam, upto=UNIT_UPTO):
    """(r, u): the class x == r (mod u) the forced primes pin x to."""
    u = forced_unit(n, fam, upto)
    return unit_residue(n, fam, u), u


def _assert_unit_shape(n, fam, unit):
    """The part of `assert_unit` that is about the integer alone: positive,
    squarefree, every prime factor under UNIT_UPTO."""
    unit = int(unit)
    if unit < 1:
        raise ValueError(f"unit {unit} is not a positive integer")
    rest = unit
    for q in primerange(2, UNIT_UPTO):
        if unit % (q * q) == 0:
            raise ValueError(
                f"unit {unit} is not squarefree: forcing pins x mod {q}, "
                f"never mod {q * q}")
        while rest % q == 0:
            rest //= q
    if rest != 1:
        raise ValueError(f"unit {unit} has a prime factor above {UNIT_UPTO}, "
                         f"which nothing forces")
    return unit


def assert_unit(n, fam, unit):
    """Raise unless `unit` is SQUAREFREE and every prime factor of it is
    forced at index n.

    A unit that is not forced is a COVERAGE bug, not an inefficiency: an
    engine sweeping x = r + unit*t never looks at the other classes, and if
    a prime of the unit leaves two classes free it has silently dropped one
    of them.  So the check is against the definition -- exactly one free
    class per prime of the unit -- and it raises.  A unit holding a SPLIT
    prime (several classes, every one of them swept) goes through
    `assert_class` with its residue instead; this guard stays strict.
    """
    fam = family(fam)
    unit = _assert_unit_shape(n, fam, unit)
    for q in primerange(2, UNIT_UPTO):
        if unit % q == 0 and len(_free(q, n, fam)) != 1:
            raise ValueError(
                f"unit {unit} is not admissible at index {n} of {fam}: {q} "
                f"leaves {len(_free(q, n, fam))} residue classes free there, "
                f"not 1, so an engine sweeping x = r + {unit}*t would skip "
                f"line it claims to cover; the largest admissible unit here "
                f"is {forced_unit(n, fam)}")
    return unit


def split_classes(n, fam, unit):
    """EVERY residue r (mod unit) a term of index n can lie in, sorted: the
    CRT of one free class per prime of `unit` -- a single residue (the
    forced class, `unit_residue`) when every prime of the unit is forced,
    and the product of the free counts when a prime of the unit is SPLIT
    (23 keeps 3 of its classes at n = 10, so 570,570 * 23 holds three).
    The list is the coverage claim of a campaign that sweeps the classes
    one by one: the union of the classes is exactly the admissible set,
    which G24 checks by walking every residue of the unit.
    """
    fam = family(fam)
    unit = _assert_unit_shape(n, fam, unit)
    out, m = [0], 1
    for q in primerange(2, UNIT_UPTO):
        if unit % q:
            continue
        frees = _free(q, n, fam)
        if not frees:
            raise ValueError(f"{q} kills every residue at index {n} of {fam}")
        inv = pow(m, -1, q)
        out = [r + m * (((a - r) * inv) % q) for r in out for a in frees]
        m *= q
    return sorted(out)


def assert_class(n, fam, unit, r0):
    """Raise unless x == r0 (mod unit) is an ADMISSIBLE class at index n:
    the unit squarefree with every prime under UNIT_UPTO, and r0 free at
    every prime of it -- so an engine sweeping x = r0 + unit*t skips no
    candidate of its class and claims no other.  Returns (unit, r0).  The
    forced class passes too (its residue is free at every unit prime); what
    this does NOT check is that the classes together cover the admissible
    set -- that is `split_classes`' list, and the campaign sweeps all of it.
    """
    fam = family(fam)
    unit = _assert_unit_shape(n, fam, unit)
    r0 = int(r0)
    if not 0 <= r0 < unit:
        raise ValueError(f"class residue {r0} is not in [0, {unit})")
    for q in primerange(2, UNIT_UPTO):
        if unit % q == 0 and (r0 % q) not in _free(q, n, fam):
            raise ValueError(
                f"class {r0} (mod {unit}) is killed by {q} at index {n} of "
                f"{fam}: {r0 % q} is not among its free residues "
                f"{_free(q, n, fam)}")
    return unit, r0


# ------------------------------------------------------------- classify

def run_length_fast(fam, x, n):
    """The oracle's run_length with huntlib's Miller-Rabin (a strong
    probable-prime chain past the proof crossing): the leading forms of
    index n whose value is prime."""
    fam, x = family(fam), int(x)
    r = 0
    for f in forms(fam, n):
        v = value(f, x)
        if v < 2 or not mr_is_prime(v):
            break
        r += 1
    return r


def fermat2(N):
    """2^(N-1) == 1 (mod N) for odd N > 2; N == 2 passes, everything else
    fails -- the device Fermat stage's test, in Python ints (G23)."""
    N = int(N)
    if N < 3 or N % 2 == 0:
        return N == 2
    return pow(2, N - 1, N) == 1


def fermat_lead(fam, x, n, T):
    """True when the leading T forms of index n all pass fermat2 at x.
    What the device Fermat stage emits, and a superset of every x whose
    leading T forms are prime (a failed Fermat test is a proof of
    compositeness)."""
    fam, x = family(fam), int(x)
    for f in forms(fam, n)[:int(T)]:
        if not fermat2(value(f, x)):
            return False
    return True


def prefix_hits(fam, n, q2, floor=1, read_n=None):
    """[(x, run)] over the exception zone of index n at depth q2 -- every
    integer between the definition's floor and the engine's with a run of
    at least `floor` FORMS -- by huntlib's chain (the oracle's own
    prefix_hits is the sympy version).  The walk is the forced class PLUS
    the integers below the point where the forced primes bind (the smallest
    value <= the prime), so nothing in the zone is skipped: A069179's a(1)
    = 4 is 1 mod 3 where 3 is forced, because X - 1 = 3 is the prime
    itself."""
    fam = family(fam)
    z = zone(q2, n, fam)
    if z is None:
        return []
    lo, hi = z
    read_n = int(n) if read_n is None else max(int(read_n), int(n))
    r0, u = forced_class(n, fam)
    out = []
    top_q = max([q for q in primerange(2, UNIT_UPTO) if u % q == 0], default=1)
    off = min_offset(fam, n)
    for x in range(lo, hi + 1):
        if x - off > top_q and x % u != r0:
            continue
        r = run_length_fast(fam, x, read_n)
        if r >= floor:
            out.append((x, r))
    return sorted(out)


class CpuEngine:
    """Segmented sieve over the dense line, no wheel.

    With `unit` > 1 (the forced unit of the filter, or a divisor of it) the
    dense line is the t line of the class x = r0 + unit*t, marked with the
    CLASS-SPACE kill sets (killed_residues with the unit), and the
    survivors come back as x.  The units here reach 1.3e7 (n = 11), where a
    window of a few million t is 1e13 of x and no dense x line is
    affordable; G9 compares the GPU's class-space stream against this one
    there, and against the x-space engine (unit 1) everywhere a dense x
    line fits.
    """

    def __init__(self, n, fam, q2=Q2_DEFAULT, unit=1, r0=None):
        self.n = int(n)
        self.fam = family(fam)
        self.q2 = q2
        if r0 is None:
            self.unit = assert_unit(self.n, self.fam, unit)
            self.r0 = unit_residue(self.n, self.fam, self.unit) if self.unit > 1 else 0
        else:
            # an EXPLICIT class of a unit holding a split prime
            self.unit, self.r0 = assert_class(self.n, self.fam, unit, r0)
        self.primes = list(primerange(2, q2 + 1))
        self.table = {q: killed_residues(q, n, self.fam, self.unit, self.r0)
                      for q in self.primes}
        self.marks_per_k = sum(len(v) / q for q, v in self.table.items())

    # ---------------------------------------------------------------- sieve
    def survivors(self, k_lo, k_hi, block=1 << 22):
        """Yield lists of the x in [k_lo, k_hi) that no prime q <= q2 kills.

        The bounds are checked EAGERLY, here, and the generator is a separate
        function -- a `yield` anywhere in this body would defer every check
        to the first `next()`.
        """
        if k_hi > k_ceil(self.n, self.fam):
            raise ValueError(f"x {k_hi} past the enforced ceiling "
                             f"{k_ceil(self.n, self.fam)}")
        if k_lo <= k_floor(self.q2, self.n, self.fam):
            raise ValueError(
                f"engines refuse to run at or below "
                f"{k_floor(self.q2, self.n, self.fam)}: a kill by q <= q2 = "
                f"{self.q2} is only a proof of compositeness once the value "
                f"exceeds q, and the smallest value is x - "
                f"{min_offset(self.fam, self.n)}")
        return self._survivors(k_lo, k_hi, block)

    def _survivors(self, k_lo, k_hi, block):
        u, r0 = self.unit, self.r0
        # the t range of the class inside [k_lo, k_hi): the least t with
        # r0 + u*t >= k_lo, up to but excluding the least with r0 + u*t >= k_hi
        t0 = -((r0 - int(k_lo)) // u)
        t_end = -((r0 - int(k_hi)) // u)
        while t0 < t_end:
            t1 = min(t0 + block, t_end)
            alive = np.ones(t1 - t0, dtype=bool)
            for q in self.primes:
                for v in self.table[q]:
                    first = (v - t0) % q
                    if first < alive.size:
                        alive[first::q] = False
            idx = np.nonzero(alive)[0]
            if idx.size:
                # Python ints, not u64: this engine is the parity reference
                # for a range that runs past 2^64.
                yield [r0 + u * (t0 + int(i)) for i in idx]
            t0 = t1

    def survives(self, k):
        """The same decision, one candidate at a time, in Python ints."""
        k = int(k)
        if (k - self.r0) % self.unit:
            return False
        t = (k - self.r0) // self.unit
        return all(t % q not in st for q, st in self._sets().items())

    def _sets(self):
        if not hasattr(self, "_frozen"):
            self._frozen = {q: frozenset(v) for q, v in self.table.items()}
        return self._frozen

    # ------------------------------------------------------------ classify
    def run_length(self, k, read_n=None):
        """The run of x = k against this filter (or against `read_n`, to
        read past it), with huntlib's chain."""
        n = self.n if read_n is None else max(int(read_n), self.n)
        return run_length_fast(self.fam, k, n)

    def hunt(self, k_lo, k_hi, read_n=None):
        """[(x, run)] for every survivor whose run reaches the filter's."""
        out = []
        for chunk in self.survivors(k_lo, k_hi):
            for k in chunk:
                r = self.run_length(int(k), read_n=read_n)
                if r >= nforms(self.fam, self.n):
                    out.append((int(k), r))
        return out


# --------------------------------- gates -----------------------------------

def _filters(fam):
    """A spread of filters, always including the open ones."""
    top = frontier(fam) + 1
    return sorted({1, 3, 4, 5, 8, top - 1, top, top + 1, top + 2, top + 4})


# Primes in (4096, 2^20] that G3 checks against a vectorised form walk: ones
# where 2 has a small order (so the kill set folds up: 2^k mod q cycles) and
# a spread of ordinary ones.  G3 checks that each is prime.
G3_BIG = (4099, 8191, 9241, 65537, 131071, 262657, 524287, 1048573, 1048583)


def _brute_kills(q, n, fam):
    """K(q, S) by evaluating every form at every residue with numpy (G3's
    large-prime leg): a*x + b modulo q, no inversions."""
    x = np.arange(q, dtype=np.int64)
    dead = np.zeros(q, dtype=bool)
    for a, b in forms(fam, n):
        v = ((a % q) * x + (b % q)) % q
        dead |= v == 0
    return set(np.nonzero(dead)[0].tolist())


# THE FORCED CLASSES the campaigns run in, per family and filter (G3 checks
# the engine's against these: the unit by the theorem, r0 = 0 on A069179,
# unit / 2 on A066081, unit - 1 on A341217 (p(1) + 1 == 0), 1 mod 6 on
# A049500, odd and 0 mod the odd forced primes on A124116, 0 on A354456).
_WANT_CLASSES = {
    "A069179": {(0, 6), (0, 30), (0, 210), (0, 2310), (0, 30030), (0, 570570),
                (0, 13123110)},
    "A066081": {(3, 6), (15, 30), (105, 210), (1155, 2310), (15015, 30030),
                (285285, 570570), (6561555, 13123110)},
    "A341217": {(5, 6), (41, 42), (461, 462), (7853, 7854), (149225, 149226),
                (3432197, 3432198)},
    "A049500": {(1, 6)},
    "A124116": {(1, 2), (7, 14), (119, 238), (2261, 4522)},
    "A354456": {(0, 2), (0, 6), (0, 42), (0, 714)},
}


def g3_table_matches_divisibility():
    """The constructed killed set must equal direct divisibility, BOTH ways,
    for every family; the inversion construction must equal a vectorised
    form walk on large primes; the class-space sets must map back exactly;
    and every unit but the forced one is refused."""
    checked = 0
    for fam in FAMILIES:
        for n in _filters(fam):
            fs = forms(fam, n)
            for q in primerange(2, 300):
                built = set(killed_residues(q, n, fam))
                direct = set(forbidden_k_residues(q, n, fam))
                if built != direct:
                    return False, (f"G3 FAIL: {fam} n={n} q={q} "
                                   f"built={sorted(built)} direct={sorted(direct)}")
                if (len(built) != w(q, n, fam) or len(built) != w_fast(q, n, fam)
                        or len(built) != w_formula(q, n, fam)):
                    return False, f"G3 FAIL: {fam} n={n} q={q}: |K| disagrees"
                for u in built:                 # and the kill is a real kill
                    if not any(value(f, u) % q == 0 for f in fs):
                        return False, (f"G3 FAIL: {fam} n={n} q={q} residue "
                                       f"{u} kills nothing")
                checked += 1
    big = 0
    most = (0, 0, 0, "")
    if not all(mr_is_prime(q) for q in G3_BIG):
        return False, "G3 FAIL: a large test modulus is not prime"
    for fam in FAMILIES:
        for n in (frontier(fam) + 1, 10, 11, 20):
            for q in G3_BIG:
                built = set(killed_residues(q, n, fam))
                brute = _brute_kills(q, n, fam)
                if built != brute or w_fast(q, n, fam) != len(brute):
                    return False, (f"G3 FAIL: {fam} n={n} q={q}: the inversion "
                                   f"construction holds {len(built)} "
                                   f"residues, the form walk {len(brute)}")
                most = max(most, (len(built), q, n, fam))
                big += 1
    # CLASS SPACE: the t residues q kills, mapped back through
    # x = r + unit*t, must be exactly the x residues q kills -- both
    # directions, same size; a prime of the unit kills no t at all; and the
    # class is what the ORACLE says survives.
    cls, classes = 0, {}
    for fam in FAMILIES:
        for n in sorted(set(_filters(fam)) | {11}):
            unit = forced_unit(n, fam)
            r = unit_residue(n, fam, unit)
            classes.setdefault(fam, set()).add((r, unit))
            # the oracle's walk of each unit prime, once (not once an x)
            walks = {q: set(forbidden_k_residues(q, n, fam))
                     for q in primerange(2, UNIT_UPTO) if unit % q == 0}
            free = [x for x in range(unit) if all(
                x % q not in kq for q, kq in walks.items())] if unit < 10 ** 6 else [r]
            if free != [r]:
                return False, (f"G3 FAIL: {fam} n={n}: the oracle leaves the "
                               f"classes {free} mod {unit} free, the engine "
                               f"sweeps {r}")
            if unit >= 10 ** 6 and any(
                    (r % q) in forbidden_k_residues(q, n, fam)
                    for q in primerange(2, UNIT_UPTO) if unit % q == 0):
                return False, f"G3 FAIL: {fam} n={n}: r0 = {r} is killed by a unit prime"
            for q in primerange(2, 300):
                kt = killed_residues(q, n, fam, unit)
                direct = set(forbidden_k_residues(q, n, fam))
                if unit % q == 0:
                    if kt:
                        return False, (f"G3 FAIL: {fam} n={n}: q={q} divides "
                                       f"the unit but kills {kt}")
                    continue
                back = {(r + unit * t) % q for t in kt}
                if back != direct or len(kt) != len(direct):
                    return False, (f"G3 FAIL: {fam} n={n} unit {unit} q={q}: "
                                   f"class-space kills map to {sorted(back)}, "
                                   f"x-space kills are {sorted(direct)}")
                cls += 1
    for fam in FAMILIES:
        if not classes[fam] <= _WANT_CLASSES[fam]:
            return False, (f"G3 FAIL: {fam}'s forced classes are {classes[fam]}, "
                           f"not among {_WANT_CLASSES[fam]}")
    for fam, units in ((("A069179", "A066081"), ((6, 30030), (9, 570570),
                                                 (10, 570570), (11, 13123110))),
                       (("A341217",), ((7, 462), (8, 7854), (10, 149226))),
                       (("A049500",), ((16, 6), (20, 6))),
                       (("A124116",), ((17, 238), (18, 4522), (21, 4522))),
                       (("A354456",), ((15, 42), (16, 714), (20, 714)))):
        for f in fam:
            for n_, want_u in units:
                if forced_unit(n_, f) != want_u:
                    return False, f"G3 FAIL: {f} n={n_} forces {forced_unit(n_, f)}"
    refused = 0
    for fam in FAMILIES:
        n = frontier(fam) + 1
        u = forced_unit(n, fam)
        for unit in (17 * u, 4, 2 * u, 67, 23 * u, 41, 31):
            try:
                assert_unit(n, fam, unit)
                return False, f"G3 FAIL: unit {unit} accepted for {fam} n={n}"
            except ValueError:
                refused += 1
    opens = "; ".join("%s n = %d x == %d (mod %d)" % ((fam, n) + forced_class(n, fam))
                      for fam, n in [(f, frontier(f) + 1) for f in FAMILIES]
                      + [("A069179", 10), ("A066081", 11)])
    return True, (f"G3 ok: the inversion K(q, S) == direct divisibility in "
                  f"both directions at all {checked} (q < 300, index, family), "
                  f"with |K| equal to the walk's and the formula's; == a "
                  f"vectorised form walk at {big} (q, index, family) on primes "
                  f"to 2^20 (the most: {most[0]} residues at q = {most[1]}, "
                  f"{most[3]} n = {most[2]}); in class space ({cls} cases) the "
                  f"t kills map back exactly through x = r0 + unit*t, the "
                  f"unit's own primes kill nothing, and r0 is the one class the "
                  f"oracle leaves free -- {opens}; {refused} inadmissible units "
                  f"refused")


def g4_cpu_matches_oracle():
    """CPU survivor set == the oracle's, on populated windows, every family,
    from small filters to each open index and past it."""
    checks = 0
    windows = []
    for fam in FAMILIES:
        top = frontier(fam) + 1
        # (family, n, q2, k_lo, span in t, unit): the dense x line at the
        # low filters; at the strong ones (the primes to 31 keep 1e-9 of x
        # at n = 10) the dense t line of the forced class, which is what the
        # campaign's parity gate compares the device against
        windows += [(fam, 3, 128, 70_000, 400_000, 1),
                    (fam, top, 64, 5 * 10 ** 12, 1_000_000, forced_unit(top, fam))]
        if fam in ("A069179", "A066081"):
            windows += [(fam, 5, 64, 2_000_000, 4_000_000, 1),
                        (fam, 10, 64, 10 ** 15, 1_000_000, 570570),
                        (fam, 12, 64, 10 ** 15, 1_000_000, 13123110)]
        else:
            # the other bases' n = 3 windows hold 57 to 7,658 survivors
            # already; their n = 5 windows cost 2-3 s of oracle each and
            # test nothing the n = 3 one does not (measured 2026-11-27)
            windows += [(fam, top + 2, 64, 10 ** 15, 1_000_000,
                         forced_unit(top + 2, fam))]
    for fam, n, q2, k_lo, span, unit in windows:
        eng = CpuEngine(n, fam, q2=q2, unit=unit)
        r0 = eng.r0
        # the t range the engine covers inside [k_lo, k_lo + span*unit)
        k_hi = k_lo + span * unit
        got = set()
        for chunk in eng.survivors(k_lo, k_hi):
            got.update(int(x) for x in chunk)
        smalls = list(primerange(2, q2 + 1))
        want = set()
        fs = forms(fam, n)
        t0 = -((r0 - int(k_lo)) // unit)
        t_end = -((r0 - int(k_hi)) // unit)
        # every value of every form, tested for divisibility at every residue
        # of every prime (a*x + b mod q depends on x mod q alone), then read
        # at each x's residue: one gather a prime where a pass a form was 20
        # s of the battery once the other bases joined (2026-11-27)
        dead = {}
        for q in smalls:
            rr = np.arange(q, dtype=np.int64)
            d = np.zeros(q, dtype=bool)
            for a, b in fs:
                d |= ((a % q) * rr + (b % q)) % q == 0
            dead[q] = d
        for c0 in range(t0, t_end, 1 << 22):
            hi = min(c0 + (1 << 22), t_end)
            idx = np.arange(0, hi - c0, dtype=np.int64)
            ok = np.ones(idx.size, dtype=bool)
            for q in smalls:
                # x mod q for x = r0 + unit*(c0 + idx), in small integers
                r = ((r0 + unit * c0) % q + (unit % q) * idx) % q
                ok &= ~dead[q][r]
            want.update(r0 + unit * (c0 + int(i)) for i in idx[ok].tolist())
        if got != want:
            bad = sorted(got ^ want)[:4]
            return False, (f"G4 FAIL: {fam} n={n} unit {unit} window {k_lo}+"
                           f"{span}t: {len(got)} engine vs {len(want)} oracle, "
                           f"symmetric difference {bad}")
        if not want:
            return False, f"G4 FAIL: {fam} n={n} window is empty -- vacuous"
        checks += len(want)
    return True, (f"G4 ok: engine survivors == the definition's (every value "
                  f"of every form tested for divisibility) on {len(windows)} "
                  f"populated windows ({checks} survivors; every family, "
                  f"filters 3 to 19, at 7e4 to 1e15, the dense x line at the "
                  f"low filters and the dense t line of the forced class at "
                  f"the open ones and above)")


# Published terms a CPU sweep affords in a gate, each in its forced class:
# a(4) and a(5) of A069179 (4.2e10 of X above a(4) = 253,680 in the class 0
# mod 2310: 1.8e7 of t), a(5) of A066081 (4.1e10 of m in the class 1155 mod
# 2310), a(4) of A341217 from its floor (exact: 1,720,949, the class 41 mod
# 42), a(10) of A049500 (1.3e7 of p in the class 1 mod 6), a(11) of A124116
# (1.7e8 in the class 7 mod 14) and a(10) of A354456 (2.1e8 in the class 0
# mod 42).  Everything bigger is the GPU canaries'.
G5_TERMS = {"A069179": (4, 5), "A066081": (5,), "A341217": (4,),
            "A049500": (10,), "A124116": (11,), "A354456": (10,)}


def g5_rederive_knowns():
    """The CPU engine finds published terms of EVERY family end-to-end, and
    FIRST: the sweep starts AT the index's floor (a(n - 1), inclusive, on an
    at-least family; the definition's floor on an exact one), in the forced
    class, with the exception zone above it covered by brute force, so the
    claim is about the line and not about a window.  On the exact family a
    hit counts only if its run stops at the index."""
    found = []
    for fam, ns in G5_TERMS.items():
        for n in ns:
            q2 = 1024
            unit = forced_unit(n, fam)
            eng = CpuEngine(n, fam, q2=q2, unit=unit)
            target = KNOWN[fam][n]
            lo = floor_x(fam, n)
            rn = n + 1 if exact(fam) else n

            def at(r):
                # at least index n -- or exactly n on an exact family
                ix = index_of(fam, r)
                return ix == n if exact(fam) else ix >= n
            pre = [x for x, r in prefix_hits(fam, n, q2, floor=nforms(fam, n),
                                             read_n=rn)
                   if x >= lo and at(r)]
            if pre and min(pre) < target:
                return False, (f"G5 FAIL: {fam}: the exception zone holds "
                               f"{min(pre)} below a({n}) = {target}")
            start = max(lo, k_floor(q2, n, fam) + 1)
            hits = [(k, r) for k, r in eng.hunt(start, target + 1, read_n=rn)
                    if at(r)]
            if not hits or min(k for k, _ in hits) != target:
                return False, (f"G5 FAIL: {fam} least solution of index {n} from "
                               f"{lo} came out {min(hits)[0] if hits else None}, "
                               f"expected {target}")
            found.append(f"{fam} a({n}) (class {eng.r0} mod {unit})")
    return True, ("G5 ok: CPU engine re-derived " + ", ".join(found) +
                  " end-to-end as FIRST occurrences from each index's floor "
                  "(inclusive; the zone by brute force; A341217's an exact "
                  "run from its definition's floor), each at its OEIS index")


def g6_run_length_matches_oracle():
    """huntlib's Miller-Rabin chain == sympy's BPSW on real candidates, and
    every published term reads its full form count in both."""
    seen = 0
    for fam in FAMILIES:
        top = frontier(fam) + 1
        xs = [1, 2, 3, 4, 5, 6, 9, 15, 210, 2913, 12345679, 10 ** 12 + 39,
              2 ** 64 + 13, 10 ** 15 + 37, 10 ** 25 + 30030, 10 ** 28 + 4849845]
        xs += [KNOWN[fam][max(KNOWN[fam])] + d for d in (0, 30030, -30030)]
        for k in xs:
            a = run_length_fast(fam, k, top)
            b = oracle_run_length(fam, k, top)
            if a != b:
                return False, (f"G6 FAIL: {fam} x={k} engine run {a} != "
                               f"oracle run {b}")
            seen += 1
        for n in sorted(KNOWN[fam]):
            x = KNOWN[fam][n]
            want = nforms(fam, n)
            if run_length_fast(fam, x, n) != want or oracle_run_length(fam, x, n) != want:
                return False, (f"G6 FAIL: {fam} a({n}) does not read its full "
                               f"run in both implementations")
            seen += 2
    # the entries' own small cases: X = 4 runs 3 forms (3, 5, 7, then 9),
    # X = 6 runs 5 (5, 7, 11, 13, 23, then 25), m = 5 runs 2 (3, 7, then
    # 1), m = 15 runs 6 (then 15 - 16 < 2), m = 2 runs 0; p(1) = 3 runs 3
    # (3, 5, 19, then 21) and p(1) = 5 runs 6 (then 749 = 7*107: the
    # entry's %e lines); p = 3 runs 4 (3, 7, 19, 67, then 259 = 7*37, its
    # %e line); a(n) = 9 runs 4 (19, 109, 1009, 10009, then 100009); k = 7
    # runs 1 (2, then 7 - 25 < 2) and k = 132 runs 3 (127, 107, 7: its %e)
    if (run_length_fast("A069179", 4, 3) != 3 or run_length_fast("A069179", 6, 3) != 5
            or run_length_fast("A069179", 2, 3) != 0
            or run_length_fast("A066081", 5, 3) != 2
            or run_length_fast("A066081", 15, 4) != 6
            or run_length_fast("A066081", 2, 3) != 0
            or run_length_fast("A341217", 3, 4) != 3
            or run_length_fast("A341217", 5, 4) != 6
            or run_length_fast("A049500", 3, 5) != 4
            or run_length_fast("A124116", 9, 6) != 4
            or run_length_fast("A354456", 7, 3) != 1
            or run_length_fast("A354456", 132, 4) != 3):
        return False, "G6 FAIL: the small cases read wrong"
    return True, (f"G6 ok: engine run lengths == sympy BPSW on {seen} "
                  f"candidates across every family (2^64 + 13, 10^28 among "
                  f"them), every published term reads its full form count in "
                  f"both, and the entries' own small cases read as they say "
                  f"(X = 4 runs 3 forms -- one pair and a half -- and X = 6 "
                  f"runs 5; m = 5 runs 2, m = 15 runs 6; p(1) = 3 runs 3 and "
                  f"p(1) = 5 runs 6; p = 3 runs 4; a(n) = 9 runs 4; k = 7 "
                  f"runs 1 and k = 132 runs 3)")


def g10_values_stay_inside_the_mr_bound():
    """Numeric hygiene: the proof crossing tight to one x per (n, F), the
    ceiling huntlib's K_CEIL and above every crossing, the engine floor one
    past where the smallest value exceeds the depth, and the last filter
    the engine can express tight to its residue list (module docstring)."""
    import doubling_gpu as _gpu
    if _gpu.NRES_MAX != NRES_MAX:
        return False, (f"G10 FAIL: NRES_MAX = {NRES_MAX} here but the GPU tail "
                       f"holds {_gpu.NRES_MAX} residues a prime")
    rows = []
    for fam in FAMILIES:
        for n in range(1, frontier(fam) + 8):
            c = k_proof(n, fam)
            if _max_value(fam, n, c - 1) >= MR_VALID_BELOW:
                return False, (f"G10 FAIL: the largest deterministic x for "
                               f"({n}, {fam}) leaves the deterministic MR zone")
            if _max_value(fam, n, c) < MR_VALID_BELOW:
                return False, (f"G10 FAIL: the proof crossing for ({n}, {fam}) "
                               f"is not tight: x = {c} is still deterministic")
            top = k_ceil(n, fam)
            if top != _ceiling.K_CEIL or top <= c:
                return False, f"G10 FAIL: the {fam} ceiling at n = {n} is {top}"
            for q2 in (32, 1024, 8192):
                fl = k_floor(q2, n, fam)
                if min(values(fam, fl, n)) > q2 or min(values(fam, fl + 1, n)) <= q2:
                    return False, (f"G10 FAIL: the engine floor at ({n}, {fam}, "
                                   f"q2 = {q2}) is {fl}, not the last x whose "
                                   f"smallest value is <= q2")
        if any(K_CEIL <= x for x in FOUND[fam].values()):
            return False, f"G10 FAIL: a {fam} find sits at or above the ceiling"
        nm = n_max(fam)
        want_nm = {"A069179": 64, "A066081": 64, "A341217": 64,
                   "A049500": 127}.get(fam, 128)
        if not maxkills(fam, nm) <= NRES_MAX < maxkills(fam, nm + 1) or nm != want_nm:
            return False, f"G10 FAIL: {fam}'s last expressible index is {nm}"
        if nm <= frontier(fam) + 3:
            return False, f"G10 FAIL: {fam} has too few open indices the engine can express"
        rows.append(f"{fam} n = {frontier(fam) + 1}: crossing x = "
                    f"{k_proof(frontier(fam) + 1, fam):.4g}, n = 10: "
                    f"{k_proof(10, fam):.4g}, last index {nm}")
    if (x_min("A066081", 9) != 514 or x_min("A069179", 9) != 3
            or x_min("A341217", 9) != 3 or x_min("A049500", 9) != 2
            or x_min("A124116", 9) != 1 or x_min("A354456", 9) != 5 ** 9 + 2):
        return False, "G10 FAIL: x_min is not the definition's floor"
    return True, ("G10 ok: the proof crossing is where the largest value of "
                  "the index reaches the deterministic MR bound (3.317e24), "
                  f"tight to one x at every index checked ({'; '.join(rows)}: "
                  "the day-long campaigns classify past it, and every discovery "
                  "is proved by certificate); the engine floor is the last x "
                  "whose smallest value (X - 1; m - 2^n; p(1); p; a(n) + 10; "
                  "k - 5^n) is at most the depth; the ceiling on the term is "
                  "huntlib's K_CEIL = %.4g on every family; and the last "
                  "filter is the one whose proved kill bound (one residue a "
                  "form) fills the GPU tail's residue list (NRES_MAX = %d)"
                  % (K_CEIL, NRES_MAX))


GATES = [g3_table_matches_divisibility, g4_cpu_matches_oracle,
         g6_run_length_matches_oracle, g10_values_stay_inside_the_mr_bound,
         g5_rederive_knowns]

# Ctrl+C is a normal exit everywhere in this repo (CONVENTIONS.md
# "Stopping a run"): one path out, no traceback, exit 130.
if __name__ == "__main__":
    def _gates():
        import time as _time
        for g in GATES:
            t0 = _time.time()
            ok, msg = g()
            print(("PASS " if ok else "FAIL ") + msg + " [%.1fs]" % (_time.time() - t0))
    _sys.exit(_shutdown.graceful(_gates) or 0)
