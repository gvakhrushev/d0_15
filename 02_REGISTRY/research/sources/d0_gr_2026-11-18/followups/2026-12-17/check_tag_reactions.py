"""Real returned signs for the paid two-copy test. Exact arithmetic.

d=2 media with one live and one inactive address, one protected control
and one padding address. Three or four scratch bits are returned coherently.
The old evidence and the received tag are separate wires.
"""
from fractions import Fraction

from check_tag_compare import tensor
from check_tag_journal import bracket, higher, neg
from check_tag_selection import (
    A, H, I, P, Z, add, adjoint, apply, check, combine, inner, mul, scale, trace,
)
from check_tag_weights import power, sq

D = 4
AP = mul(A, P)
BASE = add(I, scale(-2, H))
DIAG = scale(2, H)
CROSS = scale(4, mul(AP, H))
SAME = mul(CROSS, scale(2, AP))


def axis(i):
    return {i: I}


def identity(n):
    return [axis(i) for i in range(n)]


def mm(t, u):
    return [apply(t, x) for x in u]


def kron(t, u, width=None):
    rows = len(u) if width is None else width
    return [{rows*i+j: mul(x, y) for i, x in a.items() for j, y in b.items()}
            for a in t for b in u]


def plus(a, b):
    return add(a, neg(b))


def diff(t, u):
    return [combine((I, x), (neg(I), y)) for x, y in zip(t, u)]


def back(t, n):
    out = [{} for _ in range(n)]
    for i, col in enumerate(t):
        for j, value in col.items():
            out[j][i] = value
    return out


def gram(t):
    return [{i: inner(y, x) for i, y in enumerate(t) if inner(y, x) != Z} for x in t]


def gates(pairs, n):
    op = identity(n)
    used = set()
    for i, j, sign in pairs:
        check(i != j and not {i, j}.intersection(used), "disjoint pair")
        used.update((i, j))
        op[i] = {i: A, j: scale(sign, P)}
        op[j] = {i: scale(-sign, P), j: A}
    return op


def birth(mask, n):
    return gates(((i, i ^ mask, 1) for i in range(n) if not i & mask), n)


