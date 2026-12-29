"""GRID. Old 148 operators, reconstruction from admissions, and the composed shear."""

from fractions import Fraction as Q
from functools import lru_cache
from itertools import permutations, product
from math import isqrt
from collections import Counter

import sympy as sp

from check_record import original, issued, identity, zero

axes = range(4)
signs = (-1, 1)


def vec(i, s=1):
    return tuple(int(j == i) * s for j in axes)


def scale(s, x):
    return tuple(s * t for t in x)


def plus(p, q):
    return tuple(a + b for a, b in zip(p, q))


def minus(p, q):
    return tuple(a - b for a, b in zip(p, q))


steps = {vec(i, s) for i, s in product(axes, signs)}


def crosses():
    for i, j in permutations(axes, 2):
        for r, s in product(signs, repeat=2):
            yield i, j, r, s


def inverse(x, order):
    return (x[0], x[1] - (order != 0) * x[0], *x[2:])


def unfold(i, r, order):
    if i != 0 or not order:
        return [vec(i, r)]
    seq = (0, 1) if order == 1 else (1, 0)
    if r < 0:
        seq = seq[::-1]
    return [vec(t, r) for t in seq]


def coefficients(order):
    raw = Counter()
    for i, j, r, s in crosses():
        x = zero
        for a, t in ((i, r), (j, s), (i, -r), (j, -s)):
            for step in unfold(a, t, order):
                v = inverse(step, order)
                y = plus(x, step)
                for k in axes:
                    u = inverse(vec(k), order)
                    c = r * s * (v[i] * u[j] - v[j] * u[i])
                    raw[x, k] += c
                    raw[y, k] += c
                x = y
        assert x == zero
    assert all(not r % 2 for r in raw.values())
    return {t: r // 2 for t, r in raw.items() if r}


def maximum(C, v, sig):
    summed = Counter()
    for (x, i), r in C.items():
        summed[x, i] += r
        summed[plus(x, v), i] += sig * r
    return max(map(abs, summed.values()))


def graphs():
    C = coefficients(0)
    assert len(C) == 56
    for i, r in product(axes, signs):
        assert C[vec(i, r), i] == -6 * r
    for i, j, r, s in crosses():
        assert C[plus(vec(i, r), vec(j, s)), i] == -r
    disps = {minus(z, w) for z, i in C for w, j in C if i == j and w != z}
    # Beyond the exact difference set the two fields cannot occupy a common row.
    pos = {v for v in disps if maximum(C, v, 1) > 6}
    neg = {v for v in disps if maximum(C, v, -1) > 6}
    assert pos == steps
    mix = {plus(vec(i, 2 * r), vec(j, s)) for i, j, r, s in crosses()}
    two = {scale(2, v) for v in pos}
    assert neg == (mix | two)
    S = neg | pos
    assert len(S) == 64
    for family, m in ((pos, 14), (two, 19), (mix, 4)):
        assert {len(S & {plus(z, v) for z in S}) for v in family} == {m}
    # The transpose links of y provide an alternative identification of the marks.
    for k in axes:
        R = {
            (j, minus(x, y))
            for (x, i), a in C.items()
            if i == k
            for (y, j), b in C.items()
            if abs(a) + abs(b) > 6
        }
        R.discard((k, zero))
        assert len(R) == 116
    # Corner and interior witnesses distinguish all possible positive classes.
    for inward in product((-1, 0, 1), repeat=4):
        choices = {x for x in pos if all(a * b >= 0 for a, b in zip(x, inward))}
        assert len(choices) >= 4
        candidates = {minus(v, t) for v in choices for t in S | {zero}}
        for z in candidates:
            if z != zero:
                assert any(w != z and minus(w, z) not in pos for w in choices)
            assert any(w != z and minus(w, z) not in neg for w in choices)
    print("Two-site graph", len(pos), len(neg), "common neighbors 14 19 4, transpose degree 116.")
    v = (1, 2, 0, 0)
    assert maximum(C, v, 1) == 6
    for o, z, vals in ((1, vec(1), (5, 6)), (2, (1, 1, 0, 0), (-6, -5))):
        C = coefficients(o)
        assert (C[z, 0], C[minus(z, v), 0]) == vals
        assert maximum(C, v, 1) == 11


def actual_shear(n, order):
    # Compose the old affine receipts before taking thresholds. No stencil coefficients here.
    m = n**6
    T = n**12 * isqrt(n)
    delta = sp.Rational(11 * n**4 * isqrt(n), 2 * m)
    z = vec(1) if order == 1 else (1, 1, 0, 0)
    tags = {z, minus(z, (1, 2, 0, 0))}
    A = sp.eye(4)
    A[1, 0] = 1
    inv = A.inv()
    eta = sp.diag(1, -1, -1, -1)

    @lru_cache(None)
    def edge(x, d):
        y = plus(x, d)
        a = 1 + int(x in tags) * delta
        b = 1 + int(y in tags) * delta
        M = sp.eye(5)
        M[:4, :4] = sp.eye(4) * (b / a)
        M[:4, 4] = sp.Matrix(d) * (a + b) / (2 * a * n)
        return M

    measured = [0, 0, 0]
    for i, j, r, s in crosses():
        M = sp.eye(5)
        x = zero
        for k, t in ((i, r), (j, s), (i, -r), (j, -s)):
            for d in unfold(k, t, order):
                M = M * edge(x, d)
                x = plus(x, d)
        assert x == zero and M[:4, :4] == sp.eye(4)
        for label, b in enumerate((0, 1, -1)):
            y = sp.Matrix([sp.Rational(b, m), 0, 0, 0])
            V = (M[:4, :4] * eta + M[:4, 4] * y.T) * inv.T
            grid = T * V
            assert all(v.is_integer and abs(v) < 8 * T for v in grid)
            c = inv * grid.applyfunc(lambda v: sp.floor(v + sp.Rational(1, 2)))
            measured[label] += r * s * (c[i, j] - c[j, i])
    assert not measured[0] and measured[1] == -measured[2]
    ratio = sp.Rational(abs(measured[1]) * m * n * n * isqrt(n), 36 * T)
    assert ratio == sp.Rational(121, 72)
    return str(ratio)


def receipt(n, markers, pulses):
    m = n**6

    @lru_cache(None)
    def read(x):
        value = identity(m)
        for idx, loc, amplitude in pulses:
            if loc == x:
                value[idx] += amplitude
        return tuple(value)

    rows, limit, gain, missed = issued(n, markers, read)
    values = [max(abs(z) for z in r) for r in rows]
    assert all((max(values) > limit) == bool(f) for f in missed)
    return [Q(v, limit) for v in values], missed


def original_rows(n, markers):
    a = 11 * n**4 * isqrt(n) // 2
    b = 4 * n**3 * isqrt(n)
    c = (6 * n - 1) * n**3 * isqrt(n)
    assert b + c <= 2 * a and 2 * a < 7 * n**6
    x = vec(0, 2)
    diag = plus(x, vec(1, 2))
    tests = 0

    def check(pulses, which=None):
        nonlocal tests
        ratios, miss = receipt(n, markers, pulses)
        tests += 148
        if which is None:
            assert miss == [[], []], (n, pulses, miss)
        else:
            assert all(which in side for side in miss), (n, pulses, miss)
        return ratios

    assert max(check([(64, x, a)])) == Q(11, 12)
    for branch in (0, 1):
        ell = 64 + branch
        y = 66 + 4 * branch
        assert check([(ell, x, a), (ell, diag, a)], y)[y] == Q(77, 72)
        check([(ell, x, a), (ell, diag, -a)])
        check([(ell, x, a), (ell, zero, a)])
        check([(ell, x, a), (y, diag, a)])
        check([(ell, x, a), (65 - branch, diag, a)])
        check([(ell, x, c), (5, x, b)], y)
        check([(ell, x, c), (5, x, -b)])
        check([(ell, x, c), (5, vec(0, -2), b)])
        check([(ell, x, c), (5, vec(0, -2), -b)], y)
        check([(ell, x, c), (4, vec(1, -2), b)], y)
        check([(ell, x, c), (4, diag, b)])
    # Strong frame and rotation markers cannot be a unit coordinate.
    for idx, place in ((0, vec(1, 2)), (1, vec(0, 2)), (16, vec(0)), (19, vec(0))):
        ratios, miss = receipt(n, markers, [(idx, place, a)])
        assert miss[0] and max(ratios) > 1
        tests += 148
    q = [actual_shear(n, o) for o in (1, 2)]
    print(
        "n",
        n,
        "original signed rows",
        tests,
        "single 11/12, pair 77/72, both orders",
        q,
        flush=True,
    )


if __name__ == "__main__":
    graphs()
    table = original.late_marker_table()
    for n in (16, 64, 256):
        original_rows(n, table)
