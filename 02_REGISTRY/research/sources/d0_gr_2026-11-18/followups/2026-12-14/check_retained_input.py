"""IW1–42. Finite tests of the blind input and two orders of H.1 reports.

The NPS2 test uses a small real event bank and the actual pointer and tail.
It does not implement the refining metric table or assume a price for it.
"""
from itertools import product
from math import acos, asin, comb, cos, exp, expm1, log1p, pi, sin, sqrt
from pathlib import Path

import numpy as np

from check_late_question import (CX, G, Z, a, close, k, mm, native, need, p,
                                 prior, v)

need(prior.blob(Path(__file__).with_name("check_late_question.py")) ==
     "2cb4b97e8b35a6e758493f2e6a828ab74aa6686f", "IT input")


def incoming():
    # Port, R, k, separate phase target, two Spin wires, untouched old.
    def cx(i, j):
        return native.Gate("CX", (i, j))

    def phase(i, n):
        swap = (cx(0, i), cx(i, 0), cx(0, i))
        return swap+(native.Gate("SourceI", (0, 4, 5)),)*n+swap

    seq = phase(1, 1)+phase(2, 1)+(cx(1, 2),)+phase(2, 3)+(cx(1, 2),)*2
    need(len(seq) == 26, "IQ6 inventory")
    spin = np.asarray(native.L_I.tolist(), float)
    src = np.kron(np.diag([1., 0.]), np.eye(4))+np.kron(np.diag([0., 1.]), spin)
    ref = np.block([[np.eye(2), np.zeros((2, 2))],
                    [np.zeros((2, 2)), np.array([[0., -1.], [1., 0.]])]])
    for wire in (2, 3):
        gates = seq+phase(wire, 2)
        spec = native.Execution(7, (), (6,), gates, native.G_CX_SOURCE_I, 0, (4, 5))
        native.validate_execution(spec, max_qubits=7, max_expanded_stages=34)
        mat = np.eye(128)
        for gate in gates:
            block = CX if gate.op == "CX" else src
            axes = list(gate.wires)+[j for j in range(8) if j not in gate.wires]
            x = mat.reshape((2,)*7+(128,)).transpose(axes)
            y = mm(block, x.reshape(len(block), -1))
            mat = y.reshape(x.shape).transpose(np.argsort(axes)).reshape(128, 128)
        u = np.kron(ref, np.eye(2))
        sign = np.kron(np.eye(2), np.kron(Z, np.eye(2)) if wire == 2
                       else np.kron(np.eye(2), Z))
        close(mat, np.kron(np.eye(2), np.kron(sign@u, np.eye(8))), "IW1 control")
    close(ref@np.kron(v, v), np.r_[a*G[:, 0], p*G[:, 1]], "IW1")
    print("IW1 two hidden settings on 128 columns OK")


def instrument(A):
    # A[w] is the entire accessible pre-reader Gram on the two inputs.
    masses = np.diagonal(A, axis1=1, axis2=2).real
    s = masses.sum(axis=1)
    d = masses[:, 1]-masses[:, 0]
    z0, z1 = masses.sum(axis=0)
    T = z0+z1
    c = A[:, 0, 1]
    B = np.sum((k*d*d+k*k*c.real**2+c.imag**2)/s)/T
    F = np.sqrt(masses[:, 0]*masses[:, 1]/(z0*z1)).sum()
    H = np.sum(np.diff(np.sqrt(masses), axis=1)**2)/T
    close(H, 1-2*sqrt(z0*z1)*F/T, "IW4")
    need(B+1.e-13 >= k*H, "IW9")
    val, vectors = np.linalg.eigh(A)
    root = (vectors*np.sqrt(np.maximum(val, 0))[:, None, :]) @ vectors.conj().transpose(0, 2, 1)
    errors, bound = [], []
    for sign in (1., -1.):
        base = np.diag([1., sign])@G
        h = (base.T@A@base)[:, 0, 1]
        close(h, a*p*d+sign*(p*c-p*p*c.conj()), "IW8")
        y = root@base
        delta = y@Z@y.conj().transpose(0, 2, 1)
        error = (s-np.abs(np.linalg.eigvalsh(delta)).sum(axis=1))/2
        close(error, (s-np.sqrt(np.maximum(0, s*s-4*abs(h)**2)))/2, "IW5", 2.e-8)
        bound.append(error.sum()/T)
        reverse = base.T@y
        bad = np.abs(reverse[:, (0, 1), (1, 0)])**2
        need(np.all(bad[:, 0] <= (d*d+4*abs(c)**2)/(4*s)+1.e-12), "IW10")
        errors.extend(bad.sum(axis=0)[::-1]/(np.abs(y)**2).sum(axis=(0, 1)))
    need(max(errors)+1.e-12 >= max(bound) >= B-1.e-12, "IW9 complete reader")
    need(np.linalg.norm(A.sum(axis=0)/T-np.eye(2)/2, 2) <= sqrt(B)/k+1.e-12, "IW11")
    if not np.any(c):
        close(max(errors), k*H*T/min(p*z0+p*p*z1, p*p*z0+p*z1), "IW7")
    return B, bound


