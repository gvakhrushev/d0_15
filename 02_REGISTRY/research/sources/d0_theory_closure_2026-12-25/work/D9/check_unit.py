"""Два немалых чередования UNIT §8. Полные целые стороны и градиент после логарифма."""

from fractions import Fraction as Q
from functools import lru_cache
from itertools import product
from math import isqrt

from issued_rows import identity, issued, original


def amplitude(j):
    return Q(1, 8 * 2 ** ((j + 1) // 2))


def profile(k):
    return int(k % 4 in (0, 1))


def values(j, start, x):
    t, i, s = start
    k = t + x[0] // 2
    c = 1 + (i + x[1] // 2) % 2
    sign = s * (-1) ** ((sum(u // 2 for u in x[1:])) % 2)
    r = sign * amplitude(j)
    return c, (1 + r * profile(k)) / c, (1 - r * profile(k + 1)) / c


def prices(j, markers):
    n = 4**j
    scale = n**6
    sides = 0
    for start in product(range(4), range(2), (-1, 1)):

        @lru_cache(None)
        def field(x):
            e, a, b = values(j, start, x)
            out = identity(scale)
            for p in (0, 5, 10, 15):
                out[p] = e * scale
            assert (a * scale).denominator == (b * scale).denominator == 1
            out[64] = int(a * scale)
            out[65] = int(b * scale)
            return tuple(out)

        rows, slots, gain, missed = issued(n, markers, field)
        assert Q(slots, gain) == Q(9, 8 * isqrt(n))
        assert missed == [[], []]
        assert all(v == 0 for pair in rows for v in pair), (n, start, rows)
        sides += 2 * len(rows)
    print(f"n={n}, {sides} exact zero signed differences, actual gain and tolerances")


def window(j, k, mark):
    e = amplitude(j)
    base = Q(5, 2)
    a = 0
    for d in (0, 1):
        for u in product((0, 1), repeat=4):
            x = tuple(2 * (p + d) for p in u)
            a += values(j, (k, 0, 1), x)[mark + 1] ** (-2)
    r = (1 + e**2) / (1 - e**2) ** 2
    z = k + mark
    expected = base * (1 + (r - 1) * Q(profile(z) + 2 * profile(z + 1) + profile(z + 2), 4))
    assert a / 32 == expected
    return expected


def differences(j):
    n = 4**j
    e = amplitude(j)
    assert Q(1, 128) <= e * e * isqrt(n) <= Q(1, 64)
    for mark in (0, 1):
        a = [window(j, k, mark) for k in range(5)]
        dx = [abs(x - y) for x, y in zip(a, a[1:])]
        assert sum(bool(x) for x in dx) == 2
        # Mean value theorem for log, without taking any floating-point logarithm.
        lower = n * sum(dx) / (8 * max(a))
        assert lower >= n * e**2 / 4
    for sign in (1, -1):
        m = (1 - sign * e) / (1 + sign * e)
        assert min(1, abs(2 * m - 2) + abs(2 / m - 2)) >= 4 * e
    print(f"j={j}, lower bound for mean absolute derivative > {n * e**2 / 5}, two different clocks")


if __name__ == "__main__":
    table = original.late_marker_table()
    for j in (3, 4, 5):
        prices(j, table)
    for j in (3, 4, 5, 8, 16, 24, 36):
        differences(j)
