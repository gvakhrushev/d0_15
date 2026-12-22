#!/usr/bin/env python3
"""Recover scalar and edge weights by counting surviving rows of B_S."""

from collections import Counter
from fractions import Fraction
from itertools import product
from math import prod


def m(i):
    return 2 if i == 0 else 1


def conductance(r, x, mutate=False):
    value = prod(m(i) for s, i in enumerate(x) if s != r)
    if mutate and r == 0 and x[1] == 0:
        value += 1
    return value


def test_metric_measure():
    for L in (2, 3, 4):
        # Vertex map copies 0 at L. The edge map skips the collapsed edge.
        counts = [Counter() for _ in range(5)]
        for y in product(range(L+1), repeat=4):
            x = tuple(i % L for i in y)
            counts[4][x] += 1
            for r in range(4):
                if y[r] < L:
                    counts[r][x] += 1
        mu = counts[4]
        if len(mu) != L**4:
            raise AssertionError("Incomplete carrier")
        for r in range(4):
            if set(counts[r].values()) != {1, 2, 4, 8}:
                raise AssertionError((L, r, "wrong conductances"))
            for x, volume in mu.items():
                weight = counts[r][x]
                if volume != prod(map(m, x)) or weight != conductance(r, x):
                    raise AssertionError((L, x, r, "Gram mismatch"))
                if Fraction(volume, weight) != m(x[r]):
                    raise AssertionError((L, x, r, "metric mismatch"))

        x, y = (0, 0, 0, 0), (0, 1, 0, 0)
        bad = [Fraction(mu[p], conductance(0, p, mutate=True)) for p in (x, y)]
        if bad[0] == bad[1]:
            raise AssertionError("Mutation control failed to generate a transverse difference")


if __name__ == "__main__":
    test_metric_measure()
    print("PASS: vp_archive_tensor_seam_metric_measure")
