"""Exact controls for FACES_RU, with no use of the limiting Einstein equation."""

from itertools import product

import sympy as sp

I = sp.eye(4)
eta = sp.diag(1, -1, -1, -1)
r = [I[:, i] for i in range(4)]
axes = range(4)
Q = sp.Rational


def norm2(B):
    return sum(x * x for x in B)


def size(B):
    return sum(abs(x) for x in B)


def sk(B):
    return (B - B.T) / 2


def step(i, p, h, c):
    # Two nilpotents in a fixed block have a nonzero commutator.
    a, b = i, (i + 1) % 4
    u = 1 + sum((j + 1) * k for j, k in enumerate(p))
    return (
        I + c * h * (-1) ** u * u * r[a if p[i] % 2 else b] * r[b if p[i] % 2 else a].T
    )


def transfer(N, h, c, i):
    H = N * h
    seen = set()
    total = 0
    avg = sp.zeros(4)
    for origin in product(*([0] if j == i else range(N) for j in axes)):
        P = I
        path = sp.zeros(4)
        lower = 0
        for k in range(N):
            p = tuple(origin[j] + (k if i == j else 0) for j in axes)
            assert p not in seen
            seen.add(p)
            M = step(i, p, h, c)
            if k == 1:
                assert M * P != P * M
            P = P * M
            hV = (M - I) / (1 + size(M - I) / 4)
            lower += size(hV) / 4
            total += norm2(hV / h)
            path += hV
        HW = (P - I) / (1 + size(P - I))
        assert norm2(HW - path) <= (80 * lower**2) ** 2
        avg += HW / H
    assert len(seen) == N**4
    assert norm2(avg / N**3) <= total / N**4


def flat(n):
    h = Q(1, n)
    T = n**12 * sp.sqrt(n)
    assert T.is_integer
    even = I + h * r[0] * r[0].T
    odd = 2 * I - even
    assert (even + odd) / 2 == I
    assert min(even.det(), odd.det()) > 0
    dev = 0
    for e, b in [(even, odd), (odd, even)]:
        M = e.inv() * b
        V = (M - I) / (h * (1 + size(M - I) / 4))
        G = e.T * eta * e
        assert sk(V * G.adjugate()) == sp.zeros(4)
        assert M * b.inv() * e == I
        dev += norm2(V)
        for i, j in product(axes, repeat=2):
            if i == j:
                continue
            # complementary minor agrees on both sides of the link
            for reflected in [b if k == 0 else e for k in (i, j)]:
                assert e.det() / (e[i, i] * e[j, j]) == reflected.det() / (
                    reflected[i, i] * reflected[j, j]
                )
    assert abs(dev - 8) < 32 * h
    return dev


def price(X, Y, F):
    # One half of PRESSURE (3), evaluated at unit shifts.
    k = 0
    for i, j in product(axes, repeat=2):
        k += (X[i] * F * X[j] - X[j] * F * X[i])[i, j]
        k += (X[j] * F)[j, i] * Y[i] - (X[j] * F)[i, i] * Y[j]
    return k / 2


def waves():
    n = r[0] + r[1]
    v = eta * n
    N = [z * n.T - v * z.T * eta for z in r]
    D = [N[i] + n[i] * I for i in axes]
    X = [sk(z * eta) for z in D]
    assert X == [z * eta for z in N]
    assert sum(norm2(z) for z in D) == 20
    assert sum(norm2(z) for z in X) == 12
    # recover all entries of the contravariant source in the old basis
    P = sp.zeros(4)
    for i, j in product(axes, repeat=2):
        F = (r[i] * r[j].T + r[j] * r[i].T) / 2
        P[i, j] = price(X, 4 * v, F)
    assert P == 3 * v * v.T
    assert (P * eta).trace() == 0 and P[0, 0] == 3
    print("DRIFT: loss 20, skew 12, source", P.tolist())


if __name__ == "__main__":
    for N, c, i in product([1, 2, 4], [Q(1, 7), 1, 256], axes):
        transfer(N, Q(1, 64), c, i)
    print("36 face sums: all edges once; ordered paths, (3), contraction")
    for n in (64, 256, 1024, 4096):
        print("flat", n, "two-meter loss", flat(n), "skew 0")
    waves()
    print("D3 faces OK")
