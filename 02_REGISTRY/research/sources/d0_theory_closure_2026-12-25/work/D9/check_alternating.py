"""Exact integer sides for arbitrary one-axis alternating windows in ALTERNATING_RU.md."""

from itertools import product
from functools import lru_cache
from issued_rows import original, identity, issued


def verify(n, markers):
    m = n**6
    count = 0
    for f in product((-1, 0, 1), repeat=3):

        @lru_cache(None)
        def field(x):
            out = identity(m)
            if not any(y % 2 for y in x):
                time = x[0] // 2
                sign = 1 - 2 * (sum(y // 2 for y in x[1:]) % 2)
                out[64] = m + sign * f[1 + time] * m // 8
                out[65] = m - sign * f[1 - time] * m // 8
            return tuple(out)

        rows, _, _, missed = issued(n, markers, field)
        assert missed == [[], []]
        assert all(x == 0 for y in rows for x in y)
        count += 2 * len(rows)
    print(
        "n",
        n,
        "all",
        count,
        "raw integers are zero on 27 temporal triples, opposite reflected second mark",
    )


def strip(n):
    k = 1
    while k * k < n:
        k += 1

    def f(j, t):
        v = k if j == n else 2 * k
        return (0, 1, 0, -1)[t % 4] if j // 32 <= t < j // 32 + v else 0

    assert all(f(4 * n, 4 * t) == 0 for t in range(0, n // 8))
    c = sum(f(n, t) != 0 for t in range(n // 8))
    d = sum(abs(f(n, t + 1) - f(n, t - 1)) for t in range(n // 8))
    assert 2 * c == k and d == k
    print(
        "n",
        n,
        "active time layers",
        c,
        "sum of central jumps without divisor",
        d,
        "all inherited values constant",
    )


if __name__ == "__main__":
    table = original.late_marker_table()
    for n in (64, 256):
        verify(n, table)
    for n in (256, 1024, 4096, 16384):
        strip(n)
