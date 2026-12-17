"""An operational price selector on the 11-layer example. Exact Z[a].

A whole column of the delayed comparison is routed before either real
admission. Independent tests include a rotated clock, wrong signs,
contractions with missing norm, lower rank and a dark summand.
"""
from functools import lru_cache
from fractions import Fraction

from check_tag_journal import bracket, higher, neg
from check_tag_selection import (
    A, D, H, ID, I, P, ROOT, SECOND, Z, ZERO, add, adjoint, apply,
    check, combine, cut_data, golden, inner, join, mul, orbit, paid_clock,
    proj, scale,
)
from check_tag_weights import power, seam, sq

AP = mul(A, P)
REFLECT = scale(2, AP)
DEN = scale(4, H)
MULT = scale(8, sq(H))


def diagonal(ops):
    return [{D*t+j: v for j, v in col.items()} for t, q in enumerate(ops) for col in q]


def mm(t, u):
    return [apply(t, x) for x in u]


def minus(x, y):
    return combine((I, x), (neg(I), y))


def tensor(x, y):
    return {(i, j): mul(a, b) for i, a in x.items() for j, b in y.items()}


def experiment(x, signal):
    # Blank-return and physical P have already acted on the signal.
    # No division by success. Pointer zero has guaranteed component h*x.
    check(inner(x, x) == I, "unit preparation")
    old = {(0, i): z for i, z in x.items()}
    y = {(0, i): mul(H, z) for i, z in x.items()}
    y.update({(1, i): mul(REFLECT, z) for i, z in signal.items()})
    lr = tensor(y, old)
    rl = tensor(old, y)
    yes = (combine((A, lr)), combine((P, rl)))
    no = (combine((neg(P), lr)), combine((A, rl)))
    trial = combine((neg(P), yes[0]), (A, yes[1]))
    opposite = combine((A, no[0]), (P, no[1]))
    e = inner(trial, trial)
    check(e == inner(opposite, opposite) == mul(MULT, inner(signal, signal)), "pointer mass")
    l = inner(y, y)
    c = sq(inner(old, y))
    check(c == sq(H) and higher(l, Z), "no empty comparison")
    overlap = add(mul(mul(P, l), mul(sq(P), l)), mul(mul(sq(P), l), mul(P, l)),
                  scale(-2, sq(mul(AP, c))))
    check(overlap == mul(e, add(l, c)), "any reader on the tag alone")
    check((overlap == Z) == (not signal), "exact independent comparison")
    return e


@lru_cache(maxsize=None)
def compare(actual, ideal):
    z = add(mul(AP, actual), neg(mul(AP, ideal)))
    e = experiment(ROOT, {0: z} if z != Z else {})
    check(e == scale(8, mul(power(P, 9), sq(add(actual, neg(ideal))))), "clock comparison")
    return e


def clock_tests(path, n):
    check(len(path) == 2*n+1, "complete input including the last advance")
    bad = []
    for i, x in enumerate(path[:-1]):
        for j, y in enumerate(path):
            d = abs(i-j)
            ideal = I if not d else H if d == n else SECOND if d == 2*n else Z
            if compare(inner(x, y), ideal) != Z:
                bad.append((i, j))
    return bad


def prefixes(total):
    # Fixed register of t bits. Do not measure a stopping time.
    bags = [[()], [(0,)]]
    while len(bags[-1]) < total:
        bags.append([(0,)+s for s in bags[-1]] + [(1,)+s for s in bags[-2]])
    t = len(bags)-1
    words = bags[t]
    # Expand the actual register and erase its unused suffixes.
    labels = {s: i for i, s in enumerate(words)}
    mass = [Z]*len(labels)
    missing = Z
    for w in range(1 << t):
        code, charge, v = (), 0, I
        for j in range(t):
            bit = (w >> j) & 1
            v = mul(v, P if bit else A)
            if charge < t:
                code += (bit,)
                charge += 1+bit
        if charge == t:
            k = labels[code]
            mass[k] = add(mass[k], sq(v))
        else:
            check(charge == t+1, "one overshoot")
            missing = add(missing, sq(v))
    κ = power(P, t)
    check(mass == [κ]*len(words), "equal amplitudes after inverse")
    check(add(*mass, missing) == I, "all branches retained")
    check(higher(scale(total, κ), sq(P)) and higher(I, scale(total, κ)), "constant efficiency")
    return t, mass


def cross(path, ref, n, mass):
    # Each X_i R_j^* term uses its own prefix. h is a G^2 amplitude.
    # This is formed from the columns, without the known change of frame.
    terms = []
    for i in range(n):
        for s, u in ((i, i), (i+n, i+n), (i, i+n), (i+n, i)):
            terms.append((mul(mass[len(terms)], I if s == u else neg(H)), s, u))
    result = [[] for _ in range(2*n)]
    for w, s, u in terms:
        for c, z in ref[u].items():
            result[c].append((mul(w, z), path[s]))
    return [combine(*v) for v in result]


def direct_probe(crossed, E, Pmed, x):
    total = Z
    for i in range(len(E)):
        output = apply(crossed, minus({i: I}, E[i]))
        signal = apply(Pmed, output)
        total = add(total, experiment(x, signal))
    return total


