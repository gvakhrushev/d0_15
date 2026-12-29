"""Independent arithmetic checks for CLOSED_COST_RU.md."""

from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations
from math import isqrt
import sympy as s
from check_open_loss import reader, unit, eta
from issued_rows import original, issued, matrix_reader, zero, identity

P = s.diag(3, -1, -1, -1)


def tests():
    U = s.Matrix(4, 4, s.symbols("v:16"))
    z = s.Matrix(s.symbols("z:4"))
    Y = s.Matrix(s.symbols("y:4"))
    h = s.Symbol("h")

    def raw(y):
        return U * eta + z * y.T  # right multiplication by e^t already applied

    lift = raw(Y) - sum(
        (Y[i] * (raw(Y + h * unit[:, i]) - raw(Y)) / h for i in range(4)), s.zeros(4)
    )
    assert (lift * eta - U).applyfunc(s.cancel).is_zero_matrix
    A = U[0, 0]
    B = U[1:, 1:]

    def sq(V):
        return s.trace(V.T * V)

    om = s.trace(P * U)
    gap = om - (sq(B - s.eye(3)) + (A - 1) * (5 - A)) / 2
    assert s.expand(gap + (sq(B) - 2 - A * A) / 2) == 0
    # Opposite raw orientation, exact affine inverse, and trace cancellation.
    V = eta * U.T * eta
    assert s.expand(s.trace(P * V) - s.trace(P * U)) == 0
    raw_neg = V * eta - V * z * Y.T
    assert (
        ((raw(Y) + raw_neg) * eta - U - V - (unit - V) * z * Y.T * eta)
        .applyfunc(s.cancel)
        .is_zero_matrix
    )
    print("Raw y one-side subtraction, opposite returns and exact Lorentz trace identity.")
    x, y = s.symbols("x y")
    for i, j in combinations(range(4), 2):
        D = (unit[:, i] + x * (unit[:, i] + unit[:, j]) + x * y * unit[:, j]) / 2
        A = (2 * (unit[:, i] + unit[:, j]).T * D)[0] - 4
        assert s.expand(A - 2 * (x - 1) - (x * y - 1)) == 0
    print("Six two-step probes yield the single signed sum without reading M.")


def scalar_example(n, level):
    m = n**6

    @lru_cache(None)
    def field(x):
        out = identity(m)
        if not any(z % 2 for z in x):
            phase = (-1) ** (sum(x) // 2)
            t = (Q(n + x[1] // 2, 8 * n), Q(1, n), Q(1, isqrt(n)))[level]
            assert (t * m).denominator == 1
            out[64] = m + int(phase * t * m)
            out[65] = m - int(phase * t * m)
        return tuple(out)

    return field


def numeric(n, markers):
    for level in (0, 1, 2):
        get = scalar_example(n, level)
        fine = scalar_example(4 * n, level)
        rows, _, _, missed = issued(n, markers, get)
        assert missed == [[], []] and all(z == 0 for pair in rows for z in pair)
        W = matrix_reader(n, get)
        V = matrix_reader(4 * n, fine)
        for i, j in combinations(range(4), 2):
            u = (i, 1)
            v = (j, 1)
            assert W(zero, 0, (u, v, (i, -1), (j, -1))) == unit
            err = abs((W(zero, 0, (u,)) - V(zero, 0, (u, u, u, u)))[0, 0])
            assert err * n > (1 if level else n // 8)
    get = reader(n)
    Z = matrix_reader(n, get)
    E = s.Matrix(4, 4, list(get(zero)[:16])) / n**6
    om = 0
    for i, j in combinations(range(4), 2):
        H = Z(zero, 0, ((i, 1), (j, 1), (i, -1), (j, -1)))
        R = E * H * E.inv()
        val = s.trace(P * R)
        assert val >= 0
        if i == 0:
            assert val * n**2 > s.Rational(1, 64)
        om += val
    print(
        "n",
        n,
        "444 old scalar sides exactly zero. Null wave angular price over h^2",
        float(om * n * n),
    )


if __name__ == "__main__":
    tests()
    table = original.late_marker_table()
    for n in (64, 256, 1024):
        numeric(n, table)
