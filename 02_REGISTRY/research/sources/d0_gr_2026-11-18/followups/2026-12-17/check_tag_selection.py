"""Two tag tests on the same paid ZC12c clock. Exact Z[a], a^4+a^2=1.

Columns are sparse. Tensor with the identity on Spin for the physical
multiplicity. Even the control with two different cuts has NO dark
clock summand. No comparison of tiny floating point differences is used.
"""
from fractions import Fraction
from math import factorial

from check_return_saturation import (
    A, P, H, H2, I, Z, SECOND, add, adjoint, check, clock, combine,
    inner, monitored, mul, orbit, scale,
)

D = 16                       # reserve, reserve, f, b
ROOT = {0: I}
ID = [{i: I} for i in range(D)]
ZERO = [{} for _ in range(D)]


def apply(t, x):
    return combine(*((v, t[i]) for i, v in x.items()))


def product(u, v):
    return [apply(u, x) for x in v]


def linear(*terms):
    return [combine(*((a, t[i]) for a, t in terms)) for i in range(D)]


def complement(t):
    return linear((I, ID), (scale(-1, I), t))


def trace(t):
    return add(Z, *(x.get(i, Z) for i, x in enumerate(t)))


def hs2(t):
    return add(*(inner(x, x) for x in t))


def proj(*columns):
    return [combine(*((x.get(i, Z), x) for x in columns)) for i in range(D)]


def golden(bit):
    return [{i: A, i ^ bit: scale(-1 if i & bit else 1, P)} for i in range(D)]


def parity(x):
    return bin(x).count("1") % 2


