"""Д9. Все старые аффинные пути, целые стороны цены и несовместимость нового опыта."""

from fractions import Fraction as Q
from functools import lru_cache
from math import isqrt
from check_two_legs import differences, score
from issued_rows import issued, original, identity

markers = original.late_marker_table()


@lru_cache(None)
def slope(j, k):
    if not j:
        return Q(0)
    x, r = divmod(k, 4)
    s = slope(j - 1, x)
    L = (slope(j - 1, x - 1) - s) / 8
    R = (slope(j - 1, x + 1) - s) / 8
    return s + (L, -2 * L + R, L - 2 * R, R)[r] + Q((1, -1, -1, 1)[r], 2 ** (j - 1 + 10))


@lru_cache(None)
def b(j, k):
    if not j:
        return Q(1, 8)
    x, r = divmod(k, 4)
    return b(j - 1, x) + Q(5, 4**j) * sum(slope(j, 4 * x + z) for z in range(r))


def read(j, k, alt=0):
    n = 4**j
    m = n**6

    @lru_cache(None)
    def f(x):
        data = identity(m)
        data[65] = 3 * m // 2
        if alt:
            if alt == 2:
                count = (k + sum(i // 2 for i in x)) % 2
                for a in [0, 1]:
                    data[64 + a] += (-1) ** count * j * n**4
        else:
            data[0] = 5 * m // 4
            num = b(j, k + x[0] // 2) * m
            assert num.denominator == 1
            data[4] = int(num)
        return tuple(data)

    return f


# floor(16T z) for z=a+p b, p=(sqrt(5)-1)/2.
def scaled(a, b, T):
    A = 16 * T * (a - b / 2)
    B = 8 * T * b
    d = A.denominator * B.denominator
    z = int(A * d)
    k = int(B * d)
    z += isqrt(5 * k * k) if k >= 0 else -isqrt(5 * k * k) - 1
    return z // d


def prob(z, sgn):
    # p+(2 s q z-q^2 z^2)/(1+p z^2)
    a = 2 * sgn * z - 2 * z * z
    b = -2 * sgn * z + 3 * z * z
    den = 1 - z * z - z**4
    if not den:
        raise ArithmeticError()
    return ((a * (1 - z * z) - b * z * z) / den, 1 + (b - a * z * z) / den)


def gaps(j, k):
    T = 4 ** (12 * j) * 2**j
    A = b(j, k)
    y, z = b(j, k + 1) - A, b(j, k - 1) - A
    base = scaled(Q(0), Q(1), T)
    for sign in [1, -1]:
        x1, t1 = prob(y, sign)
        x2, t2 = prob(z, sign)
        gap = abs(base - scaled((x1 + x2) / 2, (t1 + t2) / 2, T))
        yield Q(gap, 16 * T)


def verify(j):
    n = 4**j
    for k in [0, n // 16 - 1, -n // 16, n // 32 + 1, n // 32 + 2, n // 32 + 3]:
        for sign in [-1, 1]:
            assert b(j, k) == b(j + 1, 4 * k)
            assert 4 * (b(j, k) + b(j, k + sign)) == sum(
                b(j + 1, 4 * k + r * sign) + b(j + 1, 4 * k + (r + 1) * sign) for r in range(4)
            )
        rows, slots, gain, missed = issued(n, markers, read(j, k))
        assert not any(missed)
        assert not any(v for r in rows for v in r), (
            j,
            k,
            [(u, r) for u, r in enumerate(rows) if any(r)],
        )
    for flag in [1, 2]:
        for k in [0, 1]:
            rows, slots, gain, missed = issued(n, markers, read(j, k, flag))
            assert not any(missed) and not any(v for r in rows for v in r)
    k = n // 32 + 1
    z = b(j, k)
    pieces = list(gaps(j, k))
    den = 16 * n**12 * 2**j
    assert sum(pieces) * den == differences(n, Q(0), b(j, k + 1) - z, b(j, k - 1) - z)
    if j in (6, 9):
        uniform = score(n, read(j, 0, 1))
        alt = score(n, read(j, 0, 2))
        assert uniform[0] == uniform[2] == 0
        assert min(alt[0], alt[2]) * n * n > Q(j, 10000)
    print(
        j,
        "6+4 x 148=0, exact trapezoids, one return times n^2",
        list(map(lambda t: float(n * n * t), pieces)),
        flush=True,
    )


def bound():
    for j in (32, 33, 40):
        n = 4**j
        T = n**12 * 2**j
        gains = Q(15, 8) * (2 ** (j - 8) - Q(1, 2)) - Q(25, 128**2) - Q(n**2, 16 * T)
        z = gains / (4 * 8192 * 256)
        assert z > Q(37, 10)
        r = 1 - 1 / z**2 - Q(1, n**3)
        assert r > Q(23, 25)
        print(j, "z >", float(z), "r >=", float(r))


if __name__ == "__main__":
    for j in (6, 9, 12, 32):
        verify(j)
    bound()
