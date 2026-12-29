"""Exact finite controls for HALF_ENERGY_RU §§2,5. No floating point arithmetic."""

from collections import Counter
from fractions import Fraction as Q
from itertools import product


def weights(N, stride):
    # sum |S_N(r')/N|^2 over the N roots of w. Flatten into powers of r,
    # where (r')^N=r. Non-diagonal terms survive iff N|stride*(i-j).
    totals = Counter()
    for d in range(1 - N, N):
        if stride * d % N == 0:
            totals[stride * d // N] += Q(N - abs(d), N)
    return totals


def factors(N, kappa):
    left = Counter(kappa * i + j for i in range(N) for j in range(kappa))
    right = Counter(i + N * j for i in range(N) for j in range(kappa))
    assert left == right == Counter(range(N * kappa))
    # If r' is a nontrivial kappa-th root, (r')^N must be 1 for kappa|N.
    if N % kappa == 0:
        for m in range(1, kappa):
            assert N * m % kappa == 0


def interpolation(q, M, N):
    # Integer numerator on (Z/MN)^3 of the continuous trilinear interpolant.
    w = [(a, b, N - a if b == 0 else a) for a in range(N) for b in range(2)]
    grid = {}
    for anchor in product(range(M), repeat=3):
        for ix in product(w, repeat=3):
            point = tuple(N * i + u[0] for i, u in zip(anchor, ix))
            corner = tuple((i + u[1]) % M for i, u in zip(anchor, ix))
            c = ix[0][2] * ix[1][2] * ix[2][2]
            grid[point] = grid.get(point, 0) + c * q[corner]
    assert all(grid[tuple(N * i for i in old)] == N**3 * v for old, v in q.items())
    return grid


def squared(grid, L, denom):
    norms = [0] * 4
    for p, v in grid.items():
        norms[3] += v * v
        for i in range(3):
            next_p = list(p)
            next_p[i] = (p[i] + 1) % L
            norms[i] += L * L * (grid[tuple(next_p)] - v) ** 2
    return [Q(n, L**3 * denom**2) for n in norms]


def tests():
    count = 0
    for N in (2, 4, 8, 16, 64, 256):
        for kappa in (1, 2, 4, 8, 32):
            factors(N, kappa)
            for odd in (-9, -1, 1, 3, 5, 7, 15):
                assert weights(N, odd) == {0: 1}
                if kappa == 1:
                    continue
                # The uncorrected estimate is false even arbitrarily near r=1.
                assert sum(weights(N, kappa * odd).values()) == min(kappa, N)
                count += 1
    print("geometric sums: 30 factorizations, odd strides OK")
    print(
        "bad pre-division weights at r=1:",
        count,
        "largest square",
        sum(weights(256, 32).values()),
    )
    M = 3
    q = {
        p: 2 * p[0] * p[1] - 7 * p[2] ** 2 + 3 * (p[0] == p[2])
        for p in product(range(M), repeat=3)
    }
    old = squared(q, M, 1)
    for N in (2, 4, 8):
        new = squared(interpolation(q, M, N), M * N, N**3)
        assert all(u <= v for u, v in zip(new, old))
        print(
            "prolongation by",
            N,
            "squared ratios x,y,z,value",
            *(str(u / v) for u, v in zip(new, old)),
        )
    # A nodal copy has a growing norm, despite exact old values in both rules.
    q = {p: (-1) ** p[0] for p in product(range(2), repeat=3)}
    for N in (2, 4, 8):
        fine = {p: q[tuple(i // N for i in p)] for p in product(range(2 * N), repeat=3)}
        assert squared(fine, 2 * N, 1)[0] == N * squared(q, 2, 1)[0]
    print("wrong piecewise-constant transfer: squared cost x N")


if __name__ == "__main__":
    tests()
