"""Exact sign links on any even refinement; use the original 148 paid differences.
python3 -B check_diagonal_counter.py
"""

from fractions import Fraction as Rat
from functools import lru_cache
from itertools import product, combinations
from math import prod
import sympy as S
from check_record import generators, issued, original, zero

markers = original.late_marker_table()
eye = S.eye(4)
eta = S.diag(1, -1, -1, -1)
K = 2 * S.Matrix([[0, 0, 0, 0], [0, 0, 1, -1], [0, -1, 0, 1], [0, 1, -1, 0]])
C = (eye - K / 2).inv() * (eye + K / 2)
assert C.T * eta * C == eta and C.det() == 1 and max(abs(t) for t in C) == 1
assert all(t.is_integer for t in C)
axes = range(4)
nxt = (1, 2, 3, 1)
D = [S.diag(*[-1 if j in (i, nxt[i]) else 1 for j in axes]) for i in axes]
D[0] = -D[0]


@lru_cache(None)
def read_k(a, b, i, changed):
    sign = eye if changed else D[i]
    R = C**a * sign * C ** (-b)
    assert a != b and R**3 == eye and (R + eye).det() == 4
    W = 2 * (R - eye) * (R + eye).inv()
    assert (eye - W / 2).inv() * (eye + W / 2) == R
    assert W == 2 * (R - R**2) and (eye + W / 2).det() == (eye - W / 2).det() == 4
    assert W.T * eta == -eta * W
    assert all(v.is_integer and abs(v) <= 2 for v in W)
    coef = tuple(int(W[i, j] if i == 0 else -W[i, j]) for i, j in combinations(axes, 2))
    assert sum((v * gen for v, gen in zip(coef, generators)), S.zeros(4)) == W
    return coef


def change(seq, n0, x, i):
    if len(seq) == 0:
        return False
    b = seq[-1]
    if any(z % b for j, z in enumerate(x) if j != i):
        return False
    r = x[i] % b
    return r == 1 or (r == 0 and change(seq[:-1], n0, tuple(z // b for z in x), i))


@lru_cache(None)
def colour1(seq, x):
    if not seq:
        return x % 3
    m = seq[-1]
    q, r = divmod(x, m)
    a = colour1(seq[:-1], q)
    if not r:
        return a
    b = colour1(seq[:-1], q + 1)
    assert a != b
    return (2 * a - b) % 3 if r == m - 1 else (b if r % 2 else a)


def colour(seq, z):
    return sum(colour1(seq, x) for x in z) % 3


def bump(z, i):
    return tuple(x + int(i == j) for j, x in enumerate(z))


def field(n0, seq, site):
    n = n0 * prod(seq)
    m = n**6

    @lru_cache(None)
    def get(x):
        z = tuple(nj + int(t) // 2 for nj, t in zip(site, x))
        a = colour(seq, z)
        data = [0] * 74
        data[64] = data[65] = m
        if any(int(t) % 2 for t in x):
            i = next(i for i, t in enumerate(x) if int(t) % 2)
            b = colour(seq, bump(z, i))
            zc = change(seq, n0, z, i)
            for shift in [16 + 6 * i, 40 + 6 * i]:
                data[shift : shift + 6] = [v * m for v in read_k(a, b, i, zc)]
        else:
            diag = S.diag(1, 1 + S.Rational(z[0], n) ** 2, 1, 1)
            E = C**a * diag * m
            assert all(v.is_integer and abs(v) < 7 * m for v in E)
            data[:16] = [int(v) for v in E]
        return tuple(data)

    return get


def test_original(n0, seq, site):
    n = n0 * prod(seq)
    rows, slots, gain, bad = issued(n, markers, field(n0, seq, site))
    assert bad == [[], []]
    return Rat(max(abs(v) for row in rows for v in row), slots)


def altered(n0, seq):
    n = n0 * prod(seq)
    f = field(n0, seq, zero)

    def read(x):
        v = list(f(x))
        if tuple(x) == (1, 0, 0, 0):
            v[16] += n**6 // 16
        return tuple(v)

    return issued(n, markers, read)[-1]


if __name__ == "__main__":
    for a, b, i, q in product(range(3), range(3), axes, (False, True)):
        if a != b:
            read_k(a, b, i, q)
    for seq, m in (((), 4), ((4,), 4), ((4, 4), 36), ((4, 4, 36), 64)):
        n0 = 16
        fine = seq + (m,)
        for site in product(range(-2, 3), repeat=4):
            assert colour(seq, site) == colour(fine, tuple(m * x for x in site))
            for i in axes:
                first = tuple(m * x for x in site)
                assert colour(seq, bump(site, i)) == colour(fine, bump(first, i))
                target = change(seq, n0, site, i)
                assert target == change(fine, n0, first, i)
                count = sum(
                    change(
                        fine, n0, tuple(m * x + (k if j == i else 0) for j, x in enumerate(site)), i
                    )
                    for k in range(m)
                )
                assert count == 1 + int(target)
                assert (m - count) % 2 == int(not target)
    for seq in ((4,), (4, 4), (4, 4, 36)):
        for x in product(range(-2, 5), repeat=4):
            for i, j in combinations(axes, 2):
                assert (
                    sum(
                        change(seq, 16, z, axis)
                        for z, axis in ((x, i), (x, j), (bump(x, i), j), (bump(x, j), i))
                    )
                    <= 1
                )
    print(
        "48 Cayley charts, stored frame, original angles, products, no adjacent defects on a face passed.",
        flush=True,
    )
    for n0, seq in ((16, (4,)), (16, (4, 4)), (16, (4, 4, 36)), (16, (4,) * 44)):
        peaks = []
        for i in axes:
            site = tuple(int(j == i) for j in axes)
            assert change(seq, n0, site, i)
            peaks.append(test_original(n0, seq, site))
        for site in [(0, 0, 0, 0), (2, 0, 1, 0), (7, 1, 1, 0), (n0 * prod(seq) // 4 + 1, 0, 0, 0)]:
            peaks.append(test_original(n0, seq, site))

        assert len(peaks) == 8 and max(peaks) < Rat(1, 75000000)
        print(n0 * prod(seq), "8 stars, 1184 signed probes, peak < 1/75000000 of threshold")
    bad = altered(16, (4, 4))
    assert bad == [[25, 26, 27, 31, 32, 33, 39]] * 2
    print("one angle altered", bad)
