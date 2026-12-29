"""Checks in MEAN_RU. Raw integer sides, two readings of length and the metric."""

from fractions import Fraction as Q
from functools import lru_cache
from itertools import product, combinations
from math import isqrt
import sympy as s

from issued_rows import original, issued, matrix_reader, identity, unit, zero, add
from check_open_loss import reader as negative_reader

axes = range(4)
eta = s.diag(1, -1, -1, -1)


def mix_checks():
    # The two orders have opposite signs in the skew contraction.
    a, b, u, v = s.symbols("a b u v", nonzero=True)
    full = 0
    for i, j in product((-1, 1), repeat=2):
        left = u if i == 1 else -u / a
        right = v if j == 1 else -v / b
        term = left + a**i * right - right - b**j * left
        # Reverse order gives -term and the contraction also changes sign.
        full += i * j * (term - (-term))
    expected = 8 * ((a - 1 / a) * (1 + 1 / b) * v / 4 - (b - 1 / b) * (1 + 1 / a) * u / 4)
    assert s.cancel(full - expected) == 0
    p = s.symbols("p0:4", nonzero=True)
    avg = s.prod((1 + z) / 2 for z in p)
    for i, j in product(axes, repeat=2):
        if i == j:
            continue
        shift = p[i] * s.prod((1 + p[t]) / 2 for t in axes if t != i and t != j)
        assert s.cancel((p[i] - 1) * avg - shift * (p[i] - 1 / p[i]) * (1 + p[j]) / 4) == 0
    print("Four signs, two orders and all 12 derivative identities on a single grid.")

    # Exact cancellation of the unknown conformal gradient at the zero symbol.
    r = s.Matrix([[3, -1, 0, 0], [0, 1, 2, 1], [1, 0, 1, 0], [0, 0, 1, 1]])
    H = r.T * eta * r
    inv = H.inv()
    f = s.symbols("f", positive=True)
    q = s.Matrix(s.symbols("q0:4"))
    v = s.Matrix(s.symbols("v0:4"))
    # The four symmetric increments are independent.
    d = []
    for m in axes:
        z = s.Matrix(4, 4, s.symbols(f"x{m}_0:16"))
        d.append((z + z.T) / 2)

    def gamma(i, ginv, inc):
        return ginv * s.Matrix(4, 4, lambda k, j: (inc[i][k, j] + inc[j][k, i] - inc[k][i, j]) / 2)

    def extra(i, w):
        return unit[:, i] * w.T - inv * w * H[i, :] + w[i] * unit

    for i in axes:
        inc = [f * (d[j] + 2 * v[j] * H) for j in axes]
        dif = gamma(i, inv / f, inc) + extra(i, q - v) - gamma(i, inv, d) - extra(i, q)
        assert dif.applyfunc(s.expand) == s.zeros(4)
    print("Unimodular shape and conformal covector, all independent metric increments.")


def nearest_root(w, m):
    """Nearest integer to m sqrt(w) with a certificate entirely in integers."""
    a, b = w.numerator * m * m, w.denominator
    r = isqrt(a // b)
    assert r * r * b <= a < (r + 1) ** 2 * b
    q = r + int(4 * a > (2 * r + 1) ** 2 * b)
    assert (2 * q - 1) ** 2 * b <= 4 * a <= (2 * q + 1) ** 2 * b
    return q


def checker(n, t, sign, small):
    m = n**6

    @lru_cache(None)
    def get(x):
        typ = sign * (-1 if (sum(x) // 2) % 2 else 1)
        z = 1 + typ * (1 + t + Q(x[0], 2 * n)) / (4 * (isqrt(n) if small else 1))
        row = identity(m)
        for a in (0, 5, 10, 15):
            row[a] = nearest_root(z, m)
        row[64] = row[65] = nearest_root(1 / z, m)
        return tuple(row)

    return get


def probes(n, markers):
    m = n**6
    worst = Q(0)
    for t, sign, small in product([Q(-1, 16), Q(0), Q(1, 16)], (-1, 1), (False, True)):
        get = checker(n, t, sign, small)
        rows, slots, gain, missed = issued(n, markers, get)
        assert missed == [[], []] and slots * 8 * isqrt(n) == 9 * gain
        worst = max(worst, max(Q(abs(w), slots) for row in rows for w in row))
        W = matrix_reader(n, get)
        for a, i in product((0, 1), axes):
            X, Y = [W(zero, a, ((i, b),)) for b in (1, -1)]
            assert max(map(abs, X - unit)) * m < 5
            assert (
                max(map(abs, X + Y - 2 * unit)) + max(map(abs, X.inv() + Y.inv() - 2 * unit))
            ) * m < 24
            for j in axes:
                if i != j:
                    assert W(zero, a, ((i, 1), (j, 1), (i, -1), (j, -1))) == unit

        def f(x):
            return Q(get(x)[0], m) ** 2

        def raw(x):
            return Q(get(x)[64], m)

        for i, j in product(axes, repeat=2):
            if i != j:
                val = sum(
                    b * (f(add(zero, i, 2 * b)) + f(add(add(zero, i, 2 * b), j, 2)))
                    for b in (-1, 1)
                )
                assert abs(val) * m < 8
        cell = [tuple(2 * z for z in bits) for bits in product((0, 1), repeat=4)]
        assert abs(sum(f(x) for x in cell) / 16 - 1) * m < 2
        assert abs(sum(raw(x) ** (-2) for x in cell) / 16 - 1) * m < 3
        xs = add(zero, 1, 2)
        k = 1 if not small else n
        expect = 1 - (1 + t) ** 2 / (16 * k)
        assert abs((raw(zero) * raw(xs)) ** (-2) - expect) * m < 7
        assert abs(f(zero) - f(xs)) * (1 if not small else isqrt(n)) > Q(2, 5)
        # Same parity product has a nonconstant macroscopic limit for fixed amplitude.
        if t == 0 and not small:
            assert abs((raw(zero) * raw(xs)) ** (-2) - 1) > Q(1, 20)
    print(
        "n",
        n,
        "1776 sides, amplitude 1 and sqrt(h); max/budget",
        float(worst),
        "all metric and reciprocal-square averages within 3 raw ticks.",
    )
    get = negative_reader(n)
    e = s.Matrix(4, 4, get(zero)[:16]) / m
    W = matrix_reader(n, get)
    for a, (i, j) in product((0, 1), combinations(axes, 2)):
        A = e * W(zero, a, ((i, 1), (j, 1), (i, -1), (j, -1))) * e.inv()
        p = min(1, abs(5 * A[0, 0] - A.trace() - 1))
        assert p * n * n < 1
        if i == 0:
            assert p * n * n > s.Rational(1, 64)
    print("n", n, "open-loss return on both measures: 1/64 < p/h^2 < 1 on each 0j.")


if __name__ == "__main__":
    mix_checks()
    table = original.late_marker_table()
    for n in (64, 256, 1024):
        probes(n, table)
