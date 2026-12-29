"""SIX_FLUX §§3,6. Signed paths with arbitrary weights and a full amplitude on old answers."""

from fractions import Fraction as Q
from itertools import permutations, product
from functools import lru_cache
from random import Random
from issued_rows import original, identity, issued

axes = range(4)
origin = (0,) * 4
pairs = list(permutations(axes, 2))


def move(x, i, u):
    return tuple(v + u * (k == i) for k, v in enumerate(x))


def signed(q, Y, X):
    total = 0
    for i, j in pairs:
        for s, t in product((-1, 1), repeat=2):
            x = origin
            for a, u in ((i, s), (j, t), (i, -s), (j, -t)):
                z = move(x, a, u)
                for end in (x, z):
                    for k in axes:
                        total += (
                            s * t * u * q[end] * end[k] * (X[k][i][a] * Y[j] - X[k][j][a] * Y[i])
                        )
                x = z
            assert x == origin
    return Q(total, 64)


def simplified(q, Y, X):
    linear = 0
    cross = 0
    for i, j in pairs:
        g = [[q[move(move(origin, i, s), j, t)] for t in (-1, 0, 1)] for s in (-1, 1)]
        w = Q(sum(a + 2 * b + c for a, b, c in g), 8)
        d = Q(g[0][0] - g[1][0] - g[0][2] + g[1][2], 8)
        linear += w * (X[i][i][j] * Y[j] - X[i][j][j] * Y[i])
        cross += d * (X[j][i][j] * Y[j] - X[j][j][j] * Y[i])
    return Q(linear, 4), Q(cross, 4)


def verify():
    rng = Random(68192)
    n = 0

    def value():
        return rng.randint(-11, 11)

    for index in range(96):
        X = [[[value() for _ in axes] for _ in axes] for _ in axes]
        Y = [value() for _ in axes]
        if index < 32:
            q = {x: 16 + (-1) ** (sum(x) % 2) * 3 for x in product((-1, 0, 1), repeat=4)}
        elif index < 64:
            q = {x: 16 + (-1) ** (x[0] % 2) * 3 for x in product((-1, 0, 1), repeat=4)}
        else:
            q = {x: 16 + value() for x in product((-1, 0, 1), repeat=4)}
        lin, c = simplified(q, Y, X)
        assert signed(q, Y, X) == lin + c
        if index < 64:
            assert c == 0
            same = signed(dict.fromkeys(q, 16), Y, X)
            if index < 32:
                assert same == lin
            elif same != lin:
                n += 1
    assert n > 0
    print(
        "96 exact 48-loop insertions, full alternating mode invisible,",
        n,
        "one-axis modes distinguished.",
    )


def records(j, markers):
    n = 4**j
    m = n**6
    count = 0
    for k, phase in product((n // 32, n // 16, 3 * n // 32), (-1, 1)):

        @lru_cache(None)
        def read(x):
            p = identity(m)
            sign = phase * (-1) ** (sum(y // 2 for y in x) % 2)
            a = Q(1, 8) + Q(k + x[0] // 2, 4 * n)
            u = 1 + sign * a
            assert (m * u).denominator == 1
            p[64] = p[65] = int(m * u)
            return tuple(p)

        rows, slots, gain, missed = issued(n, markers, read)
        assert not any(missed) and 0 < slots < gain
        assert all(d == 0 for pair in rows for d in pair)
        count += 2 * len(rows)
        o = read(origin)[64]
        assert read((0, 2, 0, 0))[64] + o == 2 * m
        assert abs(read((2, 0, 0, 0))[64] + o - 2 * m) * 4 * n == m
        assert abs(o - m) * 8 >= m
    print(
        f"n={n}: {count} exact zero signed differences; two equal marked units, nonvanishing contrast."
    )


if __name__ == "__main__":
    verify()
    table = original.late_marker_table()
    for j in (3, 4, 5):
        records(j, table)
