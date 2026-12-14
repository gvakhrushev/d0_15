"""IU1–27. Checks on the reduced physical readouts and matched preparations.

The differential range theorem and Bianchi argument are analytic. These
controls do not instantiate a full refining bank or select a physical price.
"""
from collections import Counter
from itertools import combinations, combinations_with_replacement, product
from math import sqrt
from pathlib import Path

import numpy as np
import sympy as sy

from check_late_question import (CX, G, a, close, k, matrix, mm, native,
                                 need, p, prior, u, v)

need(prior.blob(Path(__file__).with_name("check_late_question.py")) ==
     "2cb4b97e8b35a6e758493f2e6a828ab74aa6686f", "IT input")


def geometry():
    # Exact null tests and the connection-only principal map at a frame.
    eta = sy.diag(1, -1, -1, -1)
    e = sy.eye(4)
    rays = [e[:, 0]+s*e[:, i] for i in (1, 2, 3) for s in (-1, 1)]
    rays += [e[:, 0]+(3*e[:, i]+4*e[:, j])/5 for i, j in combinations(range(1, 4), 2)]
    rows = []
    for r in rays:
        N = r*r.T*eta
        need(N**2 == sy.zeros(4) and (e+3*N).det() == 1, "IU1 exact shear")
        rows.append([r[i]*r[j]*(1 if i == j else 2)
                     for i, j in combinations_with_replacement(range(4), 2)])
    null = sy.Matrix(rows).nullspace()
    need(len(null) == 1 and null[0] == sy.Matrix([-1, 0, 0, 0, 1, 0, 0, 1, 0, 1]),
         "IU1 only the metric")
    B = sy.Matrix.hstack(*[e[:, i]*int(j == t)-e[:, j]*int(i == t)
                           for i, j in combinations(range(4), 2) for t in range(4)])
    need(B.shape == (4, 24) and B.rank() == 4, "IU3 links suffice")
    b = sy.Symbol("b", positive=True)
    E = sy.Matrix([[2, 0, 1, 0], [0, 3, 0, 1], [0, 0, 1, 1], [0, 0, 0, 1]])
    g = E.T*eta*E
    need(sy.sqrt(-(b*g).det())*(b*g).inv() == b*sy.sqrt(-g.det())*g.inv(), "IU2")
    L, lam, q = sy.symbols("Lambda lambda q")
    R = 4*L-2*lam*q
    need(sy.expand(b*(R/2+lam*q)-2*b*L) == 0, "IU16 trace sign")
    right = B.T*(B*B.T).inv()
    need(B*right == e, "IU27 link right inverse")
    grad = sy.Matrix([2, -3, 1, 5])
    need((grad.T*B*right*grad)[0] == 39, "IU27 nonconstant ratio")
    print("IU1–7,16,26–27 exact null probes, links, scale and trace OK")


def words():
    # Port, shape, R, Spin pair, old. Keep all columns in the test.
    def cx(i, j):
        return native.Gate("CX", (i, j))

    swap = (cx(0, 1), cx(1, 0), cx(0, 1))
    z = (native.Gate("SourceI", (0, 3, 4)),)*2
    g = (native.Gate("G", (0,)),)
    li = np.array(native.L_I.tolist(), float)
    src = np.kron(np.diag([1., 0.]), np.eye(4))+np.kron(np.diag([0., 1.]), li)
    mats = {"G": G, "CX": CX, "SourceI": src}
    for M in (1, 7):
        base = Counter(swap+z+g*(2*M)+z+swap)
        runs = {}
        for n in range(2*M+1):
            seq = swap+z+g*n+z+g*(2*M-n)+swap
            need(Counter(seq) == base and len(seq) == 2*M+10, "IU20 inventory")
            ex = native.Execution(6, (), (5,), seq, native.G_CX_SOURCE_I, 0, (3, 4))
            native.validate_execution(ex, max_qubits=6, max_expanded_stages=2*M+10)
            mat = np.eye(64)
            for gate in seq:
                wires = gate.wires
                axes = list(wires)+[i for i in range(7) if i not in wires]
                x = mat.reshape((2,)*6+(64,)).transpose(axes)
                y = mm(mats[gate.op], x.reshape(2**len(wires), -1))
                mat = y.reshape(x.shape).transpose(np.argsort(axes)).reshape(64, 64)
            expected = np.linalg.matrix_power(G, 2*(M-n))
            close(mat, np.kron(np.kron(np.eye(2), expected), np.eye(16)), "IU20")
            runs[n] = mat
        for n, mat in runs.items():
            close(mm(mat, runs[2*M-n]), np.eye(64), "true inverse")
    print("IU10–12,20 literal native words, same addresses, all 64 columns OK")


