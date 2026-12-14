"""IT1–34. Two late questions on the actual r,t suffix.

Interval bounds use rational outward rounding. Matrix exercises use a
small live bank and fixed spectators. No physical tariff is assumed.
"""
from fractions import Fraction as F
from itertools import combinations
from math import log, sqrt
from pathlib import Path

import numpy as np

from check_port_record import (CX, G, X, Z, a, close, mm, native, need,
                               p, prior, proj, sq, v)

need(prior.blob(Path(__file__).with_name("check_port_record.py")) ==
     "a91b21b9cc3e91a993fa2aab24e0ccb6a7e96c57", "IS input")
k, u, d, ell = p**3, 2*a*p, p**6, -log(p)
alpha = np.array([a, p, k, u])
beta = np.array([p, a, 0., 1.])
mu = np.array([p*p, k])
rng = np.random.default_rng(33436)


def bounds():
    # Scaled rational intervals. Outward rounding without a floating-point log.
    scale = 10**42

    class I:
        def __init__(self, lo, hi=None):
            self.l = F(int(F(lo)*scale//1), scale)
            self.h = -F(int(-F(lo if hi is None else hi)*scale//1), scale)
            need(self.l <= self.h, "interval order")

        def __neg__(self):
            return I(-self.h, -self.l)

        def __add__(self, other):
            y = box(other)
            return I(self.l+y.l, self.h+y.h)

        __radd__ = __add__

        def __sub__(self, y):
            return self+(-box(y))

        def __rsub__(self, y):
            return (-self)+y

        def __mul__(self, other):
            y = box(other)
            pts = [x*t for x in (self.l, self.h) for t in (y.l, y.h)]
            return I(min(pts), max(pts))

        __rmul__ = __mul__

        def __truediv__(self, other):
            y = box(other)
            need(y.l > 0, "positive denominator")
            return self * I(1/y.h, 1/y.l)

        def __pow__(self, n):
            y = I(1)
            for _ in range(n):
                y = y*self
            return y

        def check(self, left, right):
            need(F(left) < self.l <= self.h < F(right),
                 (left, float(self.l), float(self.h), right))

    def box(x):
        return x if isinstance(x, I) else I(x)

    def ln(y):
        t = (y-1)/(y+1)
        t2 = t*t
        power, out = t, I(0)
        for n in range(60):
            out += power/I(2*n+1)
            power = power*t2
        tail = (I(max(abs(power.l), abs(power.h)))/(1-t2)/121).h
        return 2*(out+I(-tail, tail))

    lo, hi = F(0), F(1)
    for _ in range(160):
        u = (lo+hi)/2
        if u**4+u*u < 1:
            lo = u
        else:
            hi = u
    aa = I(lo, hi)
    pp = aa*aa
    kk, uu, dd, unit = pp**3, 2*aa*pp, pp**6, -ln(pp)
    low, high = I(".064"), I(".194")
    (dd*low*(1-low)).check(F(1, 18**2), 1)
    (high/(1-high)).check(0, ".241")
    # gap >= twice the off-diagonal, det' uses only same-setting pairs.
    for coeff in (2*pp**2*aa*pp/pp, 2*pp**3*uu):
        (coeff**2*low*(1-low)).check(F(".085")**2, 1)
    for coeff in (16*pp**5*dd*kk*(1-2*high), pp**5*uu**2*(1-high)**2):
        (coeff/(2*pp)).check(".008", 1)
    for Q in (low, high):
        q, r = pp**2+kk*Q, 1-dd*(1-Q)
        (r*(1-r)).check(".042", ".05")
        x, y = kk*(ln(q)-ln(1-q))/unit, dd*(ln(r)-ln(1-r))/unit
        (kk+x).check(".031", ".094")
        (dd+y).check(".391", ".410")
        for t in (pp, pp**2):
            ((1-t)*x+t*y).check(".0016", ".2")
    ((dd**2/I(".042")-4*kk**2)/unit).check(-1, "-.30")
    print("IT8,12–13,19–20,25 rational bounds OK")


def suffix():
    # Actual readout suffixes on r,t, fixed Spin 2,3 and old wire 4.
    cx = native.Gate("CX", (0, 1))
    code = (cx, native.Gate("G", (1,)), cx)
    close(G, np.array(native.G_LOCAL.tolist(), float), "G")
    close(G@X@v, [0, 1], "conclusive test")
    close(G@v, [k, u], "success")
    close(proj(X@v)-proj(v), -k*Z, "IT3")
    close(G[0]**2 @ (X@v)**2, 2*k, "early dephasing")
    close([d-p*d, p*p*d], [p**8, p**8], "best classical translation")
    for s in range(2):
        word = (native.Gate("G", (0,)),)*s + code
        ex = native.Execution(5, (), (4,), word, native.G_CX_SOURCE_I, 0, (2, 3))
        native.validate_execution(ex, max_qubits=5, max_expanded_stages=4)
        mat = np.eye(4)
        for gate in word:
            act = CX if gate.op == "CX" else (
                np.kron(G, np.eye(2)) if gate.wires[0] == 0 else np.kron(np.eye(2), G))
            mat = mm(act, mat)
        for h, inp in enumerate([v, X@v]):
            y = mat@np.kron(inp, v)
            r0, r1 = (alpha, beta)[h][2*s:2*s+2]
            close(y, np.r_[r0*(G@v), r1, 0.], "IT9")
        close([sq(v[0]*(v@G@v)), sq(v[1]*v[0])], mu, "passive weights")
    print("IT3–9 native words, true tail and early registration control OK")


def matrix(Q, t):
    w = np.kron([1-t, t], mu)
    y = np.column_stack((alpha*sqrt(1-Q), -beta*sqrt(Q)))
    P = np.sum(y*y, axis=1)
    M = mm(y.T, (w/P)[:, None]*y)
    return w, y, P, M


def frames():
    for Q in (.064, .1292, .194):
        B = np.linalg.qr(rng.normal(size=(8, 2)))[0]
        b = np.kron(np.kron(v, v), v)
        for t in (0., p*p, .5, p, 1.):
            w, y, P, M = matrix(Q, t)
            Y = mm(B, y[:2].T)
            q, r = p*p+k*Q, 1-d*(1-Q)
            H = mm(Y.T, Y)
            close(H, [[1-q, a*p], [a*p, q]], "IT7")
            close(mm(Y, np.linalg.inv(y[:2].T)), B, "IT8")
            close(mm(Y, G.T), mm(B, y[2:].T), "common decoder")
            dark = H.astype(complex)
            dark[0, 1] += .5j*sqrt(d*Q*(1-Q))
            dark[1, 0] = dark[0, 1].conjugate()
            close(np.linalg.det(dark), .75*np.linalg.det(H), "complex control")
            close(np.diag(mm(G, mm(dark, G.T))), P[2:], "same A")
            close(P, [1-q, q, 1-r, r], "IT6")
            passive = np.kron(b, np.kron(v, v))
            h = 0.
            for j in range(4):
                head = np.r_[G@v, 0., 0.] if j % 2 == 0 else np.eye(4)[2]
                leaf = np.kron(B@y[j], head)
                h += [1-t, t][j//2]*sq(passive@leaf)/sq(leaf)
            close(h, (b@B)@M@(b@B), "IT10 measured compression")
            det, slope = 0., 0.
            for i, j in combinations(range(4), 2):
                c = w[i]*w[j]*(alpha[i]*beta[j]-alpha[j]*beta[i])**2
                det += c*Q*(1-Q)/(P[i]*P[j])
                slope += c*(((1-Q)*alpha[i]*alpha[j])**2-
                            (Q*beta[i]*beta[j])**2)/(P[i]*P[j])**2
            close(np.linalg.det(M), det, "IT12")
            lo, hi = np.linalg.eigvalsh(M)
            gap = hi-lo
            need(gap > .085 and slope/gap > .008, "IT13")
            close(hi+lo, p, "trace")
            eps = 1e-5
            diff = (np.linalg.eigvalsh(matrix(Q+eps, t)[3])-
                    np.linalg.eigvalsh(matrix(Q-eps, t)[3]))/(2*eps)
            close(diff, np.array([1., -1.])*slope/gap, "IT14", 2e-9)
            # Compensate the actual rotating two-frame, including eigenbasis.
            U = rng.normal(size=(8, 8))
            U -= U.T
            V = mm(B, np.linalg.eigh(M)[1][:, ::-1])
            dot = mm(U, V)
            normal = dot-mm(V, mm(V.T, dot))
            K = mm(dot, V.T)-mm(V, normal.T)
            close(K.T, -K, "IT15 skew")
            close(mm(K, V), dot, "IT15 full motion")
            gamma = slope/gap
            C = mm(mm(V, np.diag([hi, lo])), V.T)
            dotC = mm(U, C)-mm(C, U)+mm(mm(V, np.diag([-gamma, gamma])), V.T)
            rem = dotC-mm(K, C)+mm(C, K)
            close(-b@rem@b, gamma*((b@V)[0]**2-(b@V)[1]**2), "IT17")
    print("IT6–17 real and complex controls, RC3, stationary and moving frames OK")


def prices():
    def entropy(q):
        return -q*log(q)-(1-q)*log(1-q)

    def value(Q):
        q, r = p*p+k*Q, 1-d*(1-Q)
        x, y = 1+q-entropy(q)/ell, 1+r-entropy(r)/ell+.73
        a0, a1 = np.exp(-ell*np.array([x, y]))
        t = a1/(a0+a1)
        cost = (1-t)*x+t*y-entropy(t)/ell
        close(cost, -log(a0+a1)/ell, "IT22")
        close(y-x+log(t/(1-t))/ell, 0., "selector")
        joint = np.kron([.37, .63], [(1-t)*(1-q), (1-t)*q, t*(1-r), t*r])
        close(-joint@np.log(joint)-entropy(.37),
              entropy(t)+(1-t)*entropy(q)+t*entropy(r), "IT18")
        dx = k*(1+log(q/(1-q))/ell)
        dy = d*(1+log(r/(1-r))/ell)
        return cost, (1-t)*dx+t*dy, dy-dx

    for Q in (.064, .1292, .194):
        eps = 1e-5
        plus, minus = value(Q+eps), value(Q-eps)
        close((plus[0]-minus[0])/(2*eps), value(Q)[1], "envelope", 2e-9)
        curv = (plus[2]-minus[2])/(2*eps)
        q, r = p*p+k*Q, 1-d*(1-Q)
        close(curv, (d*d/(r*(1-r))-k*k/(q*(1-q)))/ell, "IT25", 2e-9)
        need(curv < -.3 and value(Q)[2] > .297, "IT25–26")
        for g in (0., -.001, .2, -2.):
            J = rng.normal(size=(42, 42))
            H = J+J.T
            w = rng.normal(size=42)
            h1, h2 = np.linalg.svd(H, compute_uv=False)[:2]
            bound = abs(curv)*sq(w)*h2/(h1+h2)
            need(np.linalg.norm(curv*np.outer(w, w)-g*H, ord=2) >= bound, "IT28")
    print("IT18–29 joint entropy, internal optimum, differential and rank bound OK")


def preparation():
    # One common two-bit move on the whole product, with hidden spectator.
    one = np.array([p, p*p])
    pair = np.outer(one, one)
    z = np.outer([0, 1]-one[1], [0, 1]-one[1])/k
    close(np.sum(pair*z*z), 1., "IT30 norm")
    close(np.sum(pair*z, axis=0), 0., "IT30 marginals")
    fixture = np.array([[[.08, .089], [.091, .18]],
                        [[.069, .073], [.075, .159]]])
    # Algebraic test of a positive mixed action with independent errors.
    errors = rng.uniform(-1e-5, 1e-5, size=fixture.shape)
    table = fixture+errors
    contrast = np.array([[1., -1.], [-1., 1.]])
    m = k*np.sum(one[:, None, None]*table*contrast)
    lower = k*np.sum(one[:, None, None]*(fixture*contrast-np.abs(errors)))
    need(m >= lower > 0., "IT32")
    h = .4
    costs = []
    for t in (-h, 0., h):
        weights = pair*(1+t*z)
        close(np.sum(weights, axis=1), one, "IT30")
        Q = np.sum(one[:, None, None]*weights*table)
        close(Q, np.sum(one[:, None, None]*pair*table)+t*m, "IT31")
        law = np.array([p*p+k*Q, 1-d*(1-Q)])
        costs.append([.37, .22]+Q*np.array([.31, -.73])+
                     (law*np.log(law)+(1-law)*np.log(1-law))/ell)
    D, A = np.array([1., -2., 1.])@np.array(costs)
    need(A-D < -.30*(h*m)**2, "IT33")
    need(D >= 4*(h*m*k)**2/ell and A >= 4*(h*m*d)**2/ell, "IT34")
    print("IT30–34 two-bit preparation and finite price differences OK")


if __name__ == "__main__":
    bounds()
    suffix()
    frames()
    prices()
    preparation()
