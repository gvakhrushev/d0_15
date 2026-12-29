"""Physical nonzero trace-free excesses, all original issued sides."""

from fractions import Fraction as Q
from itertools import product
from math import prod, isqrt

from issued_rows import original, identity, issued

a = Q(1, 8)
b = Q(1, 16)


def record(s):
    rho = prod(s)
    R = 1 + a * (s[1] + s[2])
    u = R + rho * b * (s[1] - s[2])
    V = rho / R
    return u, V


def field(n, chi, omit=False):
    def node(p):
        y = tuple(c * (-1) ** ((t // 2) % 2) for c, t in zip(chi, p))
        u, V = record(y)
        v = identity(n**6)
        other = u * n**6
        z = u * V * n**6
        assert other.denominator == z.denominator == 1
        assert Q(3, 4) <= u <= Q(5, 4)
        for w in (0, 1):
            v[64 + w] = int(other)
            v[66 + 4 * w] = 0 if omit else int(z)
        return tuple(v)

    return node


def analytic():
    A = [Q()] * 4
    B = [Q()] * 4
    Z = Q()

    def shift(s, i):
        return tuple(c * (-1 if k == i else 1) for k, c in enumerate(s))

    for s in product((-1, 1), repeat=4):
        q, v = record(s)
        Z += q * v / 16
        for i in range(1, 4):
            for j, k, entry in ((i, 0, A), (0, i, B)):
                y = shift(s, j)
                entry[i] += (record(y)[0] + record(shift(y, k))[0]) * v / 32
    t = a * b / (1 - 4 * a * a)
    assert A == [0] * 4 and B == [0, t, -t, 0] and Z == 0, (A, B, Z)
    print("K currents all zero, diagonal excess", B, "raw Z zero.", flush=True)


if __name__ == "__main__":
    analytic()
    markers = original.late_marker_table()
    for n in (64, 256, 1024):
        worst = Q()
        count = 0
        for chi in product((-1, 1), repeat=4):
            rows, slots, gain, missed = issued(n, markers, field(n, chi))
            assert missed == [[], []], (n, chi, missed)
            assert 8 * isqrt(n) * slots == 9 * gain
            count += sum(map(len, rows))
            worst = max(worst, max(Q(abs(w), slots) for row in rows for w in row))
        print("n", n, "sides", count, "max/budget", float(worst), flush=True)
