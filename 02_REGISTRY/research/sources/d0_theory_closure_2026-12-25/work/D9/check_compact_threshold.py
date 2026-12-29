"""Д9. Целые знаки, вторые коэффициенты и три предела THRESHOLD_RU."""

from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations, permutations, product
from math import isqrt
from random import Random
import numpy as np
from check_range import old, markers

rr = Random(27122026)
axes = range(4)
sg = (-1, 1)
N = 3
sites = list(product(range(N), repeat=4))


def step(x, i, s=1):
    return tuple((v + s * int(i == k)) % N for k, v in enumerate(x))


def sk():
    a = np.zeros((4, 4), dtype=object)
    for i, j in combinations(axes, 2):
        a[i, j] = rr.randint(-4, 4)
        a[j, i] = -a[i, j]
    return a


X = {(x, i): sk() for x in sites for i in axes}
sigma = {(x, i): rr.choice(sg) for x in sites for i in axes}
f = {x: rr.choice(sg) * rr.randint(1, 6) for x in sites}


def power(x, i, j):
    return sigma[x, i] * sigma[step(x, i), j] * sigma[step(x, j), i] * sigma[x, j]


def loop(x, i, s, j, t):
    for d, r in ((i, s), (j, t), (i, -s), (j, -t)):
        y = step(x, d, r)
        yield x, y, (x if r == 1 else y, d), r
        x = y


def angular(G):
    assert G.shape == (4, 4) and np.array_equal(G.T, G)
    p1, p2 = 0, 0
    for x, (i, j), (s, t) in product(sites, permutations(axes, 2), product(sg, repeat=2)):
        A = np.zeros((4, 4), dtype=object)
        B = A.copy()
        sign = 1
        # Product of exp(epsilon * X G) through second order. A G is
        # the linear coefficient, B G twice the quadratic coefficient.
        for _, _, key, orient in loop(x, i, s, j, t):
            W = orient * X[key]
            B += (2 * A + W) @ G @ W
            A += W
            sign *= sigma[key]
        assert sign == power(step(step(x, i, min(s, 0)), j, min(t, 0)), i, j)
        p1 += sign * s * t * (A[i, j] - A[j, i])
        p2 += s * t * (B[i, j] - B[j, i])
    q1 = sum(
        16 * (power(x, i, j) - power(step(x, j, -1), i, j)) * X[x, i][i, j]
        for x in sites
        for i, j in permutations(axes, 2)
    )
    # Use 2 C^- X over integers. Desired quadratic coefficient is 8 P_G(C^- X).
    Y = {(x, i): X[x, i] + X[step(x, i, -1), i] for x in sites for i in axes}
    q2 = sum(
        4 * (Y[x, i] @ G @ Y[x, j] - Y[x, j] @ G @ Y[x, i])[i, j]
        for x in sites
        for i, j in permutations(axes, 2)
    )
    assert p1 == q1 != 0 and p2 == q2 != 0
    print("sign and angular Hessian, both orders and every base =", p1, p2)


def starts():
    for x in sites:
        direct = [0] * 4
        for (i, j), (s, t) in product(permutations(axes, 2), product(sg, repeat=2)):
            translation = [0] * 4
            for y, z, (_, d), r in loop(x, i, s, j, t):
                translation[d] += r * Q(f[y] + f[z], 2 * f[x])
            direct[i] -= s * t * translation[j]
            direct[j] += s * t * translation[i]

        def C(x, j):
            return Q(2 * f[x] + f[step(x, j)] + f[step(x, j, -1)], 4)

        calc = [
            -Q(4, f[x]) * sum(C(step(x, i), j) - C(step(x, i, -1), j) for j in axes if i != j)
            for i in axes
        ]
        assert calc == direct
    print("signed y gradients in 81 stars, both loop orders and all four axes passed.")


ns = [16]
for m in (4, 4, 36, 4, 100) + (4,) * 39:
    ns.append(ns[-1] * m)


@lru_cache(None)
def value(j, k, kind):
    n = ns[j]
    if kind == "slab":
        return 1 + Q(int(k == 0), 64)
    if kind == "jump":
        return 1 + Q(int(k >= 0), 64)

    def tent(y):
        return y if y <= 1 else 3 - 2 * y if y <= 2 else y - 3 if y <= 3 else 0

    a = 1 + sum(Q(tent(Q(abs(k) * b, n)), b) for b in ns[1 : j + 1])
    assert (a * n**6).denominator == 1
    return a


def actual(j, pos, kind):
    n = ns[j]
    m, t = n**6, n**12 * isqrt(n)

    @lru_cache(None)
    def field(x):
        v = [0] * 74
        # The old executor reads only six K entries at an edge midpoint.
        odd = sum(v % 2 for v in x)
        assert odd in (0, 1)
        if odd:
            return tuple(v)
        scaled = value(j, pos + x[0] // 2, kind) * m
        assert scaled.denominator == 1
        v[0] = int(scaled)
        v[5] = v[10] = v[15] = v[64] = v[65] = m
        return tuple(v)

    rows = old.issued_differences(n, field, markers, widths=(m, t))
    slots = 16 * 192 * 3 * (16 * t) ** 3 * (n // 16) ** 4
    maximum = max(abs(v) for pair in rows for v in pair)
    assert len(rows) == 74 and all(len(pair) == 2 for pair in rows) and maximum < slots
    return Q(maximum, slots)


def examples():
    for j, n in enumerate(ns[:-1]):
        m = ns[j + 1] // n
        assert n * (value(j, 1, "tent") - 1) == j
        assert m % 2 == 0 and m >= 4
        for k in (-2, -1, 0, 1, 2):
            fine = [value(j + 1, m * k + s, "tent") for s in range(m + 1)]
            assert fine[0] == value(j, k, "tent") and fine[-1] == value(j, k + 1, "tent")
            assert (m - 1) * (fine[0] + fine[-1]) == 2 * sum(fine[1:-1])
            for kind in ("slab", "jump"):
                assert value(j, k, kind) == value(j + 1, m * k, kind)
                means = sum(value(j + 1, m * k + s, kind) ** 2 for s in range(m)) / m
                assert (means == value(j, k, kind) ** 2) == (kind == "jump" or k != 0)
    print(
        "44 refinements with varying even divisors: exact affine trap and diverging slope, mean controls passed."
    )
    for kind in ("tent", "slab", "jump"):
        ratios = [actual(j, k, kind) for j in (1, 3, 44) for k in (-1, 0, 1)]
        print(kind, "9 sites * 148 original paid checks, worst fraction", float(max(ratios)))


if __name__ == "__main__":
    eta = np.diag([1, -1, -1, -1]).astype(object)
    U = np.array([[1, 0, 0, 0], [1, 1, 0, 1], [1, 1, 1, 0], [0, 1, 1, 1]], dtype=object)
    angular(eta)
    from sympy import Matrix

    assert Matrix(U).det() != 0
    G = U.T @ eta @ U
    assert max(np.diag(G)) <= 0
    angular(G)
    starts()
    examples()
