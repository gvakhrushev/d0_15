"""UNIT_FILTER §§6,7. Walsh classes, whole circles, integer records and measured ratios."""

from collections import defaultdict
from fractions import Fraction as Q
from functools import lru_cache
from itertools import product
from issued_rows import original, identity, issued

axes = range(4)
cube = list(product((0, 1), repeat=4))
zero = cube[0]
eps = Q(1, 8)


def move(x, i, d):
    return tuple(v + d * (k == i) for k, v in enumerate(x))


def kernel(step):
    W = defaultdict(Q)
    for b, s in product(cube, range(step + 1)):
        W[tuple(v + s for v in b)] += Q(1, 16 * (step + 1))
    return dict(W)


def split(W, points):
    Z = defaultdict(Q, W)
    for x in points:
        for s in (-2, 2):
            Z[move(x, 0, s)] += W[x] / 4
        Z[x] -= W[x] / 2
    return dict(Z)


def mon(x, j):
    return x[j] if j >= 0 else 1


def errors(W):
    assert min(W.values()) > 0 and sum(W.values()) == 1
    fail = [0] * 4
    for j in range(-1, 4):
        for b in cube[1:]:
            val = sum(
                a * mon(x, j) * (-1) ** (sum(u * v for u, v in zip(x, b)) % 2) for x, a in W.items()
            )
            fail[int(j >= 0)] += int(bool(val))
        for i in axes:
            co = defaultdict(Q)
            for x, a in W.items():
                co[x[i]] += a * mon(x, j) * (-1) ** ((sum(x) - x[i]) % 2)
            fail[2 + int(j >= 0)] += int(any(co.values()))
    return fail


def mode(x, phase):
    return (1, 0, -1, 0)[(sum(v * d for v, d in zip(x, phase))) % 4]


def w(x, j, n):
    return 1 + Q(x[j], 4 * n)


def ratio(W, x, j, n, phase):
    u0 = u15 = Q(0)
    a = b = Q(0)
    for k, c in W.items():
        y = tuple(i + offset for i, offset in zip(x, k))
        z = mode(y, phase)
        mass = c * w(y, j, n)
        u0 += mass * (1 + eps * z)
        u15 += mass
        a += c * z
        b += c * k[j] * z
    assert u0 / u15 == 1 + eps * (a * w(x, j, n) + b / (4 * n)) / u15
    return u0 / u15


def verify():
    P = kernel(0)
    W = kernel(1)
    bad = split(W, [zero])
    weak = split(W, [zero, move(zero, 1, 1)])
    assert (len(P), len(W)) == (16, 31)
    assert errors(P) == [0, 4, 0, 0]
    assert errors(W) == [0, 0, 0, 0]
    assert errors(bad)[:3] == [0, 0, 1]
    assert errors(weak)[:3] == [0, 0, 0] and errors(weak)[3] > 0
    print(
        "Corners, first moments, circles, transverse first moments, failures:",
        *[errors(k) for k in (P, W, bad, weak)],
    )
    n = 256
    phases = [tuple(2 * v for v in b) for b in cube[1:]] + [move((2,) * 4, i, -1) for i in axes]
    for j, t in product(axes, phases):
        for u in (zero, move(zero, 0, 1)):
            assert ratio(W, u, j, n, t) == 1
    t = (1, 2, 2, 2)
    for k in (64, 1024, 4096):
        assert abs(ratio(bad, zero, 1, k, t) - 1) > eps / 100
        assert abs(ratio(weak, zero, 1, k, t) - 1) * k > eps / 512
        for j in axes:
            sign = move(zero, j, 2)
            vals = [ratio(P, move(zero, j, offset), j, k, sign) for offset in (0, 1)]
            assert abs(k * (vals[1] - vals[0]) - eps / 4) < eps / k
    print(f"Exact quotients: {len(phases) * 8} tests on RP, failure of P and both split rules.")


def records(n, markers):
    m = n**6
    total = 0
    nonzero = 0
    for (phase, j), shift in product(
        [
            ((2, 0, 0, 0), 0),
            ((2, 2, 0, 0), 1),
            ((2, 2, 2, 0), 3),
            ((2,) * 4, 2),
            ((1, 2, 2, 2), 1),
            ((1, 2, 2, 2), 0),
        ],
        range(4),
    ):

        @lru_cache(None)
        def read(x):
            k = move(tuple(v // 2 for v in x), 0, shift)
            p = identity(m)
            c = w(k, j, n) ** 4
            ell = 1 + eps * mode(k, phase)
            assert (m * c).denominator == (m * ell).denominator == 1
            p[5 * j] = int(m * c)
            p[64] = int(m * ell)
            return tuple(p)

        rows, slots, gain, missed = issued(n, markers, read)
        assert not any(missed) and slots < gain
        live = [(i, v) for i, pair in enumerate(rows) for v in pair if v]
        # Threshold rounding is present even for zero continuous angular rows.
        tail = [(i, v) for i, v in live if i >= 64]
        assert all(16 <= i < 64 and abs(Q(v, gain)) < Q(1, n**4) for i, v in live if i < 64)
        if phase == (1, 2, 2, 2) and j == 1 and shift % 2:
            assert len(tail) == 2 and all(i == 66 for i, _ in tail)
            expected = Q(3, 512) + Q(1, 16384 * n**2)
            for i, v in tail:
                assert abs(abs(Q(n * v, gain)) - expected) < Q(1, n**3)
        else:
            assert not tail, (phase, j, shift, tail[:3])
        nonzero += len(live)
        total += 2 * len(rows)
    print(f"n={n}, {total} actual signed differences, {nonzero} nonzero and inside tolerance.")


if __name__ == "__main__":
    verify()
    markers = original.late_marker_table()
    for n in (64, 256, 1024):
        records(n, markers)
