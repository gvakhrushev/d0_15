"""Exact endpoint and integer-record controls for SIX_RU.md."""

from fractions import Fraction as F
from functools import lru_cache
from math import isqrt

import numpy as np

from mass_rows import all_tests


def rounded(c, n, z, a):
    # Nearest integer with ties upward to c*(1+(abs(z)/n)^a/16).
    if not z or not c:
        return c
    p, q = a.numerator, a.denominator
    num = abs(c) ** q * abs(z) ** p
    den = 16**q * n**p
    lo, hi = 0, abs(c)
    while lo + 1 < hi:
        b = (lo + hi) // 2
        if den * b**q <= num:
            lo = b
        else:
            hi = b
    assert den * lo**q <= num < den * (lo + 1) ** q
    cmp = num * 2**q - den * (2 * lo + 1) ** q
    return c + (lo + int(cmp >= 0) if c > 0 else -lo - int(cmp > 0))


def cusp(n, site, a):
    M = n**6
    e = np.array(
        [[1, 1, -1, 8], [-8, 0, 0, 0], [0, 8, 0, 0], [0, 0, 8, 0]], dtype=object
    ) * (M // 8)

    @lru_cache(None)
    def node(x, meter):
        E = e.copy()
        for k in range(4):
            E[k, 0] = rounded(E[k, 0], n, x[0] + site, a)
        return E, M, np.zeros(4, dtype=object)

    return node, lambda x, channel, i: [0] * 6


def test_samples():
    # At N=4,16,64, one outlying class may carry the whole sixth moment.
    for N in (4, 16, 64):
        s = isqrt(N)
        assert s * s == N
        mean6 = F(s**6, N**3)
        mean4 = F(s**4, N**3)
        assert mean6 == 1 and mean4 == F(1, N)
        # If the marginal changed with N, no smallness at the exceptional class.
        assert F(s**6, N**3) == 1
        print(
            "different marginals, N", N, "sixth", mean6, "fourth", mean4, "exception", 1
        )
    # A single marginal, represented on each N**3 grid by repeating eight atoms.
    atoms = [0, 1, 1, 1, 2, 2, 5, 7]
    for N in (2, 4, 8, 16):
        data = atoms * (N**3 // len(atoms))
        sixth = F(sum(v**6 for v in data), N**3)
        assert sixth == F(sum(v**6 for v in atoms), len(atoms))
        for cut in (0, 1, 2, 3, 5, 7):
            rhs = F(cut**6, N**3) + F(sum(v**6 for v in data if v > cut), N**3)
            assert F(max(data) ** 6, N**3) <= rhs
    print("one marginal: all class and truncation bounds")


def run():
    test_samples()
    for a in (F(1, 3), F(3, 10), F(1, 4)):
        k = a / 8
        p = (1 - a / 4) / (1 - a)
        assert 1 - p * (1 - a) - k == k and p - 1 > k and a - 2 * k > 0
        p4, p6 = (a - F(1, 2) + F(1, r) for r in (4, 6))
        assert p4 >= 0 and p6 <= 0 and p4 * 2 == 2 * a - F(1, 2)
        print("a", a, "exponents: four", p4, "six", p6, "cube", p4 * 2)
        for n in (64, 256):
            peak = F(0)
            for site in (0, 1):
                cut, worst, fail, values = all_tests(n, "cusp", cusp(n, site, a))
                assert not fail and len(values) == 148
                peak = max(peak, max(worst.values()) / cut)
            print("n", n, "two sites x 148 accepted; maximum / cut", peak)
    print("D4 six OK")


if __name__ == "__main__":
    run()
