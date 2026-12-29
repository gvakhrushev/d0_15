"""Д4. Точные решётки для обеих границ и проверки формул Dini."""

from fractions import Fraction as F
from itertools import combinations, product
from collections import Counter


def test_lines():
    # Никакой гладкости в периодической таблице.
    b = (1, 8, 2, -3, -4, 5, 0, 4, 3, 7, 0, -6, 1, 12)
    n = len(b)
    count = Counter()
    steps = 0
    for u in product((-1, 0, 1), repeat=3):
        if not any(u) or next(v for v in u if v) != 1:
            continue
        o = u + (0,)
        nonzero = 0
        for x in range(n):
            for i, j in combinations(range(3), 2):
                a = (b[(x + u[i]) % n] - b[(x - u[i]) % n]) * u[j]
                c = (b[(x + u[j]) % n] - b[(x - u[j]) % n]) * u[i]
                assert a == c
                k = 3 - i - j
                z = u[k] * (
                    b[(x + u[i]) % n]
                    + b[(x - u[i]) % n]
                    - b[(x + u[j]) % n]
                    - b[(x - u[j]) % n]
                )
                nonzero += z != 0
            for i, j in combinations(range(4), 2):
                for r, t, rev in product((-1, 1), (-1, 1), (0, 1)):
                    path = [r * o[i], t * o[j], -r * o[i], -t * o[j]]
                    if rev:
                        path = [-v for v in path[::-1]]
                    y = x
                    total = 0
                    for v in path:
                        total += v * (b[y % n] + b[(y + v) % n])
                        y += v
                    assert y == x and total == 0
                    steps += 1
        f = sum(v * v for v in u)
        assert (nonzero > 0) == (f == 2)
        count[f] += 1
    print("lines by active coordinates", sorted(count.items()), "two orders", steps)


def bounds():
    m = 6
    # Сумма 1/k^2 меньше 2. Младшая частота ограничена через 2*pi < 7.
    # Нижняя оценка (2/m^2 - 14*2^(-2^(m-1)-1)) >= 1/m^2.
    assert 14 * m * m < 2 ** (2 ** (m - 1) + 1)
    assert F((m + 1) ** 2, m * m) < 2
    for m in (6, 10, 16, 25, 40):
        lmax = 2 ** (m - 1) - 1
        assert 7 * lmax <= 4 * (2**m + 1)
        print("block", m, "guaranteed sum / epsilon >=", F(2 ** (m - 2), m * m))
    k = F(1, 16)
    assert 1 - F(7, 4) / 2 - k > 0
    assert F(3, 4) - k > 0 and F(1, 2) - 2 * k > 0
    print("coarse, fine, scalar margins", F(1, 8) - k, F(3, 4) - k, F(1, 2) - 2 * k)


def check_weight():
    for j in (1, 10, 100, 1000, 10000):
        # m_l=(B/(B+l))^2. У хвоста из j членов отношение не ограничено.
        B = 64
        assert F((B + j + 1) ** 2, (B + j) ** 2) ** 16 < 2
        assert F((B + j) ** 2, (B + 2 * j) ** 2) > F(1, 4)
    print("Dini tail/first term unbounded, ratio through next", 10000, "levels checked")


if __name__ == "__main__":
    test_lines()
    bounds()
    check_weight()
