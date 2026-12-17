"""Two paid registered paths with identical physical ports, including
the variation of the reference signs. No subtraction of a hidden price.
"""
from decimal import Decimal as D, localcontext
from math import fsum, sqrt

import numpy as np

from check_affine_source import continuum, decode, eta, eye, fixture, odds, ordered
from check_column_equations import data, distribute
from check_tag_coverage import adj, close, frame, mat, need, norm2, p, pro, tr, z
from check_tag_stationary import J1, j, main, proj, rot, secant

rng = np.random.default_rng(3495211)


def golden(d):
    w = np.ones(1)
    while len(w) < d:
        w = np.kron(w, [p, p*p])
    need(len(w) == d, "binary payload width")
    return w


def sign_program(U, T, S, P, ranks, t, keep_terminal=True):
    d = len(P[0])
    weights = golden(d)
    I = np.eye(d)
    # This is a moving physical sign, not a fixed diagonal in the lab.
    V = [I]
    for u, w in zip(U, T):
        V.append(mat(w, V[-1], adj(u)))
    D0 = [mat(v, s) for v, s in zip(V, S)]
    E = [proj(d, k) for k in ranks]
    Z = [mat(f, 2*e-I, adj(f)) for f, e in zip(D0, E)]
    marked = [mat(Z[i+1], u, Z[i]) for i, u in enumerate(T)]
    gold = [mat(adj(S[i+1]), u, S[i]) for i, u in enumerate(U)]
    Q = [mat(adj(f), c, f) for f, c in zip(D0, P)]
    A, B = (main(W, P)[0] for W in (T, marked))
    true = main(gold, E)[0]
    review, exact = [], []
    L = pressure = 0.
    for i in range(1, len(P)-1):
        q, k = Q[i], ranks[i]
        n = round(tr(q))
        need(n >= k, "old independent labels")
        a = fsum(weights*np.diag(q))
        b = fsum(weights[k:]*np.diag(q)[k:])
        ref = fsum(weights[:k])
        chi = 8*p**3*t*b*(a-t*b)
        x = 1-a*a+chi
        review.append(2*j(x))
        exact.append(2*j(1-ref*ref))
        if keep_terminal:
            review.append(2*(4*d*n)**2*J1)
            exact.append(2*(4*d*k)**2*J1)
        pressure += 16*z*p**3*b*(a-2*t*b)/(1-z*x)
        L += tr(mat(q, I-E[i]))
    return fsum([A, B]+review), fsum([2*true]+exact), A, L, pressure


def independent(d, ranks):
    R = len(ranks)
    U = [frame(d, False) for _ in range(R-1)]
    T = [frame(d, False) for _ in U]
    S = [np.eye(d)]+[frame(d, False) for _ in U]
    P = [proj(d, 1)]
    V = np.eye(d)
    for i, u in enumerate(U):
        V = mat(T[i], V, adj(u))
        P.append(pro(mat(V, S[i+1])[:, :ranks[i+1]]))
    x = sign_program(U, T, S, P, ranks, p*p)
    close(x[0]/z, x[1]/z, "selected total feedback")
    need(abs(x[-1]) < 1.e-17, "all new rows vanish")
    # Every mixed direction in the physical (fixed-lab) frame.
    peak = count = 0
    for i in range(1, R-1):
        v = np.linalg.eigh(P[i])[1][:, ::-1]
        for l in range(ranks[i]):
            for u in range(ranks[i], d):
                def fee(tau):
                    trial = P.copy()
                    trial[i] = pro(mat(v, rot(d, l, u, tau))[:, :ranks[i]])
                    return sign_program(U, T, S, trial, ranks, p*p, False)
                one, paid = (secant(lambda a: fee(a)[k])/z for k in (2, 0))
                need(abs(paid) < 1.e-7, "independent port row")
                peak = max(peak, abs(one))
                count += 1
    need(peak > .2, "normal on a single unreflected path is not small")

    def displaced(x, full=True):
        # Move T, U, the old frames and P independently in fixed axes.
        def move(W, j, coefficient):
            return mat(rot(d, j, d-1, x*coefficient), W)
        Tv = [move(w, 0, -(i+1)) for i, w in enumerate(T)]
        Uv = [move(w, 1, .3+i) for i, w in enumerate(U)]
        Sv = S[:1]+[move(w, 1, .4-i) for i, w in enumerate(S[1:])]
        Pv = P.copy()
        for i in range(1, R-1):
            G = rot(d, 0, 1, (i+.8)*x)
            Pv[i] = mat(G, P[i], adj(G))
        return sign_program(Uv, Tv, Sv, Pv, ranks, p*p+x/10, full)
    d0, d1 = (secant(lambda a: displaced(a, False)[k], 2.e-6)/z for k in (0, 1))
    need(abs(d0-d1) < 3.e-7 and abs(d1) > 1.e-3, "nonzero actual derivative")
    for a in (1.e-5, 1.e-3, .01, .2, .6):
        actual, predicted, _, L, dp = displaced(a, True)
        need(abs(actual-predicted)/z < 88*L + 3.e-9, "finite post-contact estimate")
        need(dp > 0., "common calibration detects every tilt")
    bad = P.copy()
    j0 = next(i for i in range(1, R-1) if ranks[i] < d)
    bad[j0] = np.eye(d)
    high = sign_program(U, T, S, bad, ranks, p*p)
    low = sign_program(U, T, S, bad, ranks, p**4)
    need(high[0] > low[0] and high[-1] > .001*z, "paid monotone discrete switch")
    # The last rank charge is not absorbed by an estimate for the old rank.
    need(abs(high[0]-high[1])/z > 88*high[3], "rank jump must be treated separately")
    print("d", d, "normal directions", count, "single peak/z", f"{peak:.5g}",
          "full response/z", f"{d0:.8g}")


