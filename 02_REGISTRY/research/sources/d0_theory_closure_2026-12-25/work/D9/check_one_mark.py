"""Д9. Целые позиции, импульс и поперечное среднее на пяти возрастах Д8."""

from fractions import Fraction as Q
from itertools import product
from math import isqrt
from functools import lru_cache
from sympy import eye, diag, Rational


def count(lines, T, n, dmax):
    return sum(max(0, sum(x) - T * 4**d // n) for x in lines for d in range(dmax + 1))


def named():
    n, T = 4, 4
    checks = 0
    for vals in product(range(T + 1), repeat=4):
        x = list(zip(*[iter(vals)] * 2))
        names = []
        for y, line in enumerate(x):
            marks = [
                (y, k, t) for k, b in enumerate(line) for t in range(1, T + 1) if 2 * t - 1 <= 2 * b
            ]
            for d in (0, 1):
                shift = T * 4**d // n
                for i, s in enumerate(marks):
                    for j, t in enumerate(marks):
                        if j - i == shift:
                            names.append((s, t))
        H = count(x, T, n, 1)
        assert H == len(names) == len(set(names))
        rhs = sum(max(0, Q(sum(line) * n, T) - 4**d) for line in x for d in (0, 1)) / n**3
        assert rhs == Q(H, n * n * T)
        for m in range(1, 5):
            for L in (1, 2, 4):
                records = {}
                for k, p in enumerate(names):
                    q, r = divmod(k, L)
                    a, b = divmod(q, m)
                    records[a % m, b, r] = p
                assert (len(records) == H) == (H <= m * m * L)
                checks += 1
    print("Exact two-label rank/capacity comparisons:", checks)


def mark(v, T):
    p = min(1, max(v, 0)) * T + Q(1, 2)
    return p.numerator // p.denominator


def impulse(n):
    T = n**12 * isqrt(n)

    @lru_cache(None)
    def values(t):
        m = isqrt(n)
        r = max(0, m - abs(t) // 2)
        a = 1 + Q(abs(t), 8 * n)
        b = 2 - a - Q((abs(t) % 2) * r * (r - 1), 32 * m * n**2)
        assert all((w * n**6).denominator == 1 for w in (a, b))
        return a, b

    slots = [0, 0]
    radius = n // 16
    for t in range(-radius, radius):
        a, b, c = map(values, (t - 1, t, t + 1))
        f = max(abs((x + z) / y - 2) for x, y, z in zip(a, b, c))
        g = max(abs(y / x + y / z - 2) for x, y, z in zip(a, b, c))
        for q, v in enumerate((f, max(f, g))):
            slots[q] += mark(v, T)
        if t in (-radius, -1, 0, 1, radius - 1):
            axes = eye(4)
            frame = diag(1, 1, *b)
            sig = (t > 0) - (t < 0)
            z = max(0, isqrt(n) - abs(t) // 2)
            fixed = Rational(sig, 8)
            corr = Rational(sig * z, 32 * n * isqrt(n)) if not t % 2 else 0
            for j in (0, 1, 2, 3):
                if j == 0:
                    A = frame.inv() * diag(1, 1, *c)
                    B = frame.inv() * diag(1, 1, *a)
                elif j == 1:
                    A = B = axes
                else:
                    N = axes.col(j) * axes.row(0) + axes.col(1) * axes.row(j)
                    K = (fixed if j == 2 else -fixed + corr) * N / n
                    A = frame.inv() * (axes - K / 2).inv() * (axes + K / 2) * frame
                    B = A.inv()
                U = A + B - 2 * eye(4)
                V = A.inv() + B.inv() - 2 * eye(4)

                def norm(Z):
                    return max(abs(Q(v)) for v in Z)

                if j == 0:
                    assert norm(U) == f and norm(V) == g
                else:
                    assert n * n * max(norm(U), norm(V)) <= 1
    assert all(v <= T // n for v in slots)
    print(
        "Actual IMPULSE old counters n=%d, J=H=0 on temporal line, n S/T = %.8f / %.8f"
        % (n, *(float(Q(n * v, T)) for v in slots))
    )


# Формула поправки по Д8 check_stored_transfer.py, 5df99210a, без зависимости от соседней ветки.
C = (1, 0, -1, 0)
S = (0, 1, 0, -1)
w = (0, 2, -2)
dw = (2, -1, -1)


def add(x, i, s):
    return tuple(t + s * (k == i) for k, t in enumerate(x))


def chi(t):
    return w[t % 3] * C[t % 4] + 2 * dw[t % 3] * S[t % 4]


F = [0] * 16
for m in range(4):
    F[4 * m] = -S[m]
    F[4 * m + 1] = C[m]
    F[4 * m - 1] = -C[m]


def potential(active, r, x):
    t, b, z = x
    if r == 1:
        return 3 * S[z % 4] * (chi(t) * C[b % 4] if active else w[t % 3])
    assert r == 2 and active
    return 12 * chi(t) * C[b % 4] * F[z % 16]


@lru_cache(16384)
def field(active, r, x):
    if r == 1 or (r == 2 and active):

        def f(y):
            return potential(active, r, y)

        v = [f(add(x, i, 1)) - f(add(x, i, -1)) for i in range(3)]
        assert all(t % 2 == 0 for t in v)
        return tuple(t // 2 for t in v)

    def f(y):
        A = [i for i, t in enumerate(y) if t % 4]
        if len(A) != 1:
            return 0
        i = A[0]
        sign = 2 - y[i] % 4
        if not sign:
            return 0
        n = tuple(t // 4 for t in add(y, i, -sign))
        return 2 * sign * field(not active, r - 1, n)[i]

    return tuple(f(add(x, i, 1)) - f(add(x, i, -1)) for i in range(3))


def terms(active, age, x):
    return tuple(sum(field(active, r, x)[i] for r in range(1, age + 1)) for i in range(3))


def stored():
    records = 0
    for active, k, t, b in product((0, 1), range(1, 6), range(-2, 4), (0, 2)):
        width = 4**k
        rows = []
        for z in range(width):

            def amp(s):
                return terms(active, k, (s, b, z))[2]

            rows.append(-3 * w[t % 3] + amp(t + 1) + amp(t - 1) - 2 * amp(t))
        assert sum(rows) == -3 * width * w[t % 3]
        if w[t % 3]:
            assert sum(map(abs, rows)) >= 6 * width
        records += width
    print("Exact STORED projected first variation across complete periods to age 5:", records)


if __name__ == "__main__":
    named()
    for n in (64, 256, 1024, 4096):
        impulse(n)
    stored()
