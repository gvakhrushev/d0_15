"""Full independent cut variations with the paid calibration branches.

Deterministic finite differences complement the analytic differential.
One scalar block only. Multiplication by the common Spin rank is exact.
"""
from math import cos, sin, sqrt, fsum

import numpy as np

from check_tag_coverage import adj, close, frame, mat, need, norm2, p, pro, tr, z

H = 1-2*p**3
C0 = 2*p**3
C1 = 4*p**4*sqrt(p)
J1 = -np.log1p(-z)
rng = np.random.default_rng(177058)


def j(x):
    return -np.log1p(-z*x)


def f(x):
    return j(1-x*x)


def df(x):
    return -2*x*z/(1-z+z*x*x)


def rot(d, a, b, t):
    g = np.eye(d)
    g[a, a] = g[b, b] = cos(t)
    g[b, a] = sin(t)
    g[a, b] = -sin(t)
    return g


def proj(d, r):
    return np.diag(np.array([1.]*r+[0.]*(d-r)))


def nuclear(g):
    return np.linalg.svd(g, compute_uv=False).sum()


def op(g):
    return np.linalg.svd(g, compute_uv=False)[0]


def main(U, Q):
    """Working logdet and its ambient adjoints from both incident edges."""
    I = np.eye(len(U[0]))
    work = []
    grad = [np.zeros_like(I) for _ in Q]
    for i, u in enumerate(U):
        p0, p1 = Q[i], Q[i+1]
        R = mat(adj(u), I-p1, u)
        F = mat(p0, R, p0)
        work.extend(j(np.linalg.eigvalsh(F)))
        W = z*np.linalg.inv(I-z*F)
        out = mat(R, p0, W)
        grad[i] += out+adj(out)
        grad[i+1] -= mat(u, p0, W, p0, adj(u))
    return fsum(work), grad


def settings(Q, ranks, grad, copies=1):
    """Independent input for every cross orientation, no field input adjusted."""
    d = len(Q[0])
    ans = {}
    for t in range(1, len(Q)-1):
        r = ranks[t]
        m = 1+r
        for k in range(copies):
            for b in range(r, d):
                ans[t, k, -1, b] = p**3
                for a in range(r):
                    g = 2*grad[t][a, b]
                    need(abs(g) <= 2*z/(1-z)+1.e-18, "two incident edges, sharp bound")
                    η = -g/(8*m*copies*C1*df(H))
                    need(abs(η) < .5, "available calibration interval")
                    ans[t, k, a, b] = η
    return ans


def lab(Q, ranks, knots):
    """All ranks are actual. The reference mask is decided before observation."""
    d = len(Q[0])
    I = np.eye(d)
    trace_values, Dη = [], {}
    for key, η in knots.items():
        t, _, a, b = key
        P, r = Q[t], ranks[t]
        m = 1+round(tr(P))
        A = p+p*p*P[b, b]
        if a == -1:
            K, c = I-proj(d, r), C0
        else:
            K, c = np.zeros_like(I), C1
            K[a, b] = K[b, a] = 1.
        # P K P has a large kernel on the rejected directions.
        vals = np.linalg.eigvalsh(mat(P, K, P))
        active_sum = f(H+c*η*vals).sum()-(d+1-m)*f(H)
        trace_values += [2*j(1-A*A), 4*m*active_sum, 4*m*m*J1]
        Dη[key] = 4*m*c*np.sum(vals*df(H+c*η*vals))
    return fsum(trace_values), Dη


def secant(lam, eps=5.e-5):
    return (lam(eps)-lam(-eps))/(2*eps)


def tangent(fwd, Q, dU):
    result = []
    I = np.eye(len(Q[0]))
    for i, U in enumerate(fwd):
        A, B = Q[i], Q[i+1]
        L, dL = (mat(I-B, g, A) for g in (U, dU[i]))
        W = z*np.linalg.inv(I-z*mat(adj(L), L))
        result.append(2*tr(mat(W, adj(L), dL)))
    return fsum(result)


