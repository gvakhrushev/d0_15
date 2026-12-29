"""Exact formal-word and multiscale checks for SPARSE_RU.md. No repository imports."""

from collections import Counter
from fractions import Fraction as Q
from itertools import permutations, product


def add(*p):
    return tuple(map(sum, zip(*p)))


def unit(i):
    return tuple((1 if i > 0 else -1) * (j == abs(i)) for j in range(1, 5))


origin = (0,) * 4


def path(x, *word):
    z = x
    out = Counter()
    for step in word:
        y = add(z, unit(step))
        out[min(z, y), abs(step)] += 1 if step > 0 else -1
        z = y
    return Counter({k: v for k, v in out.items() if v})


def linear(*rows):
    out = Counter()
    for sign, c in rows:
        for label, value in c.items():
            out[label] += sign * value
    return Counter({k: v for k, v in out.items() if v})


def S(x, i, j):
    return linear((1, path(x, i, j)), (1, path(x, -j, -i)))


def p(x, i):
    return path(x, i, i)


def verify(i, j):
    a, b = unit(i), unit(j)
    A, B = unit(-i), unit(-j)
    z = add(a, b)
    zbar = add(A, B)
    lhs1 = linear((1, S(origin, i, i)), (1, S(origin, j, j)))
    rhs1 = linear((1, S(origin, i, j)), (1, S(origin, j, i)), (1, S(z, -j, i)), (1, S(zbar, i, -j)))
    assert lhs1 == rhs1
    lhs3 = linear(
        (1, p(add(b, b), i)), (-1, p(origin, i)), (1, p(add(a, a), j)), (-1, p(origin, j))
    )
    rhs3 = linear((1, S(z, j, i)), (1, S(z, i, j)), (-1, S(z, j, -i)), (-1, S(z, -j, i)))
    assert lhs3 == rhs3
    for n in (1, 2, 3, 8):
        m = 2 * n
        terms = []

        def at(r, s):
            return tuple(r * x + s * y for x, y in zip(a, b))

        for r in range(n):
            for s in range(n):
                x = at(2 * r, 2 * s - m)
                terms.extend(
                    ((1, p(add(x, b, b), i)), (-1, p(x, i)), (1, p(add(x, a, a), j)), (-1, p(x, j)))
                )
        # The single tangential sum on each of the two edges in section 4.
        for k in range(n):
            terms.extend(
                (
                    (1, p(at(2 * k, -m), i)),
                    (-1, p(at(2 * k - m, -m), i)),
                    (1, p(at(m, 2 * k), j)),
                    (-1, p(at(m, 2 * k - m), j)),
                )
            )
        long = linear(
            (1, path(origin, *([i] * m + [j] * m))), (1, path(origin, *([-j] * m + [-i] * m)))
        )
        assert linear(*terms) == long


for i, j in permutations(range(1, 5), 2):
    for si, sj in product((-1, 1), repeat=2):
        verify(si * i, sj * j)
print(
    "48 signed orders: identities (1),(3), rectangle for m=2,4,6,16 verified in formal first order"
)


def bump(z):
    if z < 0:
        return -bump(-z)
    if z <= 1:
        return z
    if z >= 2:
        return Q(0)
    return (2 - z) ** 2 * (3 * z - 2)


def step(j):
    return Q(1, 4**j)


for levels in ((3, 6, 12, 24, 48, 96, 192, 384, 768), (3, 5, 9, 17, 33, 65, 129, 257, 513)):
    terms = []
    sign = 1
    total = 0
    for level, next_l in zip(levels, levels[1:]):
        j = level + 1
        H = step(j)
        a = min(Q(1), Q(2) ** (next_l - 2 * j))
        total += sign * a
        terms.append((a * sign, H, total))
        if total >= 1:
            sign = -1
        if total <= 0:
            sign = 1

    def value(t):
        return 1 + sum(s * H * bump(t / H) for s, H, partial in terms) / 16

    for s, H, partial in terms:
        assert (value(H) - value(0)) / H == partial / 16
        assert value(2 * H) - 2 * value(H) + value(0) == -s * H / 8
    for level in levels:
        h = step(level)
        for s, H, partial in terms:
            for centre in (0, H // h, 2 * H // h):
                for k in range(centre - 2, centre + 3):
                    a, b, c = (value((k + t) * h) for t in (-1, 0, 1))
                    assert abs(c - 2 * b + a) <= 2 * h * Q(1, 2**level)
                    assert (b * 4 ** (6 * level)).denominator == 1
    print("levels", levels, "16 times right slopes", *[str(t) for _, _, t in terms])
