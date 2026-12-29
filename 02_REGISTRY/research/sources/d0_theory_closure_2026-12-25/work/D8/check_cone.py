"""Д8. Конус, точное деление на четыре и первоначальные знаковые разности."""

from fractions import Fraction as Q
from functools import lru_cache
from itertools import product
from math import floor, isqrt

from check_record import centered, identity, issued, matrix_reader, original, stored

P = Q(7, 2)
L = Q(5, 2)
B = P / 4
cycle = {2: (-L, -P, L, L, P), 3: (-P, -L, -L, P, L)}


@lru_cache(None)
def value(axis, i, n):
    if n == 1:
        if axis == 0:
            return P * ((i > 0) - (i < 0))
        return P if i > 0 else -L
    m = n // 4
    k, r = divmod(i, 4)
    if not r:
        return value(axis, k, m)
    if axis == 0 and k in (-1, 0):
        return (P if abs(i) == 1 else B) * (1 if i > 0 else -1)
    if axis == 1 and k == 2 * m // 5:
        return cycle[2 * m % 5][r]
    return ((4 - r) * value(axis, k, m) + r * value(axis, k + 1, m)) / 4


@lru_cache(None)
def block(i, j, n):
    f = value(0, i, n)
    b = value(1, j, n)
    c, d = value(1, j + i, n), -value(1, j - i, n)
    return ((f, c - d), (-b, c + d))


def readers(i, j, n, shear=False):
    """Input uses doubled lattice addresses, K=0 at all midpoints."""
    m = n**6

    @lru_cache(None)
    def read(z):
        v = identity(m)
        u, w = z[1] // 2, z[2] // 2
        (a, c), (b, d) = block(i + u + int(shear) * w, j + w, n)
        if shear:
            b, d = b + a, d + c
        det = a * d - b * c
        assert det >= Q(7, 4)
        for k, r in zip((5, 6, 9, 10), (a, b, c, d)):
            assert (r * m).denominator == 1 and abs(r) <= 7 and abs(r / det) <= 4
            v[k] = int(r * m)
        return tuple(v)

    return read


def extrema():
    margins = []
    for x, y in product((-2, -1, 1, 2), repeat=2):
        if abs(x) == abs(y):
            continue
        for data in product((B, P), (L, P), (L, P), (L, P)):
            a, b, c, d = (mag if t > 0 else -mag for t, mag in zip((x, y, x + y, x - y), data))
            margins.append(c * (a + b) + d * (a - b))
    assert min(margins) == Q(7, 4)
    assert 2 * L**2 >= min(margins)
    for phase, r in cycle.items():
        k, child = divmod(4 * phase, 5)
        assert r[k : k + 2] == (cycle[child][0], cycle[child][-1])
        assert 2 * sum(r[1:4]) == 3 * (r[0] + r[4])
    print(f"cone: {len(margins)} endpoint cases, det>={min(margins)}, |e|<=7, |inverse|<=4")


def storage():
    for j in (0, 1, 2, 3, 4, 8, 24, 48):
        n = 4**j
        q = 2 * n // 5
        for axis in (0, 1):
            pos = axis * q
            for k in range(pos - 9, pos + 10):
                fine = [value(axis, 4 * k + t, 4 * n) for t in range(5)]
                assert fine[0] == value(axis, k, n) and fine[4] == value(axis, k + 1, n)
                assert all((r * (4 * n) ** 6).denominator == 1 for r in fine)
                assert 2 * sum(fine[1:4]) == 3 * (fine[0] + fine[4])
        for i, k in product(range(-4, 5), range(q - 4, q + 5)):
            for axis in (0, 1):
                di, dj = 1 - axis, axis
                for col in (0, 1):
                    fine = [
                        block(4 * i + t * di, 4 * k + t * dj, 4 * n)[axis][col] for t in range(5)
                    ]
                    assert 2 * sum(fine[1:4]) == 3 * (fine[0] + fine[4])
            for row in (0, 1):

                def x(u, v):
                    return block(i + u, k + v, n)[0][row]

                def y(u, v):
                    return block(i + u, k + v, n)[1][row]

                assert y(1, 0) - y(-1, 0) == x(0, 1) - x(0, -1)
                assert x(0, 0) + x(1, 0) + y(1, 0) + y(1, 1) == y(0, 0) + y(0, 1) + x(0, 1) + x(
                    1, 1
                )
        assert value(0, 2, 4 * n) - 2 * value(0, 1, 4 * n) + value(0, 0, 4 * n) == -Q(49, 8)
    print("cone: exact storage of affine steps, both curls, nonzero second difference through j=48")