def signed_mask(kind, orientation):
    # W*, sign, W in algebraic order. The sign itself is diagonal.
    # Physical ports 0=c, 1=active, 2=inactive, 3=padding.
    same = kind == "same"
    N = D*(16 if same else 8)
    pairs, diag = [], []
    for i in range(N):
        port, ab, u = i % D, (i//D) % 4, (i//(4*D)) % 2
        s = 1
        if ab in (1, 2) and port in (1, 2):
            s = orientation*(-1 if u else 1)*(1 if ab == 1 else -1)
            if kind != "diagonal":
                if port == 1:
                    other = (i+1) ^ (8*D if same else 0)
                    pairs.append((i, other, -1 if ab == 1 else 1))
                else:
                    s *= -1
            elif port == 2 and ab == 2:
                s *= -1
        diag.append({i: scale(s, I)})
    layers = [birth(mask, N) for mask in (D, 2*D, 4*D)]
    if same:
        layers.append(birth(8*D, N))
    layers.append(gates(pairs, N))
    return layers + [diag] + [adjoint(u) for u in reversed(layers)]


def paid(layers):
    # Full arrows, including all failure outputs. Relative parity is
    # initially 0 on c and 1 on b_j. a_i takes either color.
    N = len(layers[0])
    red = (1, 2) if N == 16*D else (2,)
    initial = [int(i % D in red) ^ (bin(i//D).count("1") % 2) for i in range(N)]
    colors = initial
    out = identity(N)
    count = 0
    for op in layers:
        check(gram(op) == identity(N), "whole step is unitary")
        target = [None]*N
        for i, x in enumerate(op):
            for j, a in x.items():
                k = (I, P, sq(P)).index(sq(a))
                color = colors[i] ^ (k % 2)
                check(target[j] in (None, color), "same credit on incoming edges")
                target[j] = color
                twice = k + (2+colors[i]) + (2+color)
                check(twice % 2 == 0 and twice > 0, "positive integral work with frames")
                check(2*(twice//2)-4-colors[i]-color == k, "normalized arrow")
                count += 1
        colors = target
        out = mm(op, out)
    check(colors == initial, "reversible address coloring")
    check(out == adjoint(out) and mm(out, out) == identity(N), "literal sign")
    return out, count


def run(kind, orientation):
    out, count = paid(signed_mask(kind, orientation))
    N = len(out)
    cross = SAME if kind == "same" else CROSS
    check(higher(scale(5, cross), scale(2, I)) and not higher(cross, DIAG), "mixing strength")
    b = [{i: v for i, v in x.items() if i < D} for x in out[:D]]
    η = scale(orientation, H)
    expected = [axis(0), {1: BASE}, {2: BASE}, axis(3)]
    if kind != "diagonal":
        expected[1][2] = expected[2][1] = mul(cross, η)
    else:
        expected[2][2] = add(BASE, mul(DIAG, η))
    check(b == expected, "coherent block of the measured sign")
    for name, axes in (
        ("gold", [axis(1)]),
        ("tilt", [{1: A, 2: P}]),
        ("excess", [axis(1), axis(2)]),
        ("missing", []),
    ):
        support = [axis(0)] + axes
        m = len(support)
        check(gram(support) == identity(m), "active frame")
        cut = mm(support, back(support, N))
        z = {0: A, 2: P}
        x = apply(cut, z)
        y = apply(cut, apply(out, x))
        uu = inner(x, x)
        vv = inner(y, y)
        check(not higher(P, uu) and not higher(P, vv), "surviving control")
        lr, rl = tensor(y, x), tensor(x, y)
        wrong = combine((neg(AP), lr), (AP, rl))
        e = inner(wrong, wrong)
        u = apply(cut, axis(2))
        need = scale(2, mul(power(P, 12), inner(u, u)))
        check(not higher(need, e), "observable lower bound")
        check((e == Z) == (name in ("gold", "missing")), "reader on the successful tag")
        check(higher(mul(uu, vv), Z), "first and second contacts have success")
        # Before the double contact there are two independent old
        # alternatives with retained private copies. The two columns
        # lead to the same first probability even for a tilted filter.
        before = kron([z], [z], N)
        first = gram(mm(back(kron(support, support, N), N*N), before))
        check(first == [{0: sq(uu)}], "first admission")
        # On the second contact count every input, not just the two reached.
        one = mm(back(support, N), mm(out, support))
        acts = [kron(one, identity(m)), kron(identity(m), one)]
        W = []
        for _ in range(2):
            for op in acts:
                k = len(W)
                W.extend({i+k: val for i, val in col.items()} for col in op)
        check(len(W) == 4*m*m, "old bit, received bit, two admitted spaces")
        F = diff(identity(len(W)), gram(W))
        if kind != "diagonal":
            eig = {"gold": [Z], "tilt": [scale(2, AP)],
                   "excess": [I, neg(I)], "missing": []}[name]
            gamma = cross
        else:
            eig = {"gold": [Z], "tilt": [sq(P)],
                   "excess": [Z, I], "missing": []}[name]
            gamma = DIAG
        spectrum = [plus(I, sq(add(BASE, mul(mul(gamma, η), x)))) for x in eig]
        # At most two nonzero distinct eigenvalues. Check the entire
        # annihilating polynomial as well as the traces with multiplicity.
        residue = F
        for root in spectrum:
            linear = [{j: root} for j in range(len(W))]
            residue = mm(residue, diff(F, linear))
        check(not any(residue), "second effect spectrum")
        check(trace(F) == scale(4*m, add(Z, *spectrum)), "multiplicity in the determinant")
        check(trace(mm(F, F)) == scale(4*m, add(Z, *(sq(x) for x in spectrum))),
              "second power with multiplicity")
        if name == "gold":
            check(uu == P and vv == P and e == Z, "constant pre- and post-test price")
    return count


def one_gradient(cross):
    # U sends the root to G|0>. The middle active ray is e_0.
    # A rotation of that ray changes the full first exit by -2ap.
    # Verify the normal reaction and the surviving reference derivative
    # by cross multiplication, even before the factor due to Spin.
    z = Fraction(1, 2**20)
    m = 2
    a = add(I, scale(-z, sq(P)))
    b = add(scale(1-z, I), scale(z, sq(BASE)))
    num = neg(mul(AP, b))
    den = scale(8*m, mul(cross, mul(BASE, a)))
    # g = -2ap z/a, d_lab = -(16m gamma z h/b) eta.
    # Use ratios over Z[a] to avoid any test on floating point costs.
    numerator = add(scale(-2*z, mul(AP, mul(b, den))),
                    scale(-16*m*z, mul(cross, mul(BASE, mul(a, num)))))
    check(numerator == Z, "balanced independent rotation")
    def clear(x):
        return tuple(int(i*(1 << 20)) for i in x)
    nlo, nhi = bracket(clear(num))
    dlo, dhi = bracket(clear(den))
    check(nhi < 0 < dlo and Fraction(-1, 5)*dlo < nlo and nhi < Fraction(-1, 10)*dhi,
          "strictly interior tuning and nonzero reaction")
    check(mul(AP, b) != Z, "nonzero tangential response")


if __name__ == "__main__":
    totals = {(kind, o): run(kind, o) for kind in ("diagonal", "cross", "same") for o in (-1, 1)}
    for coefficient in (CROSS, SAME):
        one_gradient(coefficient)
    print("all 32 or 64 columns of nine or eleven operations, including failures", totals)
    print("joint tag, retained old bit, four active ranks/positions, complete effect spectra OK")
    print("nonzero normal balanced exactly in (-1/5,-1/10), reference derivative retained")
