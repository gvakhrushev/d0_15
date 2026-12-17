"""Exact checks for the fixed-raw-matrix clock result.

No eigensolver, tolerance, or sampling. The positive tests use the same
11-stage clock as the replica test and the tensor closure on the same work.
The hostile example has a cyclic root and 24 coordinates per Spin copy.
"""
from fractions import Fraction as F

from check_tag_selection import (
    A, D, I, ID, P, Z, add, adjoint, apply, check, combine, golden, inner,
    mul, paid_clock, parity, product, scale, tag, trace,
)


def neg(x):
    return scale(-1, x)


def ff(x, y):
    """F_4, alpha^2=alpha+1, alpha stored as the binary number 10."""
    v = (x if y & 1 else 0) ^ (2*x if y & 2 else 0)
    return v ^ (7 if v & 4 else 0)


def red(q):
    u = 0
    for c in reversed(q):
        u = ff(2, u) ^ (c % 2)
    return u


def sq(x):
    return ff(x, x)


def mod_two():
    check(red(I) == 1 and red(A) == 2 and red(P) == 3, "residue field")
    for c in (I, A, P, mul(A, P), add(A, P), add(I, neg(A)), neg(P)):
        for d in (I, A, P, neg(A), add(I, A)):
            check(red(mul(c, d)) == ff(red(c), red(d)), "multiplication")
            check(sq(red(c) ^ red(d)) == sq(red(c)) ^ sq(red(d)), "Frobenius")
    # eta = +/- (a +/- i p). Its product with its conjugate is 1.
    for re in (A, neg(A)):
        for im in (P, neg(P)):
            h = add(re, neg(I))
            check(add(mul(re, re), mul(im, im)) == I, "unit eta")
            check(add(mul(h, h), neg(mul(im, im))) == scale(2, mul(h, re)),
                  "real component of (eta-1)^2")
            check(red(h) != 0 and red(re) ^ red(im) == 1,
                  "eta reduces to one, and its real part does not")
    check(mul(add(I, A), add(I, neg(A))) == mul(P, P), "unit denominator")
    # For a+b X^2 and b X^2 the reduced resultant is (a*b)^2.
    for a in range(1, 4):
        for b in range(1, 4):
            check(sq(ff(a, b)) != 0, "opposite phases cannot align")


def row_certificate(row):
    check(inner(row, row) == I, "unit row")
    f = 0
    for x in row.values():
        f ^= red(x)  # all phases reduce to one
    check(sq(f) == 1, "no vanished port after a paid prefix")


