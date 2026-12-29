"""Д8. Прямой запуск исходных двух сторон всех проб для отрицательной волны."""

from fractions import Fraction as Q
from functools import lru_cache

from math import factorial

from check_record import issued, matrix_reader, original, stored


def setup(n, start, cfrac=Q(1, 16), drop=False):
    m = n**6

    @lru_cache(None)
    def read(x):
        j = start + x[0] // 2 + x[1] // 2
        c = cfrac
        h = Q(1, n)
        u = h * j
        gamma2 = Q(27, 128) * c * c
        terms = 4 * n.bit_length() + 4
        b = -gamma2 * u * u
        cos = sum(b**r / factorial(2 * r) for r in range(terms))
        R = 1 / cos
        alpha = gamma2 * u * R * sum(b**r / factorial(2 * r + 1) for r in range(terms))
        C = [1, Q(-1, 2), Q(-1, 2)][j % 3]
        S = [0, 1, -1][j % 3]
        T2 = -129 * c * c * C / 32 - 4 * alpha * c * S
        V2 = 47 * c * c * C / 16 + 3 * alpha * c * S
        P2 = 93 * c * c * S / 128 + 5 * alpha * c * C / 8
        if drop:
            T2 = V2 = P2 = 0
        H = R**2 * (1 + h * c * C / 4)
        V = 1 + h * c * C / 4 + h * h * V2
        T = R * (1 - 3 * h * c * C / 2 + h * h * T2)
        P = h * (alpha + 3 * c * S / 16 + h * P2) / R
        y = 3 * c * S * V / R**2
        ell = sum((h * 17 * c * C / 12) ** r / factorial(r) for r in range(terms))
        v = [0] * 74
        v[0] = v[5] = (H + V) / 2
        v[1] = v[4] = (H - V) / 2
        v[10] = v[15] = T
        for a in (0, 1):
            k = 16 + 24 * a
            v[k + 13] = v[k + 15] = v[k + 20] = v[k + 22] = P
            v[64 + a] = ell
            v[66 + 4 * a] = y
            v[67 + 4 * a] = -y
        return tuple(round(w * m) for w in v)

    return read


def check():
    markers = original.late_marker_table()
    for n in [64, 256]:
        for start in [0, 1, 2, n // 8]:
            rd = setup(n, start)
            rows, slots, gain, miss = issued(n, markers, rd)
            assert not any(miss), miss
            ratio = max(abs(v) for pair in rows for v in pair) / slots
            m = n * stored(matrix_reader(n, rd), matrix_reader(4 * n, setup(4 * n, 4 * start)))
            print(
                "n", n, "N", start, "148 pass, max/slots %.6f, M error/h %.6f" % (ratio, float(m))
            )
    n = 4096
    for drop in [False, True]:
        rows, slots, gain, miss = issued(n, markers, setup(n, 0, Q(1, 8), drop))
        print("n", n, "omit correction", drop, "missed", miss)
        assert miss == ([[0, 1, 4, 5, 16, 22, 40, 46]] * 2 if drop else [[], []])


if __name__ == "__main__":
    check()
