"""Identities from the angular Hessian and obstructions on all four active sets."""

from itertools import combinations, product
import sympy as sp

from check_resonance import full
from check_symbol import skew


axes = range(4)
eye = sp.eye(4)
pair = list(combinations(axes, 2))


def wedge(a, b):
    return a * b.T - b * a.T


def explicit(g, s, c, z):
    """The tensor solution of (6) before imposing any of the y or scalar rows."""
    C = sp.diag(*c)
    D = (C + eye) / 2
    p = eye - D
    H = C * g - g * C
    beta = g * z
    x = g * C * z
    R = s.dot(z)
    a = sp.Matrix([s[i] / (4 * D[i, i]) for i in axes])
    diag = sp.diag(*(g[i, i] for i in axes))
    J = [z[i] * s - R * eye.col(i) for i in axes]
    tau = x + (C * beta + g * p * z - R * g * a - s * z.dot(diag * a) + R * diag * a) / 2
    V = []
    for i in axes:
        v = 2 * wedge(g.col(i), tau - x) + wedge(beta, (c[i] * eye - C) * g.col(i)) + beta[i] * H
        for r in axes:
            v -= 2 * g[i, r] * a[r] * wedge(J[r], g.col(r))
        V.append(v / 2)
    P = [wedge(eye.col(i), x) - z[i] * H + a[i] * wedge(J[i], g.col(i)) for i in axes]
    for i, j, k in product(axes, repeat=3):
        assert V[j][k, i] + V[k][i, j] + g[i, j] * tau[k] - g[i, k] * tau[j] == sum(
            g[i, r] * P[r][j, k] for r in axes
        )
    gi = g.inv()
    X = [gi * v * gi / 2 for v in V]
    assert tau == -2 * g * sp.Matrix([sum(X[j][i, j] for j in axes) for i in axes])
    return sp.Matrix([x[i, j] for x in X for i, j in pair])


def identities(G):
    s = sp.Matrix([sp.Rational(2 * j, 1 + j * j) for j in [2, -3, 4, 5]])
    c = [sp.Rational(1 - j * j, 1 + j * j) for j in [2, -3, 4, 5]]
    H = full(G, s, c)
    for j in axes:
        z = eye.col(j)
        x = explicit(G, s, c, z)
        assert H[16:40, 16:40] * x + H[16:40, 41:] * z == sp.zeros(24, 1)
    s = sp.Matrix([0, sp.sqrt(3) / 2, 0, 0])
    c = [sp.S.One, -sp.S.Half, sp.S.One, sp.S.One]
    H = full(G, s, c)
    x = explicit(G, s, c, sp.Matrix([1, 2, 3, 4]))
    assert (H[16:40, 16:40] * x + H[16:40, 41:] * sp.Matrix([1, 2, 3, 4])).applyfunc(
        sp.expand
    ) == sp.zeros(24, 1)


def ranks(G):
    checked = 0
    for subset in product((0, 1), repeat=4):
        A = [i for i in axes if subset[i]]
        if not A:
            continue
        # All nonempty supports at odd order 3. Both signs alternate.
        s = [sp.sqrt(3) * (-1) ** i / 2 if i in A else sp.S.Zero for i in axes]
        c = [-sp.S.Half if i in A else sp.S.One for i in axes]
        H = full(G, s, c)
        keep = [16 + 6 * i + j for i in axes if i not in A for j in range(6)] + list(range(41, 45))
        dif = H.extract(range(16, 45), keep)
        assert dif.rank() == len(keep)
        scalar = sp.zeros(45, 1)
        for j in axes:
            scalar[5 * j] = 1
        scalar[40] = -1
        joint = H[:, keep].row_join(H * scalar)
        assert joint.rank() == len(keep) + 1
        # The scale source contributes -4 lambda s in P'_i.
        d = H[16:40, :] * scalar
        for r in axes:
            for num, U in enumerate(skew):
                sign = sum(s[i] * U[i, r] for i in axes)
                assert d[6 * r + num] == 4 * sign
        checked += 1
    return checked


def main():
    light = sp.Matrix([[0, 1, 0, 0], [1, 0, 0, 0], [0, 0, -1, 0], [0, 0, 0, -1]])
    nondiag = sp.Matrix([[2, 1, 3, -1], [0, 2, 1, -1], [0, 0, 1, 2], [0, 0, 0, 3]])
    resonant = sp.diag(1, -7, -1, -1)
    resonant[1, 2] = resonant[2, 1] = 2
    total = 0
    for G in [light, nondiag.T * light * nondiag, resonant, sp.diag(1, -1, -1, -1)]:
        identities(G)
        total += ranks(G)
    assert total == 60
    print("4 Lorentz matrices: tensor, trace and 24 angular equations; 20 exact substitutions")
    print("all 15 active sets on each matrix: 60 independent difference and 60 common ranks")


if __name__ == "__main__":
    main()
