"""Check stability and actual two-outcome readings for nearly optimal cuts.

Frames are expressed in a common unitary coordinate system. Matrix checks
are in double precision. A last experiment uses actual common-length golden
words on a single plane and independently rotated intermediate questions.
"""
from math import atan2, cos, pi, sin, sqrt

import numpy as np

from check_local_contrast import G
from check_m1_return import check, mul, near, proj, rot, z


def hs2(X):
    return np.sum(X*X)


def polar(X):
    if X.shape[1] == 0:
        return X
    u, s, v = np.linalg.svd(X, full_matrices=False)
    check(s.min() > .5, "no lost columns")
    return mul(u, v)


def ideal(d, r, b, L):
    E, A = np.eye(d)[:, :r], np.eye(d)[:, r:2*r]
    angles = np.linspace(pi/6, pi/3, r)
    if r > 2:
        angles[1] = angles[0]
    def Y(i):
        return E*np.cos(i*angles/L)+A*np.sin(i*angles/L)
    flat = np.eye(d)[:, 2*r:2*r+b-r]
    return [Y(i) for i in range(L+1)], flat, angles


def loss(path):
    total, full = 0., 0.
    eye = np.eye(len(path[0]))
    for P, Q in zip(path, path[1:]):
        F = mul(P, eye-Q, P)
        total += np.trace(F)
        full -= np.log1p(-z*np.linalg.eigvalsh(F)).sum()
    return total, full


def move(n, eps, rng):
    U = np.eye(n)
    for _ in range(2*n):
        i, j = rng.choice(n, size=2, replace=False)
        U = mul(rot(n, i, j, rng.uniform(-eps, eps)), U)
    return U


def slopes(path, Y, angles, L, rng):
    """Check the full joint gradient in independent skew coordinates."""
    d, r = Y[0].shape
    eye = np.eye(d)
    K = sum(round(np.trace(P)) for P in path[:-1])
    actual = []
    for P, Q in zip(path, path[1:]):
        R = eye-Q
        F = mul(P, R, P)
        W = z*np.linalg.inv(eye-z*F)
        A = mul(R, P, W)+mul(W, P, R)
        B = -mul(P, W, P)
        actual.append((A, B))
    grad = [actual[0][0]]+[a[1]+b[0] for a, b in zip(actual, actual[1:])]
    prime = z*np.sin(2*angles/L)/np.sin(2*angles)/(1-z*np.sin(angles/L)**2)
    S = mul(Y[0]*prime, Y[0].T)
    Z = mul(eye-path[-1], S)
    predicted = [Z+Z.T]+[0*eye]*(L-1)
    dual = 0.
    var = 0.
    for P, B, A in zip(path, grad, predicted):
        T = mul(P, B-A)-mul(B-A, P)
        dual += np.linalg.svd(T, compute_uv=False).sum()
        u = rng.normal(size=(d, d))
        X = u-u.T
        X /= np.linalg.norm(X, 2)
        var += np.trace(mul(T, X))
    check(abs(var) <= dual+2e-17, "dual norm on simultaneous angle variations")
    return dual/z, K


def transport(path, Y, flat, angles, L):
    d, r = Y[0].shape
    eye = np.eye(d)
    X = [Y[0]]
    excess, cost = loss(path)
    short = np.sin(angles/L)**2
    gap = excess-L*short.sum()
    full_gap = cost+L*np.log1p(-z*short).sum()
    check(-1e-13 < gap < 1/8, "working neighbourhood")
    check(gap-2e-12 <= full_gap/z <= (1+64*z)*gap+2e-12, "two charges")
    for P in path[1:]:
        X.append(polar(mul(P, X[-1])))
    change = [x-y for x, y in zip(X, Y)]
    inc = sum(hs2(a-b) for a, b in zip(change, change[1:]))
    check(inc <= 8*gap+1e-11, "discrete frame energy")
    T = np.cos(angles/L)
    reduced, remainder, tangent = 0., 0., 0.
    Z = [P-proj(x) for P, x in zip(path, X)]
    for i in range(L):
        diff = X[i+1]-X[i]
        N = Y[i+1]-Y[i]
        chord = mul(diff.T, diff)
        delta = chord-mul(N.T, N)
        reduced += np.trace(chord)-hs2(chord)/4-short.sum()
        remainder += hs2(delta)/4
        tangent += T@np.diag(delta)
    near(tangent-remainder, reduced, "chord identity", 4e-13)
    local = sum(((b-a)**2).sum(axis=0) for a, b in zip(change, change[1:]))
    potential = 2*sum((v*v).sum(axis=0) for v in change[1:-1])+(change[-1]**2).sum(axis=0)
    near(tangent, T@(local-(1-T)*potential), "endpoint boundary term", 1e-12)
    loss_extra = sum(hs2(mul(eye-Q, W)) for W, Q in zip(Z, path[1:]))
    near(reduced+loss_extra, gap, "actual extra-axis price", 2e-12)
    check(sum(hs2(mul(eye-U, W)) for W, U in zip(Z, Z[1:])) <= 2*gap+1e-11,
          "nested complement estimate")
    # Backward polar embeddings from the actual extra axes into the ideal endpoint.
    frames = []
    for W in Z:
        v, V = np.linalg.eigh(W)
        near(v, np.round(v), "real additional projector")
        frames.append(V[:, v > .5])
    B = polar(mul(proj(flat), frames[-1]))
    best = [None]*L+[proj(Y[-1])+proj(B)]
    for i in reversed(range(L)):
        M = mul(frames[i+1].T, frames[i])
        B = mul(B, polar(M))
        best[i] = proj(Y[i])+proj(B)
    near(best[0], path[0], "same initial vertex")
    near(best[-1], path[-1], "same output port")
    near(loss(best)[0], L*short.sum(), "minimizer on actual ranks")
    distort = [hs2(a-b) for a, b in zip(path, best)]
    check(max(distort) <= 169*L*gap+2e-10, "frame and extra axes")
    check(gap <= 4*sum(distort)+2e-12, "converse bound")
    return gap, best


