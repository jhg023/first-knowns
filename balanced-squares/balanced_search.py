# balanced_search.py -- THE CPU ENGINE for the balanced-power entries (an
# independent exact implementation; in this GPU project it appears only in
# gates and in a find's confirmations, never as the hunting engine).
#
# It answers the same questions as the GPU engine on any window of roots of
# a line -- the census of clean depths, the distances of the fully clean
# powers, the terms -- by different machinery, so that agreement means
# something:
#
#   region      integer arithmetic only (floor division against powers of
#               ten for the common prefix, divmod for its digit counts, the
#               digit sets enumerated as 10-bit masks); the oracle uses
#               str() and itertools.combinations, the GPU engine computes
#               the prefixes on the device from base-10^9 limbs
#   roots       a bisection integer root and the start built by arithmetic;
#               the oracle uses Newton's method and a string
#   wheel       the roots mod 10^k whose power's lowest k digits avoid the
#               forbidden digits, by powering EVERY residue (numpy, k <= 6)
#               and with the exact forbidden set of each pass; the GPU
#               engine grows a looser table digit by digit on the device
#   depth       the power's digits taken one divmod at a time from the units
#               digit; the GPU engine compares chunk tables over limbs
#   distance    the counts sorted, the k largest taken; the oracle tries
#               every k-subset of the digits
#
# Nothing here imports the GPU engine or calls the oracle for a count; what
# is read from balanced_reference.py is the census DEFINITION (spec: each
# line's block size, floor and mode; XOR_MIX), which every engine must share.

import math
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))

from balanced_reference import spec, FAMILIES, XOR_MIX   # noqa: E402

MASK64 = (1 << 64) - 1
WHEEL_DIGITS = 6
EMIT_MAX = 1           # fully clean powers at distance <= this are listed
DIST_TOP = 63          # distances above this share one bucket


