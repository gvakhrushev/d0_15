"""Exact finite checks in SUM_RU.md. Requires sympy and check_two_sides.py."""

from itertools import product, combinations
from sympy import Matrix, Rational as Q, zeros, diag
from check_two_sides import ell, P, eta, eye4, step, z, h, r

axes = range(4)


def hessian():
    forms = [
        eta,
        diag(1, -2, -3, -4),
        Matrix([[0, 1, 0, 0], [1, 0, 0, 0], [0, 0, -1, 0], [0, 0, 0, -1]]),
    ]
    change = eye4 + r[0] * r[1].T + r[2] * r[0].T + r[1] * r[3].T
    forms.append(change.T * eta * change)
    units = [r[k] * r[other].T - r[other] * r[k].T for k, other in combinations(axes, 2)]
    B = [r[k] * r[other].T for k, other in product(axes, repeat=2)]

    def pa(i, X, j, Y, G):
        return (X * G * Y - Y * G * X)[i, j]

    def cross(s, b, j, X):
        C = b.trace() * X - b * X - X * b.T
        return 2 * sum(s[i] * C[i, j] for i in axes)

    covectors = [r[0], r[0] + r[1], Q(3, 5) * r[2] + Q(4, 5) * r[3], Matrix([3, 4, -4, 3])]
    for G in forms:
        basis = list(product(axes, units))
        W = Matrix([[pa(i, X, j, Y, G) + pa(j, Y, i, X, G) for j, Y in basis] for i, X in basis])
        assert W.rank() == 24
        for s in covectors:
            H = Matrix([[cross(s, b, j, X) for j, X in basis] for b in B])
            B0 = Matrix([int(i == j) for i, j in product(axes, repeat=2)])
            assert H.T * B0 == Matrix([cross(s, eye4, j, X) for j, X in basis])
            dx = -W.inv() * H.T * B0
            assert W * dx + H.T * B0 == zeros(24, 1)
            A = Matrix(4, 4, list(H * dx))
            assert A != zeros(4)
            q = (s.T * G.inv() * s)[0]
            ric = q * G + 2 * s * s.T
            assert ric != zeros(4)
            T = G.inv() * (ric - ((G.inv() * ric).trace() / 2) * G)
            assert A == 2 * T.T or A == -2 * T.T, (A, T)
    print(
        "Palatini Hessian rank 24 on four forms, sixteen independent scalar tests including null covectors"
    )


def mask():
    # For each coordinate record the age at which its successive fourth powers hit -1.
    # No destination has a second hit. The 6th option means no hit.
    arr = list(product(range(6), repeat=4))
    assert not any(all(k in a for k in range(5)) for a in arr)
    assert any(all(k in a for k in range(4)) for a in arr)
    print("Mask itinerary test: four hits possible, five impossible,", len(arr), "assignments")


def products():
    count = 0
    for x, i, other, a in product((z, step(z, 0, 1)), axes, axes, (0, 15)):
        if i == other:
            continue
        for mode in (0, 1):

            def M(y, k):
                u = P(y, k, 1, a)
                return u if mode == 0 else u * ell(y, a) / ell(step(y, k, 1), a)

            A, B, C, D = M(x, i), M(x, other), M(step(x, i, 1), other), M(step(x, other, 1), i)
            W, V, Y, Z = [(L - eye4) / h for L in (A, B, C, D)]
            ang = A * C * (B * D).inv()
            assert (ang - eye4) / h**2 == ((Y - V - Z + W) / h + W * Y - V * Z) * (B * D).inv()
            if mode == 0:
                store = ang
            else:
                assert ang == store
            count += 1
    print(count, "curvature product identities, arbitrary marks, exact scale removal")


def cutoff():
    # Tensor-product kernel = normalized interval average convolved twice.
    for k in (1, 2, 3, 4):
        R = 8**k
        L = R + 1
        a = {x: Q(L - abs(x), L * L) for x in range(-R, R + 1)}
        s = sum(a.values())

        def get(x):
            return a.get(x, 0)

        d1 = sum(abs(get(x) - get(x - 1)) for x in range(-R, R + 2))
        d2 = sum(abs(get(x) - 2 * get(x - 1) + get(x - 2)) for x in range(-R, R + 3))
        assert s == 1 and d1 == Q(2, L) and d2 == Q(4, L * L)
        assert R**4 * max(d1 * d1, d2) ** 2 <= 16
        assert 3 * R + 2 < 8 * R - 2
    # One exact product and discrete integration by parts on a torus.
    for i, j in product(range(3), repeat=2):
        D = range(7)
        x = list(product(D, repeat=3))

        def move(p, k, sgn):
            return tuple((r + sgn * int(k == other)) % 7 for other, r in enumerate(p))

        def f(p):
            return (p[0] * p[1] + 3 * p[2]) % 17

        def C(p):
            return 1 + f(move(p, 1, 2))

        def u(p):
            return f(move(p, 2, 1)) ** 2

        def grad(p):
            return f(move(p, i, 1)) - f(p)

        S = sum(grad(p) * C(p) * (u(move(p, j, 1)) - u(p)) for p in x)

        def term(p):
            q = move(p, j, -1)
            return ((grad(q) - grad(p)) * C(q) + grad(p) * (C(q) - C(p))) * u(p)

        assert S == sum(term(p) for p in x)
    print(
        "Separable cutoff: exact first and second kernel differences through R=4096, 9 product rules"
    )


if __name__ == "__main__":
    hessian()
    mask()
    products()
    cutoff()
