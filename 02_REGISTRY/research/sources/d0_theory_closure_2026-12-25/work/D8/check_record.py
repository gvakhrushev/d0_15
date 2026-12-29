"""Д8. Старые целые показания, оплаченные знаки, хранение и нелинейные волны.

Исходные вычисления Ск21–23, Ск35, Ск43ч в репозитории не меняются.
Координаты x в вызываемом коде заданы в полушагах. Нумерация строк с 0.
"""

import sys
from fractions import Fraction as Q
from functools import lru_cache
from itertools import permutations, product
from math import isqrt
from pathlib import Path

import sympy as s

sources = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(sources / "d0_gr_2026-11-18" / "followups" / "2026-12-18"))
import check_gr_execution as original  # noqa: E402

zero = (0,) * 4
axes = range(4)
unit = s.eye(4)
generators = [s.Matrix(t.astype(int).tolist()) for t in original.scene.old.bases]


def add(x, i, a):
    return tuple(v + a * (j == i) for j, v in enumerate(x))


def identity(m):
    v = [0] * 74
    for i in (0, 5, 10, 15, 64, 65):
        v[i] = m
    return v


def issued(n, markers, read):
    m, t = n**6, n**12 * isqrt(n)
    slots = 16 * 192 * 3 * (16 * t) ** 3 * (n // 16) ** 4
    gain = 32 * (2 * t) ** 4 // n**8
    assert Q(slots, gain) == Q(9, 8 * isqrt(n))
    rows = original.issued_differences(n, read, markers, widths=(m, t))
    assert len(rows) == 74 and all(len(pair) == 2 for pair in rows)
    assert all(v % 16 == 0 for pair in rows for v in pair)
    missed = [[k for k, pair in enumerate(rows) if abs(pair[col]) > slots] for col in (0, 1)]
    return rows, slots, gain, missed


def dimension(n, markers):
    m = n**6
    passed = []
    for k in (-1, 0, 1, 2, 3, 4, 5):

        def read(x):
            v = identity(m)
            v[0] += x[1] * (m // (2 * n))
            v[5] -= k * x[0] * (m // (2 * n))
            v[64] += x[0] * (m // (2 * n))
            return tuple(v)

        rows, slots, gain, _ = issued(n, markers, read)
        for col in (0, 1):
            a, b = rows[66][col], rows[67][col]
            assert a == (3 - k) * b
            assert abs(b) * 4 == gain and abs(b) > slots
            assert (abs(a) <= slots) == (k == 3)
            assert Q(abs(b), slots) == Q(2 * isqrt(n), 9)
        if not any(rows[66]):
            passed.append(k)
    assert passed == [3]
    print(
        "dimension n=%d k=-1..5 both signs; sole pass 66 at k=3; 67/slots=%s"
        % (n, Q(abs(b), slots))
    )


def contrasts(n, markers):
    """Одна и та же строка y на двух калибровках. Оси не удаляются."""
    m = n**6
    for j in (1, 2, 3):
        for contrast in (False, True):

            def read(x):
                v = identity(m)
                for r in axes:
                    slope = (1 - 3 * (j == r)) if contrast else int(j == r)
                    v[5 * r] += slope * x[0] * (m // (2 * n))
                return tuple(v)

            rows, slots, gain, _ = issued(n, markers, read)
            target = 0 if contrast else gain // 4
            assert all(abs(amount) == target for amount in rows[66])
            assert (target <= slots) == contrast
    print("contrasts n=%d all j=1,2,3 both signs: row 66 fails then passes" % n)


def matrix_reader(n, read):
    """Восстановление угловой части по первоначальным целым буквам."""
    m = n**6

    @lru_cache(None)
    def node(x, a):
        data = read(x)
        e = s.Matrix(4, 4, list(data[:16])) / m
        return e * s.Rational(data[64 + a], m)

    @lru_cache(None)
    def edge(x, a, i, sign):
        data = read(add(x, i, sign))
        k = 16 + 24 * a + 6 * i
        omega = sum((gen * data[k + offset] for offset, gen in enumerate(generators)), s.zeros(4))
        q = sign * omega / (2 * m)
        y = add(x, i, 2 * sign)
        return node(x, a).inv() * (unit - q).inv() * (unit + q) * node(y, a)

    def word(x, a, path):
        out = unit
        for i, sign in path:
            out = out * edge(x, a, i, sign)
            x = add(x, i, 2 * sign)
        return out

    return word


def centered(word):
    peak = 0
    for a in (0, 1):
        for i, j in permutations(axes, 2):
            for b, c in product((-1, 1), repeat=2):
                w = ((i, b), (j, c))
                inv = ((j, -c), (i, -b))
                forward = word(zero, a, w)
                end = add(add(zero, i, 2 * b), j, 2 * c)
                assert forward * word(end, a, inv) == unit
                diff = forward + word(zero, a, inv) - 2 * unit
                peak = max(peak, *(abs(value) for value in diff))
    return Q(int(s.numer(peak)), int(s.denom(peak)))


def stored(coarse, fine):
    peak = 0
    for a, i, b in product((0, 1), axes, (-1, 1)):
        w = ((i, b),)
        diff = coarse(zero, a, w) - fine(zero, a, w * 4)
        peak = max(peak, *(abs(value) for value in diff))
    return Q(int(s.numer(peak)), int(s.denom(peak)))


def controls(n, markers):
    m = n**6

    def cusp(x):
        v = identity(m)
        v[0] += abs(x[0]) * (m // (2 * n))
        return tuple(v)

    def affine(x):
        v = identity(m)
        v[64] += x[0] * (m // (8 * n))
        return tuple(v)

    # Излом точно хранит также сдвиг (трапеции по каждую сторону оси).
    rows, slots, gain, missed = issued(n, markers, cusp)
    assert missed == [[], []]
    assert centered(matrix_reader(n, cusp)) == Q(2, n)
    print(
        "cusp n=%d all 148 pass; max/slots=%s; S/h=2"
        % (n, Q(max(abs(v) for pair in rows for v in pair), slots))
    )

    rows, slots, gain, missed = issued(n, markers, affine)
    assert missed == [[66], [66]]
    assert centered(matrix_reader(n, affine)) == 0
    assert {Q(abs(z), slots) for z in rows[66]} == {Q(isqrt(n), 6)}
    print("affine n=%d missed=66 both signs; S=0" % n)


def wave(n, markers, name):
    if name == "vacuum":
        read = original.mixed_wave(n, 0, 0)
    else:
        read = original.material_wave(n, [Q(1, 5), -Q(1, 7)], (0, 0, 0), name == "removed")
    rows, slots, gain, missed = issued(n, markers, read)
    if name == "vacuum":
        assert not any(v for pair in rows for v in pair)
    assert missed == ([[1, 5]] * 2 if name == "removed" else [[], []])
    word = matrix_reader(n, read)
    peak = centered(word)
    assert 0 < peak * n**2 < 64
    print("%s n=%d missed=%s both signs; 0<S/h^2<64" % (name, n, missed[0]))
    return word


def check():
    markers = original.late_marker_table()
    for n in (64, 256):
        dimension(n, markers)
        contrasts(n, markers)
        controls(n, markers)
    for name in ("vacuum", "material", "removed"):
        old, new = [wave(n, markers, name) for n in (64, 256)]
        assert stored(old, new) * 64**2 < 64
    print("straight products 1:4 checked on both rulers and both orientations")


if __name__ == "__main__":
    check()
