"""Д8. Два прежних вердикта. Нумерация показаний в коде начинается с нуля."""

from fractions import Fraction as Q
from itertools import permutations, product
from math import factorial, isqrt


def budget(n, d, sites):
    m, t = n**6, n**12 * isqrt(n)
    slots = 32 * d * (d - 1) * factorial(d) * (16 * t) ** (d - 1) * sites
    unit = Q(32 * (2 * t) ** d, m * n * n)
    assert slots / unit == Q(d * (d - 1) * factorial(d) * 8 ** (d - 1) * sites * n**8, 2 * t)
    return m, t, slots, unit


def diagonal_read(n, d, a, b, c, k, sign, sites):
    """(Ск21–23), матрица e диагональна, узел изменения y в 0, K=0.

    e₀₀=1+b x¹, e₁₁=1+a x⁰, ℓ=1+c x⁰. Полная сумма 4d(d−1) обходов.
    Каждая сторона вычисляется по её двум концам. Никаких производных.
    """
    m, t, slots, unit = budget(n, d, sites)

    def column(i, x):
        e = 1 + b * x[1] if i == 0 else 1 + a * x[0] if i == 1 else 1
        return (1 + c * x[0]) * e

    def rounded(v):
        u = v * t
        assert u.denominator == 1, (n, d, a, b, c, u)
        return (2 * u.numerator + u.denominator) // (2 * u.denominator)

    raw = 0
    for i, j in permutations(range(d), 2):
        for s, u in product((-1, 1), repeat=2):
            x = [Q(0)] * d
            shift = {i: Q(0), j: Q(0)}
            for axis, orient in ((i, s), (j, u), (i, -s), (j, -u)):
                before = column(axis, x)
                x[axis] += Q(orient, n)
                after = column(axis, x)
                shift[axis] += Q(orient, 2 * n) * (before + after)
            assert not any(x)
            for row, col, orientation in ((i, j, s * u), (j, i, -s * u)):
                value = shift[row] * sign * (col == k) / m
                raw += orientation * 2 * rounded(value) * (2 * t) ** (d - 1)
    return raw / unit, Q(abs(raw), slots)


def check_d(d, n):
    sites = (n // 16) ** 4
    for sign in (-1, 1):

        def pair(a, b, c):
            return [diagonal_read(n, d, Q(a), Q(b), Q(c), j, sign, sites)[0] for j in (0, 1)]

        first, second = pair(-3, 1, 1)
        assert (first, second) == (-sign * Q(d - 4, 4), -sign * Q(1, 4))
        assert (abs(first) < abs(second)) == (d == 4)
        x, y = pair(1, 1, 1)
        assert x / y == d
        # Первоначальная аффинная подмена контракта.
        raw, fixed = diagonal_read(n, d, Q(0), Q(0), Q(1, 4), 0, sign, sites)
        assert raw == -sign * Q(d - 1, 16)
        assert fixed == Q(n**12 * isqrt(n), 8**d * d * factorial(d) * sites * n**8)
        if d >= 4:
            same_box = fixed / (n // 16) ** (d - 4)
            assert (fixed > 1) == (same_box > 1) == (d == 4)
    return (fixed, same_box) if d >= 4 else (fixed, None)


if __name__ == "__main__":
    for n in (64, 256):
        for d in range(2, 10):
            fixed, box = check_d(d, n)
            if d in (4, 5):
                print("affine n=%d d=%d fixed=%s box=%s" % (n, d, fixed, box))
        print("n=%d d=2..9 both signs; null + refusal compatible only with d=4" % n)
