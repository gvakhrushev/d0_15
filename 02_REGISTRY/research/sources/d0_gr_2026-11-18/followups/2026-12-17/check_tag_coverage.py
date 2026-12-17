"""Independent finite controls for D0_GR_TAG_SELECTION_RU. Python 3, NumPy.

All traces are whole traces. The root is not the admission filter.
Only numerical controls here. check_tag_selection.py gives the exact word.
"""
from math import factorial, log1p, sqrt

import numpy as np

p = (sqrt(5)-1)/2
z = 2.**-20
h0 = p**3
rng = np.random.default_rng(175034)


def need(cond, label):
    if not cond:
        raise ArithmeticError(label)


def close(a, b, label):
    np.testing.assert_allclose(a, b, atol=5e-12, rtol=5e-12, err_msg=label)


def adj(a):
    return a.conj().T


def mat(a, *others):
    for b in others:
        a = np.einsum("ij,j...->i...", a, b)
    return a


def norm2(a):
    return float(np.vdot(a, a).real)


def tr(a):
    return float(np.trace(a).real)


def pro(a):
    return mat(a, adj(a))


def gram(a):
    return mat(adj(a), a)


def frame(d, complex_data):
    a = rng.normal(size=(d, d))
    if complex_data:
        a = a + 1j*rng.normal(size=(d, d))
    return np.linalg.qr(a)[0]


def error(phase, x, P):
    # Two genuine paths, no normalization by successful attempts.
    u, v = mat(P, phase, x), mat(P, x)
    return p**3 * norm2(np.kron(u, v)-np.kron(v, u))


def signed_question(x, y, c):
    # A reflection on span(x,y), identity outside.
    a = sqrt((1+c)/2)
    b = sqrt((1-c)/2)
    v = b*x - a*y
    return np.eye(len(x)) - 2*np.outer(v, v.conj())