def closing_layers(sign):
    # ZC12c uses the parity of the whole word for its final coordinate.
    # Re-express the three actual layers in ordinary binary coordinates.
    def convert(i):
        return i ^ parity(i >> 1)

    cyc = clock(D//2)
    layers = []
    for t in range(3):
        layer = []
        for i in range(D):
            color = sign if t == 2 and i//2 == D//2-1 else 1
            layer.append({convert(j % D): scale(color, a)
                          for j, a in cyc[D*t+convert(i)].items()})
        layers.append(layer)
    return layers


def paid_clock(sign=1):
    b, f = golden(1), golden(2)
    work = [b, adjoint(b), b, f]
    layers = work + [adjoint(u) for u in reversed(work)] + closing_layers(sign)
    # Check every arrow against ZC7, including the inverse and seam.
    raw = []
    for t, u in enumerate(layers):
        check(product(adjoint(u), u) == ID, "isometry on every input")
        for i, col in enumerate(u):
            for j, amp in col.items():
                k = 0 if t == len(layers)-1 else 1 + int(i != j)
                a = 2 + (parity(i) ^ (t % 2))
                b = 2 + (parity(j) ^ (((t+1) % len(layers)) % 2))
                twice = k + a + b
                check(twice > 0 and twice % 2 == 0, "positive integer work")
                check(amp in ((I, A, P)[k], scale(-1, (I, A, P)[k])),
                      "normalized signed entry")
                raw.append((t, i, j, twice//2-a-b, a, b, amp == (I, A, P)[k]))
    return layers, tuple(raw)


def join(layers):
    return [{((t+1) % len(layers))*D+j: v for j, v in x.items()}
            for t, u in enumerate(layers) for x in u]


def degree_rigidity(layers):
    # On each support edge the ratio of two positive scalings at its
    # endpoints has product one. An odd cycle fixes even the degrees.
    tape = join(layers)
    reverse = adjoint(tape)
    todo, color, odd = [0], {0: 0}, False
    while todo:
        i = todo.pop()
        for j in set(tape[i]) | set(reverse[i]):
            if j in color:
                odd |= color[j] == color[i]
            else:
                color[j] = 1-color[i]
                todo.append(j)
    check(len(color) == len(tape) and odd, "one nonbipartite component per Spin")


def marks(suffix):
    # All 16 binary sign functions on the four public (f,b) outcomes.
    for s in range(16):
        diag = [{i: scale(-1 if (s >> (i % 4)) & 1 else 1, I)} for i in range(D)]
        yield product(adjoint(suffix), product(diag, suffix))


def tensor(x, y):
    return {D*i+j: mul(a, b) for i, a in x.items() for j, b in y.items()}


def tag(x, phase, cut):
    # Actually form both tensor paths and read the other golden column.
    # The reversed input gives the opposite sign of this difference.
    y, ref = apply(cut, apply(phase, x)), apply(cut, x)
    check(ref == x, "live before phase")
    left, right = tensor(y, ref), tensor(ref, y)
    ab = mul(A, P)
    err = combine((scale(-1, ab), left), (ab, right))
    mass = inner(err, err)
    c = inner(x, apply(phase, x))
    residual = combine((I, y), (scale(-1, c), x))
    check(mass == scale(2, mul(H, inner(residual, residual))), "replica identity")
    return mass, c


def frame_mark(frame, w):
    # C_w sends word 1 to w. SWAP moves the first wire to the pivot,
    # then use one CX per remaining set bit of w. The zero word is fixed.
    pivot = w & -w
    cx = []
    for i in range(D):
        j = i ^ (1 | pivot) if bool(i & 1) != bool(i & pivot) else i
        cx.append(ID[j ^ (w ^ pivot) if j & pivot else j])
    check(cx[0] == ROOT and cx[1] == ID[w], "corner transport")
    gates = product(frame, product(cx, golden(1)))
    z = [{i: scale(-1 if i & 1 else 1, I)} for i in range(D)]
    return product(gates, product(z, adjoint(gates)))


def cut_data(layers, extra, dormant=False):
    # At t=1 the extra column was prepared from 4, at t=2 it is 4 or 8.
    frames = [ID, layers[0], ID, ID]
    live = [v[0] for v in frames]
    active = [proj(x) for x in live] + [ZERO]*(len(layers)-4)
    cuts = active.copy()
    if extra:
        cuts[1] = proj(live[1], frames[1][4])
        cuts[2] = proj(live[2], ID[extra])
    if dormant:
        cuts[4] = proj(ID[4])   # No live address left, no tag at this stage.
    return frames, live, active, cuts


def certificate(layers, extra, dormant=False):
    frames, live, active, cuts = cut_data(layers, extra, dormant)
    baseline_data, first_moment, cover, hidden = [], [], [], 0
    reached = [ROOT]
    for t, (u, e, p) in enumerate(zip(layers, active, cuts)):
        pn = cuts[(t+1) % len(layers)]
        r = product(adjoint(u), product(pn, u))
        x = linear((I, p), (scale(-1, I), e))
        for m in (p, e, x, r):
            check(adjoint(m) == m and product(m, m) == m, "projective filters")
        check(product(p, e) == e, "all live columns")
        for state in reached:
            check(not apply(x, state), "no extra directions on reached history")
        reached = [apply(u, s) for s in reached]
        if t in (2, 3):
            bit = 1 if t == 2 else 2
            reached = [{i: a for i, a in s.items() if bool(i & bit) == value}
                       for s in reached for value in (False, True)]
        check(add(*(inner(s, s) for s in reached)) == I, "all recorded mass retained")
        f = product(p, product(complement(r), p))
        a = product(e, product(complement(r), e))
        c = product(x, product(complement(r), x))
        full = hs2(product(complement(p), product(r, p)))
        old = hs2(product(complement(p), product(r, e)))
        w = add(trace(a), scale(-1, hs2(a)))
        check(add(full, w, scale(-2, old)) == Z, "zero three-trial defect")
        check(product(c, c) == c and linear((I, a), (I, c)) == f, "whole spectrum")
        check(product(a, c) == ZERO, "orthogonal blocks")
        q = {2: mul(P, P), 3: I}.get(t, Z)
        check(a == linear((q, e)), "public issue and deadline")
        check(trace(c) in (Z, I), "integer extra exit")
        hidden += int(trace(c) == I)
        first_moment.append(trace(f))
        tags = []
        if t < 4:
            suffix = ID
            for op in layers[t:4]:
                suffix = product(op, suffix)
            for z in marks(suffix):
                err, coefficient = tag(live[t], z, p)
                check(err == Z and coefficient != Z, "no error, positive double pass")
                check(product(p, product(z, p)) == linear((coefficient, p)),
                      "even superpositions inside this P have the same response")
                tags.append((err, coefficient))
            if t in (1, 2):
                # These cuts have one old address. Every nonzero word is tested.
                total = Z
                for j in range(1, D):
                    z = frame_mark(frames[t], j)
                    mass, coeff = tag(live[t], z, p)
                    check(coeff == H, "positive return of the rotated tag")
                    hit = apply(p, frames[t][j])
                    check(mass == scale(8, mul(H2, inner(hit, hit))), "reserve axis")
                    total = add(total, mass)
                check(total == scale(8, mul(H2, trace(x))), "full tag sum")
                cover.append(total)
        baseline_data.append((trace(p), a, full, old, w, tags))
    return baseline_data, first_moment, tuple(cover), hidden


def returns(layers, sign):
    n = len(layers)*(D//2)
    tape = join(layers)
    path = orbit(tape, 4*n, ROOT)
    target = [I, scale(sign, H), SECOND]
    for _ in range(2):
        target.append(add(scale(2*sign, mul(H, target[-1])), scale(-1, target[-2])))
    check([v.get(0, Z) for v in path] ==
          [Z if k % n else target[k//n] for k in range(4*n+1)], "all delays")
    # The full orbit up to dimension 2n has n positive Gram pairs.
    for i in range(2*n):
        for j in range(2*n):
            want = I if i == j else scale(sign, H) if abs(i-j) == n else Z
            check(inner(path[i], path[j]) == want, "no dark clock summand")
    hit = monitored(tape, 2*n)
    check(hit[n-1] == scale(sign, H) and hit[2*n-1] == add(H2, scale(-1, I)),
          "signed first hits")
    return [mul(a, a) for a in hit], [mul(v.get(0, Z), v.get(0, Z)) for v in path]


def heat_gap(n):
    # Rational bounds on the analytic divided difference in the note.
    # Neither logarithms nor subtraction of rounded heat traces are needed.
    lo, hi = Fraction(61803398, 10**8), Fraction(61803399, 10**8)
    check(lo+lo**2 < 1 < hi+hi**2, "bracket p")
    check(2*hi**2*(1+Fraction(2, 22)) < 1, "exponential lower bound")
    tr = sum(Fraction(m, (35-m)**n) for m in (9, 11, 13))
    lower = 8*lo**3*(2*lo**2)**(n-1)*tr/(3*425*factorial(n))

    def upper(k):
        return 264*hi**3*(2*hi**2)**(k-1)/(359*22**k*factorial(k))

    check(n == 88 and Fraction(5, 10**265) < lower < upper(n) < Fraction(5, 10**264),
          "nonzero heat gap at n=88")
    check(upper(4) < Fraction(1, 2**20) and 2*hi**2 < 22,
          "heat gap smaller than the price quantum from n=4")


def verify():
    layers, raw = paid_clock()
    degree_rigidity(layers)
    base, keep, switch = [certificate(layers, i) for i in (0, 4, 8)]
    check(keep[0] == switch[0], "identical ranks, effects, three-trial data and tags")
    check(keep[1] != switch[1], "the first two outcomes break the tie")
    check([e[3] for e in (base, keep, switch)] == [0, 1, 2], "different Book prices")
    late = certificate(layers, 0, dormant=True)
    check(late[3] == 1 and late[2] == base[2], "no tag after the last live address")
    check(all(a[1:] == b[1:] for a, b in zip(late[0], base[0])),
          "the individual three-trial statistics also miss the late axis")
    check(keep[2] == switch[2] == (scale(8, H2),)*2, "strengthened tags reject both")
    for _, first, _, k in (base, keep, switch):
        check(add(*first) == add(mul(P, P), scale(1+k, I)), "absolute archive increment")
    minus, other = paid_clock(-1)
    check(raw != other, "orientation is part of the raw input")
    check(certificate(minus, 0) == base, "every admission event on the two cuts agrees")
    check(returns(layers, 1) == returns(minus, -1), "return probabilities lose the sign")
    heat_gap(len(layers)*(D//2))
    print(f"Z[a], a^4+a^2=1. {len(layers)} layers, {len(raw)} arrows, {len(join(layers))} axes per Spin input.")
    print("Connected support with an odd cycle. Even the positive degrees are unique.")
    print("Same clock. epsilon=e=0 on all cuts. K=0,1,2. Extra price per Spin = K*(-log(1-z)).")
    print("Opposite signed returns. Same masses through 4n. No dark modes. n=88.")
    print("Rational bounds on the heat gap: 5*10^-265 < H(+) - H(-) < 5*10^-264.")
    print("Full reserve test on each modified cut = 8*p^6. GR_closed=false.")


if __name__ == "__main__":
    verify()
