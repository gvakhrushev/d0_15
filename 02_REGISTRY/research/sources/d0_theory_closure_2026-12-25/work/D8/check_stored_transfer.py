"""Exact first two lifts, support orders, and transmission through successive older ages."""

from itertools import product
from functools import lru_cache
from fractions import Fraction as Q
from math import gcd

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


def terms(active, L, x):
    return tuple(sum(field(active, r, x)[i] for r in range(1, L + 1)) for i in range(3))


def check():
    assert all(
        chi(4 * t) == w[t] and chi(4 * t + 1) - chi(4 * t - 1) == -2 * dw[t] for t in range(3)
    )
    assert all(F[z + 8] == -F[z] for z in range(8))
    for active in (0, 1):
        # The full first and second exceptional lift periods at older places.
        cases = list(product(range(12), range(4), range(16)))
        for x in cases:
            y = tuple(4 * t for t in x)
            assert field(active, 1, y) == (0, 0, 3 * w[x[0] % 3])
            for r in range(1, 6):
                assert field(active, r + 1, y) == tuple(4 * q for q in field(not active, r, x))
        for x in cases[::17]:
            for m in (1, 3, 6):
                y = tuple(4 * t for t in x)
                a = terms(active, m + 1, y)
                b = terms(not active, m, x)
                assert a == (4 * b[0], 4 * b[1], 4 * b[2] + 3 * w[x[0] % 3])
        print(
            "active", active, "three-component exact lifts and old values checked through age seven"
        )

    for active, r, Z in [(0, 1, 4), (1, 1, 4), (1, 2, 16)]:
        energy = 0
        cross = 0
        for x in product(range(12), range(4), range(Z)):
            v = field(active, r, x)
            energy += sum(t * t for t in v)
            cross += sum(t * field(active, r, add(x, i, 1))[i] for i, t in enumerate(v))
        E = Q(energy, 12 * 4 * Z)
        ratio = Q(7 * energy + cross, 8 * energy)
        assert ratio <= 1
        print(
            "first unrestricted lift",
            active,
            r,
            "energy",
            E,
            "ratio",
            ratio,
            "all later ratios 7/8",
        )
    for A in range(8):
        for B in range(8):
            if (A - B) % 2 == 0:
                continue
            # Double exponents 2A and 2B. The larger cannot cancel to order 1 or 2.
            a, b = max(A, B), min(A, B)
            v = 3 * 4**a
            for i, j in product([-5, -1, 1, 5], repeat=2):
                order = v // gcd(v, i + j * 4 ** (a - b))
                assert order % 4 == 0
    print("orders of frequency products and opposite parity verified")


if __name__ == "__main__":
    check()
