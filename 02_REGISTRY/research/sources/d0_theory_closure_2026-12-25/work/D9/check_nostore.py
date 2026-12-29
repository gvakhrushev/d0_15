"""Nonunique ordered waves on old integer rows. Rounding repeated at two precisions."""

from itertools import combinations, product
from fractions import Fraction as Q
from functools import lru_cache
import sympy as s
import mpmath as mp
from issued_rows import original, generators, issued, matrix_reader, stored, zero

unit = s.eye(4)
pairs = list(combinations(range(4), 2))
eta = s.diag(1, -1, -1, -1)
b, bp, v = s.symbols("b bp v")
E = s.diag(s.Matrix([[1, s.Rational(1, 2)], [1, -s.Rational(1, 2)]]), -b, b)
G = E.T * eta * E
assert E.det() == b * b and G[0, 0] == G[1, 1] == 0 and G[0, 1] == 1
gamma = [s.zeros(4) for _ in range(4)]
for i in (2, 3):
    gamma[i][1, i] = b * bp
    gamma[0][i, i] = gamma[i][i, 0] = bp / b
grad = v * unit[:, 0]
vec = 4 * E * G.inv() * grad
ks = []
for i in range(4):
    C = unit[:, i] * grad.T - G.inv() * grad * unit[i, :] * G
    w = s.simplify((E * (gamma[i] + C) - int(i == 0) * bp * E.diff(b)) * E.inv())
    assert w.T * eta + eta * w == s.zeros(4)
    coeff = [s.simplify(w[i, j] * gen[i, j]) for (i, j), gen in zip(pairs, generators)]
    assert s.simplify(
        sum((a * gen for a, gen in zip(coeff, generators)), s.zeros(4)) - w
    ) == s.zeros(4)
    ks += coeff
evalnode = s.lambdify((b, bp, v), list(E) + ks + list(vec), "mpmath")


def reader(j, u0):
    n = 4**j
    m = n**6

    @lru_cache(None)
    def node(k, places):
        with mp.workdps(places):
            u = mp.mpf(u0.numerator) / u0.denominator + mp.mpf(k) / (2 * n)
            freq = mp.sqrt(mp.mpf(3) / 2) / 8
            wave = mp.cos(freq * u)
            deriv = -freq * mp.sin(freq * u)
            angle = mp.log(j + 1)
            vals = [0] * 74

            def issue(a):
                return int(mp.nint(m * a))

            for a, amp in enumerate((mp.cos(angle) / 8, mp.sin(angle) / 8)):
                data = evalnode(wave, deriv, amp)
                vals[:16] = list(map(issue, data[:16]))
                vals[16 + 24 * a : 40 + 24 * a] = [issue(z / n) for z in data[16:40]]
                vals[64 + a] = issue(mp.exp(amp * u))
                vals[66 + 4 * a : 70 + 4 * a] = list(map(issue, data[40:]))
            return tuple(vals)

    def read(x):
        low = node(x[0], 65)
        high = node(x[0], 100)
        assert low == high
        return low

    return read


def sums(n, read):
    word = matrix_reader(n, read)
    A = s.Integer(0)
    for a, i in product((0, 1), range(4)):
        vals = [word(zero, a, ((i, d),)) for d in (-1, 1)]
        scales = [
            s.Rational(
                read(zero)[64 + a], read(tuple(2 * d * int(k == i) for k in range(4)))[64 + a]
            )
            for d in (-1, 1)
        ]
        M, R = vals
        N, P = (v * t for v, t in zip(vals, scales))
        for C in (M + R - 2 * unit, M.inv() + R.inv() - 2 * unit, N + P - 2 * unit):
            A = max(A, max(map(abs, C)))
    assert A * n * n < 8
    return word


if __name__ == "__main__":
    markers = original.late_marker_table()
    for j in (3, 4, 5):
        n = 4**j
        for at in (Q(0), Q(1, 16)):
            read = reader(j, at)
            nxt = reader(j + 1, at)
            rows, slots, _, missed = issued(n, markers, read)
            assert missed == [[], []], (j, at, missed)
            a = sums(n, read)
            store = stored(a, matrix_reader(4 * n, nxt))
            assert store * n * j < 4
            print(
                "n",
                n,
                "u",
                at,
                "all 148 sides pass, every second response <8h², every storage error <4h/j",
            )
