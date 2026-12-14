"""IS1–39. Exact intervals and tests on a small controlled bank.

The product test exercises all event amplitudes and arbitrary protected
columns. It does not instantiate the giant grid, its clocks or a physical
choice of the historical price.
"""
from fractions import Fraction as F
from math import cos, sin
from pathlib import Path

import numpy as np

from check_input_response import (CX, G, J, X, Z, Z0, a, close, need, p, prior,
                                  proj, rotation, sq, v)

need(prior.blob(Path(__file__).with_name("check_input_response.py")) ==
     "a0cf1a1cc1887b8ce074cb3ad6f6df3427f947cc", "IQ input")
native = prior.native
H = np.linalg.matrix_power(G, 512)
c, s = H[:, 0]
k, d = s*s, (a+p)**2*c*c
b = np.array([p, p**3])
qbase = np.array([p, p*p])
slopes = np.array([-p**3, p**3])
perp = J @ v
rng = np.random.default_rng(33435)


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
    cc = aa
    for _ in range(9):
        cc = 2*cc**2-1
    kap = 1-cc**2
    kap.check(".93793", ".93794")
    dd = cc**2*(aa+pp)**2
    dd.check(".12238", ".12239")
    (cc**2*(aa-pp)**2).check(".0017", ".0018")
    ell = -ln(pp)
    eps = I(".00005")
    (2*kap*pp**7-eps).check(".064", ".065")
    (6*kap*pp**7+eps).check(".193", ".1939")
    (1-dd*I(".194")/pp**2).check(".93", "1")
    (pp**2-dd*I(".194")-I(".59")**2).check("0", ".02")
    (pp**3*dd).check(".02", ".03")

    def gains(Q):
        q = pp**2+pp**3*Q
        m = dd*Q
        g1 = pp**3*(1+ln(q/(1-q))/ell)
        # Group log terms as ratios to avoid poorly convergent series.
        g2 = pp**3+2*dd+(pp**3*ln((q-m)/(1-q-m))
                         +dd*(2*ln(m*64)-12*ln(I(2))-ln(q-m)-ln(1-q-m)))/ell
        return g1, g2

    for val in (".064", ".194"):
        g1, g2 = gains(I(val))
        g1.check(".031", ".094")
        g2.check("-1.83", "-1.18")
    g1, g2 = gains(4*kap*pp**7)
    g1.check(".06252189", ".06252190")
    g2.check("-1.43042", "-1.43041")
    n, x = 36352, F(2, 55)
    need(176 < 359*(1-x*x)*(1-x/n) and 3*x*10**5 < n and
         n < 10**(5*n-180000), "IS20 with n! >= (n/3)^n")
    print("IS6,10,13,20,24–26 exact bounds and opposite registration signs")


def native_tail():
    # e=0, f=1, second tail=2, Spin=3,4, untouched old=5.
    def spec(gates):
        return native.Execution(6, (), (5,), tuple(gates),
                                native.G_CX_SOURCE_I, 0, (3, 4))

    def cx(i, j):
        return native.Gate("CX", (i, j))

    def g(i):
        return native.Gate("G", (i,))

    swap = (cx(0, 1), cx(1, 0), cx(0, 1))
    inv = native.inverse_word(spec([g(1)]), max_qubits=6, max_expanded_stages=11)
    encode = (cx(1, 2), g(2), cx(1, 2))
    need(len(inv) == 11, "eleven paid calls")
    gates = swap+inv+encode
    native.validate_execution(spec(gates), max_qubits=6, max_expanded_stages=17)
    close(G, np.array(native.G_LOCAL.tolist(), float), "actual G")
    li = np.array(native.L_I.tolist(), float)
    close(li@li, -np.eye(4), "Spin sign")
    # Exhaust every input column, retaining Spin and old.
    mat = np.eye(64)
    for step, gate in enumerate(gates, 1):
        wires = gate.wires
        if gate.op == "CX":
            block = CX
        elif gate.op == "G":
            block = G
        else:
            need(gate.op == "SourceI", "grammar")
            block = np.kron(np.diag([1., 0.]), np.eye(4))+np.kron(np.diag([0., 1.]), li)
        trans = list(wires)+[j for j in range(7) if j not in wires]
        temp = mat.reshape((2,)*6+(64,)).transpose(trans)
        mat = (np.einsum("ab,bc->ac", block, temp.reshape(len(block), -1))).reshape(temp.shape).transpose(
            np.argsort(trans)).reshape(64, 64)
        if step == 3:
            swapped = np.kron(np.eye(4)[[0, 2, 1, 3]], np.eye(16))
            close(mat, swapped, "AD2")
        if step == 14:
            close(mat, np.einsum("ab,bc->ac", np.kron(np.kron(np.eye(2), G.T), np.eye(16)), swapped), "G inverse")
    for state, head, tail in [(v, 0, G@v), (perp, 1, np.array([1., 0.]))]:
        src = np.kron(np.kron(state, v), v)
        dst = np.kron(np.kron(v, np.eye(2)[head]), tail)
        close(np.einsum("ab,bc->ac", mat, np.kron(src[:, None], np.eye(8))), np.kron(dst[:, None], np.eye(8)),
              "IS25 all old and Spin inputs")
    print("IS5,22–25 native handoff, inverse and second 0/10 on 64 columns")