def root_floor(v, e):
    """floor(v^(1/e)) by bisection on [0, 2^ceil(bits/e)]."""
    lo, hi = 0, 1 << (-(-max(v.bit_length(), 1) // e))
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if mid ** e <= v:
            lo = mid
        else:
            hi = mid - 1
    return lo


def first_root(L):
    """The first root whose power has N digits."""
    return root_floor(10 ** (L.N - 1) - 1, L.e) + 1


def last_root(L):
    return root_floor(10 ** L.N - 1, L.e)


def start_value(L):
    """The least admissible N-digit value, by arithmetic: k = 1 is n ones;
    else 10^(N-1), plus n - 1 ones after the n zeros, plus n of each digit
    2 .. k-1 below them."""
    n, k, N = L.n, L.k, L.N
    if k == 1:
        return (10 ** n - 1) // 9
    v = 10 ** (N - 1)
    pos = N - 1 - n
    for d in [1] * (n - 1) + [d for d in range(2, k) for _ in range(n)]:
        pos -= 1
        v += d * 10 ** pos
    return v


def start_root(L):
    return root_floor(start_value(L) - 1, L.e) + 1


def block(L, r):
    u = 10 ** L.u
    b = r // u
    return max(b * u, first_root(L)), min((b + 1) * u, last_root(L) + 1)


def res9(e):
    return {pow(x, e, 9) for x in range(9)}


def bench_set(R):
    """The benchmark classes (re-implemented from the README's definition):
    the |R| least classes mod 9 outside R."""
    return tuple([c for c in range(9) if c not in R][:len(R)])


class Region:
    __slots__ = ("L", "T", "Pc", "p", "passes", "F", "L1", "M", "classes",
                 "feasible", "sets")

    def __repr__(self):
        return (f"Region(T={self.T}, Pc={self.Pc}, F={sorted(self.F)}, "
                f"classes={self.classes}, feasible={self.feasible})")


def region(L, lo, hi):
    """The common facts of the roots [lo, hi): see balanced_reference.region
    for the definition; computed here with integers only.  `passes` is the
    list of (mask(S), forbidden digits, one-left digits, classes mod 9) of
    every set the block allows (mode "set"); F, L1, classes are the union
    (mode "union": classes mod 3)."""
    e, n, k, N = L.e, L.n, L.k, L.N
    a, b = lo ** e, (hi - 1) ** e
    if a < 10 ** (N - 1) or b >= 10 ** N:
        raise ValueError("block leaves the N-digit range")
    p = 0
    while p < N:
        sh = 10 ** (N - p - 1)
        if a // sh != b // sh:
            break
        p += 1
    T = N - p
    pv = a // 10 ** T
    Pc = [0] * 10
    for _ in range(p):
        pv, d = divmod(pv, 10)
        Pc[d] += 1
    usedmask = sum(1 << d for d in range(10) if Pc[d])
    ok9 = res9(e)
    sets = []
    for mask in range(1 << 10):
        if bin(mask).count("1") != k or (mask & usedmask) != usedmask:
            continue
        digs = [d for d in range(10) if mask >> d & 1]
        if max(Pc[d] for d in digs) > n:
            continue
        if (n * sum(digs)) % 9 not in ok9:
            continue
        sets.append(digs)
    M = [0] * 10
    for digs in sets:
        for d in digs:
            M[d] = max(M[d], n - Pc[d])
    passes = []
    for digs in sets:
        want = (n * sum(digs)) % 9
        cls = tuple(x for x in range(9) if pow(x, e, 9) == want)
        F = frozenset(d for d in range(10) if d not in digs or Pc[d] >= n)
        L1 = frozenset(d for d in digs if Pc[d] == n - 1)
        passes.append((sum(1 << d for d in digs), F, L1, cls))
    classes = set()
    for digs in sets:
        want = (n * sum(digs)) % 9
        for c in range(3 if L.mode == "union" else 9):
            if L.mode == "union":
                if any(((c + 3 * t) ** 2) % 9 == want for t in range(3)):
                    classes.add(c)
            elif pow(c, e, 9) == want:
                classes.add(c)
    R = Region()
    R.L, R.T, R.Pc, R.p, R.M = L, T, Pc, p, M
    R.F = frozenset(d for d in range(10) if M[d] == 0)
    R.L1 = frozenset(d for d in range(10) if M[d] == 1)
    R.classes = tuple(sorted(classes))
    R.feasible = bool(sets)
    R.passes = passes
    R.sets = sets
    return R


_WHEELS = {}


def wheel(F, k, e=2):
    """Sorted residues w mod 10^k with no digit of F among the lowest k
    digits of w^e -- every residue powered and tested (k <= 6)."""
    key = (frozenset(F), k, e)
    if key in _WHEELS:
        return _WHEELS[key]
    mod = 10 ** k
    x = np.arange(mod, dtype=np.int64)
    pw = np.ones(mod, dtype=np.int64)
    for _ in range(e):
        pw = (pw * x) % mod
    ok = np.ones(mod, dtype=bool)
    for i in range(k):
        dig = (pw // 10 ** i) % 10
        for f in F:
            ok &= dig != f
    w = [int(v) for v in x[ok]]
    _WHEELS[key] = w
    return w


def distance_of_counts(C, n, k):
    """The fewest digit changes to a term, from the digit counts C (a list
    of ten): keep the k most frequent digits, pay |count - n| on each and
    the whole count on the rest; half of that."""
    order = sorted(C, reverse=True)
    cost = sum(abs(c - n) for c in order[:k]) + sum(order[k:])
    return cost // 2


def digit_counts(v):
    """Ten digit counts of v > 0, one divmod by 10 at a time."""
    C = [0] * 10
    while v:
        v, d = divmod(v, 10)
        C[d] += 1
    return C


def is_term(v, L):
    """Independent check: an e-th power with N digits, every count 0 or n,
    k of them n."""
    if v <= 0:
        return False
    r = root_floor(v, L.e)
    if r ** L.e != v:
        return False
    C = digit_counts(v)
    return sum(C) == L.N and all(c in (0, L.n) for c in C) and \
        sum(1 for c in C if c == L.n) == L.k


def new_census():
    return {"cnt": {}, "xor": {}, "full": 0, "dist": {}, "emit": [],
            "floor": None}


def merge(acc, part):
    for d, c in part["cnt"].items():
        acc["cnt"][d] = acc["cnt"].get(d, 0) + c
    for d, x in part["xor"].items():
        acc["xor"][d] = acc["xor"].get(d, 0) ^ x
    acc["full"] += part["full"]
    for d, c in part["dist"].items():
        acc["dist"][d] = acc["dist"].get(d, 0) + c
    acc["emit"].extend(part["emit"])
    if part["floor"] is not None:
        acc["floor"] = (part["floor"] if acc["floor"] is None
                        else max(acc["floor"], part["floor"]))
    return acc


def census(L, r_lo, r_hi, emit_max=EMIT_MAX, bench=False):
    """The census of the census pairs in [r_lo, r_hi), each root judged by
    the region of the aligned block holding it (balanced_reference, "THE
    CENSUS"):

      cnt[depth], xor[depth]   for every pair whose clean depth is at least
                               this engine's wheel depth in its block
                               (recorded as `floor`): how many, and the xor
                               of (offset + mask(S) * XOR_MIX) mod 2^64, the
                               offset r - start_root
      full                     pairs whose whole tail is clean
      dist[d]                  ... of those, how many at each distance
      emit                     [(r, distance)] for the fully clean ones at
                               distance <= emit_max, r ascending
    """
    acc = new_census()
    ref = start_root(L)
    r = max(r_lo, first_root(L))
    r_hi = min(r_hi, last_root(L) + 1)
    while r < r_hi:
        b_lo, b_hi = block(L, r)
        e_ = min(r_hi, b_hi)
        reg = region(L, b_lo, b_hi)
        if reg.feasible:
            if L.mode == "union":
                cls = set(reg.classes)
                if bench and cls == {0}:
                    cls = {1}
                merge(acc, _census_pass(L, reg, r, e_, ref, emit_max, 0,
                                        reg.F, reg.L1, cls, 3))
            else:
                for mask, F, L1, cls in reg.passes:
                    use = bench_set(cls) if bench else cls
                    if use:
                        merge(acc, _census_pass(L, reg, r, e_, ref, emit_max,
                                                mask, F, L1, set(use), 9))
        r = e_
    acc["emit"].sort()
    return acc


def _census_pass(L, reg, lo, hi, ref, emit_max, smask, F, L1, cls, mod):
    out = new_census()
    T = reg.T
    # the wheel no deeper than the stretch is long: a 10^6 table for a few
    # hundred roots costs more than it saves (every depth from k up is
    # recorded either way)
    k = min(WHEEL_DIGITS, T, max(1, len(str(hi - lo)) - 1))
    out["floor"] = k
    W = wheel(F, k, L.e)
    wmod = 10 ** k
    tmod = 10 ** T
    Pc = reg.Pc
    mix = (smask * XOR_MIX) & MASK64
    period = lo - lo % wmod
    while period < hi:
        for w in W:
            r = period + w
            if r < lo:
                continue
            if r >= hi:
                break
            if r % mod not in cls:
                continue
            x = pow(r, L.e, tmod) if T else 0
            pos = 0
            seen = 0
            while pos < T:
                x, d = divmod(x, 10)
                if d in F:
                    break
                if d in L1:
                    if seen >> d & 1:
                        break
                    seen |= 1 << d
                pos += 1
            off = ((r - ref) + mix) & MASK64
            out["cnt"][pos] = out["cnt"].get(pos, 0) + 1
            out["xor"][pos] = out["xor"].get(pos, 0) ^ off
            if pos == T:
                out["full"] += 1
                C = digit_counts(pow(r, L.e, tmod)) if T else [0] * 10
                C[0] += T - sum(C)              # the tail's leading zeros
                C = [C[d] + Pc[d] for d in range(10)]
                dist = distance_of_counts(C, L.n, L.k)
                b = min(dist, DIST_TOP)
                out["dist"][b] = out["dist"].get(b, 0) + 1
                if dist <= emit_max:
                    out["emit"].append((r, dist))
        period += wmod
    return out


def first_hit(L, r_from, r_to):
    """The least root in [r_from, r_to) whose power is a term of the line,
    swept block by block through the census; None if there is none."""
    r = r_from
    while r < r_to:
        e_ = min(r_to, block(L, r)[1])
        c = census(L, r, e_)
        hits = [x for x, d in c["emit"] if d == 0]
        if hits:
            return min(hits)
        r = e_
    return None


def compare(a, b, floor):
    """(ok, msg): two censuses agree on every depth >= floor, on the fully
    clean count, the distance histogram and the listed powers."""
    for key in ("cnt", "xor"):
        da = {d: v for d, v in a[key].items() if d >= floor and v}
        db = {d: v for d, v in b[key].items() if d >= floor and v}
        if da != db:
            diff = sorted(set(da.items()) ^ set(db.items()))[:4]
            return False, f"{key} differs at depth >= {floor}: {diff}"
    if a["full"] != b["full"]:
        return False, f"full {a['full']} != {b['full']}"
    if {d: v for d, v in a["dist"].items() if v} != \
            {d: v for d, v in b["dist"].items() if v}:
        return False, f"dist {a['dist']} != {b['dist']}"
    if sorted(a["emit"]) != sorted(b["emit"]):
        return False, f"emit {a['emit'][:3]} != {b['emit'][:3]}"
    return True, "agree"


# ------------------------------------------------------------------ gates
def _oracle_census(L, lo, hi, bench=False):
    import balanced_reference as ref
    out = new_census()
    r0 = start_root(L)
    for r, S, dep, dist in ref.census_window(L, lo, hi, bench=bench):
        off = ((r - r0) + ref.set_mask(S) * XOR_MIX) & MASK64
        out["cnt"][dep] = out["cnt"].get(dep, 0) + 1
        out["xor"][dep] = out["xor"].get(dep, 0) ^ off
        if dist is not None:
            out["full"] += 1
            b = min(dist, DIST_TOP)
            out["dist"][b] = out["dist"].get(b, 0) + 1
            if dist <= EMIT_MAX:
                out["emit"].append((r, dist))
    return out


def gate_lines():
    """The lines the small-window gates visit: A052099 n = 2..10 and, for
    every same-frequency family, every line of n = 2, 3 and the lines
    holding the published terms."""
    import balanced_reference as ref
    out = [spec("A052099", n) for n in range(2, 11)]
    for fam, Fd in FAMILIES.items():
        if Fd["mode"] != "set":
            continue
        seen = set()
        for n in (2, 3):
            for k in range(1, 11):
                out.append(spec(fam, n, k))
                seen.add((n, k))
        for n in sorted(ref.KNOWN[fam]):
            if n >= 2:
                L, _r = ref.term_line(fam, n)
                if (L.n, L.k) not in seen:
                    out.append(L)
                    seen.add((L.n, L.k))
    return out


def gate_windows():
    """Small windows the oracle can enumerate, at the places that matter:
    the start of every line, around every published term, the census block
    boundaries, the ends of the N-digit range."""
    import balanced_reference as ref
    import random
    rng = random.Random(52099)
    W = []
    for L in gate_lines():
        setm = L.mode == "set"
        w = 600 if setm else 2500
        r0 = start_root(L)
        lo, hi = first_root(L), last_root(L) + 1
        W.append((L, r0, r0 + w))
        W.append((L, r0 - w // 2, r0 + w // 2))
        W.append((L, lo, lo + w))
        W.append((L, hi - w, hi))
        if hi - lo > 6 * w:
            x = rng.randrange(lo, hi - 2 * w)
            W.append((L, x, x + w))
        u = 10 ** L.u
        bnd = (r0 // u + 1) * u
        W.append((L, bnd - w // 2, bnd + w // 2))
    for n, v in ref.KNOWN["A052099"].items():
        if n < 2:
            continue
        rt = math.isqrt(v)
        W.append((spec("A052099", n), rt - 2500, rt + 500))
    for fam, Fd in FAMILIES.items():
        if Fd["mode"] != "set":
            continue
        for n in sorted(ref.KNOWN[fam]):
            if n >= 2:
                L, rt = ref.term_line(fam, n)
                W.append((L, rt - 700, rt + 100))
    out = []
    for L, a, b in W:
        a, b = max(a, first_root(L)), min(b, last_root(L) + 1)
        if a < b:
            out.append((L, a, b))
    return out


def g_region():
    import balanced_reference as ref
    n_ok = 0
    for L, lo, hi in gate_windows():
        r = lo
        while r < hi:
            b_lo, b_hi = block(L, r)
            if (b_lo, b_hi) != ref.block_of(L, r):
                return False, f"C1: block of {r} on {L}"
            mine = region(L, b_lo, b_hi)
            o = ref.region(L, b_lo, b_hi)
            mp = sorted((m, sorted(F), sorted(L1), list(c))
                        for m, F, L1, c in mine.passes)
            op = sorted((sum(1 << d for d in S), sorted(F), sorted(L1),
                         list(c)) for S, F, L1, c in o["setinfo"])
            if (mine.T, mine.Pc, sorted(mine.F), mine.M, list(mine.classes),
                    mine.feasible, mp) != (o["T"], o["Pc"], o["F"], o["M"],
                                           o["classes"], o["feasible"], op):
                return False, f"C1: region {L} [{b_lo},{b_hi}): {mine} vs {o}"
            n_ok += 1
            r = min(hi, b_hi)
        for span in (1, 7, 100, 999):
            if lo + span <= hi:
                mine = region(L, lo, lo + span)
                o = ref.region(L, lo, lo + span)
                if (mine.T, mine.Pc, sorted(mine.F), mine.M) != \
                        (o["T"], o["Pc"], o["F"], o["M"]):
                    return False, f"C1: sub-block {L} {lo}+{span}"
                n_ok += 1
    # the roots and starts, against the oracle's Newton root and string
    for L in gate_lines():
        if (start_root(L), first_root(L), last_root(L), start_value(L)) != \
                (ref.root_lo(L), ref.digits_root_lo(L), ref.root_hi(L),
                 ref.start(L)):
            return False, f"C1: roots of {L}"
    return True, (f"C1: the integer-arithmetic region equals the oracle's "
                  f"string one on {n_ok} blocks (A052099 n = 2..10, every line "
                  f"of n = 2, 3 and the published terms' lines of the three "
                  f"same-frequency families: starts, terms, block boundaries, "
                  f"both ends of each range), per digit set; the bisection "
                  f"roots and arithmetic starts equal the oracle's")


def g_wheel():
    for e in (2, 3, 4, 5):
        for F in ([0], [0, 1], [0, 1, 2], [9], [3, 7], [], [0, 5, 8],
                  [1, 2, 3, 4]):
            for k in range(1, 5):
                mine = wheel(F, k, e)
                want = [w for w in range(10 ** k)
                        if all(int(c) not in F for c in
                               str((w ** e) % 10 ** k).zfill(k))]
                if mine != want:
                    return False, f"C2: wheel e={e} F={F} k={k}"
    return True, ("C2: the brute-force wheel equals the definition (str of "
                  "every power, zero-filled) for e = 2..5, eight digit sets, "
                  "k = 1..4")


def g_census():
    n_win = n_cand = n_full = 0
    for L, lo, hi in gate_windows():
        mine = census(L, lo, hi)
        want = _oracle_census(L, lo, hi)
        ok, msg = compare(mine, want, mine["floor"] or 0)
        if not ok:
            return False, f"C3: census {L} [{lo},{hi}): {msg}"
        n_win += 1
        n_cand += sum(want["cnt"].values())
        n_full += want["full"]
    # the benchmark classes, on the published terms' lines
    import balanced_reference as ref
    nb = 0
    for fam, Fd in FAMILIES.items():
        if Fd["mode"] != "set":
            continue
        for n in sorted(ref.KNOWN[fam])[-2:]:
            L, rt = ref.term_line(fam, n)
            mine = census(L, rt - 600, rt + 600, bench=True)
            want = _oracle_census(L, rt - 600, rt + 600, bench=True)
            ok, msg = compare(mine, want, mine["floor"] or 0)
            if not ok or any(d == 0 for _r, d in mine["emit"]):
                return False, f"C3: bench census {L}: {msg}"
            nb += 1
    return True, (f"C3: the census equals the oracle's pair by pair on "
                  f"{n_win} windows ({n_cand:,} pairs the oracle judged, "
                  f"{n_full:,} fully clean): every depth above the wheel, the "
                  f"distances and the listed powers; and in the benchmark "
                  f"classes on {nb} term windows (no term listed)")


def g_terms():
    import balanced_reference as ref
    for n in range(1, 5):
        L = spec("A052099", n)
        r = first_hit(L, start_root(L), last_root(L) + 1)
        if r is None or r * r != ref.KNOWN["A052099"][n]:
            return False, f"C4: A052099 a({n}) end to end gave {r}"
    for n in (5, 6, 7):
        rt = math.isqrt(ref.KNOWN["A052099"][n])
        r = first_hit(spec("A052099", n), rt - 200000, rt + 1000)
        if r != rt:
            return False, f"C4: A052099 a({n}) window gave {r}"
    done = []
    for fam, Fd in FAMILIES.items():
        if Fd["mode"] != "set":
            continue
        for n in sorted(ref.KNOWN[fam]):
            if n < 2:
                continue
            L, rt = ref.term_line(fam, n)
            if not is_term(rt ** L.e, L):
                return False, f"C4: is_term {fam} a({n})"
            r0 = start_root(L)
            if rt - r0 <= 60000:
                # every line of n below the term's, and the term's from its
                # start: the term is the first hit of the family's n
                for k in range(1, L.k):
                    Lk = spec(fam, n, k)
                    if first_hit(Lk, start_root(Lk), last_root(Lk) + 1):
                        return False, f"C4: {fam} n={n} hit on k={k}"
                r = first_hit(L, r0, rt + 1)
                if r != rt:
                    return False, f"C4: {fam} a({n}) from its start gave {r}"
                done.append(f"{fam} a({n})")
            else:
                r = first_hit(L, rt - 20000, rt + 100)
                if r != rt:
                    return False, f"C4: {fam} a({n}) window gave {r}"
    return True, ("C4: A052099 a(1)..a(4) end to end, a(5)..a(7) the least "
                  "term of the 200,000 roots below each; " + ", ".join(done)
                  + " end to end over every line of their n; every other "
                  "published term the least of the 20,000 roots below it")


def g_planted():
    L = spec("A052099", 8)
    r0 = start_root(L)
    a = census(L, r0 - 50000, r0)
    b = {k: (dict(v) if isinstance(v, dict) else
             (list(v) if isinstance(v, list) else v)) for k, v in a.items()}
    d = max(b["cnt"])
    b["cnt"][d] += 1
    c = {k: (dict(v) if isinstance(v, dict) else
             (list(v) if isinstance(v, list) else v)) for k, v in a.items()}
    c["xor"][d] ^= 1
    e = dict(a, emit=a["emit"] + [(r0, 1)])
    caught = sum(1 for z in (b, c, e) if not compare(a, z, 0)[0])
    return caught == 3 and compare(a, a, 0)[0], (
        "C5: the census comparator catches a planted count, a planted xor "
        "and a planted listed power, and passes the census against itself")


GATES = [g_region, g_wheel, g_census, g_terms, g_planted]


def selftest():
    ok = True
    for g in GATES:
        good, msg = g()
        print(("PASS " if good else "FAIL ") + msg, flush=True)
        ok = ok and good
    return ok


if __name__ == "__main__":
    from huntlib import shutdown
    sys.exit(shutdown.graceful(lambda: 0 if selftest() else 1))
