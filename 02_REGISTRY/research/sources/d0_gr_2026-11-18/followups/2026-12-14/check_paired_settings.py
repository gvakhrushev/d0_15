"""IX1–24. Finite checks of two registered settings and one controlled order.

Small NPS2 banks with a real tail. The input field map, its variation and
acceptance of a physical price are not assumptions of the numerical tests.
"""
from itertools import product
from math import atan2, comb, cos, log, sin
from pathlib import Path

import numpy as np

from check_retained_input import CX, G, Z, close, k, need, nps, p, prior, v

need(prior.blob(Path(__file__).with_name("check_retained_input.py")) ==
     "ec32d051bd7cf899f75444605138d69e709d7935", "IW input")
ell, pi = -log(p), v**2
s = np.array([[1., -1.], [-1., 1.]])
arms = tuple(product(range(2), repeat=2))


def H(q):
    q = np.asarray(q)
    need(q.min() >= 0, "negative mass")
    close(q.sum(), 1., "normalization")
    u = q[q > 0]
    return -np.sum(u*np.log(u))/ell


def mix(x):
    return -np.sum(s*x)/2


def joint(maps):
    # Form the unnormalized projected work vectors, keeping both controls.
    pair = CX@np.kron(v, G.T@v)
    close(pair, [v[0], 0, 0, v[1]], "IX1")
    x = np.kron(pair, pair).reshape((2,)*4)
    # rows = i, columns = report w, last index = all unmeasured work
    probs = np.sum(maps**2, axis=-1)
    P = pi@probs
    I = H(P)-pi@np.array([H(t) for t in probs])
    L = np.zeros((2, 2, 2, len(P)))
    for a, b in arms:
        for z in product(range(2), repeat=4):
            i = z[2*b+1]
            y = x[z]*maps[i]
            L[a, b, z[2*a]] += np.sum(y*y, axis=-1)
        close(L[a, b], pi[:, None]*(probs if a == b else P), "IX3")
        close(L[a, b].sum(axis=0), P, "isolated output")
        close(H(L[a, b]), H(pi)+H(P)-(a == b)*I, "IX4")
    close(mix(np.array([H(L[t]) for t in arms]).reshape(2, 2)), I, "IX18")
    return L, I, probs


def ordered(i, j):
    def columns(bank):
        mass, col = nps(bank)
        return np.sqrt(mass[:, None])*col
    a, b = columns(i), columns(j)
    return np.stack([np.kron(a, b), np.kron(b, a)])


def setting(m, l):
    # IU20 in the addressed frame. Both repeated G legs have total length 2m.
    power = lambda n: np.linalg.matrix_power(G, n)
    rot = power(m+l)@Z@power(m-l)@Z
    close(rot, power(2*l), "IU20")
    u = atan2(rot[1, 0], rot[0, 0])
    y = np.kron(G, G)@CX@np.kron(rot, np.eye(2))@np.kron(G.T@v, G.T@v)
    close(y, cos(u)*np.kron(v, v)+sin(u)*np.kron(G[:, 1], G[:, 1]), "IX5 state")
    omega = y.reshape(2, 2)**2
    close(omega, cos(u)**2*np.outer(pi, pi)+sin(u)**2*np.outer(pi[::-1], pi[::-1])
          +k*sin(2*u)*s, "IX5 masses")
    return u, omega, y


def old_block(L, x):
    # Mixed old input, protected, plus a noncommuting test of reached images.
    rho = np.array([[.61, .15j], [-.15j, .39]])
    vals = np.linalg.eigvalsh(rho)
    masses = (x.reshape(2, 2, 1, 1)**2*L).ravel()
    close(H(np.outer(masses, vals))-H(vals), H(masses), "IX10 mixed input")
    rng = np.random.default_rng(734)
    d = rng.normal(size=(16, 5, 2))+1j*rng.normal(size=(16, 5, 2))
    d = np.linalg.qr(d.reshape(-1, 2))[0].reshape(16, 5, 2)
    # Random conditional isometry followed by four fine projections per arm.
    D = d.reshape(4, 20, 2)
    D = np.linalg.qr(D)[0].reshape(4, 4, 5, 2)
    B = np.linalg.qr(rng.normal(size=(80, 2)))[0].reshape(4, 4, 5, 2)
    A = D*x[:, None, None, None]
    adj = lambda y: y.conj().swapaxes(-1, -2)
    close(np.sum(adj(A)@A, axis=(0, 1)), np.eye(2), "IX7 completeness")
    Q = A@np.linalg.pinv(A)
    h = np.sum(adj(B)@Q@B, axis=(0, 1))
    need(np.linalg.norm(h.imag) > 1.e-5, "nonscalar h")
    z = 2.**-20
    rank = np.linalg.matrix_rank(A).sum()
    J = -rank*np.log1p(-z)-np.linalg.slogdet(np.eye(2)+z*h/(1-z))[1]
    return rank, h, J


