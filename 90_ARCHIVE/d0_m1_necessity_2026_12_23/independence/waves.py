"""A short-wavelength family on the actual §7 clock.

Verify the two exact sources and a pure frame control. The continuum
computation uses symbolic identities, the edges and all 148 changes
are submitted to the archived integer counter after rounding.
"""
import contextlib
from fractions import Fraction as Q
from functools import lru_cache
import io
import json

import numpy as np
import sympy as sy

from check_access import clock, need, paper
from check_price import SIGNS

mp = paper.mp
eta = paper.ETA


def continuum():
    # G = F^T F. In null Rosen coordinates the only possible Ricci entry
    # is -tr(G^-1 G'')/2 + tr((G^-1 G')^2)/4. We verify this expression
    # without differentiating numerical samples or a trigonometric norm.
    c, nu, a, da, s, C, p, q = sy.symbols("c nu a da s C p q")
    B = sy.groebner([C*C - 1 - s*s, p*p+q*q-1], C, p, q, s, nu, a, da, c,
                    domain=sy.QQ, order="lex")

    def zero(x):
        return B.reduce(sy.cancel(x).as_numer_denom()[0].expand())[1] == 0

    def matrix(x):
        return all(zero(w) for w in x)

    identity = sy.eye(2)
    H, K, J = (sy.Matrix(v) for v in (((p, q), (q, -p)), ((-q, p), (p, q)),
                                       ((0, -1), (1, 0))))
    F = a*(C*identity+s*H)
    inv = (C*identity-s*H)/a
    dF = da*(C*identity+s*H)+a*nu*s*K
    ddF = -c*c*F+2*da*nu*s*K-a*nu**2*s*H
    need(matrix(F*inv-identity), "coframe inverse")
    Gp = dF.T*F+F.T*dF
    Gpp = ddF.T*F+2*dF.T*dF+F.T*ddF
    gi = inv*inv.T
    R = -(gi*Gpp).trace()/2+((gi*Gp)**2).trace()/4
    b = nu*s*C
    need(matrix(dF*inv-da/a*identity-b*K+nu*s*s*J), "two spin components")
    need(zero(R - 2*(c*c-b*b)), "Rosen curvature")
    # The massless equations reduce to the derivative in the *other*
    # null coordinate of a function of u alone.
    need(zero(p**2+q**2-1), "scalar pair")
    return "R_uu=2(c²-b²)=3A²"


def frame(kind, freq, u, phase=None):
    """u=t-z, transverse order x,y. Return quantities before multiplying K by h."""
    c = mp.mpf(1)/4
    b, A = c, mp.mpf(0)
    if kind == "scalar":
        b, A = mp.mpf(0), c*mp.sqrt(mp.mpf(2)/3)
    elif kind == "mix":
        b, A = 3*c/5, 4*c*mp.sqrt(mp.mpf(2)/3)/5
    elif kind in ("flat_frame", "limit"):
        b = mp.mpf(0)
    else:
        need(kind == "vacuum", "wave choice")
    if phase is None:
        phase = mp.atan2(4, 3)
    t = freq*u+phase
    p, q = mp.cos(t), mp.sin(t)
    H = np.array([[p, q], [q, -p]], dtype=object)
    P = np.array([[-q, p], [p, q]], dtype=object)
    J = np.array([[0, -1], [1, 0]], dtype=object)
    I = np.eye(2, dtype=object)
    eps = mp.asinh(2*b/freq)/2
    C, s = mp.cosh(eps), mp.sinh(eps)
    a, da = mp.cos(c*u), -c*mp.sin(c*u)
    F = a*(C*I + s*H)
    S = (da/a)*I+b*P
    antisym = -freq*s*s*J
    if kind == "flat_frame":
        angle = c*q/freq
        F = mp.cos(angle)*I+mp.sin(angle)*J
        S = 0*I
        antisym = c*p*J
    elif kind != "limit":
        need(abs(2*(c*c-b*b)-3*A*A) < mp.mpf("1e-70"), "Einstein source")
    e = np.eye(4, dtype=object)
    e[1:3, 1:3] = F
    omega = np.zeros((4, 4, 4), dtype=object)
    omega[0, 1:3, 1:3], omega[3, 1:3, 1:3] = -antisym, antisym
    for i in (1, 2):
        v = S @ F[:, i-1]
        omega[i, 1:3, 0] = omega[i, 0, 1:3] = v
        omega[i, 1:3, 3] = -v
        omega[i, 3, 1:3] = v
    ell = np.array([mp.exp(A*q/freq), mp.exp(A*p/freq)], dtype=object)
    y = np.array([[4*z, 0, 0, 4*z] for z in (A*p, -A*q)], dtype=object)
    need(np.array_equal(omega.transpose((0, 2, 1)) @ eta, -eta @ omega), "spin lift")
    # y = 4 e g^-1 dPhi, so the signs at the two ends of u=t-z coincide.
    return e, ell, y, omega


