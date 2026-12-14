"""Regression tests for IM1–22. No Monte Carlo, no inference of a physical tariff."""
from itertools import product
from math import comb, log, pi, sqrt

import numpy as np

from check_common_reader import G, R, a, close, mul, need, p, tensor, v, z
from check_timed_handoff import d, instrument, norm2, rotation, u


def tie(n, xy):
    A, B = xy
    return sum(comb(n, k)**2*A**(n-k)*B**k for k in range(n+1))


def likelihood(x, y, n):
    # Includes the exclusive events. Compare both ordering laws on every sequence.
    masks = np.array(list(product(range(len(x)), repeat=n)))
    first = np.prod(x[masks], axis=1)
    second = np.prod(y[masks], axis=1)
    forward = np.outer(first, second)
    reverse = forward.T
    close(forward.sum(), 1, "all outcomes")
    common = (forward*reverse > 0)
    ones = np.sum(masks == 1, axis=1)
    diff = ones[:, None] - ones[None, :]
    close((np.sign(forward-reverse))[common & (diff != 0)],
          np.sign(diff)[common & (diff != 0)], "orientation")
    close(forward[common & (diff == 0)].sum(), tie(n, x[:2]*y[:2]), "IM2")
    f = np.sqrt(x*y).sum()
    error = np.minimum(forward, reverse).sum()
    need(f**(2*n)/(n+1)-1e-14 <= tie(n, x[:2]*y[:2]) <= error+1e-14 and
         error <= f**(2*n)+1e-14, "IM3")


def readings(c):
    q = (1-p**3*c)/2
    X = np.array([1-q, q])
    Y = np.array([p, p**3])
    h = np.array([p*(u*c+d), a*p*(u*c-d)])
    return X, Y, h


def all_records():
    need(1-12*p**7-1/16 > .5 and d*(1+a*p)/(u*(1-a*p)) < .35, "T3 margin")
    for c in [.5, .62, .77, .91, 1.]:
        X, Y, h = readings(c)
        close(h.sum(), a*(1-R*(1-c)), "IM11")
        need(min(X-h/a) > -1e-13 and min(Y-a*h) > -1e-13, "IM14 feasible")
        for j in range(2):
            out = np.array([[sqrt(max(0, X[j]-h[j]/a)), 0, sqrt(h[j]/a)],
                            [0, sqrt(max(0, Y[j]-a*h[j])), sqrt(a*h[j])]])
            close(mul(out, out.T), [[X[j], h[j]], [h[j], Y[j]]], "IM13 Gram")
        for active in [X, h*h/Y]:
            x = np.r_[active, 1-active.sum(), 0.]
            y = np.r_[Y, 0., p**4]
            for n in range(1, 5):
                likelihood(x, y, n)
            A = tie(1, active*Y)
            B = tie(2, active*Y)
            close(A+sqrt(2*(B-A*A)), sum(np.sqrt(active*Y))**2, "IM5")
    q = .418
    f = lambda r: sqrt(p*(1-r))+sqrt(p**3*r)
    b = (sqrt(p/(1-q))-sqrt(p**3/q))/f(q)
    h = 1e-5
    close(-(log(f(q+h))-log(f(q-h)))/h, b, "IM8", 1e-9)


def passive_cut():
    # Preparation belongs to the active leg. Moving it into both operands
    # would add a fictitious undo on the return leg.
    prep = mul(G, v)
    close(abs(np.vdot(v, prep))**2, p, "physical passive reference")
    close(abs(np.vdot(prep, prep))**2, 1, "wrong reference detects no change")
    forward, backward = rotation(.24), rotation(-.14)
    left = instrument(mul(forward, G), backward)
    core = instrument(forward, backward)
    for actual, inner in zip(left, core):
        close(np.vdot(v, mul(actual, v)), np.vdot(v, mul(inner, prep)), "physical leg")
        need(abs(np.vdot(v-prep, mul(inner, prep))) > .01, "fictitious return")