def comparator(L, I):
    # Two independent blocks, one setting pair. Evaluate entropy on all leaves.
    n = 2
    full = np.array([np.kron(L[t].ravel(), L[t].ravel()) for t in arms])
    O = np.array([H(f) for f in full]).reshape(2, 2)
    close(mix(O), n*I, "IX4 n blocks")
    A = np.array([[15.], [8.]])+np.array([[11., 3.]])
    c = np.array([[.3, 4.], [1., .7]])
    close(mix(A), 0., "IX11")
    for l in (1, 5, 9, 33):
        u, W, x = setting(38, l)
        um, V, y = setting(38, -l)
        close(u, -um, "opposite angles")
        close(W.sum(0), V.sum(0), "equal b marginal")
        close(W.sum(1), V.sum(1), "equal a marginal")
        for a, b in zip(old_block(L, x), old_block(L, y)):
            close(a, b, "IX8")
        for t in (A, A+c, A+n*I*(1-s)/2):
            def value(w):
                masses = w.reshape(4, 1)*full
                close(H(masses), H(w)+np.sum(w*O), "registered settings")
                return np.sum(w*t)-H(masses)
            calc = (value(W)-value(V))/(2*u*n)
            close(calc, 2*k*sin(2*u)/u*(I-mix(t)/n)-(H(W)-H(V))/(2*u*n), "IX13", 1.e-9)
    w = np.outer(pi, pi)+.04*s
    h = 1.e-5
    def price(w):
        return (np.sum(w*(A+c))-H(w.reshape(4, 1)*full))/n
    close((price(w+h*s)-price(w-h*s))/(2*h),
          2*(I-mix(c)/n)+np.sum(s*np.log(w))/(n*ell), "IX14", 2.e-8)
    t = 1.e-5
    def direct(t):
        om = np.outer(pi, pi)*cos(t)**2+np.outer(pi[::-1], pi[::-1])*sin(t)**2+k*sin(2*t)*s
        return -H(om.reshape(4, 1)*full)/n
    close((direct(t)-direct(-t))/(2*t), 4*k*I, "IX6", 1.e-8)


def tree(L, I):
    # One complete tree A, r, B, w. The gain at B depends on A, r AND b.
    prob = pi[:, None, None, None]*pi[None, :, None, None]*L
    close(prob.sum(), 1., "one tree")
    positive = prob > 0
    surprise = lambda q: -np.log(np.where(q > 0, q, 1.))/ell
    cond = L/pi[None, None, :, None]
    after = surprise(cond)
    prefix = surprise(pi)[:, None, None, None]+surprise(pi)[None, None, :, None]
    IB = np.zeros((2, 2, 2, 1))
    for a, r in arms:
        b = (a+r) % 2
        IB[a, b, r, 0] = H(pi)/pi[b]
        close(pi@IB[a, :, r, 0], H(pi), "GAIN at b")
    mean = lambda q: (L*q).sum(axis=(2, 3))
    need(abs(mix(mean(IB))) > .01, "branch credit cannot be replaced by its mean")
    need(abs(mix(mean(IB))) <= H(pi)*np.sum(1/pi)/2, "IX17")
    for amp in (1., .5):
        e = np.where(positive, np.arange(prob.size).reshape(prob.shape)/20, 0.)
        e[0, 0] += .9
        g = np.array([[.3, .1], [.1, .8]])
        credit = prefix+IB+after+g[:, :, None, None]
        C = 17.+amp*surprise(prob)+credit+e
        close(mix(mean(C-prefix-IB-e)-g), (1+amp)*I, "IX16")
    close(mix(mean(2*surprise(prob))), 2*I, "sharp contextual cost")
    close(mix(mean(after)), I, "IX18")


