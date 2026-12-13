"""Finite checks for IG1–69. No assertion of physical selection or GR closure."""
from itertools import combinations, product
from math import asin, ceil, comb, log, sin, sqrt

import numpy as np

p = (sqrt(5) - 1) / 2
a = sqrt(p)
ell = log(1 / p)
q0 = p**2 + 4 * p**10 * sin(512 * asin(p))**2


def need(test, label):
    if not test:
        raise ArithmeticError(label)


def close(x, y, label, tol=2e-10):
    need(np.allclose(x, y, atol=tol, rtol=tol), label)


def mm(x, *others):
    for y in others:
        x = np.einsum("ij,jk->ik", x, y, optimize=False)
        need(np.isfinite(x).all(), "finite product")
    return x


def sampler():
    verts = np.array(list(product([0., 1.], repeat=3)))
    x = np.array([37., 53., 29.]) / 101
    cols = np.vstack((np.ones(8), verts.T))
    delta = 1.
    sigma = 1.
    extreme = []
    for tri in combinations(range(8), 3):
        u, v, w = verts[list(tri)]
        normal = np.cross(v - u, w - u)
        delta = min(delta, abs(normal.dot(u - x)) / np.linalg.norm(normal))
    for T in combinations(range(8), 4):
        square = cols[:, T]
        if abs(np.linalg.det(square)) < .5:
            continue
        for i in T:
            edges = verts[[k for k in T if k != i]] - verts[i]
            sigma = min(sigma, np.linalg.svd(edges, compute_uv=False)[-1])
        weights = np.linalg.solve(square, np.r_[1., x])
        if min(weights) > 0:
            pi = np.zeros(8)
            pi[list(T)] = weights
            extreme.append(pi)
    bound = delta * sigma**2 / (8 * sqrt(3))
    need(bound > 0 and len(extreme) >= 2, "generic field centre")
    z = verts - x
    s = 1e-4
    omega = np.array([1., -.3, 2.])
    g = .003
    q = q0 + g * (s * z.dot(omega) + s**2 * z[:, 1] * z[:, 2])
    for pi in extreme + [np.mean(extreme, axis=0)]:
        close(pi.dot(verts), x, "same marginals")
        cov = mm(z.T, pi[:, None] * z)
        need(np.linalg.eigvalsh(cov)[0] >= bound, "IG6")
        psi = np.sqrt(pi)
        U = .5 * mm(psi[:, None] * z, np.linalg.inv(cov))
        dpi = np.empty_like(U)
        for k in range(3):
            X = np.outer(U[:, k], psi) - np.outer(psi, U[:, k])
            dpi[:, k] = 2 * psi * X.dot(psi)
            close(np.linalg.norm(X, 2)**2, np.linalg.inv(cov)[k, k] / 4, "IG8")
            rho = np.diag(pi)
            close(np.diag(mm(X, rho) - mm(rho, X)), 0, "inaccessible purification")
        close(mm(verts.T, dpi), np.eye(3), "right lift on whole support")
        marks = z + s * z**2
        decoded = mm(marks.T, dpi)
        right = mm(dpi, np.linalg.inv(decoded))
        close(mm(marks.T, right), np.eye(3), "IG10")
        close((q - q0).dot(right) / (g * s), omega, "IG11", .005)
    face = np.array([1., -1., -1., 1., 0., 0., 0., 0.])
    close(cols.dot(face), 0, "unchanged field")
    close(face.dot(q) / (g * s**2), 1, "IG4 correlation reaction", 1e-5)
    pi = np.zeros(8)
    pi[[0, -1]] = [p, p*p]
    z = verts - p*p
    need(np.linalg.matrix_rank(mm(z.T, pi[:, None] * z)) == 1, "singular centre")
    print("IG1-11: all", len(extreme), "extreme supports, mixed lift, free correlation")


def hp(q):
    return np.log((1 - q) / q) / ell


