"""Six-layer vacuum data and their nonzero limiting Ricci tensor."""

from fractions import Fraction as Q
from functools import lru_cache
from itertools import product

from check_record import original, issued, matrix_reader, zero
from check_rosen import Profiles


def D(x):
    return tuple((x[(i + 1) % len(x)] - x[i - 1]) / 2 for i in range(len(x)))


def shifted(x):
    return x[1:] + x[:1]


s = tuple(Q(i, 2) for i in (-3, -1, 1, 3, 1, -1))
r = tuple(Q(i, 9) for i in (10, -5, -5, 10, -5, -5))
kappa = Q(3, 8)
strength = Q(2, 3) * kappa**2


def classification():
    assert set((x - y) ** 2 for x, y in zip(s, shifted(s))) == {1}
    assert D(s) == (0, 1, 1, 0, -1, -1)
    assert all(w == x * y + Q(2, 3) for x, y, w in zip(s, D(D(s)), D(D(r))))
    assert sum((x - y) ** 2 for x, y in zip(D(s), shifted(D(s)))) / 6 == Q(2, 3)
    for n in (2, 4, 6, 8, 10, 12):
        good = 0
        for step in product((Q(-1), Q(1)), repeat=n):
            if sum(step):
                continue
            curve = tuple(sum(step[:i], Q()) for i in range(n))
            slopes = D(curve)
            energy = [sum(x * x for x in slopes[i::2]) for i in (0, 1)]
            cost = [-sum(x * y for x, y in zip(curve[i::2], D(D(curve))[i::2])) for i in (0, 1)]
            assert energy == cost[::-1]
            if energy[0] == energy[1] and energy[0]:
                good += 1
        assert (good > 0) == (n >= 6)
        print(f"period {n}: {good} signed walks with equal positive parity energies")
    assert 2 * strength == Q(3, 16)
    print(f"mean energy={strength}, G00={2 * strength}, scalar source=0")


class Optical(Profiles):
    def __init__(self, j, omit=False):
        self.j = j
        self.n = 4**j
        self.omit = omit

    @lru_cache(None)
    def ab(self, t):
        x2 = strength * Q(t, self.n) ** 2
        # Taylor series in the rational square. The first omitted term is tiny.
        assert x2 < Q(1, 4)
        z = term = Q(1)
        for p in range(1, 6 * self.j + 1):
            term *= -x2 / (2 * p * (2 * p - 1))
            z += term
        assert abs(term) < Q(1, self.n**6)
        delta = kappa * s[t % 6] / self.n
        corr = 0 if self.omit else kappa**2 * r[t % 6] / self.n**2
        return z * (1 + corr + delta), z * (1 + corr - delta)

    @lru_cache(None)
    def layer(self, t):
        out = list(super().layer(t))
        out[0], out[4] = self.n**6, -(self.n**6)
        return tuple(out)


def test(j, table):
    w = Optical(j)
    n = w.n
    peak = 0
    angles = Q()
    for t in range(-3, 3):
        read = w.reader(t)
        rows, slots, gain, miss = issued(n, table, read)
        assert miss == [[], []], (t, miss)
        peak = max(peak, max(abs(q) for row in rows for q in row))
        W = matrix_reader(n, read)
        H = W(zero, 0, ((0, 1), (2, 1), (0, -1), (2, -1)))
        a = Q(read(zero)[10], n**6)
        v = Q(2 * (w.layer(t + 1)[29] - w.layer(t)[29]), n**5)
        assert n * a * H[2, 0] == v
        angles += v * v / 6
    assert abs(angles - strength) < Q(10, n)
    print(
        f"n={n}: 888 pass, max/slots={peak / slots:.9g}, six-layer mean squared return/h={float(angles):.9g}"
    )
    if j >= 6:
        rows, slots, gain, miss = issued(n, table, Optical(j, True).reader(0))
        print(f"n={n}: omit second-order term, rejected {miss}")
        assert miss == [[1, 5], [1, 5]]


if __name__ == "__main__":
    classification()
    table = original.late_marker_table()
    for j in (4, 5, 6, 7):
        test(j, table)
