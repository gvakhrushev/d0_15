"""Д8. Новые проверки на исходных целых показаниях с фазой периода три."""

from fractions import Fraction as Q
from functools import lru_cache
from itertools import product
from math import isqrt

import sympy as sp

from check_record import (
    add,
    axes,
    centered,
    generators,
    issued,
    matrix_reader,
    original,
    unit,
    zero,
)

C = unit[:, [0, 2, 3, 1]]
U = [unit, C, C * C]
P = [sp.diag(1, *(1 if j == p else -1 for j in range(3))) for p in range(3)]


def lower_sqrt(square):
    """Round down in a fixed dyadic unit, exactly, with nested projections."""
    a, b = square.numerator, square.denominator
    m = isqrt(a // b)
    assert b * m**2 <= a < b * (m + 1) ** 2
    return m


@lru_cache(None)
def rotation(p, i):
    return U[p] * (P[p] if i == 0 else unit) * U[(p + 1) % 3].T


@lru_cache(None)
def key(p, i):
    r = rotation(p, i)
    assert r**3 == unit and r.det() == 1 and r.T * r == unit
    k = 2 * (r - r.T)
    assert (2 * unit - k) * r == (2 * unit + k)
    coeffs = tuple(int(sp.trace(b.T * k) / 2) for b in generators)
    assert all(c in (0, -2, 2) for c in coeffs)
    assert sum((c * b for c, b in zip(coeffs, generators)), sp.zeros(4)) == k
    return coeffs


def letters(n, phase, f0=Q(1), slope=Q(1), remove=False, shear=False, conserved=False):
    m = n**6

    @lru_cache(None)
    def read(x):
        t = [j // 2 for j in x]
        if shear:
            if conserved:
                t[1] += t[2]
            else:
                t[2] += t[1]
        f = f0 + slope * (t[1] if conserved else sum(t[1:])) / n
        a, b, ell = (lower_sqrt(m**2 * f**i) for i in (-3, 3, -1))
        p = (phase + sum(t)) % 3
        first = lower_sqrt(m**2 * f) if conserved else b
        frame = U[p] * sp.diag(a, first, b, b)
        codes = [m * v for i in axes for v in key(p, 1 if remove else i)]
        if shear:
            i, j = (2, 1) if conserved else (1, 2)
            frame[:, i] += frame[:, j]
            codes[6 * i : 6 * i + 6] = [-m * v for v in key(p, 1)]
        result = tuple(map(int, frame)) + tuple(codes * 2) + (ell, ell) + (0,) * 8
        assert len(result) == 74 and max(map(abs, result)) < 8 * m
        return result

    return read


@lru_cache(None)
def sample(n, read, x, r):
    data = read(x)
    return sp.Matrix(4, 4, data[:16]) / n**6, sp.Rational(data[64 + r], n**6)


def affine(n, read, x, i, sign, ruler):
    e, ell = sample(n, read, x, ruler)
    end = add(x, i, 2 * sign)
    f, v = sample(n, read, end, ruler)
    mid = read(add(x, i, sign))
    idx = 16 + 24 * ruler + 6 * i
    k = sum((mid[idx + j] * b for j, b in enumerate(generators)), sp.zeros(4))
    c = sign * k / (2 * n**6)
    r = (unit - c).inv() * (unit + c)
    out = sp.eye(5)
    out[:4, :4] = r * v / ell
    out[:4, 4] = sign * (e[:, i] + out[:4, :4] * f[:, i]) / (2 * n)
    return out, end


def retention(n, phase, f, slope, conserved=False):
    old, new = (letters(m, phase, f, slope, conserved=conserved) for m in (n, 4 * n))
    w, v = matrix_reader(n, old), matrix_reader(4 * n, new)
    a = sp.Matrix(old(zero)) / n**6
    b = sp.Matrix(new(zero)) / (4 * n) ** 6
    assert a[16:64] == b[16:64] and a[66:] == b[66:]
    assert max(map(abs, a - b)) <= Q(1, n**6)
    peak = 0
    for i, s, r in product(axes, (-1, 1), (0, 1)):
        raw, _ = affine(n, old, zero, i, s, r)
        fine, x = sp.eye(5), zero
        for _ in range(4):
            mat, x = affine(4 * n, new, x, i, s, r)
            fine *= mat
        step = ((i, s),)
        diff = w(zero, r, step) - v(zero, r, step * 4)
        peak = max(peak, *map(abs, raw - fine), *map(abs, diff))
    assert peak * n**6 <= 16
    if not slope:
        assert peak == 0
    assert centered(w) >= 3


def archive():
    # The first child is selected by the original start, not by the old midpoint.
    for n in (16, 64):
        for depth in (1, 3, 7):
            d = 4**depth
            for phase in range(3):
                old = letters(n, phase)
                new = letters(n * d, phase)
                for addr in product((-2, 0, 2), repeat=4):
                    fine = tuple(v * d for v in addr)
                    assert old(addr) == tuple(q // d**6 for q in new(fine))
                    for i in axes:
                        block = slice(16 + 6 * i, 22 + 6 * i)
                        assert old(add(addr, i, 1))[block] == tuple(
                            q // d**6 for q in new(add(fine, i, 1))[block]
                        )
    n = 64
    thresholds = n**12 * isqrt(n)
    direct = []
    for m in (n, 4 * n):
        numerator = letters(m, 0, f0=Q(17, 16))(zero)[0]
        direct.append((Q(thresholds * m**6, numerator) + Q(1, 2)) // 1)
    assert direct[0] != direct[1]
    print(
        "all 74 projected letters exact at depths 1,3,7; direct old T without projection:", *direct
    )


def changed(n, p, a):
    origin = letters(n, p, conserved=True)
    mapping = sp.diag(1, a)

    @lru_cache(None)
    def read(x):
        vertex = sp.Matrix([2 * (i // 2) for i in x])
        v = list(origin(tuple(map(int, mapping * vertex))))
        frame = sp.Matrix(4, 4, v[:16]) * mapping
        v[:16] = list(map(int, frame))
        for j in range(3):
            residue = int((sum(a[:, j]) + 1) % 3) - 1
            for sector in (0, 1):
                start = 16 + 24 * sector + 6 * (j + 1)
                v[start : start + 6] = [q * residue for q in v[start : start + 6]]
        assert max(map(abs, v)) < 8 * n**6
        return tuple(v)

    return read


def criterion(markers):
    bases = [
        (sp.Matrix([[1, 1, 0], [0, 1, 1], [0, 0, 1]]), (2, -1, -1)),
        (sp.Matrix([[1, 0, 0], [0, 1, 0], [1, 0, 1]]), (0, 0, 0)),
        (sp.Matrix([[-1, -1, -1], [-1, -1, 0], [0, 1, -1]]), (7, -5, -2)),
    ]
    n = 1024
    for k, (mat, expected) in enumerate(bases):
        for p in range(3):
            rows, cap, gain, _ = issued(n, markers, changed(n, p, mat))
            for j in (66, 70):
                for val in rows[j]:
                    assert abs(Q(abs(val), gain) - Q(abs(expected[p]), 16)) <= Q(256, n**4)
                    assert (abs(val) > cap) == bool(expected[p])
        print(
            f"n=1024 basis {k + 1}: both time probes, absolute phase numerators {tuple(map(abs, expected))} over 16"
        )


def run():
    archive()
    markers = original.late_marker_table()
    for n in (16, 64, 256, 1024):
        for slope in (Q(0), Q(1)):
            peak = 0
            for p in range(3):
                read = letters(n, p, slope=slope)
                rows, slots, gain, missed = issued(n, markers, read)
                assert missed == [[], []]
                peak = max(peak, *(Q(abs(v), slots) for row in rows for v in row))
                # y components still in original order after multiplying by the cycle U.
                model = ((1 - Q(1, n**2)) ** -2 - 1) * slope / 2
                for r in (0, 1):
                    for j in axes:
                        for val in rows[66 + 4 * r + j]:
                            assert abs(Q(abs(val), gain) - int(j != 0) * model) <= Q(48, n**4)
                if n in (16, 256):
                    retention(n, p, Q(1), slope)
            assert (not peak) == (slope == 0)
            print(f"n={n} slope={slope}: phases 0,1,2; 148 signs; max/cap={float(peak):.9g}")
    n = 64
    for f, slope in ((Q(15, 16), Q(-1)), (Q(17, 16), Q(1, 2))):
        for p in range(3):
            read = letters(n, p, f, slope)
            assert issued(n, markers, read)[3] == [[], []]
            retention(n, p, f, slope)
    for p in range(3):
        rows, _, _, missed = issued(n, markers, letters(n, p, remove=True))
        assert missed[0] and missed[1]
        print(f"n=64 phase={p} same metric/scales with temporal rotation removed: rejects {missed}")
    for n in (64, 256):
        for p in range(3):
            rows, cap, gain, missed = issued(n, markers, letters(n, p, shear=True))
            magnitude = Q(6 if p == 2 else 3, 16)
            for j in (66, 70):
                for amount in rows[j]:
                    assert abs(Q(abs(amount), gain) - magnitude) <= Q(48, n**4)
                    assert abs(amount) > cap
            assert missed == [[66, 70], [66, 70]]
            print(f"n={n} phase={p} shear, |y_time|={magnitude} up to 48/n^4: rejects {missed}")
    for n in (64, 256, 1024):
        peak = 0
        for p in range(3):
            read = letters(n, p, conserved=True)
            rows, cap, gain, missed = issued(n, markers, read)
            assert missed == [[], []]
            peak = max(peak, *(Q(abs(v), cap) for row in rows for v in row))
            model = ((1 - Q(1, n**2)) ** -2 - 1) / 2
            for r, j in product((0, 1), axes):
                for val in rows[66 + 4 * r + j]:
                    assert abs(Q(abs(val), gain) - int(j == p + 1) * model) <= Q(48, n**4)
            if n == 64:
                retention(n, p, Q(1), Q(1), True)
            if n == 1024:
                trial = letters(n, p, shear=True, conserved=True)
                shifted, _, _, failed = issued(n, markers, trial)
                for j in (66, 70):
                    for amount in shifted[j]:
                        assert abs(Q(abs(amount), gain) - Q(2 if p == 0 else 1, 16)) <= Q(48, n**4)
                        assert abs(amount) > cap
                print(f"conserved n={n}, phase={p}, shear rejects {failed}")
        print(f"conserved n={n} all phases pass, max/cap={float(peak):.9g}")
    criterion(markers)
    print("both rulers, both signs: M,G retention <=16/n^6, flat exact; S>=3")


if __name__ == "__main__":
    run()