def instrument():
    code = CX@np.kron(np.eye(2), G)@CX
    close(code@np.kron([1., 0.], v), np.kron([1., 0.], G@v), "head zero")
    close(code@np.kron([0., 1.], v), np.eye(4)[2], "head one")
    for marker in [np.kron(Z, np.eye(2))@CX, CX]:
        for Q in (0., .06456, 4*k*p**7, .19386):
            t = Q/k
            out = np.zeros((2, 2, 2, 2))
            for j, weight in enumerate([1-t, t]):
                V = H if j else np.eye(2)
                y = marker@np.kron(V@G.T@v, v)
                y = np.kron(G@V.T, np.eye(2))@y
                out[j] = np.sqrt(weight)*(np.kron(np.eye(2), code)@np.kron(y, v)).reshape(2, 2, 2)
            close(out[:, :, 1, 1], 0., "no 11")
            q = np.array([sq(out[:, :, i]) for i in range(2)])
            m = np.array([sq(np.einsum("j,ijk->ik", perp, out[:, :, i])) for i in range(2)])
            close(q, qbase+Q*slopes, "IS6")
            coeff = d if marker[2, 3] < 0 else (a-p)**2*c*c
            close(m, [coeff*Q]*2, "IS5 sign and sign-free")
            if marker[2, 3] < 0:
                h = 0.
                for i in range(2):
                    y = out[:, :, i].transpose(1, 0, 2)
                    if i:
                        y = y[..., 0]
                    y = y.reshape(2, -1)
                    beta = 1-d*Q/q[i]
                    close(sq(v@y)/q[i], beta, "IS7")
                    z = (v@y)/np.sqrt(q[i]*beta)
                    target = np.eye(len(z))[0]
                    if abs(target@z) < 1-1e-13:
                        axis = target-(target@z)*z
                        axis /= np.linalg.norm(axis)
                        A = np.outer(axis, z)-np.outer(z, axis)
                        R = np.eye(len(z))+np.sqrt(1-(target@z)**2)*A+(1-target@z)*(A@A)
                    else:
                        R = np.sign(target@z)*np.eye(len(z))
                    close(R@z, target, "recovery")
                    col = (y@R.T).ravel()/np.sqrt(q[i])
                    passive = np.kron(v, target)
                    h += b[i]*(passive@proj(col)@passive)
                close(h, b@(1-m/q), "IS9 actual projected branches")
                if Q > 0:
                    joint = np.r_[q-m, m]
                    close(joint.sum(), 1., "IS25")
                    need(np.min(joint) > 0, "four reached leaves")
                    close(np.outer(b, b).sum(), (p+p**3)**2, "IS27")
    # Extra environment of the marker and arbitrary phases.
    for _ in range(6):
        w = rng.normal(size=(2, 2, 3))+1j*rng.normal(size=(2, 2, 3))
        w *= np.sqrt(np.array([qbase, qbase[::-1]]).T)[:, :, None]/np.linalg.norm(
            w, axis=2, keepdims=True)
        for row in w:
            actual = G@H.T@np.diag([c, s])@row
            diff = sq(row[1]-row[0])
            close(sq(perp@actual), k*(1-k)*diff, "IS6 complex")
            need((a-p)**2 <= diff <= (a+p)**2, "IS6 triangle")
    print("IS3–9 measured columns, sign choices, marker with memory")


def mm(x, y):
    return np.einsum("ab,b...->a...", x, y)