def hostile():
    # One known basis can be read up front. The second makes it detectable.
    _, loss = instrument(np.stack([np.outer(t, t) for t in G.T]))
    need(abs(loss[0]) < 1.e-12 and loss[1] > .01, "one-basis loophole")
    rng = np.random.default_rng(33438)
    for n in (1, 2, 9):
        y = rng.normal(size=(n, 5, 2))+1j*rng.normal(size=(n, 5, 2))
        instrument(y.conj().transpose(0, 2, 1)@y)
    for ratio in (.003, 1., 150.):
        instrument(np.array([np.diag([x, ratio*y])
                             for x, y in zip((.2, .8, 0.), (.4, .1, .5))]))
    # Same marginal for the head, extra timing label and different stop.
    A = np.array([[.5, .4, .1], [.5, .1, .4]])
    F = np.sqrt(A[0]*A[1]).sum()
    close(1-F, .5*(1-2*sqrt(.2*.8)), "IW12–13")
    need(1-F > .09, "ignoring stop would erase the whole loss")
    print("IW4–13 arbitrary complex grams, premature readout and stop OK")


def nps(angle):
    # Event, pointer, tail. Act in physical time, retain every column.
    bank = np.linalg.matrix_power(G, angle)
    state = np.kron(v, np.kron(v, v))
    state = np.kron(bank, np.eye(4))@state
    Q = np.dot(state[4:], state[4:])
    state = np.kron(CX, np.eye(2))@state
    state = np.kron(bank.T@Z, np.eye(4))@state
    encode = CX@np.kron(np.eye(2), G)@CX
    state = (np.kron(np.eye(2), encode)@state).reshape(2, 2, 2)
    close(state[:, 1, 1], 0., "NPS8 no 11")
    branches = state.transpose(1, 0, 2).reshape(2, 4)
    # For 0 the tail stays unmeasured.
    probs = np.sum(branches**2, axis=1)
    close(probs, [p-k*Q, p*p+k*Q], "IW15 NPS10")
    return probs, branches/np.sqrt(probs[:, None])


