"""D9. Finite secant identity and exact K extraction even at a rank-three W."""

from itertools import combinations
from math import isqrt
import sympy as s

unit = s.eye(4)
r = [unit[:, j] for j in range(4)]
Q = s.Rational
eta = s.diag(1, -1, -1, -1)
E = [r[i] * r[j].T - r[j] * r[i].T for i, j in combinations(range(4), 2)]
X = [u * eta for u in E]


def cay(K):
    return 2 * (unit - K / 2).inv() - unit


def ls(A, v):
    return (A.T * A).inv() * (A.T * v)


def flat(A):
    return A.reshape(16, 1)


def skew_at(W, D):
    M = s.Matrix.hstack(*[flat(F * W) for F in E])
    z = ls(M, flat(eta * D))
    return eta * sum((a * F for a, F in zip(z, E)), s.zeros(4))


def recover(H1, H2):
    B1 = H1 * eta
    B2 = H2 * eta
    a3 = ls(s.Matrix.vstack(B1.T, B2.T, r[3].T), s.Matrix([0] * 8 + [1]))
    rows = [r[0]]
    for j, B in ((1, B2), (2, B1)):
        rows.append(ls(s.Matrix.vstack(B.T, r[j].T, r[3].T), s.Matrix([0] * 4 + [1, -a3[j]])))
    rows.append(a3)
    P = s.Matrix.hstack(*rows).T
    for j in (1, 2, 3):
        P[0, j] = P[j, 0]
    return 2 * (unit - P)


def run(n, pole):
    m = n**6
    T = n**12 * isqrt(n)
    h = Q(1, n)
    delta = Q(1, m)
    K = (
        (2 - h) * X[0]
        if pole
        else sum((u * Q(i, 32) for i, u in zip((3, -4, 5, -2, 6, 7), X)), s.zeros(4))
    )
    R = cay(K)
    L = (unit + R) / 2
    V = eta + (r[3] + h * r[0] / 2) * r[3].T
    W = V - h * r[0] * r[3].T / 2
    assert W.rank() == V.rank() == 3

    def hat(A):
        return A.applyfunc(lambda x: s.floor(T * x + Q(1, 2)) / T)

    assert hat(V) == V
    sec = []
    for F in X[:2]:
        p = cay(K + delta * F) * R.inv()
        U = V + (p - unit) * W
        assert max(map(abs, U)) < 8
        H = L * F * eta * L.T * eta
        assert H * W == (unit - delta * L * F / 2) * (U - V) / delta
        sec.append((hat(U) - V) / delta)
    peak = max(map(abs, sec[0]))
    if pole:
        assert peak > n / 4
        print("rank-three W, inverse pole n", n, "D1/n", float(peak / n))
        return
    start = s.zeros(4)
    for k in range(2):
        H1, H2 = [skew_at(W, (unit - delta * start * F / 2) * Z) for F, Z in zip(X, sec)]
        estimate = recover(H1, H2)
        if k == 0:
            start = (unit - estimate / 2).inv()
    exact = estimate.applyfunc(lambda t: s.floor(m * t + Q(1, 2)) / m)
    assert exact == K
    print(
        "rank-three W, exact raw K n",
        n,
        "error in step units",
        float(max(map(abs, m * (K - estimate)))),
    )


if __name__ == "__main__":
    for n in (64, 256, 1024, 4096):
        run(n, True)
        run(n, False)