def readings(path, best, Y, angles, L):
    """All old coherences, both reports, summing over forgotten histories."""
    r = len(angles)
    eye = np.eye(len(path[0]))
    for i in range(r):
        for j in range(r):
            pre = np.outer(Y[0][:, i], Y[0][:, j])
            def output(seq, yes):
                X = pre
                for P in seq[1:-1]:
                    X = mul(P, X, P)+mul(eye-P, X, eye-P)
                B = seq[-1] if yes else eye-seq[-1]
                return mul(B, X, B)
            for sign in (1, -1):
                q = (cos((angles[i]-angles[j])/L)**L
                     + sign*cos((angles[i]+angles[j])/L)**L)/2
                B = best[-1] if sign == 1 else eye-best[-1]
                x = B@Y[0][:, i]
                y = B@Y[0][:, j]
                exact = q*np.outer(x/np.linalg.norm(x), y/np.linalg.norm(y))
                near(output(best, sign == 1), exact, "both ideal records", 2e-12)
                obs = output(path, sign == 1)
                delta = sum(np.linalg.norm(a-b, 2) for a, b in zip(path, best))
                check(np.linalg.norm(obs-exact, ord="nuc") <= 2*sqrt(2)*delta+1e-10,
                      "two-outcome instrument")
                if i == j:
                    check(q >= 1/(16*L), "conditional comparison well defined")


