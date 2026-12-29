"""Three-level identities, two-level obstruction and original integer comparisons."""

from fractions import Fraction
from functools import lru_cache
from itertools import product
from math import isqrt
import sympy as sp
from check_range import old, markers


def polynomials():
    t, x, a, b = sp.symbols("t x a b")

    def d(y):
        return (y + 2 + 1 / y) / 4

    def w(y):
        return (1 - 8 * y + 8 * y**2) ** 2

    def factor(y):
        return (y - 1) ** 4 * (y - 289) ** 2 * (y - 2401) * (y - 49) ** 2

    assert sp.cancel(d(t**4) - w(d(t))) == 0
    assert sp.expand(w(x) - 1 - 16 * x * (x - 1) * (2 * x - 1) ** 2) == 0
    assert sp.cancel((t - 1 / t) ** 2 - 16 * d(t) * (d(t) - 1)) == 0
    choices = (0, 1, x)
    F = sp.prod(x + u + v for u, v in product(choices, repeat=2))
    assert sp.expand(F - 12 * x**4 * (x + 1) ** 2 * (x + 2) * (2 * x + 1) ** 2) == 0
    # In the quotient by x+a+b, the last two coordinates satisfy their cubics.
    G = sp.groebner([x + a + b, a * (a - 1) * (a - x), b * (b - 1) * (b - x)], a, b, x, order="lex")
    assert G.reduce(sp.expand(F))[1] == 0
    assert sp.rem(sp.expand(factor(w(x))), sp.expand(F), x) == 0
    roots = (1,) * 5 + (289,) * 2 + (2401,) + (49,) * 2
    assert sp.expand(sp.prod(x - k for k in roots) - (x - 1) * factor(x)) == 0
    assert min(sum(terms) for terms in product(roots, repeat=3)) == 3
    assert sp.cancel((t**4 - 1) ** 2 - 16 * t**2 * (1 + t**2) ** 2 * d(t) * (d(t) - 1)) == 0
    assert sp.cancel(t - 1 / t - 2 * (t - 1) + (t - 1) ** 2 / t) == 0
    print("Three scales: exact Laurent identities, cubic elimination, 1000 nonzero sums")


def sign(fine, x):
    phase = x[0] // 4 + sum(x[1:]) if fine else x[0]
    return 1 - 2 * (phase % 2)


def lattice(fine, x):
    # 8 times the positive unit.
    return 8 + sign(fine, x)


def shift(x, i, s):
    return tuple(v + s * int(k == i) for k, v in enumerate(x))


def symbol(fine, x, i):
    return sum(
        s
        * (
            2 * lattice(fine, shift(x, i, s))
            + sum(lattice(fine, shift(shift(x, i, s), j, z)) for z in (-1, 1))
        )
        for j, s in product(range(4), (-1, 1))
        if j != i
    )


def pairs():
    for x in product(range(8), range(2), range(2), range(2)):
        assert lattice(True, tuple(4 * v for v in x)) == lattice(False, x)
        for fine, i in product((False, True), range(4)):
            assert symbol(fine, x, i) == 0
    assert lattice(False, (0, 0, 0, 0)) != lattice(False, (1, 0, 0, 0))
    print("Two scales: 64 restrictions, 512 exact origin rows, nonconstant unit")


def actual(fine, n, site):
    m = n**6
    t = n**12 * isqrt(n)

    @lru_cache(None)
    def field(x):
        values = [0] * 74
        if any(v % 2 for v in x):
            return tuple(values)
        place = tuple(v + z // 2 for v, z in zip(site, x))
        values[0] = values[5] = values[10] = values[15] = m
        values[64] = values[65] = m * lattice(fine, place) // 8
        assert all(type(value) is int for value in values)
        return tuple(values)

    rows = old.issued_differences(n, field, markers, widths=(m, t))
    slots = 16 * 192 * 3 * (16 * t) ** 3 * (n // 16) ** 4
    assert len(rows) == 74 and all(len(p) == 2 for p in rows)
    worst = max(abs(number) for row in rows for number in row)
    assert worst < slots
    return Fraction(worst, slots)


def paid():
    for n in (64, 256):
        ratios = [actual(False, n, (k, 0, 0, 0)) for k in range(2)]
        ratios += [actual(True, 4 * n, (a, b, 0, 0)) for a, b in product(range(8), range(2))]
        print("n", n, "and", 4 * n, "paid sides", 148 * len(ratios), "worst fraction", max(ratios))


if __name__ == "__main__":
    polynomials()
    pairs()
    paid()