def coverage(d, cmplx):
    eye = np.eye(d)
    basis = frame(d, cmplx)
    live = basis[:, :2]
    E, G, free = pro(live), pro(basis[:, :3]), basis[:, 3:]
    X = pro(mat(free, frame(d-3, cmplx)[:, :2]))
    P = E + X
    # R can mix the live and hidden spaces. S is a subprojection of R.
    v = frame(d, cmplx)
    R, S = pro(v[:, :d//2+1]), pro(v[:, :2])
    A, C, F = (mat(proj, eye-R, proj) for proj in (E, X, P))
    u = norm2(mat(eye-P, R, P))
    v0 = norm2(mat(eye-P, R, E))
    eps = u - 2*v0 + tr(A)-norm2(A)
    close(eps, tr(C)-norm2(C), "three-trial identity")
    close(eps, tr(mat(C, R)), "incoming and outgoing conditional trace")
    close(gram(mat(eye-R, P)), F, "archive effect")
    close(tr(F)-tr(A), norm2(mat(eye-R, X)), "archive count")
    probe = S.copy()
    total = 0.
    for j, y in enumerate((mat(free, frame(d-3, cmplx))).T):
        x, c = live[:, j % 2], rng.uniform(-0.85, 0.85)
        phase = signed_question(x, y, c)
        close(gram(phase), eye, "binary sign")
        w = mat(eye-E, phase, x)
        mass = error(phase, x, P)
        close(mass, 2*h0*norm2(mat(X, w)), "independent tag effect")
        weight = (j+1)/d
        total += weight*mass
        probe += weight*np.outer(w, w.conj())
    gap = np.linalg.eigvalsh(mat(adj(free), probe, free))[0]
    need(gap > 0 and gap*tr(C) <= eps + total/(2*h0) + 1e-12, "frame bound")
    close(mat(G, X), np.zeros_like(G), "no change to reached inputs")
    for strength in (z, .37, .94):
        def j(a):
            return -np.log1p(-strength*np.linalg.eigvalsh(a)).sum()
        diff = j(F)-j(A)
        need(strength*tr(C)-5e-14 <= diff <= strength*tr(C)/(1-strength)+5e-14,
             "two-sided price bound")


def hostile():
    x, y, u, v = np.eye(4)
    E = np.diag([1., 0., 0., 0.])
    X = np.diag([0., 1., 0., 0.])
    P = E+X
    # S alone covers v, the tag covers u, y is missing.
    S = np.diag([0., 0., 0., 1.])
    close(mat(X, S), np.zeros_like(X), "defect zero")
    close(error(signed_question(x, u, h0), x, P), 0., "untested exit")
    close(norm2(mat(np.eye(4)-S, X)), 1., "one lost axis")
    # Small coverage gap, fixed price. The gap cannot be omitted.
    for k in (1, 4, 10, 16):
        t = 2.**-k
        w = t*y + sqrt(1-t*t)*u
        e = error(signed_question(x, w, h0), x, P)
        close(e/(8*h0*h0*t*t), 1., "nearly invisible exit")
    # An extra active axis can be transmitted perfectly.
    R = S+X
    close(mat(np.eye(4)-R, P), mat(np.eye(4)-R, E), "no loss despite P != E")
    # Fixed raw matrix, non-unique degrees. A missing row condition
    # would also allow a nonisometric step with spectral radius 1.
    a = np.array([[0., 1.], [1., 0.]])
    b = np.diag([3., 1/3])
    close(mat(b, a, b), a, "bipartite gauge")
    t = mat(b, a, np.linalg.inv(b))
    close(max(abs(np.linalg.eigvals(t))), 1., "unit spectral radius")
    need(np.linalg.norm(gram(t)-np.eye(2)) > 1., "failed isometry")


def cyclic(m, n):
    d = len(m)
    t = np.zeros((n*d, n*d), dtype=m.dtype)
    t[d:, :-d] = np.eye((n-1)*d)
    t[:d, -d:] = m
    return t


def returns(T, J, n, estimates=None):
    r, D = J.shape[1], len(T)
    I, II = np.eye(r), np.eye(D)
    need(D == 2*n*r, "declared clock size")
    Q = II-pro(J)
    X, Z = [J], [J]
    for _ in range(n):
        X.append(mat(T, X[-1]))
        Z.append(mat(adj(T), Z[-1]))
    for w in X[1:-1]:
        close(mat(adj(J), w), np.zeros_like(I), "no early returns")
    C, B, Y = mat(adj(J), X[n]), mat(Q, X[n]), mat(Q, Z[n])
    # First returns from sequential removals at every tick.
    a = J
    for i in range(1, 2*n+1):
        hit = mat(adj(J), T, a)
        if i == n:
            close(hit, C, "first hit")
        if i == 2*n:
            close(hit, mat(adj(Y), B), "second hit")
        a = mat(Q, T, a)
    S, R = I-gram(C), I-pro(C)
    theta = norm2(S)-norm2(hit)
    gB, gY = S-gram(B), R-gram(Y)
    close(2*theta, tr(mat(gB, S+gram(B)))+tr(mat(gY, R+gram(Y))) +
          norm2(pro(B)-pro(Y)), "matrix defect with arbitrary old channels")
    # The adjoint experiment reads the full fourth moment.
    close(norm2(S), r-2*norm2(C)+norm2(mat(adj(J), Z[n], C)), "second moment of effect")
    c = np.linalg.norm(C, 2)
    alpha = 1-c*c
    need(alpha > 0, "gap on all root inputs")
    delta = max(0., 2*theta/alpha)
    need(tr(gB)+tr(gY) <= delta+1e-12, "bound on endpoint losses")
    F = np.column_stack([w for i in range(n) for w in (X[i], Z[n-i])])
    gap = np.linalg.eigvalsh(gram(F))[0]
    if delta < alpha:
        err = (sqrt(delta)+sqrt(2*max(0., theta)))/sqrt(alpha-delta)
        g = 1-c-n*(delta+err)
        need(g <= gap+1e-11, "Gram lower bound")
        if g > 0:
            a, _, b = np.linalg.svd(T)
            U = mat(a, b)
            loss = delta/g
            need(tr(II-gram(T)) <= loss+1e-11, "whole clock loss")
            N = np.linalg.lstsq(Y, B, rcond=None)[0]
            end = np.block([[C-mat(adj(C), N), I], [N, np.zeros_like(I)]])
            model = cyclic(end, n)
            M = np.linalg.solve(F, mat(U, F))
            omega = (sqrt(2)*loss + sqrt(delta+2*max(0., theta)/(alpha-delta)))/sqrt(g)
            need(sqrt(norm2(M-model)) <= omega+1e-10, "approximate cyclic shift")
            width = (1+c)*(1+1/sqrt(alpha-delta))
            b0 = sqrt(2/g)*width*omega/sqrt(D)
            if estimates is not None:
                estimates.append((loss, b0, abs(np.trace(U))))
            for j in range(1, n):
                val = abs(np.trace(mat(*([U]*j))))/D
                need(val <= j*b0+1e-11, "short thermal moment")
    return norm2(C)/r, norm2(hit)/r, theta, gap


def return_tests():
    for r, n in ((1, 2), (2, 3), (3, 5), (4, 4)):
        D = 2*n*r
        for cmplx in (False, True):
            change = frame(D, cmplx)
            J = change[:, :r]
            # Rotate the upper output. C need not even be normal. Saturation
            # requires equality of the two lower densities, not just unitarity.
            w = rng.uniform(.05, .8, r)
            H, L = np.diag(w), frame(r, cmplx)
            S = np.diag(np.sqrt(1-w*w))
            step = np.block([[mat(L, H), mat(-L, S)], [S, H]])
            if r > 1:
                # A generic unitary need not attain this sufficient condition.
                other = frame(2*r, cmplx)
                _, _, positive, _ = returns(cyclic(other, n), np.eye(D)[:, :r], n)
                need(positive > 1e-6, "different exit and entrance densities")
            for loss in (0., 1e-10, 1e-6, .04):
                m = mat(step, np.diag(1-loss*rng.uniform(size=2*r)))
                T = mat(change, cyclic(m, n), adj(change))
                _, _, defect, gap = returns(T, J, n)
                if loss == 0:
                    close(defect, 0., "unitary nonscalar step")
                    c = np.linalg.norm(step[:r, :r], 2)
                    close(gap, 1-c, "sharp Gram gap")
                else:
                    need(defect > 0, "hidden dissipation")
    q = h0*h0
    # Two spin channels. The scalar-average version accepts a lossy clock.
    C = np.diag([0., sqrt(2*q)])
    B = np.diag([1., sqrt(1-2*q)])
    u = np.block([[C, -B], [B, C]])
    v = mat(u, np.diag([1., 1., sqrt(1-2*q*q), 1.]))
    T = cyclic(v, 3)
    a, b, theta, _ = returns(T, np.eye(12)[:, :2], 3)
    close(a, q, "masked first probability")
    close(b, (1-q)**2, "masked second probability")
    close(theta, 2*q*q, "fourth moment rejects")
    close(max(abs(np.linalg.eigvals(T))), 1., "stable but not unitary")
    need(tr(np.eye(12)-gram(T)) > .001, "actual loss")


def heat_test():
    # Resolvable small n only. n=88 is checked by rational bounds elsewhere.
    sizes, beta = [9, 11, 13], 2*p*p
    colors = np.repeat(np.arange(3), sizes)
    adj_s = (colors[:, None] != colors[None, :]).astype(float)
    c = 1/(adj_s.sum(axis=1)+2)
    B = np.sqrt(c[:, None]*c[None, :])*adj_s
    C = np.diag(c)
    for n in range(1, 5):
        values = []
        for sign in (-1, 1):
            a, b = sign*h0, sqrt(1-h0*h0)
            T = cyclic(np.array([[a, -b], [b, a]]), n)
            D = len(T)
            eig = np.linalg.eigvalsh(T+adj(T))
            roots = 2*np.cos((np.arccos(a)+2*np.pi*np.arange(n))/n)
            close(eig, np.sort(np.repeat(roots, 2)), "Chebyshev roots")
            full = np.eye(33*D)-np.kron(B, np.eye(D))-np.kron(C, T+adj(T))
            Z = 2*np.exp(-beta*np.linalg.eigvalsh(full)).sum()+359*D
            f = sum(np.exp(-beta*np.linalg.eigvalsh(np.eye(33)-B-x*C)).sum() for x in roots)
            close(Z, 4*f+359*D, "full degree zero and one heat")
            values.append(Z)
        gap = log1p((values[1]-values[0])/values[0])/beta
        lo = 8*h0*beta**(n-1)*sum(c**n)/(3*425*factorial(n))
        hi = 264*h0*beta**(n-1)/(359*22**n*factorial(n))
        need(lo < gap < hi, "strict heat gap")

    def actual_heat(t):
        # G12 for a genuine contraction: do not replace t by its polar factor.
        d = len(t)
        xs = np.linalg.eigvalsh(t+adj(t)+np.eye(d)-gram(t))
        heat = sum(np.exp(-beta*np.linalg.eigvalsh(np.eye(33)-B-x*C)).sum() for x in xs)
        return np.log(359*d+2*heat)/beta

    # A wait away from the root leaves the early zeros intact, but
    # creates short nonzero traces even after polar decomposition.
    for n in (3, 6):
        g = np.array([[h0, -sqrt(1-h0*h0)], [sqrt(1-h0*h0), h0]])
        t = cyclic(g, n)
        d, eps = len(t), 5e-6
        wait = np.zeros_like(t)
        wait[2, 2] = 1.
        w = (1-eps)*t + eps*wait
        estimates = []
        for step in (t, w):
            returns(step, np.eye(d)[:, :1], n, estimates)
        need(len(estimates) == 2 and estimates[1][2] > 1.e-7, "short trace changes")
        err = abs(actual_heat(t)-actual_heat(w))
        chi = beta/22
        slope = 4*np.sqrt(c).sum()/(359*sqrt(2*np.e*beta))
        bound = sum(slope*b/d+6*np.exp(chi)*eta/359 for b, eta, _ in estimates)
        bound += 264*np.exp(chi)*chi**n/(359*beta*factorial(n))
        need(1.e-12 < err < bound, "heat estimate for a non-cyclic perturbation")

    # One fixed raw matrix with two different positive end normalizations.
    # The monitor acts on T itself. Do not balance or renormalize a loss.
    for cmplx in (False, True):
        for d in (4, 7, 11):
            u = frame(d, cmplx)
            e0 = d//2
            w = frame(d, cmplx)
            h, e = pro(w[:, :1]), pro(w[:, :e0])
            q = np.eye(d) - e

            def feedback(v):
                f = gram(mat(q, v, e))
                return -np.log1p(-z*np.linalg.eigvalsh(f)).sum()

            for strength in (1.e-4, .003):
                dep = np.diag(np.exp(-strength*rng.uniform(.05, 1., d)))
                t = mat(dep, u, dep)
                loss = tr(np.eye(d)-gram(t))
                sq = norm2(t-u)
                discrepancy = -loss-np.log(np.linalg.eigvalsh(gram(t))).sum()
                need(0 < sq <= discrepancy+1.e-12, "raw normalization midpoint")
                need(discrepancy <= loss**2/(2*(1-loss))+1.e-12, "log budget")
                x = h
                spent = visits = first = 0.
                for k in range(750):
                    visits += tr(mat(q, x))
                    y = mat(t, x, adj(t))
                    first += (k+1)*tr(mat(h, y))
                    spent += (k+1)*(tr(x)-tr(y))
                    x = mat(e-h, y, e-h)+mat(q, y, q)
                dn, an = d-first, d-e0-visits
                need(dn+1.e-10 >= spent >= loss-1.e-10, "monitored loss")
                need(-1.e-10 <= an <= dn+1.e-10, "no counts in a minimal cut")
                # Test the stronger true-loss version, as well as d_N when small.
                for v in [loss]+([dn] if dn < 1 else []):
                    dist = v/sqrt(2*(1-v))
                    thermal = slope/sqrt(d)*dist
                    archive = 2*z*sqrt(e0)/(1-z)*dist
                    need(abs(actual_heat(t)-actual_heat(u)) <= thermal+1.e-12,
                         "full heat with continuous end weights")
                    need(abs(feedback(t)-feedback(u)) <= archive+1.e-16,
                         "full feedback with continuous end weights")


def recorded_frame():
    # Intermediate readings are compulsory here. Even changing the partition
    # at each step does not evade the finite Hilbert-Schmidt contraction.
    for n in (2, 3, 5):
        m = 2*n
        b = sqrt(1-h0*h0)
        U = cyclic(np.array([[h0, -b], [b, h0]]), n)
        H = np.diag([1.] + [0.]*(m-1))
        gramian = np.zeros((m, m))
        v = np.eye(m)
        for _ in range(m):
            v = mat(U, v)
            gramian += mat(adj(v), H, v)
        close(np.linalg.eigvalsh(gramian), [1-h0]*n + [1+h0]*n, "return Gramian")
        close((1-h0)/(1+h0), p, "golden observability ratio")
        for varied in (False, True):
            op = np.eye(m*m)
            x = frame(m, True)
            original = norm2(x)
            dissipation = 0.
            for i in range(m):
                if i == 0 or varied:
                    w = np.eye(m)[:, 1:]
                    w = mat(w, frame(m-1, True))
                    projectors = [pro(g) for g in np.array_split(w, 2+(i % 2), axis=1)]
                    lost = [mat(g, U) for g in projectors]
                    sup = sum(np.kron(g, g.conj()) for g in lost)
                y = mat(U, x, adj(U))
                x = sum(mat(g, y, g) for g in projectors)
                close(mat(H, x), np.zeros_like(x), "root removed")
                dissipation += norm2(y-x)
                op = mat(sup, op)
            close(original, norm2(x)+dissipation, "measured and missing HS energy")
            need((1-h0)*original <= m*(1+h0)*dissipation + 1.e-12, "observability")
            need(np.linalg.svd(op, compute_uv=False)[0]**2 <= 1-p/m+1.e-12,
                 "uniform bound over all input matrices")


def secants():
    # A concrete physical coordinate of the 48 measured loop contrasts.
    from check_column_equations import distribute, fixture, data
    point, _ = fixture()
    _, raw = data(point)
    need(raw.size == 48, "affine comparison names")
    jump = -log1p(-z)
    prev = 0.
    for count in (1, 4, 16, 64):
        m = count*raw.size
        M = 2**((16*m-1).bit_length())
        lam = (z/M/(1-z/2))**2
        h = count**(-.25)
        gain = 64*4*lam/((3*m+1)**2*h*h)
        v = np.tile((1+raw).ravel()/sqrt(2), count)
        _, t = distribute(v, 1., 1., lam)
        def V(w):
            x = np.r_[t*w, (1-t.sum())/sqrt(m+1)]
            return -4*np.log1p(-lam*x*x).sum()
        tau = 2.**-10
        direction = np.zeros_like(v)
        direction[0] = 1.
        dv = V(v+tau*direction)-V(v-tau*direction)
        need(0 < abs(dv) < jump/4, "regular price window")
        smooth = abs(dv)/(2*tau*gain)
        changed = abs(jump+dv)/(2*tau*gain)
        need(2*abs(dv) < jump <= abs(jump+dv)+abs(dv), "strict count threshold")
        need(changed > max(prev, 1e12*smooth), "integer change cannot hide in the gain")
        prev = changed


def verify():
    for d in (6, 9, 14):
        for cmplx in (False, True):
            for _ in range(6):
                coverage(d, cmplx)
    hostile()
    return_tests()
    heat_test()
    recorded_frame()
    secants()
    print("Real and complex cuts: coverage, hidden trace and price bounds.")
    print("Root moment: nonscalar returns, loss, Gram and short thermal moments.")
    print("Averages falsely accept a lossy clock. Fourth-moment defect = 2*p^12.")
    print("Direct heat on K(9,11,13), n=1..4. Numerical controls only.")
    print("A wait away from the root changes short traces. One-column secants, m=48..3072.")
    print("Recorded histories: uniform HS contraction with fixed and changing projections.")
    print("Continuous changes of the raw end weights: heat and feedback from loss.")


if __name__ == "__main__":
    verify()
