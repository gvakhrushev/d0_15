"""Д8. Положительная разность без отклонения в метрическом уравнении."""

from functools import lru_cache
from itertools import product

import numpy as np
import sympy as sp

from check_record import identity, issued, matrix_reader, original, zero
from check_pressure import compact


def shear(n, parity):
    m = n**6

    @lru_cache(None)
    def read(position):
        v = identity(m)
        v[9] = (-1) ** ((position[1] // 2 + parity) % 2) * (m // (8 * n))
        return tuple(v)

    return read


def verify():
    markers = original.late_marker_table()
    eta = sp.diag(1, -1, -1, -1)
    unit = sp.eye(4)
    T = unit[:, 2] * unit[:, 1].T
    for n in [64, 256, 1024]:
        values = []
        for parity in [0, 1]:
            read = shear(n, parity)
            e = sp.Matrix(4, 4, read(zero)[:16]) / n**6
            sign = (-1) ** parity
            assert e == unit + sp.Rational(sign, 8 * n) * T
            inv = (e.T * eta * e).inv()
            rows, _, _, miss = issued(n, markers, read)
            assert not any(miss)
            assert all(not v for pair in rows for v in pair)
            M = matrix_reader(n, read)
            for a, i in product(range(2), range(4)):
                A = M(zero, a, ((i, 1),))
                full = M(zero, a, ((i, 1), (i, 1)))
                assert full == unit
                U = (A - unit) * n
                X = (U * inv - inv * U.T) / 2
                if i == 1:
                    assert X == sp.Rational(sign, 8) * (T - T.T)
                    assert (A + M(zero, a, ((i, -1),)) - 2 * unit)[2, 1] == -sp.Rational(
                        sign, 2 * n
                    )
                else:
                    assert X.is_zero_matrix
            values.append(sign)
        assert sum(values) == 0 and sum(v * v for v in values) == 2
        print("n", n, "296 exact zero differences, variance 1/64, peak meeting 1/(2n)")


def signed_pairs():
    rng = np.random.default_rng(44)
    base = (3, 2, 1, 2)
    B = np.zeros(base + (4, 4), dtype=object)
    scalar = np.zeros(base, dtype=object)
    X = rng.integers(-2, 3, size=(4,) + B.shape).astype(object)
    X = X - X.swapaxes(-1, -2)
    Y = rng.integers(-3, 4, size=base + (4,)).astype(object)
    count = int(np.prod(base))
    directions = 0
    for i, j in product(range(4), repeat=2):
        if i > j:
            continue
        D = np.zeros((4, 4), dtype=object)
        D[i, j] = D[j, i] = 1

        def q(A, Z):
            ang, _, _, inner = compact(D, B, scalar, A, Z)
            return ang + inner

        u = q(X, Y)
        mean_x = X.sum(axis=(1, 2, 3, 4), keepdims=True)
        mean_y = Y.sum(axis=(0, 1, 2, 3), keepdims=True)
        after = q(X * 0 + mean_x, Y * 0 + mean_y)
        total = 0
        for s in product(*(range(m) for m in base)):
            left = X - np.roll(X, s, axis=(1, 2, 3, 4))
            right = Y - np.roll(Y, s, axis=(0, 1, 2, 3))
            total += q(left, right)
        assert 2 * (u * count**2 - after) == count * total
        directions += int(bool(total))
        ones = X * 0
        ones[1, :, 0, :, :, 2, 1] = 1
        ones[1, :, 1, :, :, 2, 1] = -1
        ones -= ones.swapaxes(-1, -2).copy()
        assert not q(ones, Y * 0)
    assert directions > 0
    print(
        "10 directions, paired versus two separate readings,",
        directions,
        "nonzero. Shear null in all.",
    )


def negative():
    # (16 R²/c) X и (16 R²/c) Y на всех девяти остатках двух осей.
    size = (3, 3, 1, 1)
    b = np.zeros(size + (4, 4), dtype=object)
    phi = np.zeros(size, dtype=object)
    Y = np.zeros(size + (4,), dtype=object)
    X = np.zeros((4,) + b.shape, dtype=object)
    basis = np.eye(4, dtype=object)
    v = basis[0] - basis[1]
    for t, r in product(range(3), repeat=2):
        phase = (0, 1, -1)[(t + r) % 3]
        Y[t, r] = 48 * phase * v
        for i in (2, 3):
            X[i, t, r] = 3 * phase * (np.outer(basis[i], v) - np.outer(v, basis[i]))
    for i, j in product(range(4), repeat=2):
        if j < i:
            continue
        D = np.outer(basis[i], basis[j])
        D += D.T.copy()
        angle, vol, first, cross = compact(D, b, phi, X, Y)
        assert vol == first == 0
        assert angle * 64 == -3 * (v @ D @ v) * 16 * 9 * 16**2
        assert cross == 8 * angle
        assert 64 * (angle + cross) == -27 * (v @ D @ v) * 16 * 9 * 16**2
    print(
        "Negative null pressure on 10 directions. Angular -3/64 and coupled -24/64, total -27/64."
    )


if __name__ == "__main__":
    verify()
    signed_pairs()
    negative()
