"""Rough Rosen wave. Integral moments, grid-centre construction and signed counts."""

from fractions import Fraction as Q
from functools import lru_cache
from math import isqrt

from check_record import original, issued, matrix_reader, zero


def hat(x):
    k = x % 1
    return 2 * min(k, 1 - k)


def series(x):
    # Terminating only on the dyadic grid.
    s = Q(0)
    u = Q(1)
    while x % 1:
        s += u * hat(x)
        x *= 16
        u /= 8
    return s


def moments():
    # The zeroth to second moments of F and first two of F^2.
    f0 = Q(1, 2) / (1 - Q(1, 8))
    f1 = f0 / 2
    f2 = Q(0)
    r0 = Q(0)
    for j in range(16):
        a = hat(Q(j, 16))
        b = hat(Q(j + 1, 16)) - a
        f2 += (
            j * j * (a + b / 2)
            + 2 * j * (a / 2 + b / 3)
            + a / 3
            + b / 4
            + (j * j * f0 + 2 * j * f1) / 8
        )
        r0 += a * a + a * b + b * b / 3 + (a * f0 + b * f1) / 4
    f2 /= 16**3 - 2
    r0 /= 16 * (1 - Q(1, 64))
    r1 = r0 / 2
    return f0, f1, f2, r0, r1


mom = moments()
kappa = Q(1, 4)


def interval(a, b, d):
    # Integral with weights 1,z for a+bz+dF(z) and its square.
    f0, f1, f2, r0, r1 = mom
    return (
        a + b / 2 + d * f0,
        a / 2 + b / 3 + d * f1,
        a * a + a * b + b * b / 3 + 2 * d * (a * f0 + b * f1) + d * d * r0,
        a * a / 2 + 2 * a * b / 3 + b * b / 4 + 2 * d * (a * f1 + b * f2) + d * d * r1,
    )


def check_moments():
    for level in (1, 2):
        n = 16**level
        tot = [Q(0)] * 5
        for j in range(n):
            a = series(Q(j, n))
            b = series(Q(j + 1, n)) - a
            f, g, p, q = interval(a, b, Q(1, 8**level))
            tot[0] += f / n
            tot[1] += (j * f + g) / n**2
            tot[2] += (j * j * f + 2 * j * g + a / 3 + b / 4 + mom[2] / 8**level) / n**3
            tot[3] += p / n
            tot[4] += (j * p + q) / n**2
        assert tuple(tot) == mom
    print("F and F^2 exact moments at 16 and 256 pieces:", ", ".join(map(str, mom)))
    for j in range(4):
        n = 16**j
        values = [series(Q(k, 2 * n)) for k in range(2 * n + 1)]
        var = sum(abs(y - x) for x, y in zip(values, values[1:]))
        assert var == 2 ** (j + 1)
    print("partition variation at 1,16,256,4096 periods: 2,4,8,16")


def exponent(x, P, j):
    assert abs(x) < Q(1, 2)
    w = round(P * x)
    num = term = P
    for i in range(1, 20 * j + 1):
        term = round(Q(term * w, i * P))
        num += term
    return Q(num, P)


class Profiles:
    def __init__(self, j):
        self.j = j
        self.n = 4**j
        self.P = self.n**10
        self.level = (j + 1) // 2
        self.N = 16**self.level
        self.r = [Q(1)]
        self.w = [Q(0)]
        self.total = Q(0)
        self.moment = Q(0)

    def inv(self, r):
        P = self.P
        return Q(isqrt(P * P * r.denominator // r.numerator), P)

    def extend(self):
        N = self.N
        k = len(self.r) - 1
        a = series(Q(k, N))
        b = series(Q(k + 1, N)) - a
        f, g, p, q = interval(a, b, Q(1, 8**self.level))
        self.total += p * kappa * kappa / N
        self.moment += (k * p + q) * kappa * kappa / (N * N)
        r = 1 - Q(k + 1, N) * self.total + self.moment
        assert Q(9, 10) < r <= 1
        c0, c1 = self.inv(self.r[-1]), self.inv(r)
        self.r.append(r)
        self.w.append(self.w[-1] + kappa * ((f - g) * c0 + g * c1) / N)

    @lru_cache(maxsize=None)
    def ab(self, t):
        k = abs(t) * self.N // self.n
        while len(self.r) <= k:
            self.extend()
        a, b = [self.r[k] * exponent(s * self.w[k], self.P, self.j) for s in (1, -1)]
        return (a, b) if t >= 0 else (b, a)

    @lru_cache(maxsize=None)
    def layer(self, t):
        a, b = self.ab(t)
        hp, hq = [(x - y) / 2 for x, y in zip(self.ab(t + 1), self.ab(t - 1))]
        A = [0] * 74
        c = Q(int(t == 0), isqrt(self.n))
        A[0], A[4] = 1 + c / 2, -1 + c / 2
        A[1] = A[5] = Q(1, 2)
        A[10], A[15] = a, b
        A[64] = A[65] = 1
        for base in (16, 40):
            for i, r in ((2, hp), (3, hq)):
                off = base + 6 * i + i - 1
                A[off], A[off + 2] = r / 2, -r / 2
        out = tuple(round(v * self.n**6) for v in A)
        assert max(map(abs, out)) < 2 * self.n**6
        return out

    def reader(self, t, hostile=False):
        def read(x):
            A = self.layer(t + x[0] // 2)
            if not hostile:
                return A
            return A[:16] + (0,) * 48 + A[64:]

        return read


def check_levels(j, table):
    wave = Profiles(j)
    n = wave.n
    m = n**6
    peak = 0
    energy = Q(0)
    old = [-1, 0, 1, 2, n // 64]
    assert len(set(old)) == len(old)
    for t in old:
        read = wave.reader(t)
        rows, slots, gain, miss = issued(n, table, read)
        assert miss == [[], []]
        peak = max(peak, max(abs(z) for r in rows for z in r))
        actual = matrix_reader(n, read)
        T = actual(zero, 0, ((0, 1),))
        c = Q(int(t + 1 == 0) - int(t == 0), isqrt(n))
        assert T[1, 0] == c
        energy += n * c * c
        loop = actual(zero, 0, ((0, 1), (2, 1), (0, -1), (2, -1)))
        a = Q(read(zero)[10], m)
        hp = Q(2 * (wave.layer(t + 1)[29] - wave.layer(t)[29]), m)
        assert loop[2, 0] * a == hp
    assert energy == 2
    assert peak * 500 < slots
    print(
        f"n={n}: {148 * len(old)} signed comparisons pass, max/slots={peak / slots:.8g}, concentrated energy={energy}"
    )
    if j == 5:
        miss = issued(n, table, wave.reader(n // 64, True))[3]
        assert miss == [[29, 31, 36, 38, 53, 55, 60, 62]] * 2
        print("remove spin on both rulers, rejected", miss)


if __name__ == "__main__":
    check_moments()
    table = original.late_marker_table()
    for j in (4, 5, 6, 7, 8):
        check_levels(j, table)