def schedule():
    # One joint measurement contains positive, zero and sign-reversed probes.
    examples = [joint(ordered(*t))[:2] for t in ((1, 4), (1, 1), (4, 1))]
    for d in range(10):
        n = 2**d
        idx = [((j & -j).bit_length()-1) for j in range(1, n+1)]
        weights = np.bincount(idx)/n
        close(weights, [2.**(-i-1) for i in range(d)]+[1./n], "IX25")
        for i in range(d+1):
            need(weights[i+1:].sum() <= 2.**(-i-1), "IX25 tail")
        info = np.array([examples[i % 3][1] for i in range(d+1)])
        Q = np.sum(weights*info)
        close(Q, sum(info[i] for i in idx)/n, "IX26", 1.e-11)
        need(Q >= info[0]/2, "IX27 no sign cancellation")

    # Compute the signed Bellman payment from the entire tree at the B cut.
    for n in (1, 4, 64):
        L, I = examples[0]
        # All r words with the same number of ones have the same future entropy.
        neg, mean = 0., np.zeros((2, 2))
        for a in range(2):
            for t in range(n+1):
                mass = comb(n, t)*pi[0]**(n-t)*pi[1]**t
                child = np.array([(n-t)*H(L[a, b, 0]/pi[0])+t*H(L[a, b, 1]/pi[1])
                                  for b in range(2)])
                # Fixed local work drops out. f_b = 2 H(future | prefix, b).
                gain = -np.log(pi)/ell+2*(pi@child-child)
                close(pi@gain, H(pi), "B Bellman conditional gain", 1.e-11)
                mean[a] += mass*gain
                neg += pi[a]*mass*(pi@np.maximum(-gain, 0))
        close(-mix(mean), 2*n*I, "IX28/31", 1.e-10)
        need(neg >= 2*pi.min()**2*n*I-H(pi)/2, "IX32")
        if n == 64:
            need(neg > 0., "negative gain necessary on long tree")
    print("IX25–28, IX31–32: combined schedule and signed Bellman payment OK")


def local_work():
    rho = CX@np.kron(v, G.T@v)
    cost = np.zeros((2, 2))
    for a, b in arms:
        left, right = (np.eye(2), G)[a], (G.T, Z)[b]
        y = np.kron(left, right)@rho
        F, B = np.array([17., 1.+a]), np.array([13.+b, 24.])
        cost[a, b] = np.sum(y.reshape(2, 2)**2*(F[:, None]+B))
        t = np.kron(left.T@np.diag(F)@left, np.eye(2))
        t += np.kron(np.eye(2), right.T@np.diag(B)@right)
        close(cost[a, b], rho@t@rho, "IX29")
    close(mix(cost), 0., "IX29 entangled work cancellation")
    joint_charge = np.array([[.4, -.6], [.1, .7]])
    need(abs(mix(cost+joint_charge)) <= 2*abs(joint_charge).max(), "IX30")


def tests():
    schedule()
    local_work()
    for i, j in ((1, 4), (4, 1), (1, 1)):
        L, I, probs = joint(ordered(i, j))
        comparator(L, I)
        tree(L, I)
        d = abs(nps(i)[0][1]-nps(j)[0][1])
        if i == j:
            close(I, 0., "zero response")
        else:
            need(I > .01, "strict response")
        P = np.ones((2, 1))
        for m in range(1, 7):
            P = np.array([np.kron(row, q) for row, q in zip(P, probs)])
            tv = np.sum(abs(P[0]-P[1]))/2
            info = H((pi[:, None]*P).sum(0))-pi@np.array([H(r) for r in P])
            need(2*k*tv**2/ell-1.e-11 <= info <= H(pi)*tv+1.e-11, "IX20")
            need(9*k*min(m*d*d, p*p)/(512*ell)-1.e-11 <= info <= 2*m*d*d/ell+1.e-11, "IX21–22")
        print(f"NPS2 powers {i}, {j}: I={I:.9g}, normalized entropy derivative={4*k*I:.9g}")
    L, I, _ = joint(np.eye(2)[:, :, None])
    close(I, H(pi), "known bit")
    tree(L, I)
    # A shared noise bit correlates two outputs. Duplicate the reading in
    # both off-diagonal arms to test the leakage correction.
    common = np.zeros((2, 2, 2, 2))
    for r, t in arms:
        for b in range(2):
            common[r, t, r ^ b, t ^ b] = pi[r]*pi[t]*pi[b]
    mutual = H(common.sum((0, 1)))+2*H(pi)-H(common)
    marginal = common.sum((1, 3))
    small = H(marginal.sum(0))+H(pi)-H(marginal)
    need(mutual > 2*small > 0, "IX19 strictly correlated blocks")
    close(mix(np.full((2, 2), mutual)), 0., "leaking both partners erases the contrast")
    print("IX1–8, IX10–22: paired tree, work, selector leakage and known bit OK")


if __name__ == "__main__":
    tests()
