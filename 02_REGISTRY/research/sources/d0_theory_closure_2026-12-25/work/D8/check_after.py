"""Д8. После утраты считаем все направления по сохранённым именам до и после сжатия."""

from fractions import Fraction as Q
from itertools import product

from check_words import mul
from check_golden import matchings


def check_group(n, z, times):
    names = list(range(n))
    others = [q for q in names if q not in (0, z)]
    assert all(
        times(x, times(y, u)) == times(times(x, y), u) for x, y, u in product(names, repeat=3)
    )
    inv = [next(y for y in names if times(x, y) == 0) for x in names]

    def full(a, c, d):
        return times(times(c, inv[a]), d)

    def compressed(a, c, d):
        t = full(a, c, d)
        return t if t != full(a, d, c) else None

    words = [(full(0, q, d), full(q, 0, d)) for q in others for d in names]
    assert any(compressed(0, c, d) is not None for c, d in product(names, repeat=2))
    assert all(compressed(0, q, 0) is compressed(q, 0, 0) is None for q in others)
    best = 1
    maximizers = []
    for bit in product(range(2), repeat=n):
        equal = sum(bit[x] == bit[y] for x, y in words)
        assert equal == sum(bit[d] == bit[times(times(q, q), d)] for q in others for d in names)
        if equal <= best * 2 * len(words):
            if equal < best * 2 * len(words):
                maximizers = []
            best = Q(equal, 2 * len(words))
            maximizers.append(bit)
    if n == 8:
        assert best == 0 and len(maximizers) == 16
        assert all(full(0, q, 0) != full(q, 0, 0) for q in others)
        valid = []
        for bar in matchings(others):
            count = sum(compressed(0, q, bar[q]) is None for q in others)
            if count >= 4:
                valid.append(bar)
        assert len(valid) == 1 and all(valid[0][q] == q ^ z for q in others)
        print(
            "Q8: 48 double readings, 16 exact bits, one surviving pairing, loss flags both zero at D=1"
        )
    else:
        assert n == 12 and best == Q(1, 15)
        states = [(2, 0), (1, 1), (-1, 1), (-2, 0), (-1, -1), (1, -1)]
        distances = []
        for x, y in words:
            a, b = states[x % 6]
            c, d = states[y % 6]
            distances.append((a - c) ** 2 + 3 * (b - d) ** 2)
        assert distances.count(16) == 72 and distances.count(12) == 48
        # Twice the error is one minus the mean norm of the Bloch difference / 2.
        constant = (1 - Q(distances.count(16), len(words))) / 2
        root = -Q(distances.count(12), len(words)) / 4
        assert (constant, root) == (Q(1, 5), -Q(1, 10))
        print(
            f"Dic3: 120 double readings, optimum {best}, attaining bits {len(maximizers)}, qubit (2-sqrt(3))/10"
        )


def dic(x, y):
    j, i = divmod(x, 6)
    t, k = divmod(y, 6)
    return (i + (-1) ** j * k + 3 * j * t) % 6 + 6 * (j ^ t)


if __name__ == "__main__":
    # sqrt(7/8) < (3 + sqrt(3))/5 by two squarings, with both sides positive.
    assert 0 < Q(7, 8) * 25 - 12 and (Q(7, 8) * 25 - 12) ** 2 < 36 * 3
    check_group(8, 4, mul)
    check_group(12, 3, dic)
