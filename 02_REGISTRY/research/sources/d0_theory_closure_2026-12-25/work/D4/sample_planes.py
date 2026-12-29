"""Count frequency lifts for the 16 normals, the three parity directions and their intersections."""

from collections import Counter
from fractions import Fraction

from itertools import product, permutations, combinations
from math import gcd


def norm(v):
    d = gcd(*v) * (1 if next(x for x in v if x) > 0 else -1)
    return tuple(x // d for x in v)


def cross(v, w):
    return tuple(v[i - 2] * w[i - 1] - v[i - 1] * w[i - 2] for i in range(3))


def dot(v, w):
    return sum(x * y for x, y in zip(v, w))


axes = sorted(
    {
        norm([x * y for x, y in zip(n, s)])
        for n in set(permutations((2, 1, 1))) | {(1, 1, 1)}
        for s in product((1, -1), repeat=3)
    }
)
lines = sorted(
    {tuple(sorted(map(abs, norm(cross(n, m))))) for n, m in combinations(axes, 2)}
)

from functools import lru_cache

normals = axes + [(1, 0, 0), (0, 1, 0), (0, 0, 1)]
K = len(normals)


def bounds():
    assert K == 19
    assert all(gcd(*n) == 1 for n in normals)
    # Choose the smallest non-zero 2 by 2 minor for the joint congruence.
    d = max(min(abs(x) for x in cross(v, w) if x) for v, w in combinations(normals, 2))
    assert d <= 5
    for N in (4, 8, 16):
        grid = list(product(range(N), repeat=3))
        assert all(
            Counter(dot(n, x) % N for x in grid) == {i: N * N for i in range(N)}
            for n in normals
        )
        m = max(
            max(Counter((dot(n, x) % N, dot(w, x) % N) for x in grid).values())
            for n, w in combinations(normals, 2)
        )
        assert m <= d * N
        print("block", N, "one plane", N * N, "joint maximum", m, "bound", d * N)
    print("normals", K, "maximum least minor", d)
    assert Fraction(1, 200) * (16 + 1) < Fraction(1, 2)
    assert 2 * (16 * 8 + 3 + 1) + 1 == 265
    assert Fraction(99, 200) * 4 > 1
    print("losses: outside exponent 132, one block 265, chain 266")


def count_paths(N, depth):
    # Frequency a/b in units of the period. Membership is checked by integer multiplication.
    @lru_cache(None)
    def good(a, b):
        for n in normals:
            r = dot(a, n) % b
            if min(r, b - r) * 200 * N * N <= b:
                return True
        return any(abs(2 * x - b) * 100 * N * N <= b for x in a)

    @lru_cache(None)
    def num(a, b, k):
        if k == 0:
            return 1
        return sum(
            num(y, b * N, k - 1)
            for i in product(range(N), repeat=3)
            if good(y := tuple(x + b * z for x, z in zip(a, i)), b * N)
        )

    counts = [num(a, 4, depth) for a in product(range(4), repeat=3)]
    assert max(counts) <= 2 * K * N ** (2 * depth) * (
        1 + Fraction(10 * (K - 1), N)
    ) ** (depth - 1)
    print(
        "paths from 64 roots",
        N,
        depth,
        min(counts),
        max(counts),
        "unrestricted",
        N ** (3 * depth),
    )
    if depth == 1:
        assert max(counts) > N * N
        assert num((0, 0, 0), 4, 1) > N * N
    num.cache_clear()
    good.cache_clear()


def controls():
    # shift by half a period maps to zero but never to half a period
    for N in (2, 4, 8, 16):
        assert N * Fraction(1, 2) % 1 == 0
    # At a triple intersection four of the 16 planes occur, not just one.
    v = (0, 1, 1)
    assert sum(dot(n, v) == 0 for n in axes) == 4
    # Height h*j^1/4, core h^(3/2). Bounds on the H^1 and Holder sums for j=2^k.
    assert 1 - Fraction(3, 2) * Fraction(99, 200) > 0
    assert Fraction(1, 4) - Fraction(1, 2) < 0
    # Point peaks without the plane condition have a worse power.
    a = Fraction(99, 200)
    assert 2 * Fraction(4, 5) + Fraction(4, 5) / a - 3 > 0
    print(
        "parity, fourfold intersection, two logarithmic exponents, point peaks verified"
    )


if __name__ == "__main__":
    bounds()
    for pair in ((4, 1), (2, 3), (4, 2)):
        count_paths(*pair)
    controls()
