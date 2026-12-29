"""Отдельные 48 слов при двух мерках в световой рамке. Целые числители после подготовки."""

from functools import lru_cache
from math import isqrt
from fractions import Fraction as Q
from itertools import permutations, product
import mpmath as mp
import sympy as s

from check_record import add, zero, generators, original, issued

eta = s.diag(1, -1, -1, -1)
eye = s.eye(4)
words = [(i, a, j, b) for i, j in permutations(range(4), 2) for a, b in product((-1, 1), repeat=2)]


def vacuum(d, x, c):
    # R'' + (c cos(dx))^2 R = 0. Only preparation uses decimal approximations.
    t = mp.mpf(1)
    coeff = [mp.mpf(1)]
    force = [c * c]
    for k in range(75):
        if k:
            t *= -((2 * d) ** 2)
            t /= 2 * k * (2 * k - 1)
            force.append(c * c * t / 2)
        coeff.append(
            -sum(coeff[l0] * force[k - l0] for l0 in range(k + 1)) / ((2 * k + 1) * (2 * k + 2))
        )
    y = sum(v * x ** (2 * k) for k, v in enumerate(coeff))
    dy = sum(2 * k * coeff[k] * x ** (2 * k - 1) for k in range(1, len(coeff)))
    assert abs(coeff[-1] * x ** (2 * len(coeff) - 2)) < mp.mpf("1e-60")
    z = c * mp.sin(d * x) / d
    dz = c * mp.cos(d * x)
    return (
        y * mp.cosh(z),
        y * mp.sinh(z),
        dy * mp.cosh(z) + y * mp.sinh(z) * dz,
        dy * mp.sinh(z) + y * mp.cosh(z) * dz,
    )


def reader(d, start, regime, precision, profile=None):
    n = 4**d
    m = n**6

    @lru_cache(None)
    def layer(z):
        with mp.workdps(precision):
            h = mp.mpf(1) / n
            x = h * (start + mp.mpf(z) / 2)
            c = mp.mpf(1) / 16
            if regime == "vacuum":
                p, b, dp, db = vacuum(d, x, c)
                scalar = amp = (0, 0)
            else:
                gamma = mp.sqrt(mp.mpf(3) / 2) * c
                p, b, dp, db = mp.cos(gamma * x), 0, -gamma * mp.sin(gamma * x), 0
                if profile is not None:
                    scalar, amp = profile(x)
                elif regime == "linear":
                    scalar = (c * x, 0)
                    amp = (c, 0)
                else:
                    assert regime == "rotate"
                    scalar = (c * mp.sin(d * x) / d, c * (1 - mp.cos(d * x)) / d)
                    amp = (c * mp.cos(d * x), c * mp.sin(d * x))

            def nearest(t):
                return int(mp.nint(t * m))

            out = [0] * 74
            out[0], out[1], out[4], out[5] = m, m // 2, -m, m // 2
            out[10] = out[15] = nearest(p)
            out[11] = out[14] = nearest(b)
            for mark in (0, 1):
                out[64 + mark] = nearest(mp.exp(scalar[mark]))
                out[66 + 4 * mark] = out[67 + 4 * mark] = nearest(2 * amp[mark])
                out[16 + 24 * mark] = -nearest(h * amp[mark])
                for j in (2, 3):
                    for i in (2, 3):
                        q = dp + p * amp[mark] if i == j else db + b * amp[mark]
                        off = 16 + 24 * mark + 6 * j + i - 1
                        out[off] = nearest(h * q / 2)
                        out[off + 2] = -out[off]
            return tuple(out)

    return lambda x: layer(x[0])


def receipt(n, read, mark, markers, selected=words, matrices=False):
    """Exact independent evaluation of all marked word contractions, before summation."""
    m = n**6
    T = n**12 * isqrt(n)

    def e(x):
        return s.Matrix(4, 4, read(x)[:16])

    start = e(zero)
    adj = start.adjugate()
    y = s.Matrix(read(zero)[66 + 4 * mark : 70 + 4 * mark])

    @lru_cache(None)
    def edge(x, i, a):
        dest = add(x, i, 2 * a)
        pos = 16 + 24 * mark + 6 * i
        entries = read(add(x, i, a))[pos : pos + 6]
        raw = sum((c * g for c, g in zip(entries, generators)), s.zeros(4))
        R = (2 * m * eye - a * raw).inv() * (2 * m * eye + a * raw)
        U = s.Rational(read(dest)[64 + mark], read(x)[64 + mark]) * R
        shift = a * (e(x)[:, i] + U * e(dest)[:, i]) / (2 * n * m)
        return dest, U, shift

    def word(i, a, j, b):
        x = zero
        R = eye
        tau = s.zeros(4, 1)
        for k, direction in ((i, a), (j, b), (i, -a), (j, -b)):
            x, U, v = edge(x, k, direction)
            tau += R * v
            R = R * U
        assert x == zero
        V = (m * R * eta + tau * y.T) * start.inv().T
        assert all(abs(v) < 7 for v in V)
        rounded = V.applyfunc(lambda v: s.floor(T * v + s.Rational(1, 2)))
        if matrices:
            return rounded / T
        total = 0
        for axis in (i, j):
            col, sig = markers[(i, a), (j, b), axis]
            total += sig * (adj[axis, :] * rounded[:, col])[0]
        return int(total)

    return [word(*w) for w in selected]


def verify(d, markers):
    n = 4**d
    largest = Q(0)
    checked = 0
    distinct = 0
    hstart = n // 16
    for k in (0, hstart):
        base = None
        for regime in ("linear", "rotate", "vacuum"):
            read = reader(d, k, regime, 90)
            repeat = reader(d, k, regime, 130)
            for j in range(-4, 5):
                x = (j, 0, 0, 0)
                assert read(x) == repeat(x)
            rows, slots, gain, failed = issued(n, markers, read)
            assert not any(failed), (n, k, regime, failed)
            largest = max(largest, max(Q(abs(x), slots) for row in rows for x in row))
            for mark in range(2):
                table = receipt(n, read, mark, markers)
                assert table == [0] * 48
                checked += len(table)
            if regime == "linear":
                base = read
            elif regime == "rotate":
                for j in range(-4, 5):
                    x = (j, 0, 0, 0)
                    assert read(x)[:16] == base(x)[:16]
                if k:
                    assert read(zero)[66:74] != base(zero)[66:74]
                    # Single old perturbed word. Do not silently identify perturbed bills.
                    for record in (base, read):

                        def alter(x):
                            r = list(record(x))
                            if x == (1, 0, 0, 0):
                                r[16] += 1
                            return r

                        table = receipt(n, alter, 0, markers)
                        if record is base:
                            frozen = table
                        else:
                            distinct += sum(x != y for x, y in zip(table, frozen))
    assert distinct
    print(
        f"n={n}: {checked} exact zero individual center words, {6 * 148} signed tests, peak/budget={float(largest):.8g}, {distinct} distinct perturbed words."
    )


if __name__ == "__main__":
    table = original.late_marker_table()
    for d in (3, 5, 8):
        verify(d, table)
