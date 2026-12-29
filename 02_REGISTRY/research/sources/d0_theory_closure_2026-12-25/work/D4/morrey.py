"""Д4. Проверки увеличения в энергии. Знак, калибровка и первый момент."""

import sympy as sp
from itertools import product

from levels import H, G, ns, check


def test_gauge():
    g = sp.Matrix(4, 4, lambda i, j: sp.Symbol("g%d%d" % (min(i, j), max(i, j))))
    s = [*sp.symbols("p:3"), sp.S.Zero]
    L = sp.Matrix.hstack(*[sp.Matrix([*(B * g), 0]) for B in ns["skew"]])
    U = sp.Matrix.vstack(*[-v * sp.eye(6) for v in s], sp.zeros(4, 6))
    h = H(g, s, [1] * 4, [0] * 4)
    assert (h * L.col_join(U)).applyfunc(sp.expand).is_zero_matrix
    assert not (h * L.col_join(-U)).applyfunc(sp.expand).is_zero_matrix
    assert (h[:17, 17:] * U).applyfunc(sp.expand).is_zero_matrix
    print("six frame directions, 45 rows, arbitrary g, wrong sign detected")

    eta = sp.diag(-1, -1, -1, 1)
    for g in (eta, G, sp.diag(-3, -5, -7, 6)):
        h = H(g, s, [1] * 4, [0] * 4)
        D = h[17:, :17]
        M = h[17:, 17:]
        assert M == H(g, [0] * 4, [1] * 4, [0] * 4)[17:, 17:]
        assert M.det(method="domain-ge") == 1358954496 * g.det() ** 7
        Lg = sp.Matrix.hstack(*[sp.Matrix([*(B * g), 0]) for B in ns["skew"]])
        Q = D.T * M.inv() * D
        check(Q * Lg)
        # The symmetric part cannot be dropped in this argument.
        test = sp.diag(0, 1, 0, 0)
        v = sp.Matrix([*(g.inv() * test), 0])
        assert not (Q * v).applyfunc(sp.expand).is_zero_matrix
        print(
            "fixed frame det g",
            g.det(),
            "M",
            M.det(method="domain-ge"),
            "symmetric control nonzero",
        )


def costs():
    a, b, r, z = sp.symbols("a b r z")
    eta = sp.diag(-1, -1, -1, 1)
    A = sp.diag(1, 1, 1, 0)
    D = A.T * eta + eta * A - sp.trace(A) * eta
    assert D == sp.diag(1, 1, 1, -3)
    c = (
        -2 * r * r * sum(D[i, i] for i in (1, 2, 3))
        + sp.Rational(3, 8) * D[1, 1] * z**2
    )
    assert sp.expand(c - 2 * r * r - 3 * z * z / 8) == 0
    # All powers in the low-frequency H^-1 and frame bounds are strict.
    for alpha in map(sp.Rational, ("1/2", "1/3", "1/10", "1/100", "1/10000")):
        sigma = alpha / 9
        exponents = [
            sigma,
            1 - sigma,
            alpha - 3 * sigma,
            alpha - 2 * sigma,
            1 - 2 * sigma,
            (1 - sigma) / 2,
        ]
        assert min(exponents) > 0
        steps = int(sp.ceiling(1 / (2 * alpha))) + 1
        assert alpha * steps > sp.Rational(1, 2)
        print("alpha", alpha, "s", sigma, "active angular iterations", steps)
    print("positive contraction", c)


def poisson():
    # Nearest-neighbour Hodge projection and the curl norm, phases at the endpoints.
    t = sp.symbols("t:3")
    r = sp.Matrix([(1 + sp.I * x) / (1 - sp.I * x) - 1 for x in t])
    b = r.applyfunc(lambda a: a.subs(sp.I, -sp.I))
    for param in product([0, 1, 2], repeat=3):
        if param == (0, 0, 0):
            continue
        sub = dict(zip(t, param))
        u = r.subs(sub).applyfunc(sp.simplify)
        v = b.subs(sub).applyfunc(sp.simplify)
        q = sp.simplify(v.dot(u))
        P = (u * v.T / q).applyfunc(sp.simplify)
        check(P * P - P)
        check(u.hat() * P)
        check(-v.hat() * u.hat() - q * (sp.eye(3) - P))
    print("Hodge projection: 26 nonzero frequencies with exact phases")


if __name__ == "__main__":
    test_gauge()
    costs()
    poisson()