def pairs():
    P0, x = nps(1)
    P1, y = nps(4)
    delta, step = P1[1]-P0[1], .03
    f = np.sqrt(P1*P0).sum()
    close((P0*p*p+P1*p)[1]-(P0*p+P1*p*p)[1], k*delta, "IW17")
    close(1-f, delta**2/2*np.sum(1/(np.sqrt(P0)+np.sqrt(P1))**2), "IW18")
    for t, u in zip(x, y):
        # Changing the sign of a returned column preserves the report.
        # Alignment must undo it before archiving the work.
        for z in (t, -u):
            h = z-np.eye(4)[0]
            H = np.eye(4)-2*np.outer(h, h)/(h@h)
            align = np.diag([1., -1., 1., 1.])@H
            close(align@z, np.eye(4)[0], "IW22")
            close(np.linalg.det(align), 1., "SO completion")
    for M in (1, 2, 4):
        words = np.array(list(product((0, 1), repeat=2*M)))
        N = words[:, ::2].sum(axis=1)-words[:, 1::2].sum(axis=1)
        p0 = np.prod(P0[words[:, ::2]]*P1[words[:, 1::2]], axis=1)
        p1 = np.prod(P1[words[:, ::2]]*P0[words[:, 1::2]], axis=1)
        close(np.sqrt(p0*p1).sum(), f**(2*M), "IW18 pairs")
        for z0, z1 in ((1., 1.), (.003, 8.), (1., 1.e-15)):
            m0, m1 = z0*p0, z1*p1
            d, s, T = m1-m0, m1+m0, z0+z1
            D = N@d/(T*M*step)
            S = (N*N)@s/(M*T)
            close(D, delta/step, "IW25 sign and normalization")
            close(S, P0.prod()+P1.prod()+M*delta**2, "IW25 variance")
            B = k*(d*d/s).sum()/T
            need(k*M*step**2*D**2 <= B*S+1.e-12, "IW26")
            if z0 == z1:
                # Direct late readout of just k, after blockwise alignment.
                cols = G.T@(np.sqrt(np.stack([m0, m1], axis=1))[:, :, None]*G)
                close((cols[:, (0, 1), (1, 0)]**2).sum(axis=0), 2*k*(1-f**(2*M)), "IW22")
    print("IW15–26 real NPS2 branches, signed moments at unequal masses OK")


def late_choice():
    # One state, arbitrary complex correlations and inaccessible environment.
    rng = np.random.default_rng(33031)
    for n in (2, 5, 17):
        psi = rng.normal(size=(n, 2, 2, 3))+1j*rng.normal(size=(n, 2, 2, 3))
        psi /= np.linalg.norm(psi)
        r = np.sum(np.abs(psi)**2, axis=(2, 3))
        s, d = r.sum(axis=1), r[:, 1]-r[:, 0]
        N = rng.normal(size=n)
        B = rng.normal(size=(n, 2, 2))+1j*rng.normal(size=(n, 2, 2))
        B += B.conj().transpose(0, 2, 1)
        B /= np.linalg.norm(B, ord=2, axis=(1, 2))[:, None, None]
        corr = 2*np.sum(psi[:, 0].conj()*(B@psi[:, 1]), axis=(1, 2)).real
        need(np.all(corr**2+d**2 <= s**2+1.e-13), "IW30 local")
        err = (1-corr.sum())/2
        need((N@d)**2 <= 4*err*(1-err)*(N*N@s)+1.e-13, "IW31 hidden outputs")

    # A setting-dependent measurement can conceal its dependence even
    # in the full returned A,B distribution. It is not a common reader.
    sign = np.array(list(product((-1., 1.), repeat=2)))
    for setting in (0, 1):
        outcome = sign[:, setting]
        close(np.mean(sign*outcome[:, None], axis=0), np.eye(2)[setting],
              "IW34 setting must be hidden until both replies")
    # Equality in IW31 with a two-leaf outcome.
    d = .6
    error = .5*(1-sqrt(1-d*d))
    close(4*error*(1-error), d*d, "IW31 sharp")
    # One physical pair in two orders on a common register.
    for angle in (.31, np.pi/4):
        for q0, q1 in ((.42, .42), (.38, .47), (.47, .38)):
            P = np.array([[1-q0, q0], [1-q1, q1]])
            amp = np.array([np.cos(angle), np.sin(angle)])
            # w, R, k. Trace out the registered word only after forming each leaf.
            state = np.array([np.diag(amp*np.sqrt(P[:, i]*P[::-1, j]))
                              for i, j in product((0, 1), repeat=2)])
            N = np.array([0, -1, 1, 0])
            r = np.sum(state**2, axis=2)
            s, d = r.sum(axis=1), r[:, 1]-r[:, 0]
            close(N@d, q1-q0, "IW32 signed observable")
            close(N**2@s, q1*(1-q1)+q0*(1-q0)+(q1-q0)**2, "IW32 variance")
            rot = np.array([[1., 1.], [1., -1.]])/sqrt(2)
            both = rot@state@rot
            err = np.sum(both[:, (0, 1), (1, 0)]**2)
            f = np.sqrt(P[0]*P[1]).sum()
            close(err, .5*(1-np.sin(2*angle)*f**2), "IW33")
    print("IW30–33 one common state, sharp bound, signed count and late choice OK")