def doubled():
    for n in (16, 64, 256):
        ends = (-3 * n // 8, 9 * n // 8)

        def primitive(k):
            t = 1 if k > 0 else -1
            return sum(t * (value(1, i, n) + value(1, i + t, n)) / (2 * n) for i in range(0, k, t))

        assert [primitive(k) for k in ends] == [Q(15, 16)] * 2
        assert [sum(a * a for a in block(0, k, n)[0]) for k in ends] == [25, 49]
    # Winding of the reference homotopy in the positive orientation.
    octants = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
    pts = [(abs(x) - abs(y), abs(x + y) - abs(x - y)) for x, y in octants]
    assert pts[:4] == pts[4:]
    for (x, y), (u, v) in zip(pts, pts[1:] + pts[:1]):
        assert x * u + y * v == 0 and x * v - y * u > 0
    print("cone: same developed position 15/16, different q_xx=25,49; eight positive right angles")


def exact_diagonal(n, inc):
    """Compute the sheared plane's y_1 secant, rounding before contraction."""
    m, t = n**6, n**12 * isqrt(n)
    j = 2 * n // 5

    def moved(i, k):
        x, y = block(i + k, j + k, n)
        return x, (x[0] + y[0], x[1] + y[1])

    b = value(1, j, n)
    det = 2 * b * b
    inv = ((1 / b, 1 / (2 * b)), (-1 / b, Q(0)))
    total = 0
    for u, v in product((-1, 1), repeat=2):
        shift = []
        for r in range(2):

            def x(i, k):
                return moved(i, k)[0][r]

            def y(i, k):
                return moved(i, k)[1][r]

            corr = u * (x(0, 0) + x(u, 0) - x(0, v) - x(u, v)) + v * (
                y(u, 0) + y(u, v) - y(0, 0) - y(0, v)
            )
            shift.append(corr / (2 * n))
        for order in (-1, 1):
            for a in (0, 1):
                for r in (0, 1):
                    col = 1 - a
                    old = -inv[col][r]
                    new = old + order * shift[r] * inv[col][0] * inc / m
                    delta = floor(t * new + Q(1, 2)) - floor(t * old + Q(1, 2))
                    total += order * u * v * (1 - 2 * a) * inv[a][r] * delta
    return det * total * Q(m * n * n, 32 * t)


def finite(markers, n):
    j = 2 * n // 5
    worst = Q(0)
    for i, k in product((-2, -1, 0, 1, 2), range(j - 2, j + 3)):
        rows, cap, _, missed = issued(n, markers, readers(i, k, n))
        assert missed == [[], []]
        worst = max(worst, max(Q(abs(v), cap) for pair in rows for v in pair))
    old = matrix_reader(n, readers(1, j, n))
    child = matrix_reader(4 * n, readers(4, 4 * j, 4 * n))
    assert stored(old, child) == 0
    assert centered(old) >= Q(7, 8)
    rows, cap, gain, missed = issued(n, markers, readers(0, j, n, True))
    assert missed[0] == missed[1] and {67, 71}.issubset(missed[0])
    vals = [value(1, j + i, n) for i in range(-3, 4)]
    residue = sum(a * b for a, b in zip((-1, 2, -1, 0, 1, -2, 1), vals))
    assert missed[0] == [16, 38, 40, 62, 67, 71]
    expected = [exact_diagonal(n, inc) for inc in (-1, 1)]
    for idx in (67, 71):
        assert [Q(v, gain) for v in rows[idx]] == expected
    for inc, counted in zip((-1, 1), expected):
        assert 0 < abs(counted + inc * n * residue / 32) <= Q(32, n**4)
    print(
        f"cone n={n}: 25 x 148 signs pass, max/cap < {(int(worst * 10**12) + 1)}/10^12,"
        f" unrounded shear |row 67|={abs(n * residue / 32)}, rejected={missed[0]}"
    )


if __name__ == "__main__":
    extrema()
    storage()
    doubled()
    markers = original.late_marker_table()
    for n in (64, 256, 1024):
        finite(markers, n)
