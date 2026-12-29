"""Full M2 launch in its own raw basis. See CHARGE_RU, sections 4–6.

Shared ordering of signed affine columns with D3/nine.py at
9efa370e6d4b1dd09d91920777681f65cc9305bc. No D3 checkout or results needed.
"""

from fractions import Fraction as Q
from functools import lru_cache
from itertools import permutations, product
from math import comb, gcd, isqrt
import numpy as np

from check_point import reader, pars, C, K, pairs

A = range(4)
UNIT = np.eye(4, dtype=object)
D = np.diag(np.array([1, -1, -1, -1], dtype=object))
B = UNIT[[0, 2, 1, 3]]
a, b, c, d = UNIT
V = np.column_stack((b - c, a + d, b + c, a - d))
zero = (0, 0, 0, 0)
assert np.array_equal(V.T @ V, 2 * UNIT)
assert np.array_equal(V.T @ B @ V, -2 * D)
assert np.array_equal(V.T @ B, -D @ V.T)


def adjoint(e):
    adj = UNIT
    for k in range(1, 5):
        t = e @ adj
        s, rem = divmod(t.trace(), k)
        assert rem == 0
        if k == 4:
            assert s > 0
            return s, adj
        adj = s * UNIT - t


def reduce(a, b):
    g = gcd(b, *a.flat)
    return a // g, b // g


def move(x, r, u):
    return tuple(t + u * (j == r) for j, t in enumerate(x))


def loops():
    for r, t in permutations(A, 2):
        for u, v in product((1, -1), repeat=2):
            for dr, dt in product((0, -u), (0, -v)):
                x = move(move(zero, r, dr), t, dt)
                y = move(x, r, u)
                z = move(x, t, v)
                yield ((x, r, u), (y, t, v), (move(y, t, v), r, -u), (z, t, -v))


paths = tuple(loops())
at_zero = tuple(p for p in paths if p[0][0] == zero)
incident = tuple(
    tuple(
        p
        for p in paths
        if any(j == r and (x if u == 1 else move(x, j, -1)) == zero for x, j, u in p)
    )
    for r in A
)
assert len(set(paths)) == len(paths) == 192
assert len(at_zero) == 48 and all(len(z) == 48 for z in incident)


