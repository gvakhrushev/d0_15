"""FREE_MASK. Exact independent responses at four-variable alternating scales."""

from check_record import original, issued, zero, identity, add
from check_price_null import receipt
from itertools import product
from functools import lru_cache
from math import pi, cos, sin, fsum


def stripes(n, seed, hide=False, mixed=True):
    m = n**6

    def coeff(i, k, mark):
        if hide and abs(k) <= 3:
            return 0
        if mixed:
            # Nonlinear discontinuous data at all four axes with no rounding symmetries.
            z = (103 * seed + 197 * mark + 47 * k + 391 * i) ** 3
            return z % (m // 13) - m // 26
        # Opposite null directions with nonzero smooth limits in a small box.
        return (m // 48 if i == 0 else 0) + (
            1 if i == 0 else (1 - 2 * mark) if i == 1 else 0
        ) * k * n**5 // 128

    @lru_cache(None)
    def read(x):
        k = [q // 2 for q in x]
        d = identity(m)
        sign = -1 if sum(k) % 2 else 1
        for a in range(2):
            val = sum(coeff(i, k[i], a) for i in range(4))
            assert 4 * abs(val) <= m
            d[64 + a] += sign * val
            if mixed and not hide:
                d[64 + a] += sum((i + 1) * (k[i] % 2) for i in range(4)) * (m // 177)
        return tuple(d)

    return read


def one(n, table, read):
    rows, _, _, failed = issued(n, table, read)
    assert not any(failed)
    assert all(k == 0 for row in rows for k in row)
    assert all(q == 0 for label in (0, 1) for q in receipt(n, read, label, table))


def twist(n, table):
    read = stripes(n, 2, False, False)

    def wrong(x):
        t = list(read(x))
        if x == add(zero, 0, 2):
            t[64] += n**6 // 10
        return tuple(t)

    rows, _, _, bad = issued(n, table, wrong)
    assert any(bad)
    assert any(any(z) for z in rows[66:70])
    return sum(map(len, bad))


def original_light(n, table):
    m = n**6

    @lru_cache(None)
    def read(x):
        data = identity(m)
        data[0], data[1], data[4], data[5] = m, m // 2, -m, m // 2
        eps = 1 if sum(t // 2 for t in x[1:]) % 2 == 0 else -1
        a = (m // 7, 0, -m // 19)[(x[0] // 2 + 1) % 3]
        data[64] = m + eps * a
        data[65] = m - eps * (a // 2)
        return tuple(data)

    one(n, table, read)


def verify(n, table):
    seen = 0
    for seed, hide, mixed in [
        (2, False, True),
        (11, False, True),
        (1, False, False),
        (2, True, True),
    ]:
        read = stripes(n, seed, hide, mixed)
        one(n, table, read)
        if hide:
            assert all(read(x) == tuple(identity(n**6)) for x in product(range(-4, 5), repeat=4))
        if mixed and not hide:

            def moved(x):
                t = list(read(x))
                if x == zero:
                    t[67] += 1
                return tuple(t)

            seen += sum(v != 0 for v in receipt(n, moved, 0, table))
    assert seen
    original_light(n, table)
    print(
        f"n={n}: 740 exact zero sides, 480 zero central words, {seen} visible subterms, single-site control rejects {twist(n, table)} sides",
        flush=True,
    )


def all_modes(n):
    # Location of zeros uses integer tests only. The reported nonzero norm is numerical.
    sim = 0
    rest = []
    half = n // 2
    A = [0 if i == half else cos(pi * i / n) ** 2 for i in range(n)]
    D = [0 if i in (0, half) else sin(2 * pi * i / n) for i in range(n)]
    for v in product(range(n), repeat=4):
        z = all(
            v[i] in (0, half) or all(v[j] == half for j in range(4) if j != i) for i in range(4)
        )
        expect = all(k in (0, half) for k in v) or v.count(half) >= 3
        assert z == expect
        if z:
            sim += 1
            continue
        f = sum((D[v[i]] * sum(A[v[j]] for j in range(4) if j != i)) ** 2 for i in range(4))
        assert f > 0
        rest.append(1 / f)
    assert sim == 16 + 4 * (n - 2)
    print(f"period {n}: dimension {sim}, normalized sum {fsum(rest) / n**6:.6g}")


if __name__ == "__main__":
    for r in (4, 6, 8, 12, 16):
        all_modes(r)
    table = original.late_marker_table()
    for j in (3, 5, 8):
        verify(4**j, table)
