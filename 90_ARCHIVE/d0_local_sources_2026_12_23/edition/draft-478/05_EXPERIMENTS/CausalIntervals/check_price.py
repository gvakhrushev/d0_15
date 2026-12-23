#!/usr/bin/env python3
"""Join the decimal inputs in the supplied study to the §7 integer replay.

Compare all 74 signed coordinates before any reduction. Work with integers
before the study converts its results to floats. No claim is made about
admission of the probes.
"""
import argparse
from fractions import Fraction as Q
from functools import lru_cache
from math import isqrt
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "90_ARCHIVE/d0_closure_2026_12_22"))
sys.path.insert(0, str(ROOT / "02_REGISTRY/research/sources/d0_gr_2026-11-18"
                       / "followups/2026-12-18"))
from check_interval import homogeneous
from receipts import Reading, read
import d0_closure_checks as paper
import check_gr_execution as clock

ORIGIN = (0,)*4
# Upper triangular entries of the six generators in the actual clock.
SIGNS = tuple(int(A[i, j]) for A, (i, j) in zip(clock.scene.old.bases, paper.BASIS))
PATHS = 11*13*(11+13)
ORDER = (*range(16), *range(64, 74), *range(16, 64))
need = paper.need
SCALE = (1,)*16 + (0,)*48 + (-1,)*10
RELATIVE = (0,)*64 + (1, -1) + (0,)*8


def run_study(kind, n, code, capture):
    # Observe one function under CPython without changing its input or return.
    def inspect(frame, event, value):
        if event == "return" and frame.f_code is code and value is not None:
            capture(frame.f_locals)
    previous = sys.getprofile()
    try:
        sys.setprofile(inspect)
        return paper.stencil(kind, n)
    finally:
        sys.setprofile(previous)


def study_rows(kind, n):
    """Inspect the original integer table before its float-only return.

    No change to the archival source, arguments or arithmetic. The profile
    hook only reads the returning stencil frame and is removed on failure too.
    """
    data = {}
    def capture(local):
        for name in ("diff", "denom", "price", "norm"):
            data[name] = local[name]
    published, density, _, _ = run_study(kind, n, paper.stencil.__code__, capture)
    rows = [tuple(Q(v*n*n, data["denom"]) for v in pair) for pair in data["diff"]]
    local = Q(int(data["price"])*n*n, data["norm"])
    need(float(local) == density and all(
        tuple(map(float, pair)) == tuple(reading) for pair, reading in zip(rows, published)),
        "integer table does not match the reported values")
    return rows, local


