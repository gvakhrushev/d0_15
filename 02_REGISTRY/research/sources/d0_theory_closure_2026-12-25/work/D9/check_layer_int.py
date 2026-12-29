"""Подлинные 148 проб на сетках §6 MIXED, через неизменённый issued_rows."""

from fractions import Fraction
from functools import lru_cache
from itertools import combinations, product
from math import isqrt
from issued_rows import original, generators, issued, matrix_reader, identity, zero, unit


def table(n, center, phase):
    m = n**6
    assert isqrt(n) ** 2 == n

    @lru_cache(None)
    def get(x):
        t = center + x[1] // 2
        c = 1 + t % 2
        vals = identity(m)
        for i in (0, 5, 10, 15):
            vals[i] = c * m
        vals[64] = vals[65] = m // c
        if t == 0:
            sig = phase * (-1) ** ((x[2] // 2 + x[3] // 2) % 2)
            for a in (0, 1):
                vals[16 + 24 * a + 5] = int(generators[-1][2, 3]) * sig * (m // isqrt(n))
        return tuple(vals)

    return get


if __name__ == "__main__":
    markers = original.late_marker_table()
    for n in (64, 256, 1024):
        worst = Fraction(0)
        count = 0
        for center, phase in product(range(-2, 3), (-1, 1)):
            read = table(n, center, phase)
            rows, slots, gain, missed = issued(n, markers, read)
            assert missed == [[], []], (n, center, phase, missed)
            assert 8 * isqrt(n) * slots == 9 * gain
            worst = max(worst, max(Fraction(abs(w), slots) for row in rows for w in row))
            count += sum(map(len, rows))
            W = matrix_reader(n, read)
            for a, i in product((0, 1), range(4)):
                M, Mn = [W(zero, a, ((i, r),)) for r in (1, -1)]
                assert Mn == M.inv()
                if i != 0 or center != 0:
                    assert M == unit
                else:
                    assert 0 < n * max(map(abs, M + Mn - 2 * unit)) < 2
            for a, (i, j) in product((0, 1), combinations(range(4), 2)):
                Q = W(zero, a, ((i, 1), (j, 1), (i, -1), (j, -1)))
                p = abs(5 * Q[0, 0] - Q.trace() - 1)
                assert n * p <= 5
                if i == 0 and j == 2 and center == 0:
                    assert 3 < n * p < 4
                if i != 0 or abs(center) > 1:
                    assert p == 0
        assert worst == 0 and count == 1480
        print("n", n, "sides", count, "max/budget", float(worst), "single axis, 3 < p02/h < 4.")
