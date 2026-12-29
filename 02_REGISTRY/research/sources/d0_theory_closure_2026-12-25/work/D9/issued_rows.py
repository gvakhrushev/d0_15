"""Исходные 148 выдач и считывание транспортов.

Срез D8/check_record.py (4f448efcc7c0e25d0163d348262990cb819dceab,
blob 5ed52c5211a1dea4db4c407712683d5918d302d9). Ветка Д8 не нужна.
Импорт check_gr_execution делается один раз через действующий check_range.
"""

from fractions import Fraction as Q
from functools import lru_cache
from itertools import product
from math import isqrt

import sympy as s

from check_range import old as original

zero = (0,) * 4
axes = range(4)
unit = s.eye(4)
generators = [s.Matrix(t.astype(int).tolist()) for t in original.scene.old.bases]


def add(x, i, a):
    return tuple(v + a * (j == i) for j, v in enumerate(x))


def identity(m):
    v = [0] * 74
    for i in (0, 5, 10, 15, 64, 65):
        v[i] = m
    return v


def issued(n, markers, read):
    m, t = n**6, n**12 * isqrt(n)
    slots = 16 * 192 * 3 * (16 * t) ** 3 * (n // 16) ** 4
    gain = 32 * (2 * t) ** 4 // n**8
    assert Q(slots, gain) == Q(9, 8 * isqrt(n))
    rows = original.issued_differences(n, read, markers, widths=(m, t))
    assert len(rows) == 74 and all(len(pair) == 2 for pair in rows)
    assert all(v % 16 == 0 for pair in rows for v in pair)
    missed = [[k for k, pair in enumerate(rows) if abs(pair[col]) > slots] for col in (0, 1)]
    return rows, slots, gain, missed


def matrix_reader(n, read):
    """Восстановление угловой части по первоначальным целым буквам."""
    m = n**6

    @lru_cache(None)
    def node(x, a):
        data = read(x)
        e = s.Matrix(4, 4, list(data[:16])) / m
        return e * s.Rational(data[64 + a], m)

    @lru_cache(None)
    def edge(x, a, i, sign):
        data = read(add(x, i, sign))
        k = 16 + 24 * a + 6 * i
        omega = sum((gen * data[k + offset] for offset, gen in enumerate(generators)), s.zeros(4))
        q = sign * omega / (2 * m)
        y = add(x, i, 2 * sign)
        return node(x, a).inv() * (unit - q).inv() * (unit + q) * node(y, a)

    def word(x, a, path):
        out = unit
        for i, sign in path:
            out = out * edge(x, a, i, sign)
            x = add(x, i, 2 * sign)
        return out

    return word


def stored(coarse, fine):
    peak = 0
    for a, i, b in product((0, 1), axes, (-1, 1)):
        w = ((i, b),)
        diff = coarse(zero, a, w) - fine(zero, a, w * 4)
        peak = max(peak, *(abs(value) for value in diff))
    return Q(int(s.numer(peak)), int(s.denom(peak)))
