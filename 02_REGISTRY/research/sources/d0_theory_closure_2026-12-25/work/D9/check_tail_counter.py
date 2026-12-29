"""Sparse shear. Exact refinement, all central curls and the old 148-mark calculation."""

from fractions import Fraction as F
from itertools import combinations, product
from math import isqrt
from check_range import old, markers

zero = (0, 0, 0)


def shift(x, i, t):
    return tuple(c + t * (k == i) for k, c in enumerate(x))


def norm2(p):
    return sum(sum(c * c for c in v) for v in p.values())


def refine(p, n):
    amplitude = F(1, 8)
    data = {tuple(4 * t for t in x): v for x, v in p.items()}
    for k in range(n // 8):
        x = (8 * k + 2, 2, 2)
        assert x not in data
        data[x] = (amplitude, 0, 0)
    f = {}
    for x, v in data.items():
        for i, s in product(range(3), [-1, 1]):
            if v[i]:
                y = shift(x, i, s)
                assert y not in f
                f[y] = F(s * v[i], 2)
    field = {}
    for x in f:
        for i, s in product(range(3), [-1, 1]):
            y = shift(x, i, s)
            vec = field.setdefault(y, [0] * 3)
            vec[i] -= s * f[x]
    q = {x: tuple(v) for x, v in field.items() if any(v)}
    assert all(q[x] == v for x, v in data.items())
    assert all(sum(x) % 2 == 0 for x in q)
    assert all(sum(c * c for c in v) <= amplitude**2 for v in q.values())
    assert norm2(q) == F(7, 2) * (norm2(p) + n // 8 * amplitude**2)
    assert all(any(t % 4 for t in x) or tuple(t // 4 for t in x) in p for x in q)
    # No nonzero curl is missed outside the test set: it is adjacent to supp(q).
    sites = {shift(x, i, s) for x in q for i, s in product(range(3), [-1, 1])}
    for x in sites:
        for i, j in combinations(range(3), 2):

            def deriv(a, b):
                return q.get(shift(x, a, 1), zero)[b] - q.get(shift(x, a, -1), zero)[b]

            assert deriv(i, j) == deriv(j, i)
    print("n", n, "support", len(q), "norm2/n", norm2(q) / n, "fresh centres", n // 8)
    return q


def original(n, p, site):
    m = n**6

    def field(x):
        a = [0] * 74
        for k in range(4):
            a[5 * k] = m
        y = tuple(t + i // 2 for t, i in zip(site, x))
        for j, c in enumerate(p.get(y, zero)):
            v = F(m * c)
            assert v.denominator == 1
            a[12 + j] = v.numerator
        a[64] = a[65] = m
        return tuple(a)

    scales = (m, n**12 * isqrt(n))
    rows = old.issued_differences(n, field, markers, widths=scales)
    assert len(rows) == 74 and all(len(r) == 2 for r in rows)
    peak = max(abs(v) for r in rows for v in r)
    slots = 16 * 192 * 3 * (16 * scales[1]) ** 3 * (n // 16) ** 4
    assert peak < slots
    assert F(peak, slots) <= F(1, 301989888 if n == 64 else 77309411328)
    assert all(v % 16 == 0 for row in rows for v in row)
    print("n", n, "site", site, "148 old comparisons, peak over slots", F(peak, slots))
    return peak


if __name__ == "__main__":
    p = {}
    for n in (64, 256, 1024):
        p = refine(p, n)
        if n <= 256:
            for site in ((2, 2, 2), (3, 2, 2), (3, 3, 2), (8, 8, 8)):
                original(n, p, site)
