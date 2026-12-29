"""Checks for METRIC_BAND. Laurent and finite-grid identities, then both signs."""

from fractions import Fraction as F
from functools import lru_cache
from itertools import permutations, product
from math import floor
import numpy as np
import sympy as sp
from mass_rows import all_tests
from band import profile


def algebra():
    x, y = sp.symbols("x y", nonzero=True)
    a, b = sp.symbols("a b")
    delta = lambda x: (x - 1 / x) / 2
    mean = lambda x: (1 + x) / 2
    c = lambda x: mean(x) * mean(1 / x)
    short = delta(x) * a - delta(y) * b
    trap = (x - 1) * mean(y) * a - (y - 1) * mean(x) * b
    assert (
        sp.cancel(mean(1 / y) * trap - mean(x) * short - (c(y) - c(x)) * (x - 1) * a)
        == 0
    )
    assert sp.cancel(2 / (1 + 1 / x) * delta(x) - (x - 1)) == 0
    assert (
        sp.cancel(mean(1 / y) * trap + mean(x) * short - (c(y) - c(x)) * (x - 1) * a)
        != 0
    )
    A = sp.Matrix([[2, 1, 1], [-1, 2, 1], [1, 0, 2]])
    v = sp.Matrix(sp.symbols("v:3"))
    w = sp.Matrix(sp.symbols("w:3"))
    B = A.T * A
    val = A.cofactor_matrix().inv() * (A.inv().T * v).cross(A.inv().T * w)
    assert (val - B * v.cross(w) / B.det()).expand() == sp.zeros(3, 1)
    # Christoffel polarization on a general torsion-free jet.
    H = [
        sp.Matrix(3, 3, lambda a, b: sp.Symbol("d%d%d%d" % (a, min(i, b), max(i, b))))
        for i in range(3)
    ]
    deriv = [x.T * A + A.T * x for x in H]
    for i, j in permutations(range(3), 2):
        r = sp.Matrix(
            [(deriv[i][p, j] + deriv[j][p, i] - deriv[p][i, j]) / 2 for p in range(3)]
        )
        assert (r - A.T * H[i][:, j]).expand() == sp.zeros(3, 1)
    a, l, g = F(99, 200), F(2577, 5000), F(119, 200)
    assert a + l - 1 == F(13, 1250) and l < g < 2 * a
    print(
        "two Laurent identities, opposite sign rejected, six ordered Christoffel columns, margin",
        a + l - 1,
    )


def cells():
    def shift(u, i, s):
        return np.roll(u, -s, axis=i)

    def identity(u):
        total = 0
        test = 0
        for i in range(3):
            a, b = (i + 1) % 3, (i + 2) % 3
            plus = shift(u, i, 1) - u
            minus = shift(u, i, -1) - u
            for m, s in ((plus, 1), (minus, -1)):
                total += s * np.cross(m[..., a], m[..., b])
            test += np.cross(plus[..., a] - minus[..., a], plus[..., b] + minus[..., b])
            test -= np.cross(plus[..., b] - minus[..., b], plus[..., a] + minus[..., a])
        assert np.array_equal(2 * total, test)
        return np.max(np.abs(total))

    u = np.random.default_rng(8).integers(-3, 4, (6, 6, 6, 3, 3))
    assert identity(u) > 0
    # Intersections of parity planes, arbitrary columns on the support.
    x = np.indices((6, 6, 6))
    V = u[0, 0, 0]
    for mask in list(product((0, 1), repeat=3))[1:]:
        v = (-1) ** sum(x[i] * mask[i] for i in range(3))
        wave = v[..., None, None] * (V * np.asarray(mask))
        assert identity(wave) == 0
    print("exact 6^3 sites, all seven nonzero parity points, raw nonzero control")
    # Two compatible polarizations with different active support.
    i, j, k = x
    v = np.array([1, 1, 0])
    w = np.array([0, 1, 1])
    p = np.array([0, 1, 2, -2, 3, 4])
    q = np.array([2, -3, 0, 5, -1, 2])
    U = p[(i + j) % 6][..., None, None] * np.outer([1, 0, 0], v)
    U += q[(j + k) % 6][..., None, None] * np.outer([0, 1, 0], w)
    for a, b in permutations(range(3), 2):

        def op(i, j):
            t = U[..., j]
            m = t + shift(t, j, 1)
            return shift(t, i, 1) - shift(t, i, -1), shift(m, i, 1) - m

        assert np.array_equal(op(a, b), op(b, a))
    raw = identity(U)
    assert raw > 0
    print("both curls vanish yet the unfiltered quadratic row has maximum", raw)


def record(n, site):
    M = n**6
    E = np.array(
        [[1, 1, -1, 8], [-8, 0, 0, 0], [0, 8, 0, 0], [0, 0, 8, 0]], dtype=object
    ) * (M // 8)

    @lru_cache(None)
    def node(x, meter):
        A0 = E.copy()
        s = x[0] + site
        f, _ = profile(s, n)
        r = F(0)
        if s:
            j = n.bit_length() - 1
            k = max(0, j - abs(s).bit_length())
            b = 2 ** (k + 1) * F(abs(s), n) - 1
            assert 0 <= b <= 1
            r = (F(b, k + 1) + (1 - b) / (k + 2)) / 64
        for l in range(4):
            A0[l, 0] = floor(f * E[l, 0] + r * E[l, 3] + F(1, 2))
        return A0, M, np.zeros(4, dtype=object)

    return node, lambda x, channel, i: [0] * 6


def signs():
    e = np.eye(3, dtype=int)
    eta = np.diag([1, -1, -1, -1])

    def Q(m):
        g = m.T @ eta @ m
        return np.outer(g[:3, 3], g[:3, 3]) - g[3, 3] * g[:3, :3]

    for n in (64, 256, 1024):
        for site in (0, 1, n // 4):
            item = record(n, site)
            cut, worst, fail, values = all_tests(n, "metric", item)
            assert len(values) == 148 and not fail
            for i in range(3):
                v = np.r_[e[i], 0]
                diff = Q(item[0](tuple(v), 0)[0]) - Q(item[0](tuple(-v), 0)[0])
                assert all(
                    diff[a, b] == 0
                    for a, b in product(range(3), repeat=2)
                    if i not in (a, b)
                )
            print(
                "n",
                n,
                "site",
                site,
                "nine zero transverse differences, 148/148, max/cut",
                max(worst.values()) / cut,
            )


if __name__ == "__main__":
    algebra()
    cells()
    signs()
