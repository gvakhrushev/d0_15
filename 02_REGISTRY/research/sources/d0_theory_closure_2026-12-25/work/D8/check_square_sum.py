"""Д8. Градиентная часть на решётке, правая часть (17) RAYS.
Проверка через все слова, без частотного ограничения.
"""

from itertools import combinations_with_replacement
import numpy as np

from check_pressure import axes, direct, compact, difference, shift_sum, shift, transpose


def dual(y):
    div = sum(difference(y[..., i], i) for i in axes)

    def smooth(v, i):
        return 2 * v + shift_sum(v, i)

    result = np.zeros(y.shape + (4,), dtype=object)
    for i in axes:
        t = smooth(y[..., i], i)
        for j in axes:
            result[..., j, i] = difference(t, j)
        result[..., i, i] -= smooth(div, i)
    return result  # 8 R(y)


def check():
    seed = np.random.default_rng(94741)
    hits = 0
    for shape in [(2, 2, 2, 2), (3, 4, 2, 5), (1, 4, 3, 1), (5, 3, 2, 3)]:

        def array(*extra):
            return seed.integers(-2, 3, size=shape + extra).astype(object)

        A = array(4, 4)
        Z = A - transpose(A)
        Y = array(4)
        internal = dual(Y)
        P = np.zeros(shape, dtype=object)
        X = [shift(Z, i) - Z for i in axes]
        zero = [t * 0 for t in X]
        B = array(4, 4)
        for i, j in combinations_with_replacement(axes, 2):
            L = np.zeros((4, 4), dtype=object)
            L[i, j] = L[j, i] = 1
            y = direct(L, B, P, X, Y)
            assert compact(L, B, P, X, Y) == y
            assert y[0] == y[1] == 0
            assert y[2] == -2 * (B * internal).sum()
            assert y[3] == -2 * ((Z @ L) * internal).sum()
            assert direct(L, Z @ L, P, zero, Y)[2] == y[3]
            hits += 1
        if shape == (2, 2, 2, 2):
            assert not np.any(internal)
        else:
            assert np.any(internal)
    print(f"48 words, frame and gradient rotations have identical dual terms: {hits} exact cases")


if __name__ == "__main__":
    check()
