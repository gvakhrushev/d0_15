"""Flat angular loops at every h, original calibrated integer 148 tests."""

from fractions import Fraction as Q
from functools import lru_cache
from check_record import original, issued, matrix_reader, zero
from check_double_identities import check as check_identities
from math import isqrt
from sympy import integer_nthroot as root


def reading(n, offset=0, bad=0):
    m = n**6
    h = Q(1, n)
    p = m * m

    @lru_cache(None)
    def fields(t, sign):
        x = 1 - h * t
        assert x > 0
        b = Q(int(root(p**13 * x.numerator**3 // x.denominator**3, 13)[0]), p)
        assert b**13 <= x**3 < (b + Q(1, p)) ** 13
        a = Q(isqrt(3 * p * p), 13 * p) / x
        if bad == 1:
            a = Q(0)
        c = 1 / (169 * x) if bad != 2 else Q(0)
        w = sign * a * (1, 1, -1, -1)[t % 4]
        v = c * (-1 if t % 2 else 1)

        def exp(z):
            return 1 + z + z * z / 2

        A = exp(h * (w + v)) / b
        L = exp(h * (w / 3 + v)) / b
        return b, A, L, b / A

    @lru_cache(None)
    def read(x):
        t = x[0] // 2 + offset
        b = fields(t, 1)[0]
        data = [Q(0)] * 74
        data[0] = 1
        data[4] = -1
        data[1] = data[5] = Q(1, 2)
        data[10] = data[15] = b
        for j, sign in enumerate((1, -1)):
            _, A, L, F = fields(t, sign)
            _, Ap, _, Fp = fields(t + 1, sign)
            Fm = fields(t - 1, sign)[3]
            Y = -(Fp - Fm) / (h * F)
            data[16 + 24 * j] = -2 * (Ap - A) / (Ap + A)
            data[64 + j] = L
            data[66 + 4 * j] = data[67 + 4 * j] = Y / 2
            if bad == 3:
                data[66 + 4 * j] = data[67 + 4 * j] = 0
        vals = tuple(int(round(x * m)) for x in data)
        assert max(map(abs, vals)) < 8 * m
        return vals

    return read


def run():
    check_identities()
    table = original.late_marker_table()
    for n in (64, 256, 1024):
        peak = 0
        for off in (0, 1, 2, 3, n // 4, n // 4 + 1, n // 4 + 2, n // 4 + 3):
            read = reading(n, off)
            rows, slots, gain, miss = issued(n, table, read)
            assert miss == [[], []]
            peak = max(peak, max(abs(v) for pair in rows for v in pair))
            assert peak * 5 * n < gain
            # Check products in the original coordinates, not only the analytic letters.
            actual = matrix_reader(n, read)
            for ruler in (0, 1):
                for i in range(4):
                    for k in range(i + 1, 4):
                        assert actual(zero, ruler, ((i, 1), (k, 1))) == actual(
                            zero, ruler, ((k, 1), (i, 1))
                        )
            child = reading(4 * n, 4 * off)
            assert all(
                abs((4**6) * a - b) <= 4**6 for a, b in zip(read(zero)[:16], child(zero)[:16])
            )
            if off % 2:
                small = matrix_reader(4 * n, child)
                for ruler in (0, 1):
                    parent = actual(zero, ruler, ((0, 1),))
                    avg = small(zero, ruler, ((0, 1),) * 4)
                    assert abs(parent[0, 0] - parent[1, 1] - avg[0, 0] + avg[1, 1]) * n > Q(1, 3)
            for i in (64, 65):
                diff = abs(read(zero)[i] * 4**6 - child(zero)[i])
                assert diff * n * 100 > (4 * n) ** 6
            for a in (0, 1):
                assert not any(read(zero)[17 + 24 * a : 40 + 24 * a])
        print(
            "n=%d, eight 148-tests, peak/gain=%.8g, threshold=%.8g" % (n, peak / gain, slots / gain)
        )
    n = 4**9
    for mode, want in (
        (0, []),
        (1, [1, 5, 22, 46]),
        (2, [22, 46]),
        (3, [22, 29, 31, 36, 38, 46, 53, 55, 60, 62]),
    ):
        rows, slots, gain, miss = issued(n, table, reading(n, 0, mode))
        print("n=%d, control=%d, missed=%s" % (n, mode, miss))
        assert miss == [want, want]


if __name__ == "__main__":
    run()
