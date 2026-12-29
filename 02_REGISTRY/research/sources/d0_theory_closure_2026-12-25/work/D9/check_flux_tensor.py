"""Д9. Независимая проверка отказа чисто тензорного уравнения.
Использован исходный issued_rows.py и рациональная арифметика.
"""

from fractions import Fraction as Q
from functools import lru_cache
from itertools import permutations, product
from math import isqrt, prod


from issued_rows import original, identity, issued, generators

axes = range(4)
E = (1, -1, -1, -1)
lam = (3, 1, 1, 1)
phases = list(product((-1, 1), repeat=4))
d = Q(1, 32)
kap = Q(1, 2048)


def nearest(y):
    return (2 * y.numerator + y.denominator) // (2 * y.denominator)


def integer_root(y, B):
    r = isqrt((y.numerator * B * B) // y.denominator)
    assert r * r <= B * B * y < (r + 1) * (r + 1)
    return Q(r, B)


@lru_cache(None)
def profiles(x):
    f = 1 + kap * sum(lam[i] * ((1 + x[i]) ** 2 - 1) for i in axes)
    df = [2 * kap * lam[j] * (1 + x[j]) for j in axes]
    delta = [d / (1 + x[j]) for j in axes]
    s = [-8 * kap * lam[j] * E[j] for j in axes]
    b = [2 * E[j] * df[j] / delta[j] for j in axes]
    return f, df, delta, s, b


def fields(x, chi, t):
    f, df, delta, s, b = profiles(x)
    rho = prod(chi)
    sig = [rho * z for z in chi]
    q = 1 + sum(delta[i] * sig[i] for i in axes) + rho * d * (1 + t)
    V = [sig[i] * b[i] + s[i] * (rho / delta[i] - chi[i]) for i in axes]
    return q, V


@lru_cache(None)
def cosine_bounds(k, r, B):
    m = 1 << r
    z = k % m
    if z == 0:
        return B, B
    if z * 2 == m:
        return -B, -B
    if 4 * z in (m, 3 * m):
        return 0, 0
    assert r >= 3
    lo, hi = cosine_bounds(z, r - 1, B)
    low = isqrt(B * (B + lo) // 2)
    high = isqrt(B * (B + hi) // 2) + 1
    return (low, high) if 4 * z < m or 4 * z > 3 * m else (-high, -low)


def product_bounds(centers, t):
    # B*R is in [r,r+1], t = B*a, sign sum collapsed by integration of log.
    lo = hi = 1
    for r in centers:
        lo *= r + isqrt(r * r - ((t * t + 1023) // 1024))
        hi *= r + 1 + isqrt((r + 1) * (r + 1) - (t * t // 1024)) + 1
    return lo, hi


def centers(x, B):
    return [int(B * fields(x, chi, 0)[0]) for chi in phases]


@lru_cache(None)
def amplitude(x, n):
    B = n**12 << 100
    target = product_bounds(centers((Q(0),) * 4, B), B)
    c = centers(x, B)
    other = B // 2
    r = 3 * B // 2
    assert product_bounds(c, other)[0] > target[1]
    assert product_bounds(c, r)[1] < target[0]
    while (r - other) * n**7 > B:
        t = (other + r) // 2
        v = product_bounds(c, t)
        if v[1] < target[0]:
            r = t
        elif v[0] > target[1]:
            other = t
        else:
            return Q(t, B)  # difference in root bounded by 2^62/B by log derivative
    return Q(other + r, 2 * B)


def dataset(n, idx, no_start=False):
    r = (4 * (n.bit_length() - 1)) // 5
    B = n**12 << 100
    m = n**6

    @lru_cache(None)
    def get(p):
        k = tuple(idx[i] + p[i] // 2 for i in axes)
        x = tuple(Q(t, n) for t in k)
        chi = tuple((-1) ** (t % 2) for t in k)
        f, df, delta, s, b = profiles(x)
        root = integer_root(f, B)
        a = amplitude(x, n)
        other, r0 = cosine_bounds(k[2], r, B)
        assert (r0 - other) * n**7 < B
        u, V = fields(x, chi, Q(other + r0, 2 * B) * a)
        assert Q(3, 4) < u < Q(5, 4)
        vals = identity(m)
        for i in (0, 5, 10, 15):
            vals[i] = nearest(root * m)
        for t in range(2):
            vals[64 + t] = nearest(u * m / root)
            for j in axes:
                v = V[j] * u / (f * root)
                assert abs(v) < 2
                vals[66 + 4 * t + j] = 0 if no_start else nearest(v * m)
        return tuple(vals)

    return get


def coords(k, i, direction):
    return tuple(v + direction * (j == i) for j, v in enumerate(k))


def frozen(x, chi, t):
    # Freeze the analytic envelope, keep both parities. Only the angle uses df.
    f, df, delta, s, b = profiles(x)

    @lru_cache(None)
    def pt(k):
        ph = tuple(chi[j] * ((-1) ** (k[j] % 2)) for j in axes)
        return fields(x, ph, t)

    for axis, X in product(axes, generators):
        ang = shift = Q()
        for i, j in permutations(axes, 2):
            if axis not in (i, j):
                continue
            for a, c in product((-1, 1), repeat=2):
                path = ((i, a), (j, c), (i, -a), (j, -c))
                z = (0,) * 4
                for ii, (idx, sign) in enumerate(path):
                    nxt = coords(z, idx, sign)
                    if idx == axis:
                        src = tuple(-u for u in (z if sign == 1 else nxt))
                        q, V = pt(src)
                        grad = sum(df[other] * src[other] for other in axes)
                        ang += grad * a * c * sign * int(X[i, j] * E[j] - X[j, i] * E[i])
                        pos = src
                        for jj, (other, v) in enumerate(path):
                            vertex = coords(pos, other, v)
                            coeff = Q(a * c * v * sign, 2) * (
                                int(X[i, other]) * V[j] - int(X[j, other]) * V[i]
                            )
                            for node, depth in ((pos, jj), (vertex, jj + 1)):
                                if coeff and depth > ii:
                                    shift += coeff * pt(node)[0]
                            pos = vertex
                        assert pos == src
                    z = nxt
        assert ang + shift == 0, (x, chi, axis, X, ang, shift)


def continuum_check(x):
    f, df, delta, s, b = profiles(x)
    assert sum(E[j] * lam[j] for j in axes) == 0
    assert sum(3 * kap * lam[j] * (1 + x[j]) ** 2 / f for j in axes) < 1
    for j in axes:
        Z = -2 * E[j] * df[j]
        raw = 0
        for chi in phases:
            for t in (Q(-5, 8), Q(5, 8)):
                u, V = fields(x, chi, t)
                raw += u * V[j]
        assert raw == 32 * Z
        for i in axes:
            if i == j:
                continue
            angular = scalar = 0
            for chi in phases:
                u, V = fields(x, chi, 0)
                rho = prod(chi)
                angular += (1 - delta[j] * rho * chi[j]) * V[j]
                scalar += (1 - delta[i] * rho * chi[i]) * V[j]
            assert angular == 16 * Z and scalar == 0


if __name__ == "__main__":
    x = tuple(Q(v, 1024) for v in (2, -1, 3, 1))
    continuum_check(x)
    for chi in phases:
        frozen(x, chi, Q(3, 5))
    print(
        "16 phases x 24 independent K, exact cancellation at leading order. Z and 24 moments verified.",
        flush=True,
    )
    markers = original.late_marker_table()
    for n in (1024, 4**8, 4**12, 4**20):
        worst = 0
        m = 1 << ((4 * (n.bit_length() - 1)) // 5)
        tests = list(product((0, 1), repeat=4))
        if n >= 4**20:
            tests.extend([(2, 1, m // 8, 0), (1, 0, m // 4 + 1, 1), (1, 2, 3 * m // 8, 1)])
        for idx in tests:
            rows, slots, gain, missed = issued(n, markers, dataset(n, idx))
            assert 8 * isqrt(n) * slots == 9 * gain
            assert missed == [[], []], (n, idx, missed)
            worst = max(worst, max(Q(abs(w), slots) for row in rows for w in row))
        print(
            "n", n, "period", m, "sides", 148 * len(tests), "max/budget", float(worst), flush=True
        )
        rows, slots, gain, missed = issued(n, markers, dataset(n, (0, 0, 0, 0), True))
        assert [len(q) for q in missed] == [24, 24], missed
        print("K failures after only y is zeroed", len(missed[0]), len(missed[1]), flush=True)