def response():
    rng = np.random.default_rng(33437)
    bits = np.array(list(product((0, 1), repeat=6)))
    # First two bits are the entire radial register. Four shape controls.
    offset = bits-p*p
    w = np.r_[0., 0., .25, -.31, .52, -.27]
    scale, gain, L = .02, .09, 1.
    H = np.diag([.2, -.1, .6, .34, -.53, -.4])
    value0 = -.016
    I = value0-scale*(offset @ w)+.5*scale**2*np.sum((offset@H)*offset, axis=1)
    eb = 1.e-6
    kappa = 1-np.linalg.matrix_power(G, 512)[0, 0]**2
    ref = 4*kappa*p**7
    Q = ref+gain*I+rng.uniform(-eb/2, eb/2, len(bits))
    price = p*p+k*Q
    big = np.array([.2, .3, 1., 30.])
    def read(t):
        angle = t*w/u
        prob = (p*np.cos(angle)+a*np.sin(angle))**2
        weights = np.prod(np.where(bits, prob, 1-prob), axis=1)
        radial = weights.reshape(4, -1).sum(axis=1)
        close(radial, np.kron([p, p*p], [p, p*p]), "IU11")
        return weights@price, big @ radial, weights
    q, V, weights = read(0.)
    A = np.sum(np.abs(w))/u
    G0 = gain*scale*k
    rv2 = 6*p*p
    deriv = (weights*(offset@w)/k)@price
    need(abs(deriv/G0+w@w) <= (L*scale*rv2+eb/(gain*scale))*A, "IU13")
    obs = (q-p*p-k*ref)/(k*gain)
    need(abs(obs-value0) <= (L*scale**2*rv2+eb/gain)/2, "IU17")
    for step in (.00001, .02, .11):
        qt, Vt, wt = read(step)
        close(Vt, V, "volume-only work")
        need(abs(wt@(bits[:, 0] == bits[:, 2])-weights@(bits[:, 0] == bits[:, 2])) >
             .02*step, "joint price is visible")
        need(abs(qt-q-step*deriv) <= 2*(step*A)**2, "IU21")
    print("IU11–19,21 product preparation, gain, value and joint-price control OK")


def feedback():
    # A67 measured D at the paired endpoint, also with nontrivial old spectrum.
    U, d = (a+p)/2, (a-p)/2
    z = 2.**-20
    hp0 = 2*d*(2*U-k*d)*(p*p-k)
    need(hp0 > 0, "IU22 sign")
    for old in (np.ones(4), np.array([0., .05, .2, .99])):
        B = 2*z*np.sum(old)*hp0/k
        def measured(Q):
            b = np.array([sqrt(1-Q), sqrt(Q)])
            h = b@matrix(Q, 0.)[-1]@b
            x = 1-2*Q
            val = sum(2*mu*(U*x+s*d)**2/(1+s*k*x)
                      for mu, s in ((p*p, 1), (k, -1)))
            close(h, val, "IU22 reaches actual paired columns")
            return -np.sum(np.log1p(z*(h*old-1)))
        for x, y in ((.194, .064), (.13, .129), (.09, .081)):
            need(measured(y)-measured(x) <= B*k*(y-x) < 0., "IU23")
    print("IU22–23 paired measured return with old compression OK")


if __name__ == "__main__":
    geometry()
    words()
    response()
    feedback()