def reports(state, slope, h):
    """Complex-step compatible version of the centered 48 affine cell readings."""
    e, _, _, Y = decode(state)
    cov = mat(eta, np.linalg.inv(e).T)
    out = []
    for step in (-h, h):
        def edges(x):
            result = np.zeros((2, 4, 5, 5), dtype=state.dtype)
            a = state+step*np.einsum("i,ij->j", x, slope)
            ea, _, pa, _ = decode(a)
            for i in range(4):
                b = a+step*slope[i]
                eb, _, pb, _ = decode(b)
                V = step*decode((a+b)/2)[1][:, i]
                B = np.linalg.solve(eye-V/2, eye+V/2)*(odds(pb)/odds(pa))[:, None, None]
                result[:, i, :4, :4] = B
                result[:, i, :4, 4] = step*(ea[:, i]+np.einsum("kij,j->ki", B, eb[:, i]))/2
                result[:, i, 4, 4] = 1
            return result
        origin = edges(np.zeros(4))
        adjacent = [edges(v) for v in eye]
        for sector in range(2):
            for index, (i, j0) in enumerate(ordered):
                loop = mat(origin[sector, i], adjacent[i][sector, j0],
                           np.linalg.inv(adjacent[j0][sector, i]), np.linalg.inv(origin[sector, j0]))
                diff = loop-np.linalg.inv(loop)
                cols = e.copy()
                cols[:, i] = mat(diff[:4, :4], cov[:, j0])
                out.append(np.linalg.det(cols)+np.sum(Y[sector, index]*diff[:4, 4]))
    return np.asarray(out)


def coefficient(W, h):
    """All port rotations and a common flag in a paid directional secant.
    Only the allocation equations are solved in this finite probe.
    """
    m, M = len(W), 2**20
    lam = (z/M/(1-z/2))**2
    t = distribute((1+W)/sqrt(2), 1., 1., lam)[1]
    with localcontext() as ctx:
        ctx.prec = 88
        p0, z0 = (D(5).sqrt()-1)/2, D(1)/(2**20)
        def fee(x):
            return -(1-z0*x).ln()
        j1 = fee(D(1))
        step = D("1e-24")
        λ = (z0/M/(1-z0/2))**2
        h0 = D.from_float(h)
        # Two registered paths, Spin=4, one old name. Density divided by h^4.
        den = 128*4*λ*h0**2/(3*m+1)**2
        weights = []
        peak = D(0)
        for i, value in enumerate(W):
            w = D.from_float(float(t[i]))/D(2).sqrt()
            x = w*(1+D.from_float(float(value)))
            def actual(u):
                total = D(0)
                for s in (-1, 1):
                    q = D("0.5")+s*(x+u*w)/M
                    v = u*(i+1)*s/7
                    den0 = 1+v*v
                    # Pair the exact leakage of the two physical arms.
                    for sign in (-1, 1):
                        q1 = 1-((1-q).sqrt()+sign*v*q.sqrt())**2/den0
                        total += fee(q1)+j1
                    # One probe on this port. Four flags and two reference axes.
                    a = (p0+p0**2*v*v)/den0
                    b = p0**2*v*v/den0
                    theta = p0**2+u
                    error = 8*p0**3*theta*b*(a-theta*b)
                    total += 2*fee(1-a*a+error)+128*j1
                return 4*total
            sec = (actual(step)-actual(-step))/(2*step*den)
            expected = 16*λ*x*w/((1-λ*x*x)*den)
            peak = max(peak, abs(sec-expected))
            weights.append(float(sec))
        need(peak < D("1e-16"), "paid and normalized column weights")
        return np.array(weights), peak


def first_jet():
    state, slope = fixture()
    perturbed = state.astype(complex)+1.e-18j*np.eye(len(state))
    truth = np.array([continuum(x, slope).imag/1.e-18 for x in perturbed])
    need(min(abs(truth)) > 1.e-8 and len(truth) == 162, "all directions present")
    errors = []
    for h in (1/16, 1/32, 1/64):
        readings = reports(state, slope, h)
        if h == 1/16:
            close(readings, data(state, slope)[1], "original 48 readings")
        weights, peak = coefficient(readings, h)
        jac = np.array([reports(x, slope, h).imag/1.e-18 for x in perturbed])
        actual = np.einsum("ij,j->i", jac, weights)
        diff = abs(actual-truth)
        errors.append(np.sum(diff))
        blocks = [np.max(diff[i:j]) for i, j in ((0, 16), (16, 64), (64, 66), (66, 162))]
        print("h", h, "162 directions absolute l1", f"{errors[-1]:.6g}",
              "max by block", *(f"{a:.4g}" for a in blocks), "weight error", f"{peak:.3E}")
    need(all(b < .4*a for a, b in zip(errors, errors[1:])), "centered response shrinks")
    need(errors[-1] < .01*np.linalg.norm(truth, ord=1), "first jet is close")


if __name__ == "__main__":
    independent(4, [1, 2, 3, 1, 0, 0])
    independent(8, [1, 6, 5, 3, 4, 1, 0])
    first_jet()