def check_bounds(U, E, Q, ranks, knots, copies):
    d = len(U[0])
    _, Dη = lab(Q, ranks, knots)
    total = fsum(abs(value) for value in Dη.values())
    deviation = fsum(nuclear(a-b) for a, b in zip(Q, E))
    need(z*copies*deviation <= 5*total+1.e-18, "trace norm from actual calibration rows")
    # Hostile frame motion, not just one scalar of the spectrum.
    delta = []
    for u in U:
        g = rng.normal(size=(d, d))
        g = g-adj(g)
        delta.append(mat(g, u)/op(g))
    mismatch = abs(tangent(U, Q, delta)-tangent(U, E, delta))
    need(mismatch*copies <= 80*total+1.e-18, "right lift of the exact source")
    if deviation > .1:
        need(total > 1.e-10, "a false cut must move a calibration")
    if copies == 1 and d == 3:
        for key, g in Dη.items():
            def evaluate(a):
                settings1 = knots.copy()
                settings1[key] += a
                return lab(Q, ranks, settings1)[0]
            need(abs((g-secant(evaluate))/z) < 3.e-7, "calibration derivative from full fee")


def example(d, ranks, copies):
    U = [frame(d, False) for _ in range(len(ranks)-1)]
    E = [proj(d, r) for r in ranks]
    J0, grad = main(U, E)
    knobs = settings(E, ranks, grad, copies)
    base, gη = lab(E, ranks, knobs)
    need(max(map(abs, gη.values())) < 1.e-20, "all calibration directions")
    const = []
    for t, _, a, b in knobs:
        m = 1 + ranks[t]
        const.append(2*j(1-p*p)+4*m*(m-1)*f(H)+4*m*m*J1)
    close(base/z, fsum(const)/z, "whole comparison price at the selected centre")
    rows, peak = 0, 0.
    for t in range(1, len(E)-1):
        for a in range(ranks[t]):
            for b in range(ranks[t], d):
                def trial(tau, include):
                    Q = E.copy()
                    Q[t] = pro(rot(d, a, b, tau)[:, :ranks[t]])
                    return main(U, Q)[0]+(lab(Q, ranks, knobs)[0] if include else 0.)
                g0 = secant(lambda x: trial(x, False))
                g1 = secant(lambda x: trial(x, True))
                need(abs(g0-2*grad[t][a, b]) < 2.e-8*z, "normal from original action")
                need(abs(g1) < 2.e-6*z, "no unbalanced normal")
                peak = max(peak, abs(g0)/z)
                rows += 1
    need(peak > .05 and J0 > 0, "nonconstant working model")
    # Picking the correct projector alone does not balance the normal rows.
    # Independent rotation of the unobserved reference and instrument.
    generators = [rng.normal(size=(d, d)) for _ in U]
    alt = [frame(d, False) for _ in U]
    def physical(tau):
        axes = [np.eye(d)] + [rot(d, 0, d-1, (i+1)*tau) for i in range(len(U))]
        gold = [mat(rot(d, 0, 1, generators[i][0, 0]*tau), u) for i, u in enumerate(U)]
        target = [mat(s, e, adj(s)) for s, e in zip(axes, E)]
        actual = [mat(rot(d, d-1, 0, (i+1)*tau), u) for i, u in enumerate(alt)]
        # Compute V from the real ordered prefixes, including changing wrappers.
        V = [np.eye(d)]
        for u, w in zip(actual, gold):
            V.append(mat(u, V[-1], adj(w)))
        read = [mat(v, s) for v, s in zip(V, axes)]
        cuts = [mat(v, e, adj(v)) for v, e in zip(V, target)]
        for t in range(1, len(cuts)-1):
            g = rot(d, 0, 1, (t+1)*tau)
            cuts[t] = mat(g, cuts[t], adj(g))
        in_frame = [mat(adj(g), c, g) for c, g in zip(cuts, read)]
        values = {k: v+tau*cos(i) for i, (k, v) in enumerate(knobs.items())}
        return main(actual, cuts)[0]+lab(in_frame, ranks, values)[0], main(gold, target)[0]
    responses = [secant(lambda x: physical(x)[i], 2.e-6) for i in range(2)]
    need(abs(responses[1]) > .01*z and abs(responses[0]-responses[1]) < 2.e-5*z,
         "actual full secant against moving reference")
    for delta in (0., 1.e-7, 3.e-4, .17, 1.17):
        Q = E.copy()
        for t, r in enumerate(ranks[1:-1], 1):
            if 0 < r < d:
                basis = mat(rot(d, 0, d-1, delta), rot(d, r-1, r, delta/2))
                Q[t] = pro(basis[:, :r])
        check_bounds(U, E, Q, ranks, knobs, copies)
    larger = E.copy()
    for t, r in enumerate(ranks[1:-1], 1):
        larger[t] = proj(d, min(r+1, d))
    check_bounds(U, E, larger, ranks, knobs, copies)
    # At neutral cross calibrations a wrong commuting cut is stationary
    # in every cross control, but the diagonal control still sees it.
    neutral = {k: v if k[2] < 0 else 0. for k, v in knobs.items()}
    _, bad = lab(larger, ranks, neutral)
    need(all(abs(g) < 1e-20 for k, g in bad.items() if k[2] >= 0), "commuting control")
    need(any(abs(g) > .1*z for k, g in bad.items() if k[2] < 0), "diagonal detects hidden rank")
    return rows, len(knobs), peak


