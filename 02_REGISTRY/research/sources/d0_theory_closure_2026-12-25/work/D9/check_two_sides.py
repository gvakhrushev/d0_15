"""Д9. Точные тождества двух встречных сумм на открытых шагах."""

from functools import lru_cache
from itertools import product
from random import Random
from sympy import Matrix, Rational as Q, diag, eye, zeros

rng = Random(277598)
eye4, eta = eye(4), diag(1, -1, -1, -1)
r = [eye4[:, i] for i in range(4)]
signs = (-1, 1)
h = Q(1, 64)
z = (0, 0, 0, 0)


def step(x, i, s):
    return tuple(v + s * int(i == j) for j, v in enumerate(x))


def randint():
    return rng.randint(-2, 2)


@lru_cache(None)
def frame(x):
    u = eye4 + Matrix(4, 4, lambda a, b: Q(randint(), 24))
    assert u.det() > 0
    return u


@lru_cache(None)
def ell(x, a):
    return 1 + Q(randint(), 16) + Q(a, 256)


@lru_cache(None)
def R(x, i, s, a):
    if s == -1:
        return R(step(x, i, -1), i, 1, a).inv()
    t = Matrix(4, 4, lambda u, v: Q(randint(), 16))
    K = eta * (t - t.T)
    A = (eye4 - K / 2).inv() * (eye4 + K / 2)
    assert A.T * eta * A == eta and A.det() == 1
    return A


@lru_cache(None)
def G(x, i, s, a):
    y = step(x, i, s)
    B = ell(y, a) * R(x, i, s, a) / ell(x, a)
    A = eye(5)
    A[:4, :4] = B
    A[:4, 4] = s * h * (frame(x)[:, i] + B * frame(y)[:, i]) / 2
    return A


@lru_cache(None)
def P(x, i, s, a):
    y = step(x, i, s)
    E, F = frame(x), frame(y)
    A = G(x, i, s, a)
    assert A * G(y, i, -s, a) == eye(5)
    M = E.inv() * A[:4, :4] * F
    assert M.T * (E.T * eta * E) * M == (ell(y, a) / ell(x, a)) ** 2 * (F.T * eta * F)
    return M


@lru_cache(None)
def CD(x, i, a):
    A, B = [P(x, i, s, a) for s in (1, -1)]
    X, Y = A + B, A.inv() + B.inv()
    Z = X.inv() * A
    assert Y * X == (Z * (eye4 - Z)).inv()
    assert (Z - eye4 / 2) ** 2 == eye4 / 4 - (Y * X).inv()
    g = frame(x).T * eta * frame(x)
    assert A.T * g * A - B.T * g * B == A.T * g * X + X.T * g * A - X.T * g * X
    return X - 2 * eye4, Y - 2 * eye4


@lru_cache(None)
def b(x, i, a, dual):
    out = -2 * r[i]
    for s in signs:
        y = step(x, i, s) if dual else x
        t = -s if dual else s
        out += t * frame(y).inv() * G(y, i, t, a)[:4, 4] / h
    assert 2 * out == CD(x, i, a)[int(dual)] * r[i]
    return out


def d(x, i, j, a, dual):
    out = -2 * r[j]
    pred = CD(x, i, a)[int(dual)] * r[j]
    for s in signs:
        y = step(x, i, s) if dual else x
        t = -s if dual else s
        w = step(y, i, t)
        for v in signs:
            q = G(y, i, t, a) * G(w, j, v, a)
            out += v * frame(y).inv() * q[:4, 4] / (2 * h)
        pred += P(y, i, t, a) * b(w, j, a, False) / 2
    assert out == pred


def displacement():
    stars = [z, step(z, 0, 1), step(z, 2, -1)]
    for x, a, i, dual in product(stars, (0, 15), range(4), (False, True)):
        b(x, i, a, dual)
        for j in range(4):
            if j != i:
                d(x, i, j, a, dual)
    print(
        "Original one/two affine legs, both marks and both orientations: 48 axial and 144 transverse vector identities"
    )


def lines():
    for a, i in product((0, 15), range(4)):
        L, V = {0: eye4}, {0: eye4}
        for s in signs:
            for k in range(6):
                A = P(step(z, i, s * k), i, s, a)
                L[s * (k + 1)] = L[s * k] * A
                V[s * (k + 1)] = A.inv() * V[s * k]
        for k in range(-5, 6):
            x = step(z, i, k)
            C, D = CD(x, i, a)
            A, B = P(x, i, 1, a), P(x, i, -1, a).inv()
            assert A - B == C - (B - eye4) ** 2 * B.inv()
            assert L[k + 1] - 2 * L[k] + L[k - 1] == L[k] * C
            assert V[k + 1] - 2 * V[k] + V[k - 1] == D * V[k]
            assert L[k] * V[k] == eye4
            assert L[k].det() == (ell(x, a) / ell(z, a)) ** 4 * frame(x).det() / frame(z).det()
        for sign in signs:
            for k in range(1, 7):
                off = range(1, k) if sign == 1 else range(k)
                rhs = eye4 + sign * k * (L[1] - eye4)
                for w in off:
                    rhs += (k - w) * L[sign * w] * CD(step(z, i, sign * w), i, a)[0]
                assert rhs == L[sign * k]
    print(
        "88 noncommuting straight segments, primal and inverse second differences, determinant, 96 integrated identities"
    )


def total():
    def sq(M):
        return (M.T * M).trace()

    for x in [z, step(z, 0, 1), step(z, 2, -1)]:
        w, v, c = 0, 0, 0
        for a, i in product((0, 15), range(4)):
            c += CD(x, i, a)[0].trace()
            for t in signs:
                A = P(x, i, t, a)
                w += sq(A)
                v += sq(A - eye4)
                assert sq(A) + sq(A.inv()) - 8 == sq(A - A.inv().T)
        assert w - 64 - 2 * c == v
    print("Three exact totals W and 48 reciprocal identities")


def controls():
    J2 = Matrix([[0, 1], [-1, 0]])
    J = diag(J2, J2)
    assert J.T == -J and J**2 == -eye4
    assert (eye4 + J).inv() + (eye4 - J).inv() - 2 * eye4 == -eye4
    X = eye4 * 0
    X[:2, 2:] = J2
    G = zeros(4)
    G[:2, 2:] = G[2:, :2] = eye(2)
    for k in range(-42, 43):
        T = eye4 + k * J
        assert T.T * T == (1 + k * k) * eye4
        L = eye4 + k * X
        assert L.T * G * L == G and L.inv() == eye4 - k * X
    print("Two independent negative controls: first sum only and neutral signature")


if __name__ == "__main__":
    displacement()
    lines()
    total()
    controls()
