"""Д8. Все вещественные коэффициенты (14) с точностью до переноса суммы.

Метки переменных с ненулевым сдвигом не отождествляются.
Учтены только перенос обеих букв вместе, косость X и симметрия H.
"""

from collections import Counter
from itertools import permutations, product

axes = range(4)
pairs = tuple(product(axes, repeat=2))
zero = (0, 0, 0, 0)


def move(p, i, sign):
    return tuple(x + sign * (i == j) for j, x in enumerate(p))


def x(slot_axis, i, j, p):
    return (int(i < j) - int(i > j), ("X", slot_axis, min(i, j), max(i, j)), p)


def y(i):
    return (1, ("Y", i), zero)


def b(i, j, p=zero):
    return (1, ("B", i, j), p)


def scalar(p):
    return (1, ("p",), p)


def add(Q, coef, row, col, h=(-1, -1)):
    v, a, p = row
    w, d, q = col
    coef *= v * w
    if not coef:
        return
    shift = tuple(j - i for i, j in zip(p, q))
    opposite = tuple(-t for t in shift)
    if d < a or d == a and opposite < shift:
        a, d, shift = d, a, opposite
    Q[(a, d, shift, tuple(sorted(h)))] += coef


def angular(Q, weight, i, j, prev, side):
    axis, s, pos = side
    for r, u, loc in prev:
        for a, c in pairs:
            add(Q, 2 * weight * s * u, x(r, i, a, loc), x(axis, c, j, pos), (a, c))
    for a in axes:
        add(Q, 2 * weight * s, b(a, a), x(axis, i, j, pos))
        add(Q, -2 * weight * s, b(i, a), x(axis, a, j, pos))
        add(Q, -2 * weight * s, b(j, a), x(axis, i, a, pos))


def shift(Q, weight, i, j, side, start, end):
    axis, s, pos = side
    for loc in (start, end):
        add(Q, weight * s, b(i, axis, loc), y(j))
        if i == axis:
            add(Q, weight * s, scalar(loc), y(j))
    for a, c in pairs:
        add(Q, -weight * s * (start[c] + end[c]), x(axis, i, a, pos), y(j), (a, c))


def direct(drop=False):
    Q = Counter()
    for i, j in permutations(axes, 2):
        for a, c in product((-1, 1), repeat=2):
            if drop and (i, j, a, c) == (0, 1, 1, -1):
                continue
            prev = []
            start = zero
            for axis, s in ((i, a), (j, c), (i, -a), (j, -c)):
                end = move(start, axis, s)
                side = (axis, s, start if s == 1 else end)
                for u, v, sign in ((i, j, 1), (j, i, -1)):
                    angular(Q, sign * a * c, u, v, prev, side)
                    shift(Q, sign * a * c, u, v, side, start, end)
                prev.append(side)
                start = end
            assert start == zero
    return {k: v for k, v in Q.items() if v}


def compact(drop=False):
    Q = Counter()
    for i, j in pairs:
        for a, c in pairs:
            for r, s in product((0, -1), repeat=2):
                add(Q, 4, x(i, i, a, move(zero, i, r)), x(j, c, j, move(zero, j, s)), (a, c))
                add(Q, -4, x(j, i, a, move(zero, j, s)), x(i, c, j, move(zero, i, r)), (a, c))
        for u, v in product((1, -1), (0, -1)):
            pos = move(move(zero, i, u), j, v)
            for a in axes:
                add(Q, 8 * u, b(a, a), x(j, i, j, pos))
                add(Q, -8 * u, b(i, a), x(j, a, j, pos))
                add(Q, -8 * u, b(j, a), x(j, i, a, pos))
                add(Q, 4, x(j, j, a, pos), y(i), (a, i))
                add(Q, -4, x(j, i, a, pos), y(j), (a, i))
                if not drop:
                    coeff = -2 * u * (1 + 2 * v)
                    add(Q, coeff, x(j, i, a, pos), y(j), (a, j))
                    add(Q, -coeff, x(j, j, a, pos), y(i), (a, j))
        for u, v in product((1, -1), (0, 0, 1, -1)):
            pos = move(move(zero, i, u), j, v)
            neg = move(move(zero, j, u), i, v)
            add(Q, 2 * u, b(i, j, pos), y(j))
            if i == j:
                add(Q, 2 * u, scalar(pos), y(j))
            add(Q, -2 * u, b(i, i, neg), y(j))
            add(Q, -2 * u, scalar(neg), y(j))
    return {k: v for k, v in Q.items() if v}


def check():
    left, right = direct(), compact()
    assert left == right, list(set(left.items()) ^ set(right.items()))[:5]
    assert direct(True) != right
    assert compact(True) != left
    counts = Counter(a[0] + d[0] for a, d, _, _ in left)
    print("48 words, all coefficients over Z (times 16), net nonzero", len(left))
    print("XX, BX, BY, Yp, XY:", *(counts[k] for k in ["XX", "BX", "BY", "Yp", "XY"]))
    print("controls: missing word or missing pole term both detected")


if __name__ == "__main__":
    check()