def post_readout():
    # Move the legs and independently perturb the full bank/tail in branch 0.
    # Branch 1 retains its zero tail. This movement escapes the reciprocal task.
    gen = np.array([[0, 1j, .3, 0], [1j, 0, 0, .5], [-.3, 0, 0, -.7j], [0, -.5, -.7j, 0]])
    vals, vec = np.linalg.eigh(1j*gen)
    tau = np.arccos(a)

    def values(t):
        f = rotation(.33-tau+.7*t)
        b = rotation(.33-tau-.4*t)
        K = instrument(f, b)
        U = mul(vec*np.exp(-1j*vals*t), vec.conj().T)
        active = [mul(U, tensor(mul(K[0], v), mul(G, v))),
                  tensor(mul(K[1], v), np.array([1, 0]))*np.exp(.9j*t)]
        passive = [a*tensor(v, v), p*a*tensor(v, np.array([1, 0]))]
        D = np.array([np.vdot(B, A) for A, B in zip(active, passive)])
        if t == 0:
            close(D, readings(np.cos(.66))[2], "IM10 actual NPS2")
            need(abs(sum(D))**2 > abs(D[0]-D[1])**2+.1, "unseen phase change")
        x = np.array([abs(np.vdot(B, A))**2/norm2(B) for A, B in zip(active, passive)])
        y = np.array([norm2(B) for B in passive])
        T = tie(1, x*y)
        measured = T+sqrt(2*(tie(2, x*y)-T*T))
        angle = np.angle(D[0]*np.conj(D[1]))
        close(measured-abs(sum(D))**2, 2*abs(D[0]*D[1])*(1-np.cos(angle)), "IM12 defect")
        close(y, [p, p**3], "passive mass includes the 10 tail")
        return abs(sum(D))**2, measured

    h = 1e-5
    for t in [-h, 0., h, .05]:
        coherent, measured = values(t)
        need(measured >= coherent-1e-13, "IM12")
    direct, observed = (np.array(values(h))-np.array(values(-h)))/(2*h)
    close(direct, observed, "all controls first-order contact", 2e-9)
    # A pure one-branch phase must produce strictly quadratic loss at the origin.
    _, _, h0 = readings(np.cos(.66))
    for phase in (.05, .1):
        direct = abs(h0[0]+np.exp(1j*phase)*h0[1])**2
        close(sum(h0)**2-direct, 2*h0[0]*h0[1]*(1-np.cos(phase)), "isolated phase")
        need(sum(h0)**2-direct > 1e-5, "finite phase defect")


def counter_derivative():
    def run(values):
        # Coefficients are probabilities by count on the first side.
        left = right = np.array([1.])
        for c in values:
            _, Y, h = readings(c)
            left = np.convolve(left, h*h/Y)
            right = np.convolve(right, Y)
        return -log(np.dot(left, right))/len(values)

    for n in [2, 5, 13, 57]:
        variation = np.cos(np.arange(n)*.25)+.33
        start, step = np.full(n, .7), 1e-5
        observed = (run(start+step*variation)-run(start-step*variation))/(2*step)

        def single(c):
            h = readings(c)[2]
            return -2*log(sum(h)), h[1]/sum(h)

        dL, dt = (np.array(single(.7+step))-np.array(single(.7-step)))/(2*step)
        t = single(.7)[1]
        def K(t):
            theta = np.arange(2*n+1)*pi/(2*n+1)
            return np.mean((1-4*t*(1-t)*np.sin(theta)**2)**n)
        pred = dL-(log(K(t+step))-log(K(t-step)))/(2*step*n)*dt
        close(observed, np.mean(variation)*pred, "IM17-18", 1e-9)


def absolute():
    phi = 1/p
    S = np.array([1., 2., 3., 3., 1., 4.])
    ds = np.array([.8, -.2, .9, -.1, .2, -.4])
    eq = np.array([True, False, True, False, False, False])
    n = 3
    def prices(t):
        masses = phi**(-S-t*ds)
        Z, Ze = sum(masses), sum(masses[eq])
        return -np.log([Z, Ze/Z, Z-Ze])/(n*log(phi))
    h = 1e-5
    full, contrast, other = (prices(h)-prices(-h))/(2*h)
    mass = phi**(-S)
    freq = sum(mass[eq])/sum(mass)
    close(contrast, (np.average(ds[eq], weights=mass[eq])-np.average(ds, weights=mass))/n, "IM19")
    close(full, other+freq/(1-freq)*contrast, "IM20")
    ds += .75
    close((prices(h)-prices(-h))/(2*h), [full+.25, contrast, other+.25], "hidden overhead")
    old = np.array([.5]*4)
    delta = np.array([.21, .3, .12, .18])
    c, v0 = np.array([.65, .71, .8]), np.array([.09, -.2, .01])
    def L(t):
        return np.prod([sum(readings(y)[2])**2 for y in c+t*v0])
    def J(t):
        return -np.sum(np.log1p(z*(L(t)*(old+t*delta)-1)))/z
    weight = 4*L(0)*old[0]/(1-z+z*L(0)*old[0])
    close((J(h)-J(-h))/(2*h*weight), -sum(2*R*v0/(1-R*(1-c)))-np.mean(delta)/old[0],
          "IM21", 1e-8)


if __name__ == "__main__":
    all_records()
    passive_cut()
    post_readout()
    counter_derivative()
    absolute()
    print("IM: exact enumeration, two counters, physical NPS2, derivatives and total mass OK")
