"""Д9. Секущие, восстановление шага и импульс."""

from functools import lru_cache
from itertools import product
from math import isqrt
from sympy import Matrix, Rational as Q, eye, zeros
from check_two_sides import frame, ell, G, P, CD, eta, eye4, h, r, z, step

delta = h**6


def flat(B):
    return eta * B.T * eta


@lru_cache(None)
def triple(x, i, j, a):
    assert i < j
    y = step(x, i, 1)
    t = step(y, j, 1)
    B, D = [G(q, k, 1, a)[:4, :4] for q, k in ((x, i), (y, j))]

    def read(X, Y, Z):
        L = eye(5)
        L[:4, :4] = B
        L[:4, 4] = h * (X[:, i] + B * Y[:, i]) / 2
        K = eye(5)
        K[:4, :4] = D
        K[:4, 4] = h * (Y[:, j] + D * Z[:, j]) / 2
        u = (L * K)[:4, 4] / h
        return (u.T * eta * u)[0]

    values = list(map(frame, (x, y, t)))
    q = read(*values)
    answer = []
    for s, (w, c) in enumerate(((x, i), (y, i), (t, j))):
        d = zeros(4, 1)
        for p in range(4):
            w1 = values[:]
            w1[s] = w1[s] + delta * r[p] * r[c].T
            w0 = values[:]
            w0[s] = w0[s] - delta * r[p] * r[c].T
            u, v = read(*w1), read(*w0)
            d[p] = (u - q) / delta - delta * (ell(w, a) / ell(x, a)) ** 2 * eta[p, p] / 4
            assert d[p] == (u - v) / (2 * delta)
        answer.append(eta * d)
    true = (G(x, i, 1, a) * G(y, j, 1, a))[:4, 4] / h
    assert answer == [true, flat(B) * true, flat(D) * flat(B) * true]
    return answer


def recover(U, V, scale):
    assert U.rank() == V.rank() == 3
    gold = U.T * eta * U
    pair = next((i, j) for i, j in product(range(3), repeat=2) if gold[i, j])
    assert scale**2 == (V.T * eta * V)[pair] / gold[pair]
    w = next(q for q in r if U.row_join(q).det())
    D = V.T * eta
    b = D.nullspace()[0]
    i = next(k for k in range(4) if b[k])
    v0 = D.col_join(r[i].T).inv() * (scale**2 * U.T * eta * w).col_join(zeros(1, 1))
    den = V.row_join(b).det()
    if den:
        k = (scale**4 * U.row_join(w).det() - V.row_join(v0).det()) / den
    else:
        assert (b.T * eta * b)[0] == 0
        k = ((scale**2 * w.T * eta * w - v0.T * eta * v0)[0]) / (2 * b.T * eta * v0)[0]
    v = v0 + k * b
    L = V.row_join(v) * U.row_join(w).inv()
    assert L * U == V and L.T * eta * L == eta * scale**2 and L.det() == scale**4
    return flat(L), bool(den)


@lru_cache(None)
def edge(x, i, a):
    mats = []
    for j in range(4):
        if j == i:
            continue
        if j > i:
            u, v = triple(x, i, j, a)[:2]
        else:
            u, v = triple(step(x, j, -1), j, i, a)[1:]
        mats.append((u, v))
    U, V = [Matrix.hstack(*w) for w in zip(*mats)]
    y = step(x, i, 1)
    B, _ = recover(U, V, ell(y, a) / ell(x, a))
    assert B == G(x, i, 1, a)[:4, :4]
    M = frame(x).inv() * B * frame(y)
    assert M == P(x, i, 1, a)
    return M


def random_checks():
    for a, x, i in product((0, 15), (z, step(z, 2, 1)), range(4)):
        A = edge(x, i, a)
        B = edge(step(x, i, -1), i, a).inv()
        assert (A + B - 2 * eye4, A.inv() + B.inv() - 2 * eye4) == CD(x, i, a)
    words = triple.cache_info().currsize
    print(
        words,
        "two-leg words,",
        12 * words,
        "one-sided quadratic polarizations and central checks,",
        edge.cache_info().currsize,
        "unique positive edges, 16 tests of both sums",
    )


def exceptional():
    for a, i in product((0, 15), range(4)):
        B = G(z, i, 1, a)[:4, :4]
        lam = ell(step(z, i, 1), a) / ell(z, a)
        for m in (1, 2, 3):
            U = Matrix.hstack(r[0] + r[m], *[r[j] for j in (1, 2, 3) if j != m])
            V = flat(B) * U
            X, nondeg = recover(U, V, lam)
            assert not nondeg and X == B
        U = Matrix.hstack(*[r[i] + r[j] for j in range(4) if j != i])
        X, nondeg = recover(U, flat(B) * U, lam)
        assert nondeg and X == B
    print("24 null-hyperplane triples and 8 regular triples, both branches exact")


def impulse(n):
    m = isqrt(n)
    assert m * m == n
    h, K = Q(1, n), Q(1, 8)

    def value(t):
        w = max(0, m - abs(t) // 2)
        add = -2 * K * K * h * h * w * (w - 1) * (abs(t) % 2) / m
        return 1 + K * h * abs(t), 1 - K * h * abs(t) + add

    A, D, s = 0, 0, 0
    region = min(2 * m + 2, n // 2 - 1)
    assert region == 2 * m + 2
    for t in range(-region, region + 1):
        v, f, w = map(value, (t - 1, t, t + 1))
        for b0, b, b1 in zip(v, f, w):
            A += abs((b1 + b0) / b - 2) / h
            D += abs(b / b1 + b / b0 - 2) / h
        if t == 0:
            s = ((w[0] + v[0]) / f[0] - 2) / h
    assert s == 2 * K and A < 1 and D < 1
    print(
        "Impulse n=%d, layer=%s, C mass=%.7f, inverse C mass in strip=%.7f"
        % (n, s, float(A), float(D))
    )


def opposite():
    for i in (1, 2, 3):
        for v, w in product((-1, 1), repeat=2):
            D = eye4.copy()
            for k in range(1, 4):
                if k != i:
                    D[k, k] = -1
            for j in (1, 2, 3):
                x = v * r[0] + w * D * r[j]
                y = v * r[0] + w * r[j]
                assert x.T * eta * x == y.T * eta * y
                assert (x == y) == (i == j)
    print("36 null static lengths, 24 different vector responses")


if __name__ == "__main__":
    random_checks()
    exceptional()
    opposite()
    for n in (64, 256, 1024, 4096, 65536):
        impulse(n)