def completion():
    q = .1292
    probs = qbase+q*slopes
    u = 1-d*q/probs
    rates = d*qbase/probs**2
    eig = np.array([0., .1, .7, 1.])
    for angles in ([0., 0.], [0., np.pi/2], [np.pi/2, 0.], [np.pi/2]*2, [.3, .8]):
        theta = np.array(angles)
        chi = np.cos(theta)**2
        h = (b*u)@chi
        M = 1-Z0+Z0*h*eig
        W = Z0*np.sum(eig/M)
        gamma = W*((b*rates)@chi)
        if max(chi) > .5:
            need(gamma > .02*W, "IS10 positive")
        else:
            need(gamma < 1e-32, "two dark branches")
        for i in range(2):
            curv = (2*W*b[i]*u[i]*(2*chi[i]-1)
                    +np.sum((Z0*eig/M)**2)*(b[i]*u[i]*sin(2*theta[i]))**2)
            if chi[i] < .25:
                need(curv < -.9*W*b[i]*u[i], "IS12 curvature")
        def price(Q, angle):
            compressed = (b*(1-d*Q/(qbase+slopes*Q)))@(np.cos(angle)**2)
            return -np.log1p(Z0*(compressed*eig-1)).sum()

        def other(Q, angle):
            return Z0*(sin(Q-angle[0])+Q*angle[1]**2)

        def full(Q, angle):
            return price(Q, angle)+other(Q, angle)

        def derivative(fun, dq, da):
            t = 1.e-5
            return (fun(q+t*dq, theta+t*da)-fun(q-t*dq, theta-t*da))/(2*t*Z0)
        step = np.array([-.8, .4])
        close(derivative(full, 1., step), gamma/Z0+derivative(other, 1., 0.)+
              derivative(full, 0., step), "IS14 with coupled cost", 2e-9)
    # Full real tangent lift of a two-frame, followed by an arbitrary terminal test.
    O = np.linalg.qr(rng.normal(size=(6, 2)))[0]
    R = rng.normal(size=(6, 6))
    Rd = R-R.T
    dO = mm(Rd, O)
    A = mm(O.T, dO)
    B = dO-mm(O, A)
    K = mm(mm(O, A), O.T)+mm(B, O.T)-mm(O, B.T)
    close(K.T, -K, "IS15 skew")
    close(mm(K, O), dO, "IS15 columns")
    need(np.linalg.norm(K, 2) <= 2*np.linalg.norm(dO, 2), "lift bound")
    t = q/k
    weights = np.sqrt([1-t, t])
    D = np.stack([np.outer(v, v), (G@H.T)@np.diag([c, -s])@np.stack([v, X@v])])
    Y = np.einsum("j,ij,jkl->ikl", weights, O, D)
    Yq = np.einsum("j,ij,jkl->ikl", np.array([-1., 1.])/(2*k*weights), O, D)
    close(sq(Yq), 1/(4*k*k*t*(1-t)), "IS16")
    U = rng.normal(size=Y.shape)
    W = rng.normal(size=Y.shape)
    dY = np.einsum("j,ij,jkl->ikl", weights, dO, D)+Yq
    # P(Y) depends jointly on amplitudes and squared amplitudes.
    def dp(dy):
        return 4*(Y*U).sum()**3*(dy*U).sum()+2*(Y*W*dy).sum()

    close(dp(dY)-dp(mm(K, Y)), dp(Yq), "IS17 nonlinear", 2e-10)
    test = np.array([[.3, .8], [.5, -.2]])
    close(sq(mm(np.eye(6), Y).reshape(6, 4)@test.ravel()),
          sum(weights[j]**2*(D[j]*test).sum()**2 for j in range(2)),
          "fixed reader mixture")
    print("IS9–17 return, curvature, joint tangent lift, nonlinear terminal cost")


def measured_shift(angle):
    # Root -> common square calls -> router to two one-dimensional
    # sectors. Each branch births a 2-state helper, then has a real
    # square edge and its leaf. The defect closure gives a short cycle.
    n = 6
    off = 2*(n+1)
    D = off+10
    T = np.zeros((D, D))
    for j in range(n):
        T[2*j+2:2*j+4, 2*j:2*j+2] = rotation(angle if j == 2 else .03)
    for i in range(2):
        row = off+i*5
        T[row, off-2+i] = 1.
        T[row+1:row+3, row] = v
        T[row+3:row+5, row+1:row+3] = X
        T[i, row+3:row+5] = v@X
        T[row+1:row+3, row+3:row+5] = proj(perp)@X
    close(mm(T.T, T), np.eye(D), "unitary RC1")
    return T, n


def clocks():
    a0, N = measured_shift(.1)
    a1, _ = measured_shift(.42)
    r, t = np.eye(len(a0)), np.eye(len(a1))
    found_short = found_long = False
    for j in range(1, 3*N+1):
        r, t = mm(r, a0), mm(t, a1)
        if j < N:
            close(np.trace(r), np.trace(t), "IS19 low traces")
            found_short |= abs(np.trace(r)) > .1
        else:
            found_long |= abs(np.trace(r)-np.trace(t)) > .01
    need(found_short and found_long, "IS19 short fixed loop and changed long loop")
    Q0, Q1 = .1291, .1293
    for eps in (0., .00001, .0004):
        def Jmin(Q, theta):
            h = (b*(1-d*Q/(qbase+slopes*Q))).sum()*cos(theta)**2
            return -4*np.log1p(Z0*(h-1))

        lower = 4*Z0*(.02*(Q1-Q0)-b.sum()*eps**2/(1-Z0))
        need(Jmin(Q1, 0.)-Jmin(Q0, eps) >= lower > 0., "IS21")
    print("IS19–21 unchanged short cycles with nonzero moments and changed long cycles")


