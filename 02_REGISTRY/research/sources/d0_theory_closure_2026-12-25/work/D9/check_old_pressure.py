"""Independent sign and calibration from the original integer execution with two marks."""

from itertools import combinations
from fractions import Fraction as Q
from functools import lru_cache
from math import isqrt
import sympy as s
from issued_rows import original, generators

unit = s.eye(4)
pairs = list(combinations(range(4), 2))
eta = s.diag(1, -1, -1, -1)
E = s.diag(s.Matrix([[1, 1], [1, 0]]), -1, 1)
G = E.T * eta * E
assert E.det() == 1 and G[0, 0] == 0 and G[0, 1] == 1 and G[1, 1] == 1


def skew(i, j):
    return unit[:, i] * unit[:, j].T - unit[:, j] * unit[:, i].T


def generators_at(a, b, v, c):
    out = []
    for X in (
        s.zeros(4),
        -c * skew(0, 1) + a * skew(0, 2) + b * skew(0, 3) + v * skew(2, 3),
        c * skew(0, 2) - v * skew(0, 3),
        v * skew(0, 2) + c * skew(0, 3),
    ):
        z = E * X * G * E.inv()
        coeff = [int(z[i, j] * gen[i, j]) for (i, j), gen in zip(pairs, generators)]
        assert sum((k * gen for k, gen in zip(coeff, generators)), s.zeros(4)) == z
        out += coeff
    return out


def issued(n, atoms):
    m = n**6
    T = n**12 * isqrt(n)
    gain = 32 * (2 * T) ** 4 // n**8
    A = [generators_at(*x) for x in atoms]

    @lru_cache(None)
    def field(x):
        out = [0] * 74
        if any(k % 2 for k in x):
            phase = (-1) ** ((x[0] % 4) // 2)
            for j, a in enumerate(A):
                out[16 + 24 * j : 40 + 24 * j] = [phase * z * n**5 for z in a]
        else:
            out[:16] = [int(z * m) for z in E]
            out[64:66] = [m, m]
        return tuple(out)

    rows = original.issued_differences(n, field, markers, widths=(m, T), separate=True)
    out = [[Q(sgn * int(row[j]), gain) for sgn, row in zip((-1, 1), rows[0])] for j in (0, 1)]
    # Row zero changes E_{00}. This is exactly delta E = E r1 r0^T.
    want = [c * c - v * v for a, b, v, c in atoms]
    print(
        "n", n, "target", want, "errors", *[max(abs(r - y) for r in u) for u, y in zip(out, want)]
    )
    assert all(abs(r - y) < Q(128, n * n) for u, y in zip(out, want) for r in u)
    return out


if __name__ == "__main__":
    markers = original.late_marker_table()
    for n in (64, 256, 1024):
        issued(n, ((1, -2, 1, 0), (-1, 1, 2, 0)))
        issued(n, ((0, 0, 1, 0), (0, 0, 0, 1)))