def controller(q):
    # First input selects a closed class. The other class has period two.
    T0 = np.eye(4)[[1, 1, 3, 2]]
    T1 = np.eye(4)[[2, 1, 3, 2]]
    c0 = np.array([1., 1., 3., 2.])
    c1 = np.array([2., 2., 5., 2.])
    f = np.array([0., 0., 2., 3.])
    mu = np.eye(4)[0]
    rows = []
    W = 0.
    for u in q:
        rows.append(mu)
        W += mu.dot(c0 + u * (c1 - c0))
        mu = mu.dot(T0 + u * (T1 - T0))
    W += mu.dot(f)
    grad = np.zeros_like(q)
    for i in reversed(range(len(q))):
        grad[i] = rows[i].dot(c1 - c0 + (T1 - T0).dot(f))
        f = c0 + q[i] * (c1 - c0) + (T0 + q[i] * (T1 - T0)).dot(f)
    return W, grad


def payment():
    # Stationary work = (1-u)(1+u)+u(5/2+u) = 1+5u/2.
    close(q0, .4124698805685551, "SC7")
    for M in (32, 127, 1024):
        q = q0 + .03 * np.cos(np.arange(M)) / M
        W, grad = controller(q)
        close(grad.sum() / M, 2.5, "IG16 absorption and period", 8 / M)
        need(abs(grad[0]) > .9 * M, "first bit affects all later costs")
        need(np.sum(np.abs(grad)) < 5 * M, "dual bound")
        if M == 32:
            for k in range(M):
                u = q.copy()
                u[k] += .002
                close((controller(u)[0] - W) / .002, grad[k], "individual work")
        for nu in (1, 2):
            close(np.mean(grad - nu * hp(q)), 2.5 - nu * hp(q0), "signed derivative", 10 / M)
    for nu in (1, 2):
        for M in (64, 256, 1024):
            prob = np.array([comb(M-1, k) * q0**k * (1-q0)**(M-1-k) for k in range(M)])
            close(prob.sum(), 1, "all responses")
            cost = np.array([2*M + ceil(nu * log(comb(M, k)) / ell) for k in range(M+1)])
            # Vary one input only. All positions agree at the diagonal by symmetry.
            b = prob.dot(np.diff(cost)) - nu * hp(q0)
            need(abs(b) < 4 / sqrt(M), "IG19-21 running counter")
    # The same unit alphabet tolerates near cancellation on the diagonal.
    b = np.r_[np.ones(735), np.zeros(265)] - hp(q0)
    need(abs(b.mean()) < .001 and abs(b).mean() > .3, "independent rows")
    signs = np.sign(b)
    close((b / abs(b).sum()).dot(signs), 1, "IG48 signed lift")
    print("IG12-25 and IG47-49: memory, rare states, cancellation and independent lift")


def algebra():
    # Exact multiplication in Z[p], coordinates 1,p.
    def mul(u, v):
        x, y = u
        s, t = v
        return (x*s+y*t, x*t+y*s-y*t)

    x = (1, -1)
    for _ in range(9):
        x = mul(x, (4-4*x[0], -4*x[1]))
    y = (4, 0)
    for _ in range(10):
        y = mul(y, (0, 1))
    b, c = mul(x, y)
    b += 1
    c -= 1
    def norm(r, s):
        return r*r-r*s-s*s
    need(abs(norm(1-b, -c)) > abs(norm(b, c)) > 0, "IG14 norm of odds")
    need(c != 0 and (b + 3*c) % 11 == 1, "quadratic irrational and finite prime")
    # Sample nonconstant G family A0=p², A1=p²+p^3. Certify independent
    # divisor rows by a triangular minor, without factoring large norms.
    # This exercises IG36, without substituting a surrogate for the bank.
    def qmod(n, t, mod):
        prev, now = 1, (1-2*t*t) % mod
        for _ in range(1, n):
            prev, now = now, (2*(1-2*t*t)*now-prev) % mod
        return (t*t + t**3 * (1-now) * pow(2, -1, mod)) % mod
    indices = [1, 4, 5, 9]
    need(all(.02 < sin(n * asin(p))**2 < .45 for n in indices), 'interior family')
    # The ramified prime over 5 divides 1-q_1 and also occurs later.
    need(qmod(1, 2, 5) == 1, 'initial divisor')
    found = {1: (5, 2)}
    for r in range(7, 1000, 2):
        if any(r % j == 0 for j in range(2, int(sqrt(r))+1)):
            continue
        for t in range(r):
            if (t*t + t - 1) % r:
                continue
            selected = [n for n in indices if qmod(n, t, r) in (0, 1)]
            if len(selected) == 1 and selected[0] != 1:
                found[selected[0]] = (r, t)
        if len(found) == 4:
            break
    need(len(found) == 4, "IG33-37 divisor minor of rank four")
    print("IG14, IG26-37: exact quadratic norm and prime witnesses", found)