def launch(j, loc, is_seed):
    n, eps, beta, pi = pars(j)
    M = n**6
    T = n**12 * isqrt(n)
    initial = reader(j, loc)
    slots = 16 * 192 * 3 * (16 * T) ** 3 * (n // 16) ** 4
    gain = 32 * (2 * T) ** 4 // n**8
    assert Q(slots, gain) == Q(9, 8 * isqrt(n))
    empty = (-1, 0)

    @lru_cache(None)
    def vertex(x, a, edit):
        if x != zero and edit != empty:
            return vertex(x, a, empty)
        k, side = edit
        old = initial(tuple(2 * t for t in x))
        E = V * M
        ell = old[64 + a] + (k == 64 + a) * side
        yy = V @ np.array(old[66 + 4 * a : 70 + 4 * a], dtype=object)
        y = np.array([round(Q(-t, 2)) for t in yy], dtype=object)
        if 0 <= k < 16:
            E.flat[k] += side
        if k in range(66 + 4 * a, 70 + 4 * a):
            y[k - 66 - 4 * a] += side
        assert 0 < ell < 8 * M and max(abs(E).flat) < 8 * M and max(abs(y)) < 8 * M
        det, adj = adjoint(E)
        return E, ell, adj, reduce(np.vstack((M * B, y)) @ adj.T, det)

    @lru_cache(None)
    def rotation(base, r, a, u, edit):
        first = 16 + 24 * a + 6 * r
        k, side = edit
        vary = base == zero and k in range(first, first + 6)
        if not vary and edit != empty:
            return rotation(base, r, a, u, empty)
        old = initial(move(tuple(2 * t for t in base), r, 1))
        raw = np.zeros((4, 4), dtype=object)
        for (i0, m), val in zip(pairs, old[first : first + 6]):
            raw[i0, m] = val
            raw[m, i0] = -val
        # Diagonal basis stores D K. Matrix coordinates store K' B.
        num = V @ D @ raw @ V.T @ B
        assert np.array_equal(num, -num.T)
        new = np.zeros((4, 4), dtype=object)
        for i, (i0, m) in enumerate(pairs):
            val = round(Q(num[i0, m], 2)) + (vary and i == k - first) * side
            new[i0, m] = val
            new[m, i0] = -val
        assert max(abs(new).flat) < 8 * M
        omega = u * new @ B
        det, adj = adjoint((2 * M) * UNIT - omega)
        return reduce(adj @ ((2 * M) * UNIT + omega), det)

    @lru_cache(None)
    def edge(x, r, u, a, edit):
        y = move(x, r, u)
        base = x if u == 1 else y
        k, _ = edit
        varying_edge = base == zero and k in range(16 + 24 * a + 6 * r, 22 + 24 * a + 6 * r)
        varying_node = (x == zero or y == zero) and (0 <= k < 16 or k == 64 + a)
        if edit != empty and not varying_edge and not varying_node:
            return edge(x, r, u, a, empty)
        R, den = rotation(base, r, a, u, edit)
        E, p = vertex(x, a, edit)[:2]
        F, q = vertex(y, a, edit)[:2]
        mat = np.zeros((5, 5), dtype=object)
        mat[:4, :4] = 2 * n * M * q * R
        mat[:4, 4] = u * (den * p * E[:, r] + q * (R @ F[:, r]))
        mat[4, 4] = 2 * n * M * p * den
        return reduce(mat, mat[4, 4])

    def score(path, a, edit):
        x, r, u = path[0]
        _, t, v = path[1]
        _, _, adj, (Z, den) = vertex(x, a, edit)
        z = Z[:, [r, t]]
        for step in reversed(path):
            G, q = edge(*step, a, edit)
            z = G @ z
            den *= q
        assert max(abs(z[:4]).flat) < 8 * den
        result = (2 * T * z[:4] + den) // (2 * den)
        return u * v * (adj[r] @ result[:, 1] - adj[t] @ result[:, 0])

    @lru_cache(None)
    def cost(path, a):
        return score(path, a, empty)

    def delta(k, sign):
        if k < 16:
            meters, words = A[:2], paths
        elif k < 64:
            meter, r = divmod((k - 16) // 6, 4)
            meters, words = (meter,), incident[r]
        elif k < 66:
            meters, words = (k - 64,), paths
        else:
            meters, words = ((k - 66) // 4,), at_zero
        diff = sum(score(p, a, (k, sign)) - cost(p, a) for p in words for a in meters)
        num = 16 * (T // M) ** 3 * diff
        assert type(num) is int and num % 16 == 0
        assert Q(num, gain) == Q(n * n * diff, 32 * T * M**2)
        return num

    rows = [[delta(k, sign) for sign in (-1, 1)] for k in range(74)]
    miss = [[k for k, row in enumerate(rows) if abs(row[s]) > slots] for s in (0, 1)]
    peak = max(
        abs(v) for k, pair in enumerate(rows) for v in pair if not is_seed or k not in (64, 65)
    )
    assert peak < slots
    if is_seed:
        target = -6 * beta * 8 * (2 * K + 3) * Q(C, 4**K) ** 2 / (pi * eps**4)
        assert miss == [[64, 65], [64, 65]]
        for a in (0, 1):
            ell = vertex(zero, a, empty)[1]
            left, right = rows[64 + a]
            measured = Q((ell + 1) * right - (ell - 1) * left, 2 * M * gain)
            assert abs(measured / target - (-1) ** a) < Q(1, 10**15)
    else:
        assert miss == [[], []]
        assert vertex(zero, 0, empty)[1] > M > vertex(zero, 1, empty)[1]
    print(
        f"M2 j={j} {'seed' if is_seed else 'front'}: thresholds=148, refusals={miss}, other max/slots={peak / slots:.9g}"
    )


def interpolation():
    assert adjoint(V)[0] == 4
    for m in (1, 2, 5, 16, 32):
        coeff = [
            sum((-1) ** k * comb(m + j - 1, j) * comb(j, k) for j in range(k, m + 1))
            for k in range(m + 1)
        ]
        assert sum(abs(c) for c in coeff) <= (m + 1) * 8**m
        # Annihilates the first m moments around w=1. The next is nonzero.
        for p in range(m + 2):
            val = sum(c * comb(m + k, p) for k, c in enumerate(coeff))
            assert val == int(p == 0) if p <= m else val != 0
        for w in (Q(7, 8), Q(15, 16), Q(63, 64)):
            got = sum(c * w ** (m + k) for k, c in enumerate(coeff))
            assert abs(got - 1) <= (4 * (1 - w)) ** m
    for s in range(2, 16):
        d = s * s
        neg = s * (s - 1) // 2
        assert (neg == 1) == (s == 2)
        assert d - neg >= 2
    print("M2 frame det=4, G'=-2D; launcher polynomial jets at 1 exact through m=1,2,5,16,32")


if __name__ == "__main__":
    interpolation()
    for j in (20,):
        launch(j, (Q(3, 2), 0, 0, 0), True)
        launch(j, (4, Q(3, 2), 2, 0), False)