def geometry(Pmed, V, E, e, factor):
    # The full rotation identity, including non-nested projections.
    pv, ve = mm(Pmed, V), mm(V, E)
    loss, gap = Z, Z
    for z, y in zip(pv, ve):
        d = minus(z, y)
        a = minus(z, apply(Pmed, y))
        gap = add(gap, inner(d, d))
        loss = add(loss, inner(a, a))
    ep = add(*(x.get(i, Z) for i, x in enumerate(E)))
    mp = add(*(x.get(i, Z) for i, x in enumerate(Pmed)))
    check(e == mul(factor, loss), "measured projection loss")
    check(gap == add(scale(2, loss), ep, neg(mp)), "rank plus mixed terms")
    if higher(mp, ep) or ep == mp:
        check((e == Z) == (pv == ve), "selection iff")
    return loss


def clock_controls(layers, n, ref):
    tape = join(layers)
    check(not clock_tests(ref, n), "full Gram and shifted Gram")
    for other in (paid_clock(-1)[0], seam(layers, True)[0]):
        bad = clock_tests(orbit(join(other), 2*n, ROOT), n)
        check((0, n) in bad and (0, 2*n) not in bad, "opposite orientation")
    loss = tape.copy()
    loss[1] = combine((P, tape[1]))
    bad = clock_tests(orbit(loss, 2*n, ROOT), n)
    check((0, n) not in bad and (0, 2*n) in bad, "first hit preserved, second changed")
    shifted_root = combine((A, ROOT), (P, ref[1]))
    bad = clock_tests(orbit(tape, 2*n, shifted_root), n)
    check((0, 1) in bad and (0, n) not in bad and (0, 2*n) not in bad,
          "early return lost, long calibration unchanged")
    # A two-dimensional inaccessible rotation costs heat (dimension
    # changes) yet leaves all the comparisons on the cyclic sector intact.
    extra = tape + [{2*n: A, 2*n+1: P}, {2*n: neg(P), 2*n+1: A}]
    check(orbit(extra, 2*n, ROOT) == ref, "dimension witness necessary")
    check(len(extra) > 2*n, "extra paid modes")


def audit():
    layers = paid_clock()[0]
    n = len(layers)*D//2
    ref = orbit(join(layers), 2*n, ROOT)
    check(add(P, sq(P)) == I and add(I, neg(sq(H))) == DEN, "golden constants")
    check(orbit(golden(1), 4, ROOT)[4][0] == SECOND, "G^4 reference")
    clock_controls(layers, n, ref)
    t, slots = prefixes(4*n)
    coeff = mul(DEN, slots[0])
    factor = mul(MULT, sq(coeff))
    check(factor == scale(128, power(P, 12+2*t)), "absolute tag scale")
    check((n, t, len(slots)) == (88, 13, 377), "smallest register")
    lo, hi = bracket(factor)
    check(Fraction(14, 10**7) < lo <= hi < Fraction(16, 10**7), "certified scale")
    _, _, active, _ = cut_data(layers, 0)
    E = diagonal(active)
    samples = [(0, False, 0), (4, False, 2), (8, False, 2), (0, True, 1)]
    for changed in (False, True):
        # The second representation changes the old active image itself.
        gauges = [ID]*len(layers)
        if changed:
            gauges[2], gauges[4], gauges[8] = golden(4), golden(8), golden(2)
        V = diagonal(gauges)
        wire = mm(mm(V, join(layers)), adjoint(V))
        path = orbit(wire, 2*n, ROOT)
        check(not clock_tests(path, n), "all advance comparisons after basis change")
        crossed = cross(path, ref, n, slots)
        check(crossed == [combine((coeff, q)) for q in V], "recovered map on all time columns")
        for extra, dormant, expected in samples:
            P0 = diagonal(cut_data(layers, extra, dormant)[3])
            Pmed = mm(mm(V, P0), adjoint(V))
            e = direct_probe(crossed, E, Pmed, ROOT)
            loss = geometry(Pmed, V, E, e, factor)
            check(loss == scale(expected, I) and e == scale(expected, factor), "active count")
        short = active.copy()
        short[2] = ZERO
        reduced = mm(mm(V, diagonal(short)), adjoint(V))
        e = direct_probe(crossed, E, reduced, ROOT)
        check(e == Z and mm(reduced, V) != mm(V, E), "need old distinctions")
        tilted = active.copy()
        tilted[2] = proj(golden(4)[0])
        rotated = mm(mm(V, diagonal(tilted)), adjoint(V))
        e = direct_probe(crossed, E, rotated, ROOT)
        check(geometry(rotated, V, E, e, factor) == sq(P), "unseen change at equal rank")
    print("n=88  D/r=176  distinct delay pairs=31152  slots=352/377  register=13")
    print("leak per Spin=0,2,2,1  tilted=p^2  missing live axis=undetected without lower bound")
    print("one extra axis: 1.4e-6 < 128*p^38 < 1.6e-6, before conditioning")
    print("orientation, second return, early return, changed basis and dark space controls OK")


if __name__ == "__main__":
    audit()
