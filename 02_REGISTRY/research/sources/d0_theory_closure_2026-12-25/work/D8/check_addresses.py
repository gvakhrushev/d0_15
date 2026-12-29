"""Exact finite test of the address counter. The arrays here test the reading rule only."""

from collections import Counter
from fractions import Fraction as Q
from itertools import product

import numpy as np

letters = tuple(product(range(4), repeat=4))


def extend(parent):
    # Along axis 0 set M=I+h*u*X with X_01=1 and X^2=0.
    # Products on four consecutive edges therefore use the sum of u.
    n = parent.shape[0] * 4
    fine = np.broadcast_to((1 - 2 * (np.arange(n) % 2))[:, None, None, None], (n,) * 4).copy()
    fine[:, ::4, ::4, ::4] = np.repeat(parent, 4, axis=0)
    assert np.all(abs(fine) == 1)
    assert np.array_equal(coarse(fine, (0, 0, 0, 0)), 4 * parent)
    return fine


def coarse(field, r):
    return sum(np.roll(field, -i, axis=0)[tuple(slice(j, None, 4) for j in r)] for i in range(4))


def readings(field, den):
    # Unit volume, step of the output 1/n. Values never exceed one.
    n = field.shape[0] // 4
    assert field.shape == (4 * n,) * 4 and np.max(abs(field)) <= den
    block = sum(np.roll(field, -i, axis=0) for i in range(4))
    grouped = block.reshape((n, 4) * 4)
    sums = (grouped * grouped).sum(axis=(0, 2, 4, 6)).ravel()
    assert len(sums) == 256
    B = tuple(Q(int(v), n**4 * (4 * den) ** 2) for v in sums)
    E = Q(int((field * field).sum()), (4 * n) ** 4 * den**2)
    diffs = sum(
        int(((np.roll(field, -i, axis=0) - np.roll(field, -j, axis=0)) ** 2).sum())
        for i in range(4)
        for j in range(i + 1, 4)
    )
    assert E - sum(B) / 256 == Q(diffs, 16 * (4 * n) ** 4 * den**2)
    return B


def law(B, b, d):
    T = tuple(min(Q(b), t) for t in B)
    mean = sum(T) / 256
    weights = tuple((1 + (t - mean) / (b * 2**d)) / 256 for t in T)
    assert min(weights) > 0 and sum(weights) == 1
    return weights


def length(x):
    # least nonnegative l with x >= 2**(-l)
    y = (x.denominator + x.numerator - 1) // x.numerator
    return (y - 1).bit_length()


def two_levels():
    parent = np.ones((1,) * 4, dtype="i8")
    one = extend(parent)
    two = extend(one)
    B = readings(two, 1)
    assert B[0] == 1 and sum(B) / 256 <= Q(1, 64)
    settings = list(product((1, 2), repeat=2))
    root = [law(B, *s) for s in settings]
    weights = {}
    cache = {}
    for i, r in enumerate(letters):
        branch = readings(coarse(two, r), 4)
        if branch not in cache:
            cache[branch] = [law(branch, *s) for s in settings]
        nxt = cache[branch]
        for j in range(256):
            weights[i, j] = Q(1, 2 * 256**2) + sum(a[i] * b[j] for a, b in zip(root, nxt)) / 8
    assert len(weights) == 65536 and sum(weights.values()) == 1
    sizes = [length(value) for value in weights.values()]
    # Canonical prefix code: disjoint dyadic intervals for every word.
    high = max(sizes)
    end = 0
    for size in sorted(sizes):
        width = 1 << (high - size)
        assert end % width == 0
        end += width
    assert end <= 2**high
    assert weights[0, 0] > Q(1, 256**2)
    # A coherent relabelling permutes the addresses, including the carry.
    shift = (3, -7, 1, 6)
    shifted = np.roll(two, shift, axis=tuple(range(4)))

    def digit(pos):
        return tuple(u % 4 for u in pos)

    old = digit(shift)
    new = digit(tuple(u // 4 for u in shift))
    assert np.array_equal(coarse(coarse(shifted, old), new), 16 * parent)
    first = readings(shifted, 1)
    second = readings(coarse(shifted, old), 4)
    i, j = letters.index(old), letters.index(new)
    assert all(
        law(first, *s)[i] * law(second, *s)[j] == root[k][0] * cache[readings(one, 1)][k][0]
        for k, s in enumerate(settings)
    )
    print(
        "65536 words, sum 1, disjoint intervals, shifted digits, lengths",
        sorted(Counter(sizes).items()),
    )


def many():
    # At each genuine old beginning B=1, outside the four possible
    # longitudinal shifts B=0 by cancellation on alternating edges.
    L = 64
    lower = Q(1, 2 * L**2) * (Q(1, 256) * (1 + Q(63, 128))) ** L
    assert length(lower) < 8 * L
    uniform = (Q(1, 256),) * 256
    assert law((Q(1),) * 256, 1, 1) == uniform
    print(
        "64 levels by induction: flat length",
        length(uniform[0] ** L),
        "distinguished old lines at most",
        length(lower),
    )


if __name__ == "__main__":
    two_levels()
    many()
