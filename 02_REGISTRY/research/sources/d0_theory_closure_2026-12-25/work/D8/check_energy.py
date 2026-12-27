"""Д8. Суммарный отклик старых рёбер. Формулы до округления и 148 старых ответов."""

from collections import defaultdict
from fractions import Fraction as Fr
from functools import lru_cache
from itertools import product, permutations
from math import isqrt

import sympy as sp

from check_record import axes, identity, issued, original, matrix_reader, stored, zero

XYZ = range(3)
a = Fr(1, 1024)
origin = (0, 0, 0)


def move(p, i, s):
    return tuple(t + (i == j) * s for j, t in enumerate(p))


def diff(fun, p, i):
    return (fun(move(p, i, 1)) - fun(move(p, i, -1))) / 2


def potential(p):
    return a * Fr(p[0] ** 3, sum(t * t for t in p) or 1)


def base(p, i):
    return diff(potential, p, i)


@lru_cache(None)
def child_value(j, p):
    """Potential in units of mesh size. The six corrections never overlap."""
    if j:
        for i, s in product(XYZ, (-1, 1)):
            corner = move(p, i, -s)
            if not any(t % 4 for t in corner):
                k = tuple(t // 4 for t in corner)
                mismatch = field(j - 1, k, i) - base(corner, i)
                return potential(p) + s * mismatch
    return potential(p)


@lru_cache(None)
def field(j, p, i):
    return diff(lambda x: child_value(j, x), p, i)


def lift(data):
    """Apply the signed interpolation operator to one finite field."""
    phi = defaultdict(Fr)
    for (p, i), v in data.items():
        for s in [-1, 1]:
            phi[move(tuple(4 * t for t in p), i, s)] += s * v
    out = defaultdict(Fr)
    for p, v in phi.items():
        for i, s in product(XYZ, (-1, 1)):
            out[move(p, i, s), i] -= s * v / 2
    return {key: v for key, v in out.items() if v}


def norm(data):
    return sum(v * v for v in data.values())


def test_lift():
    data = {
        (p, i): Fr((7 * p[0] + 11 * p[1] * (i + 1) + p[2] ** 2 + 5 * i) % 7 - 3)
        for p, i in product(product(range(-1, 2), repeat=3), XYZ)
    }
    for j in range(3):
        new = lift(data)
        derivative = defaultdict(Fr)
        for (p, i), v in data.items():
            derivative[p, i] -= v
            derivative[move(p, i, -1), i] += v
        assert norm(new) == 4 * norm(data) - norm(derivative) / 4
        assert all(sum(p) % 2 == 0 for p, i in new)
        assert norm(new) <= 4 * norm(data)
        if j:
            assert 2 * norm(new) == 7 * norm(data)
        data = new
    print("S: exact norm identity including overlaps, squared energy ratio 7/8 on even support")


def grid(j, center, scalar):
    n = 4**j
    m = n**6

    @lru_cache(None)
    def read(x):
        data = identity(m)
        p = tuple(t // 2 + c for t, c in zip(x[1:], center))
        if scalar:
            time = Fr(x[0] // 2, n)
            f = 1 + (-1) ** (sum(p) % 2) * (1 + time) / 8
            assert isinstance(f, Fr)
            for i in axes:
                data[5 * i] = isqrt(int(m * m * f))
            data[64] = data[65] = isqrt(int(m * m / f))
            assert data[0] ** 2 <= m * m * f < (data[0] + 1) ** 2
            assert data[64] ** 2 <= m * m / f < (data[64] + 1) ** 2
        else:
            for i in XYZ:
                val = field(j, p, i) * m
                data[1 + i] = val.numerator // val.denominator
        return tuple(data)

    return read


def physical():
    markers = original.late_marker_table()
    for j in [3, 4, 5]:
        n = 4**j
        for p in product(range(-2, 3), repeat=3):
            for i in XYZ:
                assert field(j, p, i) == field(j + 1, tuple(4 * t for t in p), i)
                assert abs(field(j, p, i)) < 1
                for ell in XYZ:
                    assert diff(lambda x: field(j, x, ell), p, i) == diff(
                        lambda x: field(j, x, i), p, ell
                    )
        probes = 0
        for p, scalar in [
            (origin, False),
            ((0, 1, 0), False),
            ((1, 2, 3), False),
            ((5, -4, 1), False),
            (origin, True),
            ((0, 1, 0), True),
        ]:
            read = grid(j, p, scalar)
            rows, slots, gain, missed = issued(n, markers, read)
            assert missed == [[], []], (p, scalar, missed)
            assert all(abs(t) <= slots for r in rows for t in r)
            probes += 2 * len(rows)
            if not scalar:
                fine = grid(j + 1, tuple(4 * t for t in p), False)
                assert stored(matrix_reader(n, read), matrix_reader(4 * n, fine)) * n**6 < 16
        print(f"n={n}: 125 old sites x 3 axes, exact central curl, {probes} signed outcomes passed")


def check_loop_coefficients():
    """Direct differentiation of 48 ordered loops, edge coordinates of a positive edge."""
    coeff = defaultdict(int)
    target = defaultdict(int)
    # Upper and lower entries of U H^{-1} are read with opposite signs.
    for (i, ell), s, t in product(permutations(axes, 2), (-1, 1), (-1, 1)):
        p = zero
        for d, sign in [(i, s), (ell, t), (i, -s), (ell, -t)]:
            q = move(p, d, sign)
            vertex = tuple(-x for x in (p if sign == 1 else q))
            coeff[d, i, ell, vertex] += s * t * sign
            coeff[d, ell, i, vertex] -= s * t * sign
            p = q
        assert p == zero
    for i, ell in permutations(axes, 2):
        for s, t in product((-1, 1), (0, 1)):
            vertex = move(move(zero, i, s), ell, t)
            target[ell, i, ell, vertex] -= 2 * s
            target[ell, ell, i, vertex] += 2 * s
    assert {k: n for k, n in coeff.items() if n} == target
    assert len(target) == 96
    print("48 loops: all 96 nonzero scalar coefficients of -8 D_i P_l on positive edges agree")


def internal_equations():
    # Two metrics with lightlike axes, one with mixed temporal and spatial entries.
    eta = sp.diag(1, -1, -1, -1)
    identity = sp.eye(4)
    variables = sp.symbols("b:24")
    v, w = sp.Matrix(sp.symbols("v:4")), sp.Matrix(sp.symbols("w:4"))
    for e in [
        sp.Matrix([[1, 1, 0, 0], [1, -1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]),
        sp.Matrix([[1, 1, 1, 1], [0, 1, 0, 1], [0, 0, 1, 1], [1, 1, 1, 0]]),
    ]:
        if e.det() < 0:
            e[1, :] = -e[1, :]
        assert e.det() > 0
        g = e.T * eta * e
        gi = g.inv()
        assert any(g[i, i] == 0 for i in axes)
        ans = []
        for i in axes:
            z = sp.zeros(4)
            for p, (m, k) in enumerate((u, v) for u in axes for v in axes if u < v):
                z[m, k] = variables[6 * i + p]
            ans.append(gi * (z - z.T))

        def qform(table):
            return (
                sum(
                    ((table[i] * table[j] - table[j] * table[i]) * gi)[i, j]
                    for i, j in permutations(axes, 2)
                )
                / 2
            )

        def ctable(cov):
            return [identity[:, i] * cov.T - gi * cov * identity[i, :] * g for i in axes]

        def tcol(table):
            return sp.Matrix([sum(table[i][i, j] for i in axes) for j in axes])

        def norm2(cov):
            return (cov.T * gi * cov)[0]

        assert tcol(ctable(w)) == 3 * w
        form = qform(ans)
        assert sp.hessian(form, variables).rank() == 24
        raw = (form - 2 * (v.T * gi * (tcol(ans) - 3 * w))[0]).expand()
        after = (
            qform([b + c for b, c in zip(ans, ctable(v))]) + 3 * norm2(v + w) - 3 * norm2(w)
        ).expand()
        assert raw == after
        assert sp.hessian(raw, variables + tuple(v)).rank() == 28
    print("Sk39: both lightlike charts, all polynomial coefficients agree; ranks 24 and 28")


if __name__ == "__main__":
    internal_equations()
    check_loop_coefficients()
    test_lift()
    physical()