def reference():
    stages, raw = paid_clock()
    check(len(raw) == 336 and D == 16, "input word")
    work = stages[:8]
    old = work + [golden(1 << j) for j in range(4) for _ in range(2 << j)]
    for label, steps in (("ZC4", old), ("ZC12c", stages)):
        prefix = ID
        first = None
        for k, u in enumerate(steps, 1):
            check(product(adjoint(u), u) == ID, "unitary layer")
            prefix = product(u, prefix)
            for row in adjoint(prefix):
                row_certificate(row)
                if (label == "ZC12c" and first is None and
                        {i//2 % 2 for i in row} == {0, 1}):
                    partial = [0, 0]
                    for i, x in row.items():
                        partial[i//2 % 2] ^= red(x)
                    check(all(sq(x) != 0 for x in partial), "two unit parts")
                    first = k
            if k == len(work):
                check(prefix == ID, "the whole preparation was inverted")
        if label == "ZC12c":
            check(first == 4, "the first mixed pair is G_f")
            print("ZC12c: all 176 port rows retained, first parity crossing at layer 4.")
        else:
            check(len(steps) == 38, "paid length of tensor closure")
            exponents = {2*sum((1 if x & 1 << j else -1)*(1 << j)
                               for j in range(4)) for x in range(D)}
            check(len(exponents) == D, "simple tensor modes")
            print("ZC4: all 608 port rows retained; 16 different phase exponents.")


def prod(u, v):
    return [apply(u, col) for col in v]


def ident(n):
    return [{i: I} for i in range(n)]


def proj(n, s):
    return [{i: I} if i in s else {} for i in range(n)]


def difference(t, u):
    return [combine((I, x), (neg(I), y)) for x, y in zip(t, u)]


def closed(layers):
    return [{4*((k+1) % len(layers))+j: v for j, v in col.items()}
            for k, u in enumerate(layers) for col in u]


def terms(layers, cuts):
    """Entire prefix statistics on the maximally mixed input and every live axis."""
    result = []
    for k, u in enumerate(layers):
        src = cuts[k]
        dest = cuts[(k+1) % len(cuts)]
        first = prod(u, src)
        second = prod(dest, first)
        denied = difference(first, second)
        returned = prod(adjoint(u), second)
        # Retain the actual branch operators, not only their traces.
        result.append((src, first, second, denied, returned, prod(src, returned),
                       prod(adjoint(denied), denied)))
    return result


def hostile():
    n, d = 4, 24
    ref = ident(n)
    x = adjoint(golden(1)[:n])
    y = adjoint(golden(2)[:n])
    mid = ref[:2] + golden(1)[2:n]
    minus = [mid[0], {1: neg(I)}] + mid[2:]
    layers = [x, y, minus, mid, adjoint(y), adjoint(x)]
    v = prod(adjoint(x), adjoint(y))
    check(len(v[0]) == 4 and len(adjoint(v)[0]) == 4, "all modes meet the root")
    check(prod(adjoint(v), v) == ref, "change of basis")
    # After two rotations the frame parity is restored. The two pure
    # wires keep parity separately during the middle pair of layers.
    for k, layer in enumerate(layers):
        for i, col in enumerate(layer):
            for j, amp in col.items():
                def credit(t, b):
                    return 2+(parity(b) ^ int(t % 2 == 1 and not (t == 3 and b < 2)))
                exp = 0 if len(col) == 1 else 1 + int(i != j)
                start, end = credit(k, i), credit(k+1, j)
                check((exp+start+end) % 2 == 0, "integer credit frame")
                check(mul(amp, amp) == (I, P, mul(P, P))[exp], "oriented weight")
    # D' = D / p^2 on port 1 in stage 3 only. The same raw matrix is used.
    diag = [ref[0], {1: P}] + ref[2:]
    actual = layers.copy()
    actual[2] = prod(diag, layers[2])
    actual[3] = prod(layers[3], diag)
    U, T = map(closed, (layers, actual))
    check(prod(adjoint(U), U) == ident(d), "reference isometry")
    S = ident(d)
    S[13] = {13: P}
    check(prod(prod(S, U), S) == T, "same raw matrix, changed positive degrees")
    lost = difference(ident(d), prod(adjoint(T), T))
    expect = [{} for _ in range(d)]
    for i in (9, 13):
        expect[i] = {i: P}
    check(lost == expect and trace(lost) == scale(2, P), "PSD loss on two inputs")
    # v is a unit-circle mode supported on the whole cycle. Its port 1
    # at stage 3 vanishes, despite connectivity and cyclicity of the root.
    blocks = [v[0]]
    for g in layers[:-1]:
        blocks.append(apply(g, blocks[-1]))
    vec = {4*k+i: z for k, block in enumerate(blocks) for i, z in block.items()}
    check(13 not in vec and apply(T, vec) == apply(U, vec) == vec, "radius one")
    seen = {0}
    for _ in range(d):
        seen |= {j for i in seen for j in U[i]}
    check(len(seen) == d, "connected directed support")
    # In the v basis the four return modes are +1, -1 and the G^2 pair.
    mon = ref
    for g in layers:
        mon = prod(g, mon)
    check(prod(adjoint(v), prod(mon, v)) == prod(mid, minus), "simple return spectrum")
    root = {0: I}
    cuts = [proj(n, {0} if k <= 2 else set()) for k in range(6)]
    check(terms(layers, cuts) == terms(actual, cuts), "all early records coincide")
    effects = terms(layers, cuts)
    for k in range(6):
        operator = effects[k][-1]
        live = 0 if k >= 3 else 1
        q = Z if not live else (I if k == 2 else mul(P, P))
        check(trace(operator) == q, "identical working feedback")
        leakage = difference(effects[k][4], effects[k][5])
        u = trace(prod(adjoint(leakage), leakage))
        check(u == add(q, neg(mul(q, q))), "u=v=w, hence epsilon zero")
        if live:
            end = ref
            for g in layers[k:2]:
                end = prod(g, end)
            for mask in range(16):
                sign = [{i: neg(I) if mask & (1 << i) else I} for i in range(4)]
                phase = prod(adjoint(end), prod(sign, end))
                err, c = tag(root, phase, cuts[k])
                check(err == Z and c != Z, "all live tag questions pass")
    # f'' <= chi f' and exp(2*chi) <= 1/(1-2*chi).
    # p>3/5 gives beta=2(1-p)<4/5. Use chi<2/55.
    chi = F(2, 55)
    gap = F(6, 5)-d*chi/(1-2*chi)
    check(gap > F(1, 4), "strict heat gap in units of the derivative")
    print("Connected cyclic-root control: same prefix, tags and F, different heat.")
    print("Loss = 2*p, saturated eigenvalue = 1, (Z(T)-Z(U))/(2*f'(0)) > 1/4.")


if __name__ == "__main__":
    mod_two()
    reference()
    hostile()
