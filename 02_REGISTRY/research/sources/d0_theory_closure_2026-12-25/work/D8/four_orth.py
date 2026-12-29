"""Two uncoupled 2-by-2 blocks. Exact computations for Sec. 4 of FOUR_TORUS_RU.md."""

import sympy as S

x, y, j, k, u, h, z = S.symbols("x y j k u h z")
D = S.diag(x, y)
P = S.diag(j, k)
U = S.Matrix(
    [
        [-2 * u * (3 - 2 * u), u * (2 * j * u * (x + y) - 2 * u - 1)],
        [u * (2 * k * u * (x + y) - 2 * u - 1), -2 * u * (3 - 2 * u)],
    ]
)
W = S.diag(
    -k * u * u * (x + y) ** 2 + 6 * u * u * x + u * u * y,
    -j * u * u * (x + y) ** 2 + u * u * x + 6 * u * u * y,
)
alpha = 3 - 4 * ((j * x - 1) + (k * y - 1)) * u * u
B = alpha * S.eye(2) + U
M = B.T * P.adjugate() * B + P.det() * (alpha * W - U.T * D * U)
A = M * S.Matrix([1, -1])


def test():
    sub = {j: 1, k: -1, x: (z + h) / 2, y: (z - h) / 2}
    diff = S.factor((A[0] - A[1]).subs(sub) / (4 * u * u * z))
    assert S.expand(diff - (u * u * z * z + (5 * u - 7 * u * u) * h + 23 * u * u - 25 * u + 7)) == 0
    assert S.expand(U.det().subs(sub) / u**2 - (4 * u**2 * z**2 + 12 * u**2 - 52 * u + 35)) == 0
    assert S.expand(alpha.subs(sub) - (3 - 4 * u * u * (h - 2))) == 0
    lo = S.factor(23 * u * u - 25 * u + 7 - (5 - 7 * u) ** 2 / 4)
    print("j=1, k=-1", diff, "lower bounds", lo, S.factor(lo + 2 * (5 * u - 7 * u * u)))
    sub[j] = -1
    c = S.cancel((A[0] + A[1]).subs(sub) / (4 * h * u * u))
    d = S.cancel((A[0] - A[1]).subs(sub) / 2)
    r = S.factor(S.resultant(c, d, z))
    r0 = S.factor(S.resultant(alpha.subs(sub), S.cancel(U.det().subs(sub) / u**2), z))
    for a in r, r0:
        b = S.Poly(a.subs(u, u / 4), u).clear_denoms(convert=True)[1].primitive()[1].set_modulus(2)
        print("j=k=-1, resultant", a, "mod 2", b.as_expr())
        assert len(b.terms()) == 1


if __name__ == "__main__":
    test()
