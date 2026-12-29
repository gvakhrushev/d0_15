"""Same signed price in circular polarisation. All test decisions use integers."""

from fractions import Fraction as Q
from functools import lru_cache
from math import isqrt

from check_record import original, issued, matrix_reader, zero


KAPPA = Q(3, 8)


class Circle:
    def __init__(self, n, L, rotate=True):
        self.n = n
        self.L = L
        self.grid = n**12
        self.eps = KAPPA * L / n
        a = self.eps**2
        s = Q(1, L)
        c = self.root(1 - s * s)
        g = 1 - 2 * a * c + a * a
        e = (KAPPA / n) ** 2
        b = self.root(g)
        self.angle = (c, s)
        self.roll = ((1 - a * c) / b, a * s / b) if rotate else (Q(1), Q(0))
        self.dilation = (self.root((g + e) / (g + 2 * e)), self.root(e / (g + 2 * e)))

    def root(self, x):
        return Q(isqrt(self.grid**2 * x.numerator // x.denominator), self.grid)

    def mult(self, x, y):
        a, b = x
        c, d = y
        return tuple(Q(round(z * self.grid), self.grid) for z in (a * c - b * d, a * d + b * c))

    def power(self, x, t):
        if t < 0:
            return self.power((x[0], -x[1]), -t)
        y = (Q(1), Q(0))
        while t:
            if t % 2:
                y = self.mult(y, x)
            t //= 2
            if t:
                x = self.mult(x, x)
        return y

    @lru_cache(None)
    def frame(self, t):
        rho = self.power(self.dilation, t)[0]
        r, u = self.power(self.roll, t)
        a, b = self.mult((r, u), self.power(self.angle, t))
        a *= self.eps
        b *= self.eps
        return tuple(rho * z for z in (r + a, b - u, b + u, r - a))

    @lru_cache(None)
    def layer(self, t):
        A = [Q(0)] * 74
        A[0], A[4] = 1, -1
        A[1] = A[5] = Q(1, 2)
        A[10], A[11], A[14], A[15] = self.frame(t)
        A[64] = A[65] = 1
        hP = [(x - y) / 2 for x, y in zip(self.frame(t + 1), self.frame(t - 1))]
        for base in (16, 40):
            for j in range(2):
                for i in range(2):
                    off = base + 6 * (2 + j) + i + 1
                    A[off] = hP[2 * i + j] / 2
                    A[off + 2] = -A[off]
        out = tuple(round(x * self.n**6) for x in A)
        assert max(map(abs, out)) < 2 * self.n**6
        return out

    def reader(self, t):
        return lambda x: self.layer(t + x[0] // 2)


def test(n, L, table):
    w = Circle(n, L)
    peak = 0
    charge = Q()
    for t in (0, 1, n // 64):
        read = w.reader(t)
        rows, slots, gain, miss = issued(n, table, read)
        assert miss == [[], []], (n, L, t, miss)
        peak = max(peak, max(abs(q) for row in rows for q in row))
        W = matrix_reader(n, read)
        for j in (2, 3):
            loop = W(zero, 0, ((0, 1), (j, 1), (0, -1), (j, -1)))
            v = []
            for i in (0, 1):
                off = 16 + 6 * j + i + 1
                dp = Q(2 * (w.layer(t + 1)[off] - w.layer(t)[off]), n**5)
                actual = sum(
                    Q(w.layer(t)[10 + 4 * i + k], n**6) * n * loop[k + 2, 0] for k in (0, 1)
                )
                assert actual == dp
                v.append(dp)
            value = sum(x * x for x in v) * L**2
            assert Q(1, 16) < value < 1
            if t == 0 and j == 2:
                charge = value
    print(
        f"n={n}, L={L}: 444 pass, max/slots={peak / slots:.9g}, L^2*|delta p_2(0)|^2={float(charge):.9g}"
    )
    assert peak * 1000000 < 26 * slots
    if n == 1024:
        bad = Circle(n, L, rotate=False)
        miss = issued(n, table, bad.reader(0))[3]
        print("omit compensating rotation:", miss)
        assert miss == [[27, 51], [27, 51]]


if __name__ == "__main__":
    T = original.late_marker_table()
    print("limiting G00=2*kappa^2=", 2 * KAPPA**2)
    for n in (256, 1024, 4096, 16384):
        for L in (1, isqrt(isqrt(n)), isqrt(n), n // isqrt(isqrt(n))):
            test(n, L, T)
