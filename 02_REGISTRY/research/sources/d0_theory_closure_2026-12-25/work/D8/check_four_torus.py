"""Checks for the shifted two-dimensional proof in FOUR_TORUS_RU.md, Python and SymPy.
The identities supplement the rank and limiting arguments in the text.
Run: python3 -B check_four_torus.py
"""

from itertools import product
import sympy as S

M = S.Matrix
E = S.eye(4).columnspace()


def wedge(x, y):
    return x * y.T - y * x.T


def dot(A, B):
    return (A.T * B).trace() / 2


def schur(G, s, P):
    H = G.inv()
    C = S.eye(4) - 2 * P
    R = G * C - C * G
    a = M([P[i, i] / s[i] if s[i] else 0 for i in range(4)])

    def p0(z):
        return [(i, wedge(i, G * z)) for i in E]

    def L(z):
        return [(e, a[i] * wedge(z[i] * s - s.dot(z) * e, G * e)) for i, e in enumerate(E)]

    def S1(z):
        return p0(C * z) + [(z, R)] + L(z)

    def pair(A, B):
        return S.expand(
            sum(
                (u * x).dot(H * v * y) - (u * y).dot(H * v * x) - x.dot(G * y) * dot(u, H * v * H)
                for x, u in A
                for y, v in B
            )
        )

    return H, C, R, a, p0, L, S1, pair


def check_common():
    a, c = S.symbols("a c")
    s = E[0] + E[1]
    P = S.diag(a, c, 0, 0)
    H = M([[2, 1, 4, 1], [1, -3, -3, 3], [4, -3, 2, 9], [1, 3, 9, -5]])
    G = H.inv()
    H, C, R, h, p0, L, S1, pair = schur(G, s, P)
    b = M([13, -5, 7, 2])
    z = M([-3, 5, 7, 11])
    u = [h[i] * (z[i] * s - s.dot(z) * e) for i, e in enumerate(E)]
    V = sum((u[i][i] * (G * e) - G[i, i] * u[i] for i, e in enumerate(E)), S.zeros(4, 1))
    assert S.expand(pair(p0(b), L(z)) - b.dot(V)) == 0
    assert S.expand(pair([(b, R)], p0(z)) + z.dot(R * b)) == 0
    assert (
        S.expand(
            pair([(b, R)], L(z))
            + (R * b).dot(H * V)
            + 2 * sum((G * b)[i] * u[i].dot(H * R * e) for i, e in enumerate(E))
        )
        == 0
    )
    assert (
        S.expand(
            pair(L(z), L(z))
            - V.dot(H * V)
            - 2
            * sum(
                G[i, j] * (u[i][j] * u[j][i] - G[i, j] * u[i].dot(H * u[j]))
                for i, j in product(range(4), repeat=2)
            )
        )
        == 0
    )
    for i, e in enumerate(E):
        for j, f in enumerate(E):
            ans = wedge(e, b[j] * f - G[j, j] * H * b) + 2 * G[i, j] * wedge(f, H * b)
            V = wedge(z, E[(j + 1) % 4])
            assert pair([(f, wedge(b, G * f))], [(e, V)]) == dot(ans, V)
    for x, r1, r2 in [(1, 2, 3), (1, 0, 0), (0, 2, 3)]:
        H = M([[x - 2, 2, 1, 0], [2, -x - 2, r1 - 1, r2], [1, r1 - 1, 2, 9], [0, r2, 9, -5]])
        G = H.inv()
        p = H * s
        r = M([0, 0, r1, r2])
        H, C, R, h, p0, L, S1, pair = schur(G, s, S.diag(a, a, 0, 0))
        T = S1(p) + p0(2 * a * p)
        assert S.expand(pair(T, S1(p)) + a * a * r.dot(G * r)) == 0
        if r1 == 0 or x == 0:
            const = 3 * (1 - a) ** 2 if r1 == 0 else 3 - a
            for e in E:
                assert S.expand(pair(T, S1(e)) - const * s.dot(e)) == 0
    s = E[0]
    H = M([[0, 1, 2, 4], [1, -1, 2, 1], [2, 2, 1, 3], [4, 1, 3, 1]])
    H, C, R, h, p0, L, S1, pair = schur(H.inv(), s, S.diag(a, 0, 0, 0))
    p = H * s
    for e in E:
        assert S.expand(pair(S1(p) + p0(2 * a * p), S1(e)) - 3 * s.dot(e)) == 0
    print("Sec. 1, Schur contractions, null cases, Sec. 2 response (13), exact tests")


