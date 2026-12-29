"""Д3. Две внешние оболочки, дискретное тождество и конечный запас."""

from itertools import combinations, product
import sympy as s

Q = s.Rational


def stencil(B):
    eye = s.eye(B.rows)
    for i in range(B.rows):
        yield eye[:, i], B[i, i]
    for i, j in combinations(range(B.rows), 2):
        for k in (1, -1):
            yield eye[:, i] + k * eye[:, j], k * B[i, j] / 2


def algebra():
    b, c, d, e, f, g = s.symbols("b c d e f g")
    B = s.Matrix([[b, c, d], [c, e, f], [d, f, g]])
    assert s.simplify(
        sum((w * v * v.T for v, w in stencil(B)), s.zeros(3)) - B
    ).is_zero_matrix
    z = s.symbols("z")
    P = 1 - 35 * z**4 + 84 * z**5 - 70 * z**6 + 20 * z**7
    assert s.diff(P, z, 4).expand() == (840 * s.legendre(3, 2 * z - 1)).expand()
    assert s.diff(P, z).factor() == (-140 * z**3 * (1 - z) ** 3).factor()
    assert all(s.diff(P, z, j).subs(z, k) == 0 for k in (0, 1) for j in (1, 2, 3))
    assert P.subs(z, 0) == 1 and P.subs(z, 1) == 0
    a = s.diff(P, z, 2)
    abs_int = s.integrate(-(1 + z) * a, (z, 0, Q(1, 2))) + s.integrate(
        (1 + z) * a, (z, Q(1, 2), 1)
    )
    assert abs_int == Q(105, 16)
    assert s.integrate((1 + z) * a, (z, 0, 1)) == 1
    print("stencil exact; |P^(4)| <= 840; signed and absolute shell", 1, abs_int)
    R = s.symbols("R", positive=True)
    X = s.Matrix(s.symbols("x:3"))
    radius = s.sqrt(X.dot(X))
    U = 1 / radius
    p = s.Function("p")
    cut = p(radius / R)
    for i in range(3):
        left = s.diff(U * cut, X[i], 2) - cut * s.diff(U, X[i], 2)
        n = X[i] / radius
        zz = s.symbols("zz")
        right = (
            s.diff(p(zz), zz, 2).subs(zz, radius / R) * n**2 / R**2
            + s.diff(p(zz), zz).subs(zz, radius / R) * (1 - 3 * n**2) / (R * radius)
        ) / radius
        assert s.simplify(left - right) == 0
    print("radial commutator componentwise exact")


def summation():
    # Short periodic check includes all mixed entries, and a nonzero commutator.
    d = 3
    B = s.Matrix([[0, 2, 1], [2, -1, 3], [1, 3, 2]])
    assert B.det() != 0
    coeff = [(tuple(map(int, v)), w) for v, w in stencil(B)]

    def L(F, x):
        def a(v, k):
            return tuple((j + k * step) % 7 for j, step in zip(x, v))

        return sum(w * (F(a(v, 1)) + F(a(v, -1)) - 2 * F(x)) for v, w in coeff)

    def U(x):
        return (4 * x[0] * x[1] + 3 * x[1] - x[2] ** 2 + 2 * x[2] * x[0]) % 29

    def cut(x):
        return int(sum(min(j, 7 - j) ** 2 for j in x) <= 4)

    def probe(x):
        return (3 * x[2] + x[0] * x[1] + x[0] ** 2) % 11

    a = b = 0
    for x in product(range(7), repeat=d):
        a += probe(x) * (L(lambda y: U(y) * cut(y), x) - cut(x) * L(U, x))
        b += cut(x) * (U(x) * L(probe, x) - probe(x) * L(U, x))
    assert a == b != 0
    print("periodic summation, mixed stencil", a, b)


def bounds():
    delta = Q(1, 65536)
    t = Q(1, 2**100)
    k2 = (1 + t**4) / (1 - delta - t**4)
    assert k2 < Q(1001, 1000) ** 2
    alpha2 = 32 * k2 * 9 / (4096 - 2 * t) ** 2
    assert alpha2 < Q(1, 225) ** 2
    assert 12 * alpha2 < Q(1, 15) ** 2
    assert s.Rational(2, 1) ** 13 == 8192 and Q(8, 3) ** 10 > 8192
    assert (4 * 4096 + 10 * t) ** 3 < 2**45
    assert 70 * 64 * 4 * 2**45 < 2**54 * 3**4
    # Absolute integration bound after division by M, then by 4*pi > 12.
    q = 4 * 2**89 * t + 2**54 * t**2
    margin = (
        1 - delta / 3 - 20 * delta - (Q(105, 16) + Q(137, 16) * delta) / 15 - q / 12
    )
    assert margin > Q(14, 25)
    print("annular margin / (4 pi M) exceeds", int(margin * 10**6), "/ 1000000")
    print("probability bound < 1/15; discrete errors / M <=", q.evalf(6))


if __name__ == "__main__":
    algebra()
    summation()
    bounds()