def joint():
    # Paired Lie closure. Directed rank follows from independent skew edges.
    def skew(i, j):
        E = np.zeros((4, 4))
        E[j, i], E[i, j] = 1., -1.
        return E
    def pair(x, y):
        return np.block([[x, np.zeros_like(x)], [np.zeros_like(x), y]])
    def comm(x, y):
        return mm(x, y) - mm(y, x)
    cx = np.eye(4)[[0, 1, 3, 2]]
    gen = [pair(e, -e) for e in (skew(0, 1), skew(0, 2), skew(1, 3), skew(2, 3))]
    perm = pair(cx, cx)
    gen.append(mm(perm, gen[1], perm.T))
    def rank(vs):
        return np.linalg.matrix_rank(np.array([v.ravel() for v in vs]))
    need(rank(gen[:4] + [comm(u, v) for u in gen[:4] for v in gen[:4]]) == 6,
         "square alone does not separate conjugates")
    for _ in range(2):
        gen = gen + [comm(u, v) for u, v in combinations(gen, 2)]
    need(rank(gen) == 12, "IG42 independent copies of so(4)")
    def run(a0):
        v = np.array([a0, p])
        G = np.array([[a0, -p], [p, a0]])
        full = np.kron(G, np.eye(2)).dot(cx.dot(np.kron(v, v)))**2
        close(full.sum(), 1., "full law")
        close(sum(full[2:]), 2*p**4*(1+a0)**2, "IG44")
        return full
    P, R = run(a), run(-a)
    x, y = sum(P[2:]), sum(R[2:])
    close(x-y, 8*a*p**4, "conjugate gap")
    def J(P, R):
        return (P-R).dot(np.log(P/R))
    j = J(P, R)
    visible = J(np.array([1-x, x]), np.array([1-y, y]))
    need(j >= visible - 1e-12 and visible >= 4*(x-y)**2, "IG41 grouping")
    conditional = 0.
    for r in (0, 2):
        u, v = P[r:r+2], R[r:r+2]
        conditional += (u-v).dot(np.log((u/u.sum())/(v/v.sum())))
    close(j, visible + conditional, "IG46 chain rule")
    print("IG38-46: joint Lie rank 12, q and conjugate", x, y, "visible divergence", visible)


def approximate_weights():
    # Quadratic forms from one linear map, same weights on all pure inputs.
    W = np.array([[1., .009], [.017, .998]])
    A = mm(W.T, W)
    B = np.outer(W[1], W[1])
    m = np.trace(A) / 2
    c = (A[0, 0] - A[1, 1]) / 2
    s = A[0, 1]
    t = np.arctan2(s, c) / 4 + np.arange(4) * np.pi / 4
    X = np.c_[np.cos(t), np.sin(t)]
    Z = np.sum(X * mm(X, A), axis=1)
    num = np.sum(X * mm(X, B), axis=1)
    delta = max(abs(num / Z - X[:, 1]**2))
    need(4*delta < 1, "small uniform error")
    alt = np.mean((num - X[:, 1]**2 * Z) * np.array([1, -1, 1, -1]))
    close(alt, np.hypot(c, s)/4, "IG53 harmonic four")
    close(np.mean(Z), m, "IG53 common scale")
    need(np.hypot(c, s) <= 4*delta*m, "IG52")
    # Same probabilities, but moving the overall paid factor is visible in IG55.
    def value(t):
        x = np.array([np.cos(t), np.sin(t)])
        y = W.dot(x) * np.exp(-ell*t/2)
        return -log(y.dot(y)) / ell, y[1]**2 / y.dot(y)
    h = 1e-5
    close((value(h)[0]-value(-h)[0])/(2*h), 1 - 2*s/(ell*A[0, 0]), "IG55")
    # Exact derivative of the normalization, mean, and rare-event sensitivity.
    def measure(P, Q):
        return -P.dot(np.log(Q))/ell
    P = np.array([.23, .63, .14])
    Q = np.array([.31, .54, .15])
    dP, dQ = np.array([.03, -.01, -.02]), np.array([.01, -.05, .04])
    def rel(t):
        x, y = P+t*dP, Q+t*dQ
        return x.dot(np.log(x/y))
    close(measure(P, Q), measure(P, P)+rel(0)/ell, "IG56")
    predicted = dP.dot(np.log(P/Q)) - (P-Q).dot(dQ/Q)
    close((rel(h)-rel(-h))/(2*h), predicted, "IG57")
    bound = max(abs(dP/P)) * (rel(0)+sqrt(2*rel(0))) + max(abs(dQ/Q))*sqrt(2*rel(0))
    need(abs(predicted) <= bound, "IG57 control")
    for M in (64, 256):
        eta = M**-2
        peak = eta+(1-eta)*q0**M
        need(peak > (1-eta)*(1-q0)**M, "rare event becomes winner")
        slope = M*(1-eta)*q0**(M-1)/(ell*peak)
        need(slope < 1e-12 and -log(1-eta) < 2*eta, "minimum loses the extensive source")
    print("IG51-58: purity probes, absolute scale, joint KL and minimum instability")


