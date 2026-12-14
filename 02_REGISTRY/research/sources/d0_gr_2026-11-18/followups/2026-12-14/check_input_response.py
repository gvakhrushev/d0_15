"""IQ1–40. Checks of the input row and retained-flag test.

These tests do not identify the primary Cost minus Info with a determinant.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import comb, cos, e, log, pi, sin, sqrt, tanh
from pathlib import Path

import numpy as np

from check_absolute_comparison import prior
from check_common_reader import CX, G, X, Z, a, close, mul, need, p, proj, v

need(prior.blob(Path(__file__).with_name("check_common_reader.py")) ==
     "89b6b2261dfe45ed684ac1dbe30a5ffa02eafa63", "IK input")
J = X @ Z
R0 = .5 + a*p
Z0 = 2.**-20
FLAG = np.array([p, p*p])


def sq(y):
    return np.vdot(y, y).real


def rotation(t):
    return cos(t)*np.eye(2) + sin(t)*J


def input_test():
    close(J@v, (proj(np.array([0., 1.]))-p*p*np.eye(2))@v/(a*p), "IQ1")
    sx = np.diag([1., 1j])
    i = np.eye(2)
    cz = CX @ np.kron(i, sx**3) @ CX @ np.kron(sx, sx)
    close(cz, np.diag([1, 1, 1, -1]), "routed phase")
    psi = np.kron(v, v)
    phi = CX @ cz @ psi
    close(phi, np.concatenate((a*v, p*(J@v))), "IQ6")
    close(CX @ cz @ np.kron(i, G.T) @ psi, [a, 0, 0, p], "RP1")
    for m in (np.eye(2), np.diag([1.2, .6]), np.array([[.8, .5j], [.3, 1.]]),
              np.array([[1., .3], [0., sqrt(.91)]])@G.T):
        y, dy = m@v, m@J@v
        q = np.diag([0., 1.])
        l = (m@q-q@m)@v
        r = sq(q@y)/sq(y)
        close(sq(l), p*p*sq(m[0, 1])+p*sq(m[1, 0]), "IQ5")
        z = 2*np.vdot(y, dy).real/sq(y)
        close(2*(r-p*p+np.vdot(y, l).real/sq(y))/(a*p), z, "IQ4")
        frac = []
        for u in (i, G):
            joint = np.kron(u, m)@phi
            frac.append(sq(joint[2:])/sq(joint))
        r0, rg = frac
        close((rg-p*p*(1-r0)-p*r0)/(p*p*(1-r0)), z, "IQ9")
        if np.allclose(m, i):
            close(frac, [p*p, 2*p**3], "IQ7")
    close(r0, p*p, "one test alone")
    need(abs(z) > .1, "equal column norms can hide nonzero input response")
    print("IQ1–10 physical CZ, return, independent norm and cross-term tests")


def convolution(left, right):
    out = {}
    for i, x in left.items():
        for j, y in right.items():
            out[i+j] = out.get(i+j, F(0))+x*y
    return {i: x for i, x in out.items() if x}


def highest_mode():
    c = F(2, 5)
    z = {0: F(1, 30), 1: F(-1, 120), -1: F(-1, 120)}
    pair = {k: -x for k, x in convolution(z, z).items()}
    pair[0] += (1-c)**2
    event = {0: F(1)}
    for h in range(1, 7):
        event = convolution(event, pair)
        need(event[2*h] == (-z[1]**2)**h, "IQ11")
        for j in range(1, 2*h+1):
            mass = convolution(event, {0: 1, -j: F(1, 9), j: F(1, 9)})
            need(max(mass) == 2*h+j and min(mass) == -max(mass), "IQ12")
    print("IQ11–12 exact upper and lower Laurent modes, six deadlines")


def state(x, n):
    return np.array([sqrt(comb(n, k))*x[0]**(n-k)*x[1]**k for k in range(n+1)])


def wave(n, t):
    h = np.arange(n+1)
    coeff = np.array([sqrt(comb(n, k)/2**n) for k in range(n+1)])
    u = coeff*np.exp(1j*(n-2*h)*t)
    return u, 1j*(n-2*h)*u


def real_counterexample():
    alpha = .2
    for n in (2, 4, 8, 16, 32, 64):
        u, du = wave(n, pi/4)
        a0, _ = wave(n, 0)
        shift = np.diag(a0[1:]/a0[:-1], -1)
        w = np.eye(n+1) + alpha*(shift+shift[::-1, ::-1])
        y = mul(w, u)
        dz = 2*np.vdot(y, mul(w, du)).real/sq(y)
        close(dz, -8*alpha*(1-2.**-n)/(1+2*alpha**2*2.**-n), "IQ14")
        for t in (-.71, 0., pi/4, 1.4):
            x, _ = wave(n, t)
            goal = (1+2*alpha*cos(2*t))*x
            goal[[0, -1]] -= alpha*2**(-n/2)*np.exp(1j*(n+2)*t*np.array([1, -1]))
            close(mul(w, x), goal, "IQ13")
        pole = np.eye(n+1)[0]
        close(1-1/sq(mul(w, pole)), alpha**2*n/(1+alpha**2*n), "complex rejection")
    print("IQ13–14 N=64 log slope", dz, "real residual at pi/4", sqrt(2)*alpha*2**(-n/2))


def complex_control():
    for n in (1, 3, 9, 17):
        j = np.arange(n+1)
        k = np.diag((j+1)/(n+1))
        tau = .002/n
        delta = tau**2/(1+tau**2)
        b = sqrt(n*delta)
        d = sqrt(1-delta)-pi*b
        s = sqrt(1+tau**2)
        bound = 2*b*(1+(sqrt(log(1+n)**2+4*(e-1))+sqrt(e))/d)
        mean = np.zeros(n+1)
        nodes, weights = np.polynomial.legendre.leggauss(n+1)
        for node, weight in zip(nodes, weights):
            t = (node+1)/2
            x = np.array([sqrt(1-t), sqrt(t)*np.exp(.43j)])
            tangent = np.array([-x[1].conjugate(), x[0]])
            u = state(x, n)
            du = u*((n-j)*tangent[0]/x[0]+j*tangent[1]/x[1])
            mean += weight*abs(u)**2/2
            y = np.stack((u, tau*mul(k, u)), axis=1)
            dy = np.stack((du, tau*mul(k, du)), axis=1)
            f = np.einsum('i,ij->j', u.conj(), y)
            rem = y-np.outer(u, f)
            need(sq(rem) <= delta*sq(y) and sqrt(sq(y)) >= d*s, "IQ15–16")
            need(abs(2*np.vdot(y, dy).real/sq(y)) <= bound, "IQ20")
            close(sq(du), n, "tensor tangent")
            df = np.einsum('i,ij->j', du.conj(), y)
            close(df, np.einsum('i,ij->j', du.conj(), rem), "IQ17")
            need(np.linalg.norm(df) <= b*s, "IQ17 bound")
        close(mean, np.ones(n+1)/(n+1), "IQ21")
    print("IQ15–21 complex preparations, hidden memory, derivative and sphere average")


def gates(u, w):
    left = ("SSBDDBSS", "SSBSSBDD")[u]
    groups = (("SSD",)*4, ("SSS", "SDD", "SSS", "SDD"))[w]
    return left + "".join(g+t for g, t in zip(groups, "TBTB"))


def walk(seq, i, x, d, y):
    h = 0
    log_bits = []
    for op in seq:
        log_bits.append({"S": d, "D": d, "B": x, "T": i}[op])
        if op == "S":
            h += d
        elif op == "D":
            y ^= d
        elif op == "B":
            d ^= x
        else:
            d ^= i
    return (h % 4, d, y), log_bits


def assignments():
    variants = list(product(range(2), repeat=2))
    for i, x, d, y in product(range(2), repeat=4):
        ref = None
        for k in variants:
            seq = gates(k[0], k[0]^k[1])
            need(len(seq) == 24 and Counter(seq) == Counter(gates(0, 0)), "op counts")
            value, activity = walk(seq, i, x, d, y)
            need(value == (2*x*k[i], d, y), "IQ34 centre in quaternion memory")
            if ref is None:
                ref = activity
            need(ref == activity, "different ordered activation")
    n = 35922
    powers = np.linalg.matrix_power(G, n)
    for k in variants:
        for i in (0, 1):
            h = Z if k[i] else np.eye(2)
            close(h@powers@h, powers.T if k[i] else powers, "IQ30")
    print("IQ30,34 all four assignments, full phase, wires and activation", n+48)


def pressure():
    logs = np.log([.84, 1.13])
    nu, step = .97, .12
    # Rows i, columns A and B. A assigns minus to zero, plus to one.
    sigma = np.array([[0, 1], [1, 0]])
    ref = logs[sigma]
    indep = FLAG[:, None]*np.exp(ref)
    pair = FLAG[:, None]*np.array([[.79, 1.21]])
    for m in (indep, pair):
        shares = m/m.sum(axis=0)
        omega = log(m[1, 0]*m[0, 1]/(m[0, 0]*m[1, 1]))
        diff = np.log(m)-ref
        dl = diff[1, 0]+diff[0, 1]-diff[0, 0]-diff[1, 1]
        slope = (logs[0]-logs[1])/(2*nu*step)
        close(slope, (dl-omega)/(4*nu*step), "IQ25–26")
        if m is indep:
            close(dl, 0, "factorized cost")
            need(np.max(abs(shares-FLAG[:, None])) > .04, "changed early law")
        else:
            close(omega, 0, "IQ27")
            close(shares, np.stack((FLAG, FLAG), axis=1), "unchanged early law")
            # Sharp common relative amplitude error for a symmetric distortion.
            rho = tanh(abs(logs[1]-logs[0])/4)
            fac = 2/(np.exp(logs[0]/2)+np.exp(logs[1]/2))
            close(abs(fac*np.exp(logs/2)-1), [rho]*2, "IQ31–33")
            close(abs(dl), 4*log((1+rho)/(1-rho)), "sharp bound")
    print("IQ25–33 early law retained vs reweighted, required amplitude change", rho)


def feedback():
    # Retain an actual rectangular old map, including a null direction.
    past = np.array([[.62, .18, .09], [.11, -.23, .54]])
    t = past.T@past
    cold = np.vstack((past, np.zeros((1, 3))))
    old = np.vstack((cold, np.linalg.cholesky(np.eye(3)-t).T))
    close(old.T@old, np.eye(3), "old inclusion")
    probs = np.array([.033, .122])
    # Both legs are separately movable rotations on the incoming control.
    core = np.diag(1-2*R0*probs)
    cf = v@core@v
    dq = (probs[1]-probs[0])*2*a*p
    dc = np.array([v@core@J@v, (J@v)@core@v])
    close(dc, [-R0*dq]*2, "NPS12 two independent legs")
    for overlaps in (np.ones(2), v):
        weights = FLAG*overlaps
        b = sum(weights)
        c0 = cf*b
        # Complete V has both flag sectors, carrier and passive projection.
        def block(c, dc0):
            c *= a
            dc0 *= a
            return (np.vstack((c*old, sqrt(1-c*c)*old)),
                    np.vstack((dc0*old, -dc0*c/sqrt(1-c*c)*old)))

        u, _ = block(cf, 0)
        zero = np.zeros_like(u)
        vs = np.vstack((a*u, p*u))
        incl = np.zeros_like(vs)
        for i in (0, 1):
            sl = slice(i*len(u), i*len(u)+3)
            incl[sl, :] = v[i]*overlaps[i]*np.eye(3)
        # Where a copy exists, append the passive part orthogonal to |ii>.
        rem = 1-sq(v*overlaps)
        if rem > 1e-12:
            incl = np.vstack((incl, sqrt(rem)*np.eye(3)))
            vs = np.vstack((vs, np.zeros((3, 3))))
        close(mul(incl.T, incl), np.eye(3), "passive isometry")
        comp = mul(incl.T, vs)
        close(comp, a*c0*cold, "IQ38 passive compression")
        h = (1-Z0)*np.eye(3)+Z0*(comp.T@comp)
        h_inv = np.linalg.inv(h)
        gain = 4*p*R0*b*b*cf*np.trace(h_inv@t)
        need(gain > 0, "IQ40 positive normalized gain")
        effect = np.eye(len(vs))+mul(mul(vs, h-np.eye(3)), vs.T)
        close(mul(effect, vs), mul(vs, h), "Doob")
        total = 0.
        for i in (0, 1):
            for leg in dc:
                _, du = block(cf, leg)
                dv = np.vstack((a*du if i == 0 else zero, p*du if i == 1 else zero))
                if len(vs) > len(dv):
                    dv = np.vstack((dv, np.zeros((3, 3))))
                dcomp = mul(incl.T, dv)
                dh = dcomp.T@comp+comp.T@dcomp  # units of z0
                de = mul(mul(vs, dh), vs.T)
                temp = mul(mul(dv, (h-np.eye(3))/Z0), vs.T)
                de += temp+temp.T
                trow = -np.trace(h_inv@mul(mul(vs.T, de), vs))
                close(trow, gain*dq*weights[i]/(2*b), "IQ23–24,39")
                close(trow, -np.trace(h_inv@dh), "whole log determinant")
                total += trow
        close(total, gain*dq, "IQ40 all four rows")
        # Change only the unused programme. The marked frequency is constant.
        masses = {}
        for k in product(range(2), repeat=2):
            qvals = probs[list(k)]
            c = weights@(1-2*R0*qvals)
            h = (1-Z0)*np.eye(3)+Z0*p*c*c*t
            masses[k] = FLAG*h[0, 0]
            close(masses[k]/sum(masses[k]), FLAG, "IQ39")
        left, middle, right = (masses[k] for k in ((0, 0), (0, 1), (1, 1)))
        d0 = log(middle[0]/left[0])
        d1 = log(right[1]/middle[1])
        close(d0+d1, log(sum(right)/sum(left)), "IQ35–36")
        need(min(abs(d0), abs(d1)) > 1e-9, "sensitivity to opposite programme")
        print("IQ22–24,35–40, b, common gain / z0, untouched log shifts", b, gain, d0, d1)


if __name__ == "__main__":
    input_test()
    highest_mode()
    real_counterexample()
    complex_control()
    assignments()
    pressure()
    feedback()
    print("No promotion of physical selection or GR.")