def signature_gaps(kind, n):
    """Retally the old signatures at the finer threshold using the study alone.

    Read the complete square H and the incoming columns Z before the rounded
    scalar is used. The extra monitor is local to this command. Its only
    outputs are signed counts A1-A0 in the study order, per common copy.
    """
    m, t = n**6, n**12*isqrt(n)
    centre = {}
    gaps = [[0, 0] for _ in range(74)]
    seen = [[0, 0] for _ in range(74)]
    code = paper.stencil.__code__
    local = next(c for c in code.co_consts if getattr(c, "co_name", None) == "local_term")

    def capture(d):
        r, u, j, i = (d[k] for k in ("r", "t", "j", "index"))
        den = int(d["den"])
        need(den > 0, "oriented square")

        def tally(axis, other):
            col = d["H"][:4] @ d["Z"][:, other]
            # Number of plus thresholds minus half the range.
            counts = [(2*t*int(x)+den)//(2*den) for x in col]
            need(all(abs(x) < 8*t for x in counts), "threshold reserve")
            return sum(int(y)*z for y, z in zip(d["adj"][axis], counts))

        v = int(d["orient"])*(tally(r, u)-tally(u, r))
        if j == -1:
            centre[i] = v
        else:
            side = d["bump"]
            index = int(side == 1)
            gaps[j][index] += side*(v-centre[i])
            seen[j][index] += 1

    run_study(kind, n, local, capture)
    need(len(centre) == 384 and all(x == y > 0 for x, y in seen), "all signed supports")
    # In (Ск43х), divide the change in k by 32 for one polarity.
    unit = PATHS*(t//m)**3//2
    need(unit*2*m**3 == PATHS*t**3, "signature multiplicity")
    return [[x*unit for x in row] for row in gaps], unit


def first_return(s0, s1, m=0):
    """Specialize the two W exchanges to AB, AB and c different from a.

    At the turn all other old bits are correct. Version 1 is the upper
    endpoint of the same oriented comparison, on either side of the centre.
    """
    b = m ^ (1-int(s0))
    received = b ^ (1-int(s1))
    # Initially both switches are AB, so the first W leaves a in place.
    switches = [0, 0]
    switches[1-received] ^= 1
    # The second W exchanges a and c iff its switch is now BA.
    return bool(switches[m]), b != m


def inspect_gap(length, g, gap, *, refine, unit=1):
    """Generate paired first returns from study counts with no price input.

    All agreements return a unchanged. The actual common prefix can contain
    both kinds of agreements. Their initial polarities are never needed.
    """
    need(abs(gap) <= length*g and g % unit == gap % unit == 0, "rank units")

    def probe(u, r):
        # Only query the last rank of each group of unit consecutive ranks.
        rank = u*g+(r+1)*unit-1
        need(0 <= rank < (length-1)*g, "interior ranks only")
        if rank < length*g-abs(gap):
            return False, None
        return first_return(gap < 0, gap > 0)

    return read(length, g//unit, probe, refine=refine)


def last_interior(n, t, row):
    """Return the number of interior marks hit by the unmatched suffix.

    Use units of one copy (common multiplicity cancels). The two signs
    are separate experiments. Rank is zero-based and fixed before the vote.
    """
    length, paths = 16*t, PATHS
    g = 288*paths*length**3*(n//16)**4
    gap = abs(row)*paths*(2*t)**4/n**8  # |Delta K_*|/32 per polarity
    need(gap.denominator == 1 and gap <= length*g, "invalid gap")
    first = length*g - int(gap)
    probe = (length-2)*g + (g-1)
    missed = max(0, length-1 - first//g)
    need((probe >= first) == (missed > 0) == (abs(row) > Q(9, 8*isqrt(n))),
         "exact rank compared to capacity")
    return missed


def payment_accuracy():
    """Compare the calibrated stop with the two parts of the coherent loss."""
    from itertools import product

    mp = paper.mp
    p = (mp.sqrt(5)-1)/2
    r, tol = mp.sqrt(p), mp.mpf("1e-50")
    mu = (p*p, p**3, p**3, p**4)  # conditional AA, AB, BA, BB
    a = p*p*min(mu)
    gap = a*(1-a)*(1-r)**2/(1-a+a*p)
    bound = 1/(1+p*p)

    def measure(gamma, f):
        z = sum(m*v*v for m, v in zip(mu, f))
        q = sum(m*v for m, v in zip(mu, f))
        weight = p*gamma**2+p*p*z
        wrong = p**3*(gamma-q)**2
        refusal = p*p*sum(m*(v-q)**2 for m, v in zip(mu, f))
        correct = (p*gamma+p*p*q)**2
        need(abs(weight-correct-wrong-refusal) < tol, "missing coherent outcome")
        return 1/(1+p*z), (wrong+refusal)/weight

    attained = 0
    for gamma, *f in product((r, 1, 1/r), repeat=5):
        stop, loss = measure(gamma, f)
        if all(v == gamma for v in f):
            need(loss < tol, "common scaling is invisible after normalization")
            need(gamma != r or abs(stop-bound) < tol, "stop boundary")
        else:
            need(loss >= gap-tol, "grid gap")
            attained += abs(loss-gap) < tol
    need(attained == 2, "two equivalent rare-name errors")
    stop, loss = measure(1, [1, 1, 1, r])
    need(stop < bound and abs(loss-gap) < tol, "sharp coherent threshold")
    stop, loss = measure(1, [1, 1, 1, p**1000])
    need(abs(loss-a) < tol and abs(stop-p/(1-a)) < tol, "rare charge")
    # The strict tests cannot isolate an exact price with continuous charges.
    c = (1+r)/2
    stop, loss = measure(c, [c]*4)
    need(p < stop < bound and loss < tol, "continuous counterexample")
    # Independently replay both binomial tails at their last passing counts.
    from math import comb
    def tail(k):
        return sum(comb(256, i)*bound**i*(1-bound)**(256-i) for i in range(k+1))
    need(tail(172) < mp.mpf("0.03915") < mp.mpf("0.05") < tail(173),
         "early receipt cutoff")
    for j, n in ((4, 8097), (16, 835352687)):
        least = p**(2*j+2)
        g = least*(1-least)*(1-r)**2/(1-least+least*p)
        need((1-g)**n <= mp.mpf("0.05") < (1-g)**(n-1), "coherent sample size")
    need(sum(comb(256, i)*p**i*(1-p)**(256-i) for i in range(173)) > mp.mpf(".96"),
         "acceptance under the all-one list")
    # A rare attenuation on the least probable word. Compare the stopped
    # experiment and the coherent projection directly, including refusals.
    for j, last in ((4, 7725), (16, 820979828)):
        mass = p**(2*j)
        a0 = p*p*mass
        z = 1-mass+mass*r*r
        early = 1/(1+p*z)
        need(abs(early-p/(1-a0*(1-p))) < tol, "rare early rate")
        g = 1-(p+p*p*(1-mass+mass*r))**2/(p+p*p*z)
        second = early**2/p+(1-early)**2/(1-p)
        need(abs(second-1-(early-p)**2/(p*(1-p))) < tol, "likelihood ratio")
        s = mp.mpf(".95")
        def lower(m):
            return (1-g)**m*(s-mp.sqrt(s*(1-s)*(second**m-1)))
        need(lower(last) > 1-s > lower(last+1), "adaptive lower bound")
        print("word length", j, "two-bit test needs at least", last+1, "trials")
    print("Two-letter calibration: 243 weight lists; gap", mp.nstr(gap, 12),
          "stop", mp.nstr(bound, 12))


def receiver():
    # Exhaust the possible counts for a small list. Real addresses are
    # tested from their integer counts in last_interior, never by sampling.
    length, g = 4, 2
    size = length*g
    for a in range(size+1):
        for b in range(size+1):
            keep = min(a, b)
            first = size - abs(a-b)
            def votes(rank):
                return (rank < keep or (rank >= first and a > b),
                        rank < keep or (rank >= first and b > a))
            need(tuple(map(sum, zip(*(votes(i) for i in range(size))))) == (a, b),
                 "full occupancy")
            def report(rank, m, version):
                left, right = votes(rank)
                if rank // g == length-1:
                    return 0  # no non-wrapping increment here
                old = m ^ (1-left)
                return old ^ (1-(left, right)[version])
            probe = (length-1)*g-1
            conflict = report(probe, 0, 1) == report(probe, 1, 0)
            failed = sum(report(i, m, v) != m for i in range(size-g)
                         for m in (0, 1) for v in (0, 1))
            need(failed == 2*max(0, abs(a-b)-g) and conflict == (failed > 0),
                 "first reading")
            for m in (0, 1):
                def switches(u, r):
                    return first_return(*votes(u*g+r), m)
                full = read(length, g, switches, refine=True)
                gap = b-a
                need(full == inspect_gap(length, g, gap, refine=True), "same changes")
                ratio = Q(abs(gap), g)
                if abs(gap) > g:
                    need(full.minimum == full.maximum == ratio and
                         full.sign == (1 if b > a else -1), "recover both signs")
                else:
                    need(full == Reading(0, 1, Q(0), Q(1), None), "invisible final mark")
                blind = read(length, g, lambda u, r: (switches(u, r)[0], None), refine=True)
                need(blind.sign is None and blind.minimum <= ratio <= blind.maximum,
                     "polarity withheld")
    # All first-return bits coincide after the lists are swapped.
    need(first_return(True, False) == (True, False)
         and first_return(False, True) == (True, True), "hidden orientation")
    # Move a single discrepancy away from the named probe. The new order
    # keeps both counts. Without the declared schedule the implication fails.
    x = [0]*(size-g-1) + [1]*(g+1)
    x[0], x[probe] = x[probe], x[0]
    need(sum(x) > g and x[probe] == 0, "free permutation control")


def unsorted():
    """With no matching order the interior signed sum is sharp to one mark."""
    length, g = 3, 2
    size = length*g
    for left in range(1 << size):
        for right in range(1 << size):
            above = 0
            for k in range(size-g):
                s0, s1 = (x >> k & 1 for x in (left, right))
                moved, different = first_return(s0, s1)
                if moved:
                    above += 1 if different else -1
            gap = right.bit_count()-left.bit_count()
            need(abs(gap-above) <= g, "unordered interior bound")
    # Every omitted interior rank can conceal the first excess.
    for hidden in range(size-g):
        reply = [0]*(size-g)+[1]*g
        reply[hidden] = 1
        need(sum(reply) == g+1 and not any(x for i, x in enumerate(reply[:size-g])
                                           if i != hidden), "unseen discrepancy")


def issued_base(kind, n):
    node, edge = paper.prepared(kind, n)

    @lru_cache(None)
    def read_site(x):
        # The original coordinate scale has doubled to include edge midpoints.
        odd = [i for i, v in enumerate(x) if v % 2]
        pos = tuple(v // 2 for v in x)
        if not odd:
            values = node(pos)
            return values[:16] + (0,)*48 + values[16:]
        need(len(odd) == 1, "not an edge midpoint")
        r = odd[0]
        row = [0]*74
        for a in (0, 1):
            k = 16 + 24*a + 6*r
            row[k:k+6] = [s*v for s, v in zip(SIGNS, edge(pos, r, a))]
        return tuple(row)
    return read_site


def raw_rows(markers, base, n, t, *, delivery=None):
    """Both signed comparisons in clock order. Keep all 74 before reductions."""
    changes = clock.issued_differences(n, base, markers, widths=(n**6, t), delivery=delivery)
    need(len(changes) == 74 and all(len(pair) == 2 for pair in changes), "74 both signs")
    scale = Q(n**8, 32*(2*t)**4)
    return [(-int(left)*scale, int(right)*scale) for left, right in changes]


def study_order(raw, orient_rotations=True):
    for j in ORDER:
        a, b = raw[j]
        if orient_rotations and 16 <= j < 64 and SIGNS[(j-16) % 6] < 0:
            # Reversing a basis vector exchanges the two sides and changes the sign.
            yield -b, -a
        else:
            yield a, b


def signed(markers, base, n, t, orient_rotations=True):
    return study_order(raw_rows(markers, base, n, t), orient_rotations)


def cut(markers, base, n, t, powers, degree):
    # Use the same issued centre for the two endpoints. Only the new data
    # are rounded, without first aligning the old numerators to n(n+1).
    old = base(ORIGIN)
    m = Q(n+1, n)
    def end(factor):
        values = [v*factor**d for v, d in zip(old, powers)]
        delta = tuple((v + Q(1, 2)) // 1 - w for v, w in zip(values, old))
        need(all(abs(i+j) < 8*n**6 for i, j in zip(old, delta)), "window")
        return int(clock.issued_differences(n, base, markers, {ORIGIN: delta},
                                            widths=(n**6, t)))
    return Q((end(m) - end(1/m))*n*n, 32*(2*t)**4) / (m**degree - m**(-degree))


def compare_limits(data, n, rows, initial, local, current):
    """Pair balance B and three independent changes of the grid data.

    All four profiles have identity frame at the origin. No fitted factor.
    Deliberately leave the triple count and both individual scalar rows out
    of the predicted errors. Compare to those measurements afterwards.
    """
    B = data["balance"]
    time = sum(rows[0])/2
    lam = (-B - 3*time)/10
    s00 = (B - 7*time)/10
    waves = [(-2*local-4*lam+sign*current)/6 for sign in (1, -1)]
    scalar = [sum(rows[j])*v/(6*n**6) for j, v in enumerate(initial[64:66], start=16)]
    errors = [lam-data["lambda"], s00-data["S_uu"], time+data["E_uu"]]
    for a, b, c in zip(waves, data["wave"], scalar):
        errors.extend((a-b, a-c))
    error = max(abs(x) for x in errors)
    need(error*n**2 < 200, ("crossed identities", n, error))
    return error


def recover_signs(kind, n, cap, table, expected):
    """Decode the original study. Compare with the clock only after reading."""
    counts, unit = signature_gaps(kind, n)
    t = n**12*isqrt(n)
    length = 16*t
    g = 288*PATHS*length**3*(n//16)**4
    need(g == unit*576*16**3*n**18*(n//16)**4, "compressed ranks")
    coarse_calls = full_calls = exact = 0
    for j, pair in enumerate(counts):
        for k, change in enumerate(pair):
            coarse = inspect_gap(length, g, change, refine=False, unit=unit)
            full = inspect_gap(length, g, change, refine=True, unit=unit)
            x = table[j][k]/cap
            need(Q(change, g) == x, (kind, j, k, "two independent integer totals"))
            need(coarse.minimum <= abs(x) <= coarse.maximum and
                 coarse.marks == full.marks == last_interior(n, t, table[j][k]),
                 "bracket from the returned letter")
            need(coarse.calls <= 1+2*coarse.marks.bit_length() and
                 full.calls <= coarse.calls+(g//unit-1).bit_length(), "query bound")
            if full.marks:
                need(coarse.sign == full.sign and
                     full.minimum == full.maximum and full.sign*full.minimum == x,
                     (kind, j, k, "exact response from first returns"))
                exact += 1
            else:
                need(full == Reading(0, 1, Q(0), Q(1), None), "no invented sign")
            coarse_calls = max(coarse_calls, coarse.calls)
            full_calls = max(full_calls, full.calls)
    need(exact == 2*len(expected), "both signs")
    print(f"{kind:10} {exact} exact, {148-exact} bounded, max probes {coarse_calls}/{full_calls}")


def early_reading(kind, n, markers, base, report=False):
    """Use (Ск43ч) on a single record. Never average signs or internal rows."""
    t = n**12*isqrt(n)
    raw = raw_rows(markers, base, n, t)
    table = list(study_order(raw))
    cap = Q(73728*(n//16)**4*n**8, t)
    need(isqrt(n)**2 == n and n % 16 == 0 and cap == Q(9, 8*isqrt(n)), "resolution")
    frame = {0, 5, 10, 15}
    fields = {16, 17}
    expected = {"line": set(), "transverse": set(), "circle": fields,
                "radiation": frame, "extra": frame | fields}[kind]
    names = {**{5*i: f"e{i}{i}" for i in range(4)}, 16: "ell0", 17: "ell15"}
    for label, rows, wanted in (("study", table, expected),
                                ("clock", raw, {ORDER[i] for i in expected})):
        for side in (0, 1):
            failed = {i for i, row in enumerate(rows) if abs(row[side]) > cap}
            need(failed == wanted, (kind, label, n, side, failed, wanted))
    for j, pair in enumerate(table):
        missed = [last_interior(n, t, v) for v in pair]
        need(all((m > 0) == (j in expected) for m in missed), (kind, n, j, missed))
        if kind == "extra" and j in expected:
            target = -Q(15, 8) if j in fields else -Q(15, 16)
            need(all(abs(v-target) < Q(1, n*n) for v in pair), "extra branch")
        if report and j in expected:
            ratios = [abs(v)/cap for v in pair]
            print(f"{kind:10} {names[j]:5} {j:2}->{ORDER[j]:2}",
                  *(f"{float(x):14.9f}" for x in pair),
                  *(f"{float(x):9.5f}" for x in ratios), *missed)
    if report:
        recover_signs(kind, n, cap, table, expected)
        small = max(abs(v) for j, pair in enumerate(table) if j not in expected for v in pair)
        print(f"{kind:10} within limit: {74-len(expected)} rows, max |response|={float(small):.6g}")
        scale = cut(markers, base, n, t, SCALE, 2)
        current = cut(markers, base, n, t, RELATIVE, 1)
        if kind == "extra":
            need(current == 0 and abs(scale) < Q(1, n*n), "same fine settings")
        print(f"{kind:10} local scale={float(scale):.6g} relative current={float(current):.6g}")


def original_comparison(markers, kinds):
    samples = homogeneous(report=False)
    agreement = 0
    for kind in kinds:
        previous = None
        for n in (8, 16, 32, 64, 128, 256):
            base, t = issued_base(kind, n), n**12
            rows = list(signed(markers, base, n, t))
            published, density = study_rows(kind, n)
            need(len(published) == len(rows) == 74, "coordinates")
            for j, pair in enumerate(rows):
                need(pair == published[j], (kind, n, j))
                agreement += 2
            if kind == "extra" and n in (64, 128):
                # Separate regime (Ск43г). One pending receipt, fixed 256 starts.
                bound = Q(147456*256, n**4)
                need(all((abs(x) <= bound) == (n == 64) for j in (0, 16) for x in rows[j]),
                     "one pending receipt")
            if n == 16 and kind == "transverse":
                wrong = list(signed(markers, base, n, t, orient_rotations=False))
                need(any(rows[i] != wrong[i] for i in range(26, 74)), "swapped sign control")
            if n not in (16, 64, 256):
                continue
            local = cut(markers, base, n, t, SCALE, 2)
            current = cut(markers, base, n, t, RELATIVE, 1)
            a, b = base(ORIGIN)[64:66]
            reference = (a*sum(rows[16])-b*sum(rows[17]))/(2*n**6)
            need(abs(local-density)*n**3 < 100, "unaligned scale test")
            need(abs(current-reference)*n**3 < 100, "unaligned current test")

            if (kind, n) in samples:
                err = compare_limits(samples[kind,n], n, rows, base(ORIGIN), local, current)
                need(previous is None or 10*err <= previous, "two independent implementations")
                previous = err
                if n == 256:
                    print(kind, "crossed calibration error:", f"{float(err):.6g}")

            if kind == "extra":
                need(current == 0 and abs(local) < Q(1, n*n), "short conditions")
                early_reading(kind, n, markers, base)
    need(agreement == 4440, "incomplete coverage")
    print(agreement, "exact one-sided densities match the original table.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--receipts", action="store_true",
                        help="test price calibration and first returns including all five profiles at n=1024")
    args = parser.parse_args()
    paper.mp.dps = 70
    need(SIGNS == (1, 1, 1, -1, -1, -1), "generator convention changed")
    markers = clock.literal_retention()
    receiver()
    payment_accuracy()
    unsorted()
    kinds = ("line", "transverse", "circle", "radiation", "extra")
    if not args.receipts:
        original_comparison(markers, kinds)

    n = 1024
    print("n=1024   tolerance=9/256   rows in study -> clock, zero based")
    print("profile    field  rows    response(-)    response(+)    ratio-    ratio+  marks- marks+")
    for kind in kinds:
        early_reading(kind, n, markers, issued_base(kind, n), report=True)


if __name__ == "__main__":
    main()
