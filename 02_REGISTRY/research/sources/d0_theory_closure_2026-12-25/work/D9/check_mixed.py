"""Точечная проверка (3)–(5),(9),(10) для поперечных пар в MIXED_RU.md."""

from itertools import product
from random import Random
import sympy as sp
from functools import lru_cache

rng = Random(291022)


def mat():
    return sp.Matrix(4, 4, [rng.randrange(-2, 3) for _ in range(16)])


S = sp.Matrix([[1, 1, 0, 0], [0, 1, 2, 0], [0, 0, 1, 1], [0, 0, 0, 1]])
H = S.T * sp.diag(1, -1, -1, -1) * S
G = H.inv()
J = mat()
i, j = 1, 3


def col(A):
    return A[i, j] - A[j, i]


def HJ(V):
    return sp.trace(J) * V - J * V - V * J.T


def B(Y):
    return col(HJ(Y * G))


def B0(Y):
    return col(Y * G)


def X(Y):
    A = Y * G
    return HJ((A - A.T) / 2) * H


def N(Y):
    return Y.T * H + H * Y - sp.trace(Y) * H / 2


def E(P, Y):
    return -col(HJ(Y * G * P * G)) + col(X(Y) * G * P * G)


@lru_cache(None)
def line(k, n):
    return mat()


def axis(k, u, v):
    return line(k, v if k == i else u)


def mult(k, u, v, t):
    A = axis(k, u, v)
    return A + t * X(A)


def signed(sig, tau, t):
    F = mult(i, 0, 0, t)
    Fp = mult(i, 0, tau, t)
    L = mult(j, 0, 0, t)
    Lp = mult(j, sig, 0, t)
    D = tau * (Lp - L) - sig * (Fp - F)
    P = sig * tau * (F * Lp - L * Fp) - D * (tau * L + sig * Fp)
    if tau < 0:
        P += Lp**2 - L**2
    if sig < 0:
        P -= Fp**2 - F**2
    # Четыре шага, прямое произведение рядов.
    linear = sp.zeros(4)
    second = sp.zeros(4)
    for Y, e in [(F, sig), (Lp, tau), (Fp, -sig), (L, -tau)]:
        second += linear * (e * Y) + (Y**2 if e < 0 else sp.zeros(4))
        linear += e * Y
    assert linear == D and second == P
    return P


def average(t):
    F = mult(i, 0, 0, t)
    L = mult(j, 0, 0, t)
    Cf = (mult(i, 0, -1, t) + mult(i, 0, 1, t)) / 2
    Cl = (mult(j, -1, 0, t) + mult(j, 1, 0, t)) / 2
    return F * (Cl - L) + Cf * L - Cl * Cf


def self_terms(t):
    # Единственные собственные квадраты после суммы по знакам.
    return (
        (mult(i, 0, 1, t) ** 2 - mult(i, 0, -1, t) ** 2)
        - (mult(j, 1, 0, t) ** 2 - mult(j, -1, 0, t) ** 2)
    ) / 4


for _ in range(7):
    line.cache_clear()
    for k in [i, j]:
        Y = axis(k, 0, 0)
        assert X(Y).T * H + H * X(Y) == sp.zeros(4)
        assert B0(X(Y)) == B(Y)
    for t in [-1, 0, 1]:
        M = sp.zeros(4)
        for s, u in product([-1, 1], repeat=2):
            M += s * u * signed(s, u, t)
        assert M / 4 == average(t) + self_terms(t)
    # Проверяем разность линейной части по смещённой форме.
    Y = axis(j, 0, 0)
    P = N(axis(i, 0, 0))
    z = sp.symbols("z")
    G1 = (H + z * P).inv()
    a = col(HJ(Y * G1)) - col(X(Y) * G1)
    assert a.subs(z, 0) == 0 and sp.diff(a, z).subs(z, 0) == E(P, Y)
print(
    "7 наборов. Оба знака направлений. Прямой ряд, компенсация, производная обратной формы и остаток из двух собственных квадратов проверены точно."
)