def prepared(kind, n):
    M, freq = n**6, n.bit_length()-1
    need(n == 2**freq, "one refining sequence")

    def quant(v):
        x = int(mp.floor(M*v+mp.mpf("0.5")))
        need(abs(x) < 8*M-1, "signed reserve")
        return x

    @lru_cache(None)
    def data(i):
        return frame(kind, freq, mp.mpf(i)/(2*n))

    @lru_cache(None)
    def read(pos):
        e, ell, y, spin = data(pos[0]-pos[3])
        odd = [i for i, x in enumerate(pos) if x % 2]
        if not odd:
            return tuple(map(quant, e.flat))+(0,)*48+tuple(map(quant, [*ell, *y.flat]))
        need(len(odd) == 1, "midpoint")
        r = odd[0]
        row = [0]*74
        for j in range(2):
            corr = (np.outer(e[:, r], y[j])-np.outer(y[j], e[:, r])) @ eta / 4
            K = (spin[r]+corr)/n
            first = 16+24*j+6*r
            row[first:first+6] = [s*quant(K[m, k]) for s, (m, k) in zip(SIGNS, paper.BASIS)]
        return tuple(row)
    return read


def centre(kind, n, markers):
    rows = clock.issued_differences(n, prepared(kind, n), markers, widths=(n**6, n**12))
    need(len(rows) == 74 and all(len(pair) == 2 for pair in rows), "independent sides")
    scale = Q(n**8, 32*(2*n**12)**4)
    actual = [[s*int(r)*scale for r, s in zip(pair, (-1, 1))] for pair in rows]
    target = [0]*74
    if kind == "limit":
        target[0] = target[3] = Q(-1, 8)
        target[12] = target[15] = Q(1, 8)
    error = max(abs(v-t) for row, t in zip(actual, target) for v in row)
    load = sum(abs(v) for row in actual for v in row)/(18*148)
    return error, load


def run():
    mp.dps = 90
    out = {"continuum": continuum(), "profiles": {}}
    with contextlib.redirect_stdout(io.StringIO()):
        markers = clock.literal_retention()
    for kind in ("limit", "scalar", "vacuum", "mix", "flat_frame"):
        values = {n: centre(kind, n, markers) for n in (64, 1024, 16384)}
        need(values[64][0] > values[1024][0] > values[16384][0], "peak raw row")
        if kind == "limit":
            need(values[16384][0] < Q(1, 10**10) and
                 abs(values[16384][1]-Q(1, 2664)) < Q(1, 10**12), "limit has a source")
        else:
            need(values[16384][0] < Q(1, 500) and values[16384][1] < Q(1, 10**5),
                 "two signs at high resolution")
        out["profiles"][kind] = {n: [float(v[0]), float(v[1])] for n, v in values.items()}
    return out


if __name__ == "__main__":
    print(json.dumps(run()))
