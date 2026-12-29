"""Д8. Три проверки потери скалярного измерения. Запуск из каталога work/D8."""

from fractions import Fraction as F
from functools import lru_cache
from itertools import product

import sympy as sp

from check_record import axes, identity, issued, original, matrix_reader, stored, zero

identity4 = sp.eye(4)
eta = sp.diag(1, -1, -1, -1)


def grid(j, mode, center):
    n = 4**j
    m = n**6

    @lru_cache(None)
    def read(x):
        time = F(x[0] // 2, n)
        p = sum(t // 2 for t in x[1:]) + center
        data = identity(m)
        if mode == 0:
            ell = 1 + F((-1) ** ((x[1] // 2 + center) % 2), j + 4)
        elif mode == 1:
            ell = 1 + (-1) ** (p % 2) * (1 + time) / 8
        else:
            ell = 1 + time / 8
            for i in axes:
                data[5 * i] = m * (-1) ** (p % 2)
        assert isinstance(ell, F)
        data[64] = data[65] = int(ell * m // 1)
        assert data[64] <= ell * m < data[64] + 1
        return tuple(data)

    return read


def main():
    markers = original.late_marker_table()
    for j in [3, 4, 5]:
        n = 4**j
        probes = 0
        for mode, p in product(range(3), range(2)):
            read = grid(j, mode, p)
            rows, slots, gain, missed = issued(n, markers, read)
            assert missed == [[], []], (j, mode, p, missed)
            assert all(abs(v) <= slots for row in rows for v in row)
            probes += len(rows) * 2
            word = matrix_reader(n, read)
            for a, i, sign in product((0, 1), axes, (-1, 1)):
                M = word(zero, a, ((i, sign),))
                assert M == (M.trace() / 4) * identity4
                if mode == 0 and i == 1:
                    assert abs(M[0, 0] - 1) > sp.Rational(1, j + 4)
                if mode == 2:
                    assert M == ((-1 if i else 1 + sp.Rational(sign, 8 * n)) * identity4)
            if mode == 2:
                child = grid(j + 1, mode, 4 * p)
                assert tuple(4**6 * v for v in read(zero)[16:]) == child(zero)[16:]
                for size, data in [(n, read), (4 * n, child)]:
                    e = sp.Matrix(4, 4, data(zero)[:16]) / size**6
                    assert e.T * eta * e == eta and e.det() == 1
                assert stored(word, matrix_reader(4 * n, child)) == 2
        print(f"n={n} all {probes} probes passed, trace-free parts zero, lost sign costs 2")


if __name__ == "__main__":
    main()
