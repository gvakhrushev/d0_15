"""Single-level tests for ONE_NET_RU.md."""

from functools import lru_cache
from itertools import combinations, product
from fractions import Fraction
import mpmath as mp
import sympy as s
from check_nostore import unit, eta, sums, evalnode
from issued_rows import identity, original, issued, stored, matrix_reader, zero

pairs = list(combinations(range(4), 2))
tr = [(0, 1), (1, 2), (0, 2), (0, 3)]
roots = [unit[:, i] + unit[:, j] for i, j in pairs]
idx = [(i, j) for i in range(4) for j in range(i, 4)]


def row(r):
    return [r[i] * r[j] * (2 - int(i == j)) for i, j in idx]


def matrix_tests():
    X = s.Matrix.hstack(*(unit[:, i] + unit[:, j] for i, j in tr))
    gram = s.Matrix([row(r) for r in roots] + [row(unit[:, i] - unit[:, j]) for i, j in tr])
    assert gram.det() != 0 and X.det() != 0
    E = unit + (unit[:, 0] + unit[:, 1]) * s.Matrix([[1, 1, -1, -1]]) / 8
    A = E.T * eta * E
    assert E.det() == s.Rational(5, 4) and A[0, 0] != eta[0, 0]
    assert all((r.T * (A - eta) * r)[0] == 0 for r in roots)
    print(
        "exact determinants of 10 forms and 4 shifts",
        gram.det(),
        X.det(),
        "g00 ambiguity on six values",
        eta[0, 0],
        A[0, 0],
    )
    return E


def constant(n, e):
    m = n**6
    vals = identity(m)
    assert all(t.is_integer for t in m * e)
    vals[:16] = [int(t) for t in m * e]
    return lambda x: tuple(vals)


def wave(n, at, scaled):
    m = n**6

    @lru_cache(None)
    def node(k, prec):
        with mp.workdps(prec):
            x = mp.mpf(at.numerator) / at.denominator + mp.mpf(k) / (2 * n)
            c = 1 + int(scaled) / mp.sqrt(n)
            freq = mp.sqrt(mp.mpf(3) / 2) / 8
            b = mp.cos(freq * x)
            bp = -freq * mp.sin(freq * x)

            def issue(t):
                return int(mp.nint(m * t))

            vals = [0] * 74
            for a, amp in enumerate((mp.mpf(3) / 40, mp.mpf(1) / 10)):
                data = evalnode(b, bp, amp)
                vals[:16] = [issue(c * z) for z in data[:16]]
                vals[16 + 24 * a : 40 + 24 * a] = [issue(z / n) for z in data[16:40]]
                vals[64 + a] = issue(mp.exp(amp * x))
                vals[66 + 4 * a : 70 + 4 * a] = [issue(z / c) for z in data[40:]]
            return tuple(vals)

    def read(x):
        vals = node(x[0], 65)
        assert vals == node(x[0], 100)
        return vals

    return read


def g(n, get):
    e = s.Matrix(4, 4, get(zero)[:16]) / n**6
    return e.T * eta * e


def tests(n, markers, e):
    cnt = 0
    for E in unit, e:
        get = constant(n, E)
        rows, slots, _, missed = issued(n, markers, get)
        assert missed == [[], []]
        assert all(not x for pair in rows for x in pair)
        cnt += 2 * len(rows)
    top = Fraction(0)
    for scaled, at in product((False, True), (Fraction(0), Fraction(1, 16))):
        get = wave(n, at, scaled)
        child = wave(4 * n, at, scaled)
        rows, slots, _, missed = issued(n, markers, get)
        assert missed == [[], []], (n, at, scaled, missed)
        cnt += 2 * len(rows)
        top = max(top, max(Fraction(abs(z), slots) for pair in rows for z in pair))
        Z = sums(n, get)
        assert stored(Z, matrix_reader(4 * n, child)) * n * n < 4
        err = max(map(abs, g(n, get) - g(4 * n, child)))
        if scaled:
            assert 1 <= err * s.sqrt(n) < 2
        else:
            assert err * n**6 < 8
        for a, (i, j) in product((0, 1), pairs):
            H = Z(zero, a, ((i, 1), (j, 1), (i, -1), (j, -1)))
            assert max(map(abs, H - unit)) * n * n < 4
    print(
        "n",
        n,
        cnt,
        "genuine sides. max/budget",
        float(top),
        "Both lifts: Q-I and offset of M < 4 h^2. Slow metric offset / sqrt(h) in [1,2).",
    )


def capacity_test():
    # Algebraic test of one radius per height, including jumps across many heights.
    q = Fraction

    def level(t, a):
        return min(a, max(q(0), t - a))

    pts = [q(i, 16) for i in range(40)] + [q(1, 8**i) for i in range(8)]
    scales = [q(1, 8**i) for i in range(8)]
    for t, z in product(pts, repeat=2):
        assert sum((level(t, a) - level(z, a)) ** 2 for a in scales) <= (t - z) ** 2
    # Exact telescoping identity for the 1D triangular average of pure differences.
    T = s.Symbol("T")
    for m in range(1, 13):
        lhs = T**m + T ** (-m) - 2
        rhs = (T + 1 / T - 2) * sum((m - abs(j)) * T**j for j in range(1 - m, m))
        assert s.expand(lhs - rhs) == 0
    print("Clipped jumps, pure second-difference averaging exact.")


if __name__ == "__main__":
    E = matrix_tests()
    capacity_test()
    markers = original.late_marker_table()
    for n in (64, 256, 1024):
        tests(n, markers, E)