def check_fixed():
    import four_fixed as F
    import four_fixed0 as G

    u, v = F.u, F.v
    assert (
        F.rd(S.factor(S.together(F.sta(1)[-1]).as_numer_denom()[0]))
        == u**10 * v**4 + u**9 * v**5 + u**8 * v**6 + u**7 * v**7
    )
    assert (
        S.factor(
            F.sta(-1)[-1].subs(v, u)
            - 8 * u**4 * (u - 3) ** 2 * (6 * u**2 - 5 * u - 2) / (u - 1) ** 3
        )
        == 0
    )
    for sign in (1, -1):
        _, sol = F.solve0(sign)
        y, m, t = sol
        assert (
            F.rd(S.factor(S.together(F.sta(sign)[-1]).as_numer_denom()[0]))
            == u**10 * v**4 + u**9 * v**5 + u**8 * v**6 + u**7 * v**7
        )
        if sign == 1:
            assert (
                S.factor(y.subs(v, u) - 1)
                == S.factor(m.subs(v, u))
                == S.factor((t - F.Z1).subs(v, u) + (u - 3) * (u - 1))
                == 0
            )
        else:
            assert (
                S.factor(y.subs(v, u) - (3 * u - 1) / (1 - u))
                == S.factor(m.subs(v, u) - 2 * (u - 3))
                == 0
            )
    for q, pol in enumerate(G.pol):
        f = (G.f1, G.f2, G.f3)[q]
        assert (
            S.factor(pol / f / G.g)
            == (
                -u * (u - 3) ** 2 * (v - 3) ** 2 * (2 * v - 1) ** 2,
                u * (u - 3) ** 2 * (v - 3) * (2 * v - 1),
                u * (u - 3) * (v - 3) * (2 * v - 1) ** 2,
            )[q]
        )
    assert S.expand(G.red(G.R12) / u**10 / v**10 - G.red(G.R13) / u**9 / v**5) == u**2 + v**2
    assert S.factor(S.gcd(G.R12.subs(v, u), G.R13.subs(v, u))) == 4 * u**8 * (u - 3) ** 2 * (
        2 * u - 1
    )
    print("Sec. 2, resultants in the fixed-axis proof")


def check_time():
    import four_time as T
    import four_special as F

    h, b, m = T.a, T.b, T.m
    x = T.P
    p = S.factor(
        T.f(T.cc * T.vw - T.cw * T.vc)
        * (-4 * x * h * m * (h**2 - x**2))
        / (b**2 * (-(x**2) + h**2 + 2 * m))
    )
    assert S.degree(p, b) == 2 and p.subs(b, -b) == p
    assert S.factor(p.subs(b, 0) - x * x * h * h * (h * h - x * x) * (h * h - x * x + 4 * m)) == 0
    assert (
        S.factor(
            p.subs(b * b, 2 * x * x * h * h / (h * h + x * x))
            - x * x * h * h * (x * x + h * h) * (h * h - x * x + 2 * m)
        )
        == 0
    )
    a, c, s, t, b, m = F.a, F.c, F.s, F.t, F.b, F.m
    assert (
        S.factor(F.P.det() + 9 * a * a * (c + 1) ** 2 * ((s + b * t) ** 2 + m * t * t) / (4 * m))
        == 0
    )
    print("Sec. 5, generalized time-axis case, non-diagonal Schur determinant")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O or PYTHONOPTIMIZE")
    check_common()
    check_fixed()
    from four_orth import test

    test()
    check_time()
