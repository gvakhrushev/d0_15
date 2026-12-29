"""Exact checks for PLANES. All directions of a possible binomial divisor."""

from itertools import product, combinations
from functools import reduce
from math import gcd
from collections import defaultdict
import sympy as sp


def basis(i, k=1):
    return tuple(k * int(i == j) for j in range(4))


def add(*xs):
    return tuple(map(sum, zip(*xs)))


def laurent():
    # -16*u^t A s, s_i=(t_i-1/t_i)/(2i), d_i=(2+t_i+1/t_i)/4
    A = sp.Matrix(4, 4, sp.symbols("a:4_:4"))
    coeff = defaultdict(int)
    for i, j, k in product(range(4), repeat=3):
        if i == k:
            continue
        for b, c in product((-1, 1), repeat=2):
            for d in (-1, 0, 1):
                z = add(basis(i, b), basis(j, c), basis(k, d))
                coeff[z] += (2 - abs(d)) * b * c * A[i, j]
    coeff = {z: sp.expand(v) for z, v in coeff.items() if sp.expand(v) != 0}
    assert max(sum(map(abs, z)) for z in coeff) == 3
    edge = 0
    for i, j, b in product(range(4), range(4), (-1, 1)):
        if i == j:
            continue
        z = add(basis(i, 2), basis(j, b))
        assert coeff[z] == A[i, i] + b * A[j, i]
        edge += 1
    print("Laurent support", len(coeff), "signed edge terms", edge)
    return A, coeff


def directions(A, coeff):
    def primitive(v):
        g = reduce(gcd, v)
        return tuple(sorted((abs(t) // g for t in v), reverse=True))

    seen = {
        primitive(tuple(a - b for a, b in zip(v, w))) for v, w in combinations(coeff, 2)
    }
    n = 0
    for alpha in sorted(seen):

        def congruent(v):
            # v0 and w0 are between -2 and 2.
            return [
                (m, coeff[w])
                for m in range(-4, 5)
                if (w := add(v, tuple(m * a for a in alpha))) in coeff
            ]

        S = sum(alpha)
        for i, j in product(range(4), repeat=2):
            if i == j:
                continue
            if S <= 2 and alpha[i] == alpha[j] == 0:
                signs = (1, -1)
            elif S >= 3 and alpha[i] == 0:
                signs = (1, -1)
            elif alpha[3] != 0:
                signs = (-1,)
            else:
                signs = ()
            for sign in signs:
                v = add(basis(i, 2), basis(j, sign))
                assert congruent(v) == [(0, A[i, i] + sign * A[j, i])]
                n += 1
        if S == 2:
            assert alpha == (1, 1, 0, 0)
            for i in (2, 3):
                assert congruent(add(basis(i, 2), basis(0))) == [
                    (-1, A[i, i] - A[1, i]),
                    (0, A[i, i] + A[0, i]),
                ]
    m = sp.symbols("m")
    x, y = sp.symbols("x y")
    # For S=2 the two free columns have minor zero for all translates m.
    assert sp.Matrix([[x, y], [m * x, m * y]]).det() == 0
    print("primitive directions up to signed permutations", len(seen), "singletons", n)


def blocks():
    # A reflection relative to arbitrary q,p1,p2,p3 in coordinates of that basis.
    s = sp.Matrix(sp.symbols("s:4"))
    v = sp.Matrix(sp.symbols("v:4"))
    J = sp.diag(1, -1, -1, -1)
    b = s * v.T + v * s.T
    assert sp.simplify(
        s[0] * v - v[0] * J * s - sp.Matrix([0, b[0, 1], b[0, 2], b[0, 3]])
    ) == sp.zeros(4, 1)
    # Two independent pairs of planes; a cross block proportional to a fixed matrix.
    a, d = s[:2, :], s[2:, :]
    R = sp.Matrix([[0, -1], [1, 0]])
    assert sp.expand(((R * a).T * b[:2, 2:] * (R * d))[0]) == 0
    B = sp.Matrix(2, 2, sp.symbols("b:4"))
    P = sp.hessian(((R * a).T * B * (R * d))[0], list(s))
    assert sp.expand(P.det() - B.det() ** 2) == 0
    X = sp.Matrix(sp.symbols("X:3"))
    L = sp.ones(3, 1)
    q = X.cross(L)
    frame = sp.Matrix.hstack(q, L, X)
    assert sp.expand(frame.det() + q.dot(q)) == 0
    print("reflection, two planes and moving angular basis OK")


def sharp():
    # Three independent rows are needed for the direct pointwise rank argument.
    # Original axes, q=(1,1,1,1), p_j=e_j. Rational tan(theta/2).
    d = [sp.Rational(1, 1 + k * k) for k in range(1, 5)]
    s = sp.Matrix([2 * k * z for k, z in enumerate(d, start=1)])
    u = sp.Matrix([(sum(d) - z) * a for z, a in zip(d, s)])
    r = sp.Matrix(sp.symbols("r:4"))
    v = sp.diag(1, -1, -1, -1) * r
    b = sp.ones(1, 4) * (s * v.T + v * s.T)
    for i in (1, 2, 3):
        Q = sp.Matrix([u.dot(r)] + [b[0, j] for j in (1, 2, 3) if i != j]).jacobian(r)
        assert Q.rank() == 3
    print("pointwise nullity without one mixed reading", 4 - Q.rank())


if __name__ == "__main__":
    directions(*laurent())
    blocks()
    sharp()
