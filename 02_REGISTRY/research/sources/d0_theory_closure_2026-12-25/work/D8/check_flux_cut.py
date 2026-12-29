"""FLUX_CUT. Exact 48-word current and paired disjoint angular secants."""

from collections import defaultdict
from functools import lru_cache
from itertools import product
from math import isqrt
from fractions import Fraction as Q

import sympy as s
from check_price_null import receipt, reader, eta, words, original, issued, zero, add
from check_record import generators
from check_axis_lift import reader as resonant

E = s.eye(4)
r = [E[:, i] for i in range(4)]
w = (0, 1, 1, 1)
axes = range(4)
pair = (0, 5)


def divergence():
    # Times 64. Independent coefficients Z_i(0) and phi(x).
    x = defaultdict(int)
    want = defaultdict(int)
    for i, a, j, b in words:
        d = [s.zeros(4, 1), a * r[i], b * r[j], -a * r[i], -b * r[j], s.zeros(4, 1)]
        y = zero
        for p in (1, 2, 3):
            y = tuple(v + int(u) for v, u in zip(y, d[p]))
            v = d[p] + d[p + 1]
            for k, u in ((i, -v[j]), (j, v[i])):
                x[k, y] += a * b * u
                x[k, zero] -= a * b * u
    for i, j, a in product(axes, axes, (-1, 1)):
        if i == j:
            continue
        for b, d in [(-1, 1), (0, 2), (1, 1)]:
            y = add(add(zero, i, a), j, b)
            want[i, y] -= 2 * a * d
    keys = set(x) | set(want)
    assert all(x[k] == want[k] for k in keys)
    assert all(sum(v * y[i] for (j, y), v in x.items() if j == i) == -48 for i in axes)
    assert all(
        eta * generators[k] == r[i] * r[j].T - r[j] * r[i].T for k, i, j in [(0, 0, 1), (5, 2, 3)]
    )
    assert sum(((generators[k] * eta).T * (generators[k] * eta) for k in pair), s.zeros(4)) == E
    print(
        "All",
        len(keys),
        "integer coefficients of the 48-word row, slope -48/64, complementary generators.",
    )


def twist(read, perm):
    @lru_cache(None)
    def get(y):
        x = tuple(y[perm.index(i)] for i in axes)
        raw = read(x)
        out = list(raw)
        for a, i in enumerate(perm):
            for j in axes:
                out[4 * j + a] = raw[4 * j + i]
            for offset in (16, 40):
                out[offset + 6 * a : offset + 6 * a + 6] = raw[offset + 6 * i : offset + 6 * i + 6]
        return tuple(out)

    return get


def cut(n, read, mark, table):
    def mat(offset, index=None):
        def shift(z):
            x = add(z, 0, offset)
            t = list(read(x))
            if index is not None and z == add(zero, 0, 1):
                t[16 + 24 * mark + index] += 1
            return tuple(t)

        return receipt(n, shift, mark, table, [w], matrices=True)[0]

    m = n**6
    V = mat(0)
    e = (eta * V).inv().T
    end = (eta * mat(2)).inv().T
    c = end.det() / e.det()
    t = s.Rational(isqrt(isqrt(int(m**4 * c))), m)
    v = e * r[0]
    z = ((E + t * e * end.inv()) / 2).T * eta * v
    k = max(pair, key=lambda a: (generators[a] * eta * z).dot(generators[a] * eta * z))
    real = s.Matrix(4, 4, read(zero)[:16]) / m
    y = s.Matrix(read(zero)[66 + 4 * mark : 70 + 4 * mark]) / m
    target = real.adjugate() * y

    def angle(a):
        C = eta * (mat(0, a) - V) * V.inv() * m
        A = (C + C.T) / 2
        u = C * v
        d = u.dot(u)
        if not d:
            return 0, None
        b = (2 * u.T * A - u.dot(A * u) * u.T / d) / d
        return d, -2 * n * e.det() * (b * V).T

    both = {a: angle(a) for a in pair}
    fixed = max(pair, key=lambda a: both[a][0])
    diff = max(abs(c) for q in (fixed, k) for c in both[q][1] - target)
    return k, diff


def layers(j, table):
    n = 4**j
    base = reader(j, n // 8, "rotate", 95)
    other = twist(base, (2, 1, 3, 0))
    selected = set()
    error = 0
    peak = 0
    for read in (base, other, resonant(n, 0)):
        rows, slots, _, bad = issued(n, table, read)
        assert not any(bad)
        peak = max(peak, *(Q(abs(u), slots) for row in rows for u in row))
        for mark in (0, 1):
            k, loss = cut(n, read, mark, table)
            selected.add(k)
            error = max(error, loss)
    assert selected == set(pair)
    print(
        f"n={n}, both planes selected, 444 signs, peak {float(peak):.6g}, maximum current error {float(error):.7g}",
        flush=True,
    )
    assert error < 2 / n


def planes():
    for n in (9, 15, 21):
        d = Q(1, n)

        def U(a, b):
            return Q(((a % n) + 2 * (b % n)) ** 2, n**2)

        def J(i, a, b):
            if i == 0:
                return U(a, b) - U(a, b - 1)
            return U(a - 1, b) - U(a, b)

        assert all(
            J(0, a, b) - J(0, a - 1, b) + J(1, a, b) - J(1, a, b - 1) == 0
            for a, b in product(range(n), repeat=2)
        )
        for m in (2, 3, 7):
            for j in range(m):
                weights = [m * int(a % m == j) - 1 for a in range(n)]
                z = [d * (sum(weights[: a + 1]) - Q((a + 1) * sum(weights), n)) for a in range(n)]
                assert max(map(abs, z)) <= 2 * m * d
                lhs = sum(
                    (weights[a] - d * sum(weights)) * J(0, a, b) * U(a, b)
                    for a, b in product(range(n), repeat=2)
                )
                rhs = -sum(
                    z[a]
                    * (
                        J(0, a + 1, b) * (U(a + 1, b) - U(a, b))
                        + J(1, a + 1, b) * (U(a, b + 1) - U(a, b))
                    )
                    / d
                    for a, b in product(range(n), repeat=2)
                )
                assert lhs == rhs
    print("Exact summation across 36 cuts including incomplete periods.")


if __name__ == "__main__":
    divergence()
    planes()
    table = original.late_marker_table()
    for j in (4, 6, 8):
        layers(j, table)
