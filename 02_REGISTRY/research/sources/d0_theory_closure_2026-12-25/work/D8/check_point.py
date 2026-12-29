"""Two scalar launches. Same raw signs and slots as check_record."""

from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations
from math import isqrt, comb
import sys

from check_record import issued, original, zero

K = 10
C = (2 * K + 1) * comb(2 * K, K)
eta = (1, -1, -1, -1)
axes = tuple(range(4))
pairs = tuple(combinations(axes, 2))


def pars(j):
    n = 4**j
    eps = Q(1, 2 ** (8 + j // 40))
    alpha = Q(1, 2 ** (26 + 3 * j // 4))
    p = n**8
    pi = 4 * Q(sum((-1) ** k * (p // (2 * k + 1)) for k in range(j + 1)), p)
    assert 3 < pi < 4
    return n, eps, alpha, pi


@lru_cache(maxsize=4096)
def primitive(s, p):
    if s <= 1:
        return (Q(0),) * 5
    if s >= 2:
        return (Q(1),) + (Q(0),) * 4
    q = (s - 1) * p
    assert q.denominator == 1
    x = q.numerator
    m = p - 2 * x
    b = x * (p - x)
    raw = C * b**K
    w = raw // p ** (2 * K - 1)
    wp = C * K * m * b ** (K - 1) // p ** (2 * K - 2)
    g = raw * b // ((2 * K + 2) * p ** (2 * K + 1))
    gp = raw * m // (2 * p ** (2 * K))
    # The coefficients of the beta polynomial primitive are integers.
    F = 0
    for j in reversed(range(K + 1)):
        num, rem = divmod((-1) ** j * C * comb(K, j), K + j + 1)
        assert not rem
        F = F * x + num * p ** (K - j)
    F = F * x ** (K + 1) // p ** (2 * K)
    return tuple(Q(u, p) for u in (F, g, w, wp, gp))


@lru_cache(maxsize=4096)
def shape(s, r, p):
    F, g, w, wp, gp = primitive(s - r, p)
    H, v, b, bp, vp = primitive(s + r, p)
    seed = 8 * w * b
    if r == 0:
        return 2 * (g * w - F * gp), 2 * (g * wp + F * (w - (Q(3, 2) - s) * wp)), Q(0), seed
    W = (g * H - F * v) / r
    Wt = (gp * H + g * b - w * v - F * vp) / r
    Wr = (-gp * H + g * b + w * v - F * vp - W) / r
    return W, Wt, Wr, seed


def exponential(z, j, p):
    assert abs(z) <= Q(1, 2)
    # Taylor sums in integer units p. The per-term rounding is bounded by 1/p.
    q = round(z * p)
    total = term = p
    for k in range(1, 20 * j + 1):
        term = term * q // (p * k)
        total += term
        if abs(term) <= 1:
            break
    return Q(total, p)


def reader(j, loc, omit=False):
    n, eps, alpha, pi = pars(j)
    m, p = n**6, n**10
    assert all((n * eps * x).denominator == 1 for x in loc)
    scale = alpha * (2 * K + 3) / pi / eps**2

    @lru_cache(None)
    def read(offset):
        x = tuple(s + Q(t, 2 * n) / eps for s, t in zip(loc, offset))
        q = sum(t * t for t in x[1:]) * p * p
        r = Q(isqrt(q.numerator // q.denominator), p)
        W, dt, dr, _ = shape(x[0], r, p)
        z = Q(round(scale * W * p), p)
        w = [Q(round(scale * dt * p / eps), p)] + [
            Q(round(scale * dr * x[i] * p / r / eps), p) if r else Q(0) for i in axes[1:]
        ]
        fields = [Q(0)] * 74
        for i in axes:
            fields[i * 5] = 1
        for a, sign in enumerate((1, -1)):
            fields[64 + a] = exponential(sign * z, j, p)
            for i in axes:
                fields[66 + 4 * a + i] = 0 if omit else sign * 4 * eta[i] * w[i]
                for k, (u, v) in enumerate(pairs):
                    val = eta[u] * w[v] * (i == u) - eta[v] * w[u] * (i == v)
                    fields[16 + 24 * a + 6 * i + k] = sign * val / n
        out = tuple(int(round(t * m)) for t in fields)
        assert max(map(abs, out)) < 2 * m and min(out[64:66]) * 2 > m
        return out

    return read


def identities():
    # Integral in the cone and moments of the same finite preparation.
    from math import factorial

    def moment(k, r):
        return Q(factorial(k) * factorial(r), factorial(k + r + 1))

    m0, m1, m2 = [C * moment(K + i, K) for i in range(3)]
    tail = Q(C, 2 * K + 2) * moment(K + 1, K + 1)
    assert m0 == 1 and m1 == Q(1, 2)
    assert tail == m2 - m1 * m1 == Q(1, 4 * (2 * K + 3))
    assert 4 * (2 * K + 3) * tail == 1
    print("paired null variables: 4*(2k+3)*tail=1, mass=1, var=%s" % tail)


def logarithm_rows(n, read, rows, gain, a):
    m = n**6
    q = read(zero)[64 + a]
    left, right = rows[64 + a]
    return (
        -Q(q * left, m * gain),
        Q(q * right, m * gain),
        Q((q + 1) * right - (q - 1) * left, 2 * m * gain),
    )


def run(levels=(20, 44, 112)):
    table = original.late_marker_table()
    identities()
    source = (Q(3, 2), 0, 0, 0)
    pulse = (4, Q(3, 2), 2, 0)
    for j in levels:
        n, eps, alpha, pi = pars(j)
        for label, loc in (("seed", source), ("front", pulse)):
            read = reader(j, loc)
            rows, slots, gain, miss = issued(n, table, read)
            if label == "seed":
                f0 = Q(C, 4**K)
                signal = 3 * alpha * (2 * K + 3) * 8 * f0**2 / (pi * eps**4)
                assert miss == [[64, 65], [64, 65]]
                err = max(
                    abs(v / signal - sign)
                    for a, sign in enumerate((1, -1))
                    for v in logarithm_rows(n, read, rows, gain, a)
                )
                assert err < Q(1, 10**15)
            else:
                assert miss == [[], []]
                assert read(zero)[64] > n**6 > read(zero)[65]
            peak = max(
                abs(v)
                for k, pair in enumerate(rows)
                for v in pair
                if label == "front" or k not in (64, 65)
            )
            assert 8 * peak < slots
            name = "exact" if (n**12 * isqrt(n)).bit_length() <= 1024 else "wide"
            tail = " log error<1e-15" if label == "seed" else ""
            print(
                f"j={j} {name} {label}: refusals={miss}, other max/slots={peak / slots:.9g}" + tail
            )
    j = 44
    n = pars(j)[0]
    _, _, _, miss = issued(n, table, reader(j, pulse, True))
    target = [16, 17, 22, 25, 29, 31, 38, 39, 40, 41, 46, 49, 53, 55, 62, 63]
    assert miss == [target, target]
    print(f"j={j} remove both y at the front: both signs reject {target}")


if __name__ == "__main__":
    run(tuple(map(int, sys.argv[1:])) or (20, 44, 112))
