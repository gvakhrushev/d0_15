"""Direct coefficient of epsilon^2 of complete N from the kinetic primitive."""

from sing import (
    A,
    B,
    C,
    D,
    G,
    axis_0,
    J,
    L,
    Mat,
    N,
    S,
    W,
    Z,
    a,
    b,
    c,
    d,
    delta,
    diag,
    f,
    g,
    h,
    pair,
    t,
    u,
    v,
    x,
    y,
)
from sing2 import Kr, qmix, qpol
from sing3 import E, F, qW
from sympy import Rational as Q
from check_clean import coefficient, lower_first, answer, pair as exact

n = S.symbols("n")


def trueQ(sub):
    dct = {A: 2, B: 3, u: 2, v: 3, D: 2, E: 3, F: 1, n: 2, f: -5, g: 1, h: -7}
    dct.update(sub)
    Zt = (t * (Z + n * W) + t * t * (A * u * axis_0 + (B - u * u + v * v - n * D) * L)).subs(dct)
    st = (N + t * delta - t**3 * (u**3 * axis_0 + v**3 * J) / 4).subs(dct)
    Ct = (C + t * diag(0, 0, E, F) + t**2 * diag(u * u, v * v, 0, 0) / 2).subs(dct)
    at = Mat([1 / (t * u), 1 / (t * v), (1 - Ct[2, 2]) * (1 - t * D) / 2, (1 - Ct[3, 3]) / 2]).subs(
        dct
    )
    Gt = G.subs(dct)
    Nt = lower_first(Gt, coefficient(Gt, Ct, st, at, Zt))
    pieces = [[m.applyfunc(lambda w: S.expand(w).coeff(t, k)) for m in Nt] for k in range(3)]
    VV = [answer(Gt, p)[0] for p in pieces]
    val = [sum(exact(Gt, pieces[k], VV[q - k]) for k in range(q + 1)) for q in range(3)]
    expected = qpol().subs(dct) + qmix().subs(dct) + Kr(Z, Z).subs(dct)
    expected += 2 * (E * pair(Z).diff(c) + F * pair(Z).diff(d)).subs(dct)
    expected += (2 * n * qW() + n**2 * Kr(W, W)).subs(dct)
    print(val, expected)
    assert val == [0, 0, expected]


if __name__ == "__main__":
    trueQ({a: 1, b: 1, c: Q(1, 3), d: Q(3, 4), x: 2, y: 3, n: 0})
    trueQ({a: 1, b: 0, c: Q(1, 3), d: Q(3, 4), x: 2, y: 3, n: 0})
    trueQ({a: 1, b: 1, c: Q(1, 3), d: Q(1, 3), x: 2, y: 3})
    trueQ({a: 2, b: 1, c: Q(1, 3), d: Q(1, 3), x: 5, y: 4})
