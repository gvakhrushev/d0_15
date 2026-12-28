"""Д18. Строка логарифма, пространственный фильтр и скачок времени."""
from collections import defaultdict
from fractions import Fraction as Q
from itertools import product, permutations


AXES = tuple(range(4))
ZERO = (0, 0, 0, 0)


def move(x, axis, sign):
    return tuple(z + sign * (i == axis) for i, z in enumerate(x))


def compact(values):
    return {k: v for k, v in values.items() if v}


def flux():
    # h = 1. Два индекса у коэффициента задают номер Y и узел пробы.
    from_paths = defaultdict(Q)
    from_formula = defaultdict(Q)
    words = 0
    for i, j in permutations(AXES, 2):
        for sigma, tau in product((-1, 1), repeat=2):
            x = ZERO
            for axis, sign in ((i, sigma), (j, tau), (i, -sigma), (j, -tau)):
                y = move(x, axis, sign)
                other = j if axis == i else i
                cross = 1 if axis == i else -1
                coeff = Q(sigma * tau * sign * cross, 64)
                for b in (x, y):
                    from_paths[other, b] += coeff
                    from_paths[other, ZERO] -= coeff
                x = y
            assert x == ZERO
            words += 1
        for offset, weight in ((-1, 1), (0, 2), (1, 1)):
            for sign in (-1, 1):
                b = move(move(ZERO, i, offset), j, sign)
                from_formula[j, b] -= Q(weight * sign, 32)
    assert words == 48
    assert compact(from_paths) == compact(from_formula)
    for i, j in product(AXES, repeat=2):
        moment = sum(w * x[j] for (other, x), w in from_paths.items() if i == other)
        assert moment == -Q(3, 4) * (i == j)
    print(f"Loop flux: {words} signed ordered words, {len(compact(from_paths))} nonzero coefficients, first moments -3I/4.")


def jump():
    for n in (1, 2, 3, 11, 97):
        def test(t):
            return Q(n - t, n) if 0 <= t < n else Q(0)
        got = {t: (test(t + 1) - test(t - 1)) / 2 for t in range(-2, n + 2)}
        expected = defaultdict(Q)
        expected[-1] = expected[0] = Q(1, 2)
        for k in range(n):
            expected[k] -= Q(1, 2*n)
            expected[k + 1] -= Q(1, 2*n)
        assert compact(got) == compact(expected)
        assert sum(map(abs, got.values())) <= 2
        assert sum(got.values()) == 0
    print("Temporal jump: endpoint weights 1/2 and trapezoid average exact.")


def spatial():
    factors = ([1, 1], [3, -2, 3])
    first = [sum(a * b for i, a in enumerate(factors[0]) for j, b in enumerate(factors[1]) if i+j == k) for k in range(4)]
    assert first == [3, 1, 1, 3]
    weights = {(i,j,k): Q(x,32) for i,x in enumerate(first) for j,k in product(range(2),repeat=2)}
    assert len(weights) == 16 and sum(weights.values()) == 1
    for i in range(3):
        assert sum(w*(-1)**p[i] for p,w in weights.items()) == 0
    assert 3 * 2 * Q(1, 3) - 2 == 0
    signals = {(p, a, loop, col, change)
               for p in weights for a in (0, 15)
               for loop, col in (((1,2),1), ((1,2),2), ((1,3),3))
               for change in (0, 1)}
    assert len(signals) == 192
    assert all(col in loop and 0 not in loop for _, _, loop, col, _ in signals)
    print("16 sites, 192 readings, every column used by its spatial loop.")


if __name__ == "__main__":
    flux()
    jump()
    spatial()