def transfer():
    # IS28: a projective prior record precludes the other test.
    E = proj(v)
    F0 = np.diag([1., 0.])
    close(np.linalg.norm(E@F0-F0@E, 2), a*p, "IS28")
    # One marked column per input direction, with a hidden mixed direction.
    coeffs = rng.normal(size=(16, 42))
    omega = rng.normal(size=42)
    A = np.column_stack((np.eye(42), coeffs.T))
    lift = np.vstack((np.eye(42), np.zeros((16, 42))))
    close(mm(A, lift), np.eye(42), "IS29")
    error = .00001*rng.normal(size=58)
    actual = mm(A.T, omega)+error
    need(np.linalg.norm(omega) <= np.linalg.norm(actual)+np.linalg.norm(error),
         "IS31 converse")
    need(np.linalg.norm(actual) <= np.linalg.norm(A, 2)*np.linalg.norm(omega)
         +np.linalg.norm(error), "IS31 direct")
    # The record is on wire 0, port 1, auxiliary working state 2.
    P = np.kron(F0, np.eye(4))
    B = np.kron(np.eye(2), np.kron(E, np.eye(2)))
    U = np.kron(np.eye(2), np.kron(E, rotation(.8))+np.kron(np.eye(2)-E, X))
    close(mm(U.T, mm(mm(P, B), U)), mm(P, B), "IS32 controlled storage")
    y = rng.normal(size=8)
    y /= np.linalg.norm(y)
    for t in [.00001, .021, .19]:
        V = np.kron(np.eye(2), np.kron(rotation(t), np.eye(2)))
        need(abs(sq(mm(B, mm(V, y)))-sq(mm(B, y))) <= abs(sin(t)), "IS33")
        F1 = rotation(t).T@E@rotation(t)
        delta = max(1-v@F1@v, abs(F1[0, 0]-p))
        eps = min(1., ((1+p)*delta+2*a*p*np.sqrt(delta))/p**2)
        need(perp@F1@perp < eps and 1-v@F1@v < eps, "IS35")
    # Same port-only calibration on one bank input cannot cover an omitted control.
    bad = np.kron(np.eye(2), np.kron(np.eye(2), F0)+np.kron(Z, np.eye(2)-F0))
    for j in range(2):
        z = np.kron(np.kron([1., 0.], v), np.eye(2)[j])
        prob = sq(mm(B, mm(bad, z)))
        close(prob, [1., (p-p**2)**2][j], "IS34 hidden bank")
    print("IS28–35 two tests, calibration and illicit side channel")


def common_procedure():
    table = np.array([[0., 0., 1.], [0., .4, 0.], [0., .4, 1.], [.4, 0., 0.]])
    r = p**3
    delta = .4
    need((1-r)*delta > r, "IS36 resolution")
    weights = (1-r)*r**np.arange(3)
    y = mm(table, weights)
    for j, row in enumerate(table):
        for i in range(j):
            first = np.flatnonzero(row-table[i])[0]
            need(abs(y[i]-y[j])+1.e-13 >= r**first*((1-r)*delta-r), "IS37")
    # Answer probabilities with the setting retained, in 42 visible directions.
    n = 42
    w = np.full(n, 1./n)
    A = np.column_stack([np.eye(n), np.arange(n)[:, None]])
    D = np.vstack((w[:, None]*A, -w[:, None]*A))
    x = np.arange(n+1)/73
    close(.5*np.linalg.norm(mm(D, x), 1), w@abs(mm(A, x)), "IS38")
    close(mm(np.hstack([n*np.eye(n), np.zeros((n, n))]), D), A, "IS39")
    hidden = np.r_[-np.arange(n), 1.]
    close(mm(D, hidden), 0., "unobservable preparation")
    need(hidden[-1] != 0., "hidden cost cannot factor")
    cancelled = np.r_[1., -1., np.zeros(n-1)]
    z = mm(D, cancelled)
    close(z[:n].sum(), 0., "lost setting")
    need(np.linalg.norm(z) > .02, "visible with settings")
    print("IS36–39 common finite reader, 42 directions and hidden price")


if __name__ == "__main__":
    bounds()
    native_tail()
    instrument()
    completion()
    clocks()
    transfer()
    common_procedure()
    print("No physical admission, price selection or GR closure inferred.")