def archived_bit():
    def binom(n, q):
        return np.array([comb(n, j)*q**j*(1-q)**(n-j) for j in range(n+1)])

    for M in (1, 2, 3, 16, 75):
        for q0, q1 in ((p*p, p), (.42, .42), (.413, .4105), (.55, .4)):
            lower, upper = binom(M, q0), binom(M, q1)
            joint = np.outer(upper, lower)
            x1, x0 = np.tril(joint).sum(), np.triu(joint).sum()
            mu = x1-x0
            close(mu, np.sign(q1-q0)*np.abs(joint-joint.T).sum()/2, "IW35")
            scale = sqrt(M)*abs(q1-q0)
            need(3*min(scale, p)/32 <= abs(mu)+1.e-12 <= min(1, scale/p)+2.e-12, "IW36")
            grad = upper*(np.arange(M+1)-M*q1)/(q1*(1-q1))
            diff = np.outer(grad, lower)
            slope = np.tril(diff, -1).sum()-np.triu(diff, 1).sum()
            close(slope, M*binom(M-1, q1)@(lower[:-1]+lower[1:]), "IW37")

    # A biased tie can move the optimum to either boundary.
    H = np.array([[1., 1.], [1., -1.]])/sqrt(2)
    for left, right in ((0., 1.), (.001, .06), (.94, .999), (.26, .74),
                        (.5, .5), (.33, .817)):
        lo, hi = asin(sqrt(left)), asin(sqrt(right))
        emin = (1-cos(hi-lo))/2
        need((right-left)**2/4 <= emin+1.e-12 <= (right-left)/2+2.e-12, "IW42")
        for e in (0., .0002, .02, .16, .5):
            eta = acos(1-2*e)
            if eta >= hi-lo:
                t, u, delta = lo, hi, 0.
            else:
                t = max(lo, min(hi-eta, pi/4-eta/2))
                u = t+eta
                delta = (right-left-sin(eta)*sin(2*t+eta))/2
            amp = np.array([[sin(t), sin(u)], [cos(t), cos(u)]])
            close(np.sum(amp**2, axis=0), 1., "IW40 complete")
            close(np.abs(amp[0]**2-[left, right]).sum()/2, delta, "IW41 TV")
            err = sum(np.sum((H@np.diag(row)@H)[(0, 1), (1, 0)]**2)
                      for row in amp)/2
            close(err, min(e, emin), "IW39 attainable")
            if e == 0:
                close(delta, (right-left)/2, "IW41 perfect agreement")
            # Search the whole feasible region in one variable. For fixed
            # angle t, the closest second angle is the projection of hi.
            grid = np.linspace(0, pi/2, 20001)
            other = np.clip(hi, grid-eta, grid+eta)
            best = np.min(abs(np.sin(grid)**2-left)+abs(np.sin(other)**2-right))/2
            need(delta-1.e-12 <= best <= delta+1.e-4, "IW41 independent minimum")
    print("IW34–42 one-bit interference, tie bias and attainable frontier OK")


def refine():
    for D in (0., -.43, .83):
        a0 = .45
        out = []
        for j in (3, 6, 12, 18):
            step, M = 2.**-j, 4**j
            delta = step*(D+step)
            q0, q1 = a0-delta/2, a0+delta/2
            loss = delta**2/2*((sqrt(q0)+sqrt(q1))**-2+
                               (sqrt(1-q0)+sqrt(1-q1))**-2)
            total = -expm1(M*log1p(-loss))
            need(1-exp(-M*delta**2/(4*p)) <= total+1.e-13 <=
                 M*delta**2/(4*p*p)+2.e-13, "IW19")
            out.append(total)
        close(out[-1], 1-exp(-D*D/(8*a0*(1-a0))), "IW20", 3.0e-6)
        if D:
            copied = 1-(1-loss)**2
            need(copied < 1.e-9 and out[-1] > .04, "same marginals, copied replies")
        else:
            need(out[-1] < 1.e-10, "stationary response")
    print("IW19–21 limit and repeated-copy control OK")


if __name__ == "__main__":
    incoming()
    hostile()
    pairs()
    late_choice()
    archived_bit()
    refine()
