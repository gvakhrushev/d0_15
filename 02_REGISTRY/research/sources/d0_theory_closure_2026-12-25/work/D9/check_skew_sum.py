"""Exact checks for SKEW_SUM_RU.md. Requires Python 3 only."""

from random import Random
from itertools import permutations

rng = Random(147)
D = range(4)


def zero():
    return [[0] * 4 for _ in D]


def basis(i, j, x=1):
    a = zero()
    a[i][j] = x
    a[j][i] = -x
    return a


def add(*xs):
    return [[sum(x[i][j] for x in xs) for j in D] for i in D]


def times(a, b):
    return [[sum(a[i][k] * b[k][j] for k in D) for j in D] for i in D]


def t(a):
    return [[a[j][i] for j in D] for i in D]


def brackets(A, H, B, i, j):
    return times(times(A, H), B)[i][j] - times(times(B, H), A)[i][j]


def random_scalar():
    return rng.randrange(-10, 11)


def skew():
    return add(*(basis(i, j, random_scalar()) for i in D for j in D if i < j))


def sym():
    a = [[random_scalar() for j in D] for i in D]
    return add(a, t(a))


def diagonal(c):
    return [[c[i] * int(i == j) for j in D] for i in D]


def test_pressure():
    for i, j, k, axis in permutations(D):
        for _ in range(100):
            c = [random_scalar() for _ in D]
            H = diagonal(c)
            # Keep the fixed sample stream shared with the first run.
            _ = skew()
            B = skew()
            assert brackets(basis(i, k), H, B, i, j) == -c[k] * B[j][k]
            assert brackets(basis(i, k), H, B, i, k) == 0
            assert brackets(basis(j, axis), H, B, i, j) == c[axis] * B[i][axis]
            assert brackets(basis(j, axis), H, B, i, k) == 0
            assert brackets(basis(i, axis), H, B, i, j) == -c[axis] * B[j][axis]
            F = sym()
            u, v, w, z = [random_scalar() for _ in D]
            X = add(basis(i, axis, u), basis(j, k, v))
            Y = add(basis(j, axis, w), basis(k, i, z))
            assert brackets(X, F, Y, i, j) == -u * w * F[axis][axis] - v * z * F[k][k]


def test_trace():
    for m in D:
        for k in D:
            for _ in range(100):
                d = [random_scalar() for _ in D]
                S = [skew() for _ in D]
                R = [sum(S[i][i][k] for i in D) for k in D]
                J = zero()
                J[m][k] = 1
                G = [add(times(J, V), times(V, t(J))) for V in S]
                assert -sum(d[i] * G[j][i][j] for i in D for j in D) == d[m] * R[k] - sum(
                    d[i] * S[m][i][k] for i in D
                )


def test_common_derivative():
    # d_k leaves P_i as multiplier on the i-edge. No assumptions about parity.
    for _ in range(2000):
        u, v, w = [random_scalar() for _ in range(3)]
        bar = u + v + w - u * v - v * w - w * u + u * v * w
        assert bar - u == (1 - u) * (v + w - v * w)


def test_commutator():
    # Operators D,C,P in directions i,j evaluated via translations
    # of the two factors of the product written as independent symbols.
    from fractions import Fraction as F

    for _ in range(1000):
        x, u, y, v = [F(rng.randrange(1, 20), rng.randrange(1, 20)) for i in D]

        def p(a):
            return (1 + a) / 2

        def d(a):
            return (a - 1 / a) / 2

        def c(a):
            return (a + 1 / a) / 2

        a = d(x * u) * p(y * v) - d(u) * p(v)
        b = d(x) * c(u) * p(v) + (c(x) - 1) * d(u) * p(v) + d(x * u) * (y - 1) * v / 2
        assert a == b


def test_actual_y():
    from itertools import product

    def edge(i, u):
        return [[[v * 2 for v in row] for row in G[i][u]]][0]

    for _ in range(16):
        H = sym()
        G = [[times(skew(), H) for _ in range(9)] for i in D]

        def avg(i, j, b, c):
            k = 0 if i == j else i + 1
            return G[j][k][b][c] + G[j][-k][b][c]

        expected = [
            8 * sum(avg(i, j, j, i) * (k == i) - avg(i, j, i, i) * (k == j) for i in D for j in D)
            for k in D
        ]
        actual = [0] * 4
        for (i, j), s, t in product(permutations(D, 2), [-1, 1], [-1, 1]):
            prefix = zero()
            v = [0] * 4
            for a, u, g in [(i, s, 0), (j, t, s * (i + 1)), (i, -s, t * (j + 1)), (j, -t, 0)]:
                M = edge(a, g)
                for b in D:
                    v[b] += u * prefix[b][a] + M[b][a] // 2
                prefix = add(prefix, [[u * m for m in row] for row in M])
            actual[j] += s * t * v[i]
            actual[i] -= s * t * v[j]
        assert actual == expected, (actual, expected)


if __name__ == "__main__":
    test_actual_y()
    test_pressure()
    test_trace()
    test_common_derivative()
    test_commutator()
    print("Exact diagonal pressure and e rows, common derivative and commutator passed.")
