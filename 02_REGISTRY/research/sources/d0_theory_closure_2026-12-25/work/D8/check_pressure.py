"""Д8. Проверка вклада переменных углов без наблюдения аффинного сдвига.

Из каталога Д8 запустить python3 -B check_pressure.py.
"""

import sys
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations, permutations, product

import numpy as np

import check_stored_wave as stored
from check_record import identity, issued, original, matrix_reader, stored as stored_edges

axes = range(4)
E = np.eye(4, dtype=np.int64)


def shift(F, i, sign=1):
    return np.roll(F, -sign, axis=i)


def at(F, p):
    return np.roll(F, tuple(-v for v in p), axis=(0, 1, 2, 3))


def difference(F, i):
    return shift(F, i) - shift(F, i, -1)


def shift_sum(F, i):
    return shift(F, i) + shift(F, i, -1)


def trace(A):
    return A.trace(axis1=-2, axis2=-1)


def transpose(A):
    return A.swapaxes(-1, -2)


def mixed(A, X):
    return trace(A)[..., None, None] * X - A @ X - X @ transpose(A)


def direct(H, B, p, X, Y):
    """16 раз P,A,J1,J2 после снятия rho/4. Буквы X с двумя верхними индексами."""
    A = B + p[..., None, None] * E
    P = M = J1 = J2 = 0
    for i, j in permutations(axes, 2):
        for u, v in product((1, -1), repeat=2):
            pos = np.zeros(4, dtype=int)
            T = np.zeros_like(B)
            C = np.zeros_like(B)
            D = np.zeros_like(Y)
            R = np.zeros_like(Y)
            for slot_axis, s in ((i, u), (j, v), (i, -u), (j, -v)):
                end = pos + s * E[slot_axis]
                X0 = s * at(X[slot_axis], pos if s > 0 else end)
                C += T @ H @ X0
                T += X0
                D += s * (at(A, pos) + at(A, end))[..., :, slot_axis]
                R -= (X0 @ H) @ (pos + end)
                pos = end
            L = mixed(B, T)
            P += 2 * u * v * (C[..., i, j] - C[..., j, i]).sum()
            M += 2 * u * v * (L[..., i, j] - L[..., j, i]).sum()
            J1 += u * v * (D[..., i] * Y[..., j] - D[..., j] * Y[..., i]).sum()
            J2 += u * v * (R[..., i] * Y[..., j] - R[..., j] * Y[..., i]).sum()
    return tuple(map(int, (P, M, J1, J2)))


def compact(H, B, p, X, Y):
    A = B + p[..., None, None] * E
    bars = [X[i] + shift(X[i], i, -1) for i in axes]
    P = M = J1 = J2 = 0
    for i, j in product(axes, repeat=2):
        P += 4 * (bars[i] @ H @ bars[j] - bars[j] @ H @ bars[i])[..., i, j].sum()
        M += 8 * mixed(B, difference(bars[j], i))[..., i, j].sum()
        J1 += 2 * (difference(2 * A + shift_sum(A, j), i)[..., i, j] * Y[..., j]).sum()
        J1 -= 2 * (difference(2 * A + shift_sum(A, i), j)[..., i, i] * Y[..., j]).sum()
        F = shift_sum(bars[j], i) @ H
        D = difference(X[j] - shift(X[j], j, -1), i) @ H
        J2 += 4 * (F[..., j, i] * Y[..., i] - F[..., i, i] * Y[..., j]).sum()
        J2 -= 2 * (D[..., i, j] * Y[..., j] - D[..., j, j] * Y[..., i]).sum()
    return tuple(map(int, (P, M, J1, J2)))


def compare():
    rng = np.random.default_rng(140)
    cases = 0
    for shape in [(2, 2, 2, 2), (1, 1, 4, 1), (3, 4, 2, 5), (4, 3, 3, 3)]:
        for _ in range(2):
            B = rng.integers(-2, 3, size=shape + (4, 4), dtype=np.int64)
            p = rng.integers(-2, 3, size=shape, dtype=np.int64)
            X = rng.integers(-2, 3, size=(4,) + B.shape, dtype=np.int64)
            X = X - transpose(X)
            Y = rng.integers(-2, 3, size=shape + (4,), dtype=np.int64)
            for i, j in combinations(range(5), 2):
                k = j - 1
                H = np.outer(E[i], E[k])
                if i != k:
                    H += H.T
                a = direct(H, B, p, X, Y)
                b = compact(H, B, p, X, Y)
                assert a == b, (shape, i, k, a, b)
                cases += 1
    print("48 words, exact P, A, J1, J2, including poles and time edges:", cases)


