"""Vacuum-looking closed returns, non-Einstein analytic metric."""

from fractions import Fraction
from itertools import combinations, product
from functools import lru_cache
import mpmath as mp
import sympy as s
from issued_rows import original, issued, identity, generators, matrix_reader, add, zero

unit = s.eye(4)
eta = s.diag(1, -1, -1, -1)
pairs = list(combinations(range(4), 2))
for (i, j), G in zip(pairs, generators):
    assert abs(G[i, j]) == 1 and (G.T * eta + eta * G).is_zero_matrix
eps = 128


def algebra():
    a, p = s.symbols("a p")
    b = s.Symbol("b", nonzero=True)
    q = 1 - a - p
    rotation = s.Matrix([[a, p, q], [q, a, p], [p, q, a]])
    poly = p**2 - (1 - a) * p - a * (1 - a)

    def rem(x):
        return s.rem(s.expand(x), poly, p)

    assert not any(rem(x) for x in rotation.T * rotation - s.eye(3))
    assert rem(rotation.det() - 1) == 0
    E = s.diag(1, b, b, b)
    for bits in product((-1, 1), repeat=3):
        D = s.diag(*bits)
        U = s.diag(1, D * rotation * D)
        for i in range(1, 4):
            F = s.eye(4)
            F[i, i] = -1
            W = F * U * F
            assert ((U + W)[:, i] - 2 * a * unit[:, i]).is_zero_matrix
            # Complementary cofactor of the (0,i) angular pair.
            for j in (i,):
                e = unit[:, 0] * unit[:, j].T - unit[:, j] * unit[:, 0].T
                B = eta * E.inv().T * e * E.inv() * E.det()
                C = U * B * U.T + W * B * W.T
                assert (C.subs(a, 1 / b**2) - 2 * eta * e).applyfunc(s.cancel).is_zero_matrix
    t = s.Symbol("t", real=True)
    f = 1 + (1 + t) ** 2 / eps
    assert s.cancel(-3 * f.diff(t, 2) / f + 6 / (eps * f)) == 0
    print("Proper rotations, averaged columns, complementary bivectors and Ricci exact.")


def field(n, at, ph):
    m = n**6

    @lru_cache(None)
    def frame(x, dps):
        with mp.workdps(dps):
            t = mp.mpf(at.numerator) / at.denominator + mp.mpf(x[0]) / (2 * n)
            b = 1 + (1 + t) ** 2 / eps
            a = 1 / (b * b)
            p = (1 - a + mp.sqrt((1 - a) * (1 + 3 * a))) / 2
            q = 1 - a - p
            D = mp.diag([(-1) ** ((ph[i - 1] + x[i] // 2) % 2) for i in range(1, 4)])
            rotation = D * mp.matrix([[a, p, q], [q, a, p], [p, q, a]]) * D
            V = mp.eye(4)
            V[1:, 1:] = rotation
            return b, V

    @lru_cache(None)
    def rounded(x, dps):
        with mp.workdps(dps):
            vals = identity(m)
            b = frame(x, dps)[0]
            for axis in (5, 10, 15, 64, 65):
                vals[axis] = int(mp.nint(m * b))
            for i in range(4):
                if x[i] % 2 == 0:
                    continue
                L = frame(add(x, i, -1), dps)[1]
                R = frame(add(x, i, 1), dps)[1]
                U = L.T * R
                K = 2 * (U - mp.eye(4)) * (U + mp.eye(4)) ** -1
                for r, ((j, axis), G) in enumerate(zip(pairs, generators)):
                    v = int(mp.nint(m * K[j, axis] * int(G[j, axis])))
                    for a in (0, 1):
                        vals[16 + 24 * a + 6 * i + r] = v
            return tuple(vals)

    def read(x):
        a = rounded(x, 65)
        assert a == rounded(x, 105)
        return a

    return read


def peak(A):
    return max(map(abs, A))


def develop(n, read):
    word = matrix_reader(n, read)

    @lru_cache(None)
    def step(x, i, sgn):
        return word(x, 0, ((i, sgn),))

    def walk(path):
        M = unit
        w = s.zeros(4, 1)
        x = zero
        for i, q in path:
            old = M
            M = M * step(x, i, q)
            w += q * (old + M)[:, i] / (2 * n)
            x = add(x, i, 2 * q)
        return M, w

    cost = 0
    for i, j in pairs:
        Q, w = walk(((i, 1), (j, 1), (i, -1), (j, -1)))
        assert peak(Q - unit) * n**6 < 80
        assert peak(w) * n**7 < 80
        if (i, j) in [(0, 1), (2, 3)]:
            m, v = walk(((i, 1), (j, 1)))
            cost += 2 * n * (v[i] + v[j]) - 4
    assert cost < -s.Rational(1, 32), float(cost)
    resp = []
    for i in range(1, 4):
        z = peak(step(zero, i, 1) + step(zero, i, -1) - 2 * unit)
        assert z > s.Rational(1, 8)
        resp.append(z)
    return max(resp), cost


def tests(n, markers):
    top = Fraction()
    resp = []
    costs = []
    cnt = 0
    for at, bits in product((Fraction(0), Fraction(1, 16)), product((0, 1), repeat=2)):
        get = field(n, at, (0, *bits))
        rows, slots, _, missed = issued(n, markers, get)
        assert missed == [[], []], (at, bits, missed)
        top = max(top, max(Fraction(abs(z), slots) for pair in rows for z in pair))
        cnt += 2 * len(rows)
        A, cost = develop(n, get)
        resp.append(A)
        costs.append(cost)
    print(
        "n",
        n,
        cnt,
        "old signed sides passed, max/budget",
        float(top),
        "loop rotation error <80h^6, shift error <80h^7, min peak C",
        float(min(resp)),
        "upper signed cost per mark",
        float(max(costs)),
        flush=True,
    )


if __name__ == "__main__":
    algebra()
    markers = original.late_marker_table()
    for n in (64, 256, 1024):
        tests(n, markers)