def physical_columns():
    """48 actual affine reports. Differentiate the paid feedback before taking pairs."""
    from decimal import Decimal as D, localcontext
    from check_column_equations import data, distribute, fixture
    point, _ = fixture()
    _, raw = data(point)
    need(raw.size == 48, "the declared stencil")
    m, M = raw.size, 2**10
    lam = (z/M/(1-z/2))**2
    t = distribute((1+raw)/sqrt(2), 1., 1., lam)[1]
    with localcontext() as ctx:
        ctx.prec = 76
        p0 = (D(5).sqrt()-1)/2
        z0 = D(1)/(2**20)
        h0, gamma0, gamma1 = 1-2*p0**3, 2*p0**3, 4*p0**4*p0.sqrt()
        s = -2*z0*h0/(1-z0+z0*h0*h0)
        def logfee(x):
            return -(1-z0*x).ln()
        def fee(x):
            return logfee(1-x*x)
        step = D("1e-21")
        λ = (z0/M/(1-z0/2))**2
        # Gain with a single retained name, h=1 in this finite amplitude check.
        Γ = 64*4*λ/(3*m+1)**2
        largest = D(0)
        for i, value in enumerate(raw):
            weight = D.from_float(float(t[i]))/D(2).sqrt()
            x = weight*(1+D.from_float(float(value)))
            calibration = {}
            for branch in (-1, 1):
                q = D("0.5")+branch*x/M
                g = -2*z0*(q*(1-q)).sqrt()/(1-z0*q)
                calibration[branch] = -g/(16*gamma1*s)
            def actual(u):
                total = D(0)
                for b in (-1, 1):
                    q = D("0.5")+b*(x+u*weight)/M
                    # Independent normal and calibration motion on both addresses.
                    v = u*(i+1)*b/7
                    den = 1+v*v
                    q1 = 1-((1-q).sqrt()+v*q.sqrt())**2/den
                    total += logfee(q1)+logfee(1)
                    mass = p0+p0**2*v*v/den
                    for c0, gamma, measure in ((p0**3, gamma0, v*v/den),
                                              (calibration[b], gamma1, 2*v/den)):
                        total += (2*logfee(1-mass*mass)+8*fee(h0+gamma*(c0+b*u)*measure)
                                  +16*logfee(1))
                return 4*total
            # The heat term cancels identically by the common outer reversal.
            observed = (actual(step)-actual(-step))/(2*step*Γ)
            predicted = 8*λ*x*weight/(1-λ*x*x)/Γ
            largest = max(largest, abs(observed-predicted))
            need(abs(predicted) > D("1e-4"), "nonzero on each reference address")
        need(largest < D("1e-18"), "post-gain error on all 48 paid comparisons")
        print(f"48 affine readings, 96 honest cuts, 192 settings, max normalized error {largest:.3E}")

if __name__ == "__main__":
    for args in ((3, [1, 1, 2, 0, 0], 1), (5, [1, 2, 4, 3, 1, 0], 2),
                 (8, [1, 4, 3, 2, 8, 0, 0], 1)):
        count, controls, signal = example(*args)
        print(f"d={args[0]}, independent rotations={count}, controls={controls}, "
              f"peak unpaid derivative/z={signal:.6f}")
    print("full calibration derivatives, action at all contacts, moving frame and uniform bound OK")
    physical_columns()
