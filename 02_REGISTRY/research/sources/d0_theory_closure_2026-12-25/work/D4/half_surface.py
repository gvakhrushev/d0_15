"""Stationary H_minus on translated surfaces for arbitrary timelike G_33."""

from hashlib import sha256
import subprocess

import sympy as sp

import cycles as c

PIN = "a8c8f1c8919c4c789d75951cf5ec6b5aa01c1e83"
SOURCE = "02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/D8/check_four_rank.py"
DIGEST = "17871004c3ffe5047c931748828116681e726a2ce96bc7dce8b6589e40ba5f4a"


def pair_checks():
    src = subprocess.check_output(["git", "show", f"{PIN}:{SOURCE}"])
    assert sha256(src).hexdigest() == DIGEST
    d8 = {"__name__": "four_rank"}
    exec(compile(src, SOURCE, "exec"), d8)
    # The coupled case and all cases in which the two off-diagonals are nonzero.
    d8["check"](3, False)
    d8["check"](3, True)
    rows = list(d8["sample"](3, True))
    g, b, v, w = sp.symbols("g b v w")
    axes = (g, b, v, w)
    for drop in (1, 2):
        variables = tuple(z for k, z in enumerate(axes) if k != drop)
        polynomials = [
            sum(
                sp.Rational(str(x)) * sp.prod(t**p for t, p in zip(axes, m))
                for m, x in row.items()
                if not m[drop]
            )
            for row in rows
        ]
        ideal = sp.groebner(polynomials, *variables, domain=sp.QQ, order="grevlex")
        assert list(ideal) == [g * w - 1]
        print(
            "fixed at order 3 with",
            axes[drop],
            "= 0, Groebner basis",
            list(ideal),
            flush=True,
        )


def remaining():
    a = sp.Symbol("a")
    b = (3 + 4 * a * a) / (3 - 4 * a * a)
    D = 6 * b * b - 7 * b - 7
    G = sp.Matrix(
        [
            [-1, 0, 0, 1],
            [0, -1, b, a * b],
            [0, b, -1, a * b],
            [1, a * b, a * b, D / (4 * (b + 1))],
        ]
    )
    H = G.inv().applyfunc(sp.factor)
    assert [H[k, k] for k in range(4)] == [
        -sp.Rational(7, 3),
        -1,
        -1,
        -sp.Rational(4, 3),
    ]
    assert sp.cancel(H[1, 2] + (4 * a * a + 3) / 6) == 0
    assert sp.cancel(H[0, 2] - (4 * a * a + 3) / (6 * a)) == 0
    # A pair of arbitrary positive spatial scales remains. In the normalized
    # chart s is divided by a scale and tan is multiplied by it. Do not
    # specialize those factors to 1. z_0 is eliminated by the scalar row.
    e = sp.eye(4)
    X, Y, ell, m, h = sp.symbols("X Y ell m h")
    P, R = ell * X, m * Y
    A, B = 39 + 28 * ell, 39 + 28 * m
    sine = sp.Matrix([1, h * X, h * Y, 0])
    tan = sp.Matrix([sp.Rational(3, 2), h * P, h * R, 0])
    C = sp.ones(4, 1) - sp.Matrix([t * s / 2 for t, s in zip(tan, sine)])
    Z = e[:, 1:]
    Z[0, 0] = -3 * h * X / 4
    Z[0, 1] = -3 * h * Y / 4
    M = c.compact(G, sine, C, tan)
    assert (M[16, 41:] * Z).applyfunc(lambda y: sp.expand(y).coeff(h, 1)).is_zero_matrix
    assert (M[16, 41:] * Z).subs(h, 0).is_zero_matrix
    K = M[17:41, 17:41]
    assert h not in K.free_symbols
    inv = K.inv().applyfunc(sp.factor)
    F = M[17:41, 41:] * Z
    F0, F1, F2 = [F.applyfunc(lambda y: sp.expand(y).coeff(h, k)) for k in (0, 1, 2)]
    W0 = (-inv * F0).applyfunc(sp.cancel)
    W1 = (-inv * F1).applyfunc(sp.cancel)
    assert (W0.T * F0).applyfunc(sp.cancel).is_zero_matrix
    U = W0.T * F1 + F1.T * W0
    expected = sp.Matrix([[0, 0, A * X], [0, 0, B * Y], [A * X, B * Y, 0]]) / 64
    assert (U - expected).applyfunc(sp.cancel).is_zero_matrix
    Q2 = (W0.T * F2 + F2.T * W0 + W1.T * F1)[:2, :2].applyfunc(sp.cancel)
    r = sp.Matrix([B * Y, -A * X])
    z = sp.Poly(sp.expand((r.T * Q2 * r)[0]), X, Y)
    assert sp.cancel(z.coeff_monomial(X**3 * Y) - b * ell * A * (21 * B - A) / 16) == 0
    assert sp.cancel(z.coeff_monomial(X * Y**3) - b * m * B * (21 * A - B) / 16) == 0
    print("all positive scales: first-order row and two fourth-degree coefficients OK")
    # Same expansion independently at two unequal scales, with the physical s,t.
    for g1, g2 in ((2, 3), (3, 1)):
        scale = sp.diag(1, g1, g2, 1)
        g = scale * G.subs(a, sp.Rational(2, 3)) * scale
        u, v = sp.Rational(3 * g1 * g1, 8), sp.Rational(3 * g2 * g2, 8)
        sub = {a: sp.Rational(2, 3), ell: u, m: v}
        K0 = c.compact(g, [0] * 4, [1] * 4, [0] * 4)[17:41, 17:41]
        K0inv = K0.inv()
        for x, y in ((1, 1), (1, -2)):
            ss = sp.Matrix([1, g1 * h * x, g2 * h * y, 0])
            tt = sp.Matrix(
                [sp.Rational(3, 2), 3 * g1 * h * x / 8, 3 * g2 * h * y / 8, 0]
            )
            cc = sp.ones(4, 1) - sp.Matrix([t * s / 2 for t, s in zip(tt, ss)])
            F0 = c.compact(g, ss, cc, tt)[17:41, 41:] * (
                scale.inv() * Z.subs({X: x, Y: y})
            )
            q0 = -F0.T * K0inv * F0
            mat = [q0.applyfunc(lambda t: sp.expand(t).coeff(h, k)) for k in range(3)]
            assert mat[0].is_zero_matrix
            assert mat[1] == expected.subs(sub).subs({X: x, Y: y})
            assert mat[2][:2, :2] == Q2.subs(sub).subs({X: x, Y: y})
    print("direct expansion before diagonal rescaling: four checks OK")


if __name__ == "__main__":
    pair_checks()
    remaining()