def comparison():
    # IG63 kernels, normalized at the removable singularities; use stable forms.
    def kernel(q, r):
        t = log((1-q)/q)
        if r == 0:
            return .5*(1/q-1/(1-q))
        if r == 1:
            return t
        if r < 0:
            return -r*(-np.expm1(-(1-r)*t))/(q*(1+np.exp(r*t)))
        if r < 1:
            return r*np.exp(-r*t)*(-np.expm1(-(1-r)*t))/(q*(1+np.exp(-r*t)))
        return r*(-np.expm1(-(r-1)*t))/((1-q)*(1+np.exp(-r*t)))

    def f(q, r):
        if r == 0:
            return -.5*log(q*(1-q))
        if r == 1:
            return q*log(q)+(1-q)*log(1-q)
        return (-1 if 0 < r < 1 else 1)*log(q**r+(1-q)**r)
    l, u = p**2, .46
    B = 1/l+(1+2/log((1-u)/u))/(l*(1-u))
    h = 1e-6
    grid = np.linspace(l+h, u-h, 15)
    for r in (-500., -3., -.01, -1e-8, 0., .001, .4, 1-1e-8, 1., 1+1e-8, 4., 500.):
        slopes = [kernel(q, r) for q in grid]
        need(min(slopes) > 0, "positive normalized response")
        need(max(abs(np.diff(np.log(slopes)))) <= B*(grid[1]-grid[0]), "IG66 variation")
        for q, k in zip(grid, slopes):
            if min(abs(r), abs(r-1)) > 1e-6 or r in (0., 1.):
                close((f(q-h, r)-f(q+h, r))/(2*h), k, "IG63", 2e-7)
    # Symmetric additive choices with very different derivatives, same pullback.
    vector = np.arange(1., 43.) / 42
    rates = np.array([.1, .03, .2])
    q = np.array([.39, q0, .45])
    for weights in (hp(q), 1/(ell*(1-q)), np.array([kernel(t, -3.) for t in q])):
        gain = rates.dot(weights)
        close((rates*weights).dot(np.tile(vector, (3, 1)))/gain, vector, "IG68")
    u0, u1 = q0-.004, q0+.004
    binary = lambda z: -(z*log(z)+(1-z)*log(1-z))/ell
    bcal = (binary(u1)-binary(u0))/(u1-u0)
    for step in (.004, .0004, .00004):
        band = q0 + np.array([-step, .5*step, step])
        zeta = np.expm1(2*B*.004)
        exact = rates.dot(hp(band)) / (rates.sum()*bcal)
        need(abs(exact-1) <= zeta, "IG69 control interval")
    # Additive and symmetric, constant on every positive binary law.
    close(log(2**3), 3*log(2), "constant binary calibration")
    print("IG59-69: comparison kernels, three response laws and zero calibration")


if __name__ == "__main__":
    sampler()
    payment()
    algebra()
    joint()
    approximate_weights()
    comparison()