def transverse():
    # Вещественное проверяемое поле, R=1, c=-1/10. Воспроизведём форму из M,g.
    Ginv5 = np.diag([0, 1, -5, -5])
    Ginv5[0, 1] = Ginv5[1, 0] = 5
    for parity in (0, 1):
        a, b, angle = stored.fields(parity)
        # Среднее DB и угол. Единичный переменный репер E0 снизу
        # сокращается у N и у поправок из строк 2,3.
        for i in (2, 3):
            angle[..., i, :, :] -= stored.N[i]
        db = np.stack([shift(a + b, i) - a - b for i in axes])
        U = db + np.moveaxis(angle, -3, 0)
        X = U @ Ginv5
        X10 = X - transpose(X)
        zeros = np.zeros_like(a)
        col = []
        for i, j in combinations(range(5), 2):
            k = j - 1
            H = np.outer(E[i], E[k])
            if i != k:
                H += H.T
            P, A, J1, J2 = compact(H, zeros, zeros[..., 0, 0], X10, zeros[..., 0])
            value = Q(P, 1600 * int(np.prod(stored.shape)))
            col.append(value)
            assert value == (4 if i == k == 1 else 0), (i, k, value)
            assert A == J1 == J2 == 0
        print("stored with masks, parity", parity, "upper tensor", *col)


def move(p, i, s):
    return tuple(u + s * (i == slot_axis) for slot_axis, u in enumerate(p))


@lru_cache(None)
def phi(j, p):
    if tuple(v % 4 for v in p) == (1, 2, 2):
        return Q(1, 4**j)
    for i, sign in product(range(3), (-1, 1)):
        q = move(p, i, -sign)
        if all(v % 4 == 0 for v in q):
            return sign * shear(j - 1, tuple(v // 4 for v in q), i)
    return Q(0)


@lru_cache(None)
def shear(j, p, i):
    if not j:
        return Q(0)
    return (phi(j, move(p, i, 1)) - phi(j, move(p, i, -1))) / 2


def star(j, center):
    m = 4 ** (6 * j)

    @lru_cache(None)
    def read(x):
        data = identity(m)
        p = tuple(u + r // 2 for u, r in zip(center, x[1:]))
        for i in range(3):
            v = m * shear(j, p, i)
            assert v.denominator == 1
            data[1 + i] = int(v)
        return tuple(data)

    return read


def flat():
    marks = original.late_marker_table()
    mass = Q(0)
    for j in (1, 2, 3):
        n = 4**j
        new_mass = (
            sum(
                shear(j, p, i) ** 2
                for p in product(range(n), repeat=3)
                if sum(p) % 2 == 0
                for i in range(3)
            )
            / n
        )
        assert new_mass == Q(7, 8) * mass + Q(3, 128)
        mass = new_mass
    print("flat, volume times squared shear/h, j=3:", mass)
    for j in (3, 5, 8):
        n = 4**j
        for center in [(1, 2, 2), (2, 2, 2), (8, 8, 8), (22, 36, 2)]:
            target = tuple(4 * r for r in center)
            read, fine = star(j, center), star(j + 1, target)
            assert stored_edges(matrix_reader(n, read), matrix_reader(4 * n, fine)) == 0
            rows, slots, _, missed = issued(n, marks, read)
            assert missed == [[], []] and len(rows) == 74
            for i in range(3):
                ps = [shear(j + 1, move(target, i, r), i) for r in range(5)]
                assert ps[0] == shear(j, center, i)
                assert ps[4] == shear(j, move(center, i, 1), i)
                old_sum = 4 * n * (2 * sum(ps[1:4]) - 3 * (ps[0] + ps[4]))
                assert old_sum == -16 * n * (ps[0] + ps[4])
                if center == (1, 2, 2):
                    assert old_sum == 8
        print("flat, j", j, "exact storage, 4 x 148 signs, shifts at seed 8,8,8")
    phi.cache_clear()
    shear.cache_clear()


if __name__ == "__main__":
    compare()
    transverse()
    flat()
    if "--stored" in sys.argv:
        stored.check()