def run():
    rng = np.random.default_rng(20170317)
    maxima = [0., 0.]
    count = 0
    for r, b, d in ((1, 1, 3), (2, 4, 7), (4, 7, 12)):
        for L in (4, 7, 16, 29):
            Y, flat, angles = ideal(d, r, b, L)
            path = [proj(y)+proj(flat[:, :i*(b-r)//L]) for i, y in enumerate(Y)]
            for eps in (0., 1e-5, .0004, .002, .005):
                changed = [path[0]]
                for P in path[1:-1]:
                    U = move(d, eps, rng)
                    changed.append(mul(U, P, U.T))
                changed.append(path[-1])
                gap, best = transport(changed, Y, flat, angles, L)
                diff, K = slopes(changed, Y, angles, L, rng)
                if eps:
                    check(diff <= 33*sqrt(K*gap), "joint differentiated estimate")
                    maxima[0] = max(maxima[0], diff/sqrt(K*gap))
                    maxima[1] = max(maxima[1], max(hs2(a-b) for a, b in zip(changed, best))/(L*gap))
                else:
                    near(diff, 0., "all free rows at exact optimum", 2e-12)
                if eps == .002:
                    readings(changed, best, Y, angles, L)
                count += 1
    print("nonconstant ranks and both reports:", count, "max gradient and gap ratios", maxima)


def planar():
    """Four free intervals. All intermediate probes are paid on held substeps."""
    theta, L = atan2(G[1, 0], G[0, 0]), 4
    e = np.array([1., 0.])
    # Four extra bits, one for each reading exactly once, including final B,
    # and one parity wire. The real width on the free intervals is 2*32.
    tape = np.eye(32)
    H = np.outer(e, e)
    def full(P):
        return np.kron(tape, P)
    desired = theta*(1-np.arange(1, L)/L)
    correct = L*sin(theta/L)**2
    ideal_price = -L*np.log1p(-z*sin(theta/L)**2)
    expected = sin(2*theta/L)/(1-z*sin(theta/L)**2)
    base = abs(sin(theta))
    check(base > .5, "interior endpoint")
    near((1-base**2)**.5, G[0, 0], "physical first command")

    def execute(powers, budget):
        # The unfilled pairs of the common budget are G followed by inverse G.
        # Those substeps are transported exactly with the held question.
        mem = np.kron(tape[:, 0], e)
        W = np.eye(64)
        P = full(H)
        total, layers, B, M = 0., 0, np.eye(64), 0.
        def act(U, after, repeated=1, held=False):
            nonlocal P, total, layers, W, mem, M
            sent = mul(U, P)
            leak = sent-mul(after, sent)
            if held:
                near(leak, 0., "all states of a held reading", 3e-11)
            else:
                M += hs2(leak)
                total -= np.log1p(-z*np.linalg.eigvalsh(mul(leak.T, leak))).sum()
            W = mul(U, W)
            mem = mul(U, mem)
            P = after
            layers += repeated

        angles = [theta]
        for i, k in enumerate([*powers, 0]):
            # Compute the actual golden power on a 2-plane. Re-orthogonalize
            # only by the analytic trigonometric formula at the same angle.
            V = rot(2, 0, 1, 2*k*theta).T
            near(np.linalg.matrix_power(G, 2*k), V, "primary power", 3e-10)
            angles.append(2*k*theta)
            Q = full(proj(V[:, :1]))
            act(full(G) if i == 0 else B, Q)
            if i < L-1:
                act(full(V.T), full(H), 2*budget, True)
            shift = tape[:, np.arange(32) ^ (1 << i) ^ 16]
            act(np.kron(shift, H)+full(np.eye(2)-H), full(H), 1, True)
            if i < L-1:
                act(full(V), Q, 2*budget, True)
        act(B, 0*B)
        near(mul(W.T, W), B, "all columns of the paid inverse", 8e-12)
        angles = np.array(angles)
        steps = np.sin(np.diff(angles))**2
        near(M/32-1, steps.sum(), "full free mass and immediate empty cut")
        near(total/32+np.log1p(-z), -np.log1p(-z*steps).sum(), "absolute feedback")
        # Negative last outcome on the real tape, including all old rejections.
        reject = hs2(mem.reshape(32, 2)[np.arange(32) & 8 == 0])
        near(reject, (1-np.prod(1-2*steps))/2, "real rare output on the tape")
        gap = steps.sum()-correct
        check(gap > 0, "unattained exact optimum")
        dprice = (total/32+np.log1p(-z)-ideal_price)/z
        near(dprice, gap, "excess with tiny nonlinear correction", 64*z*gap+3e-14)
        derivative = sin(2*(theta-angles[1]))/(1-z*steps[0])
        return (gap, abs(derivative-expected),
                abs(reject-(1-cos(2*theta/L)**L)/2), 2*layers+3)

    previous = 10.
    for budget in (32, 256, 2048, 16384):
        cmds = 2*theta*np.arange(budget+1)
        powers = [int(np.argmin(np.abs(np.sin(cmds-q)))) for q in desired]
        gap, slope, error, length = execute(powers, budget)
        check(gap < previous, "improving accuracy on the specified budgets")
        check(slope < 33*sqrt(L*gap), "true derivative in a free question frame")
        previous = gap
        print("program", budget, "powers/2", powers, "duration", length,
              "gap, slope/z, rare error", "%.5g %.5g %.5g" % (gap, slope, error))

def two_scales():
    # Exact planar formulas for the two probes, without materializing a tape
    # of 2^L entries. A smooth angle path of acceleration two is deliberate.
    theta = .72
    def small(x):
        return -np.log1p(-z*sin(x)**2)/z
    errors, frozen = [], []
    for k in (3, 4, 5, 6):
        t = 2.**(-k)
        L = 2**(3*k)
        u = theta/L
        expected = L*sin(2*u)/(1-z*sin(u)**2)
        def endpoint(a, track):
            dx = a+a*a
            if track:
                return L*L*small((theta+dx)/L)
            return L*((L-1)*small(u)+small(u+dx))
        for track, results in ((True, errors), (False, frozen)):
            slope = (endpoint(t, track)-endpoint(-t, track))/(2*t)
            results.append(abs(slope-expected))
        # Perturb each angle with independent speed of magnitude at most one.
        # The analytic quadratic remainder is bounded by 8 L^2*w.
        w = t/L**2
        check(8*L*L*w <= 8*t, "separate angular probe scale")
    check(errors[-1] < .001 and all(y < x for x, y in zip(errors, errors[1:])),
          "transported normalized field probe")
    check(frozen[-1] > 50 and all(y > x for x, y in zip(frozen, frozen[1:])),
          "a common coarse step need not recover the derivative")
    print("two scales, transported vs frozen", np.round(errors, 7), np.round(frozen, 2))

if __name__ == "__main__":
    run()
    planar()
    two_scales()
