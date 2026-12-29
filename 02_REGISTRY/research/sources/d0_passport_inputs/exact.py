"""Sparse maps in the unnormalised matrix-unit basis. Coefficients are a+bφ."""
from __future__ import annotations

from numbers import Rational

from inputs import require

ZERO, ONE, PHI = (0, 0), (1, 0), (0, 1)


def pair(x):
    require(len(x) == 2 and all(isinstance(c, Rational) and not isinstance(c, bool)
                                 and c.denominator == 1 for c in x),
            "integer pair required")
    return tuple(map(int, x))


def times(x, y):
    a, b = x
    c, d = y
    return a*c+b*d, a*d+b*c+b*d


def plus(x, y):
    return x[0]+y[0], x[1]+y[1]


def minus(x, y):
    return x[0]-y[0], x[1]-y[1]


def golden(n):
    """Independent recurrence for both signs of the integer exponent."""
    a, b = ONE
    for _ in range(abs(n)):
        a, b = (b, a+b) if n > 0 else (b-a, a)
    return a, b


def positive(x):
    """Compare (2a+b) + b√5 with zero."""
    a, b = pair(x)
    c = 2*a+b
    if b == 0:
        return c > 0
    return (c >= 0 or 5*b*b > c*c) if b > 0 else (c > 0 and c*c > 5*b*b)


def diagonal(values):
    return {(i, i): x for i, x in enumerate(values) if x != ZERO}


def identity(n):
    return diagonal([ONE]*n)


def transpose(matrix):
    return {(j, i): x for (i, j), x in matrix.items()}


def scale(x, matrix):
    return {k: times(x, v) for k, v in matrix.items()} if x != ZERO else {}


def combine(*matrices):
    out = {}
    for m in matrices:
        for k, v in m.items():
            out[k] = plus(out.get(k, ZERO), v)
    return {k: v for k, v in out.items() if v != ZERO}


def difference(m, n):
    return combine(m, scale((-1, 0), n))


def product(m, n):
    rows = {}
    for (k, j), y in n.items():
        rows.setdefault(k, []).append((j, y))
    out = {}
    for (i, k), x in m.items():
        for j, y in rows.get(k, ()):
            out[i, j] = plus(out.get((i, j), ZERO), times(x, y))
    return {k: v for k, v in out.items() if v != ZERO}


def compose(*factors):
    ans, *rest = factors
    for factor in rest:
        ans = product(ans, factor)
    return ans


def trace(m):
    s = ZERO
    for (i, j), value in m.items():
        if i == j:
            s = plus(s, value)
    return s


def in_shape(m, n, k):
    if not isinstance(m, dict):
        return False
    for (i, j), v in m.items():
        if not (type(i) is type(j) is int and 0 <= i < n and 0 <= j < k
                and pair(v) == v and v != ZERO):
            return False
    return True
