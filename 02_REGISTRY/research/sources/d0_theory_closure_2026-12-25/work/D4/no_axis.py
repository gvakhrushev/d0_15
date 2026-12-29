"""Д4. Алгебра для теоремы 3 о пределе без выбранной оси."""

import sympy as sp
from rest import ricci


def kundt():
    u, v, x, y = coords = sp.symbols("u v x y", real=True)

    def f(v):
        return sp.Function(v)(x, y)

    p, q, A, B, H, s = map(f, ("p", "q", "A", "B", "H", "s"))
    w = 2 * v * p + A
    z = 2 * v * q + B
    S = sp.exp(2 * s)
    g = sp.Matrix([[H, 1, w, z], [1, 0, 0, 0], [w, 0, -S, 0], [z, 0, 0, -S]])
    pairs = {(0, 1), (2, 2), (2, 3), (3, 3)}
    R = ricci(g, coords, find=lambda i, j: (i, j) in pairs)
    P = p**2 + q**2
    curvature = -s.diff(x, 2) - s.diff(y, 2)
    xx = p.diff(x) - p * s.diff(x) + q * s.diff(y)
    yy = q.diff(y) + p * s.diff(x) - q * s.diff(y)
    xy = p.diff(y) + q.diff(x) - 2 * (p * s.diff(y) + q * s.diff(x))
    expected = {
        (0, 1): (2 * P - p.diff(x) - q.diff(y)) / S,
        (2, 2): curvature + 2 * xx - 2 * p**2,
        (2, 3): xy - 2 * p * q,
        (3, 3): curvature + 2 * yy - 2 * q**2,
    }
    for ij in sorted(pairs):
        assert sp.simplify(R[ij] - expected[ij]) == 0, ij
    assert sp.simplify((R[2, 2] + R[3, 3]) / 2 + S * R[0, 1] - curvature - P) == 0
    print("stationary null chart: Ric_uv and all three Ric_ab, K=-|p|^2")


def commutator():
    a, b, c, x, y = sp.symbols("a b c x y", real=True)
    P = a * a + b * b
    d1 = [a * a + P / 2, a * b + c, x]
    d2 = [a * b - c, b * b + P / 2, y]

    def D(factors, v):
        return sp.expand(sum(w * v.diff(z) for z, w in zip((a, b, c), factors)))

    def bracket(i):
        return sp.expand(D(d1, d2[i]) - D(d2, d1[i]))

    eqs = [bracket(0) + P * b, bracket(1) - P * a]
    sol = sp.solve(eqs, [x, y])
    # q=exp(2s)I. In a conformal chart ds=0, compute the commutator
    # on a covector directly with s11=r, s12=t, s22=-K-r.
    r, t, K = sp.symbols("r t K")

    def gamma(u, v):
        ds = [u, v]
        unit = sp.eye(2)
        # Connection on vectors, matrices G_i^k_j.
        return [
            sp.Matrix(
                2,
                2,
                lambda k, j: unit[k, j] * ds[i]
                + unit[k, i] * ds[j]
                - unit[i, j] * ds[k],
            )
            for i in range(2)
        ]

    cov = sp.Matrix([a, b])
    diff = -gamma(r, t)[1].T * cov + gamma(t, -K - r)[0].T * cov
    assert sp.simplify(diff - sp.Matrix([K * b, -K * a])) == sp.zeros(2, 1)
    assert sol == {x: 4 * a * c, y: 4 * b * c}
    cyl = D(d1, sol[y]) - D(d2, sol[x])
    assert sp.expand(cyl.subs(sol)) == 8 * c**2
    # Reversing the curvature sign would fail already at p=(1,0), c=0.
    assert (bracket(1) + P * a).subs(sol).subs({a: 1, b: 0, c: 0}) == 2
    print("covector bracket (Kb,-Ka): dc=4cp, d^2 c=8c^2, reversed sign rejected")


def null_frame():
    a, b, c, d, e, f = sp.symbols("a:f")
    g = sp.diag(1, 1, -1, -1)
    g[0, 0] = g[1, 1] = 0
    g[0, 1] = g[1, 0] = 1
    F = sp.Matrix([[0, a, b, c], [-a, 0, d, e], [-b, -d, 0, f], [-c, -e, -f, 0]])
    C = sp.expand(sp.trace(F.T * g * F * g))
    assert C == -2 * a**2 - 4 * b * d - 4 * c * e + 2 * f**2
    assert C.subs({a: 0, b: 0, c: 0, f: 0}) == 0
    assert C.subs({a: 0, b: 0, c: 0, f: 1}) == 2
    print("null Killing norm: screen curl absent -> no free term; unit curl leaves 2")


def optical():
    R, N, m = sp.symbols("R N m", nonzero=True)

    # Work with a formal m, including negative m after simplification.
    def ds(a):
        return sp.factor(N * sp.diff(a, R) + m / R**2 * sp.diff(a, N))

    def dl(a):
        return N * ds(a)

    def check(a):
        num = sp.together(a).as_numer_denom()[0]
        assert sp.rem(num, N**2 - 1 + 2 * m / R, N) == 0

    assert sp.simplify(-2 * ds(N) / R - ds(ds(N)) / N) == 0
    assert sp.simplify(ds(ds(N)) + 2 * N * ds(N) / R) == 0
    V = N**2
    check(ds(V) ** 2 - V * (1 - V) ** 4 / (4 * m**2))
    K = -dl(dl(R / N)) / (R / N)
    check(K + m * (2 * R - 3 * m) / R**4)
    check(K + (1 - V) ** 3 * (1 + 3 * V) / (16 * m**2))
    print(
        "static optical radius: gradient identity and radial curvature for all m != 0"
    )


if __name__ == "__main__":
    kundt()
    commutator()
    null_frame()
    optical()
