"""Checks for D0_GR_FIRST_RECORD_RU.md, not a physical admission test."""
from itertools import product
import numpy as np
import sympy as sy

rng = np.random.default_rng(31217)
p = (np.sqrt(5)-1)/2
w = 2*p**3


def need(v, msg):
    if not v:
        raise ArithmeticError(msg)


def mm(*args):
    a = args[0]
    for b in args[1:]:
        a = np.einsum("ij,jk->ik", a, b)
    return a


def ortho(n, k):
    return np.linalg.qr(rng.standard_normal((n, k)))[0]


def close(a, b, tol=1.e-10):
    need(np.max(np.abs(a-b)) < tol, "identity failed")


def exact():
    q, z, t = sy.symbols("q z t", positive=True)
    s = sy.sqrt(q*(1-q))
    # One unknown hidden column with V overlap sqrt(t).
    for outside in (0, 1):
        F = sy.Matrix([[q, s*sy.sqrt(t)], [s*sy.sqrt(t), (1-q)*t+(1-t)*outside]])
        A = sy.eye(2)-z*F
        det = A.det()
        schur = (1-z*q)*(1-z*(t*(1-q)/(1-z*q)+(1-t)*outside))
        need(sy.cancel(det-schur) == 0, "determinant")
        derivative = -det.diff(q)/det
        trace = ((F-F*F)*z*A.inv())[0, 0]/(q*(1-q))
        need(sy.simplify(derivative-trace) == 0, "two forms of gain")
    for r in (q, 1-q):
        a = sy.sqrt(r)
        b = sy.sqrt(1-r)
        proj = sy.Matrix([a, b])*sy.Matrix([[a, b]])
        need((proj*proj-proj).applyfunc(sy.simplify).is_zero_matrix, "sharp twin")
    A = sy.diag(1, 1, 0, 0)
    B = sy.diag(q, 1-q, 1, 0)
    need(A.trace() == B.trace() and sy.simplify(
        (A**2-B**2).trace()-2*q*(1-q)) == 0, "equal trace, unequal second moment")
    da = (sy.eye(4)-z*A).det()
    db = (sy.eye(4)-z*B).det()
    need(sy.cancel(db/da-1-z**2*q*(1-q)/(1-z)) == 0, "different full prices")
    print("symbolic Schur, trace identity, same-rank stationary twins")


def hidden():
    n, m = 4, 17
    W = np.eye(m)[:, :n]
    V = np.eye(m)[:, n:2*n]
    Y = np.eye(m)[:, 2*n:2*n+3]
    for z, k, q in product((2.**-20, .45), (0, 1, 5, 10, m-n), (.04, .36, .77)):
        X = np.vstack([np.zeros((n, k)), ortho(m-n, k)])
        H = np.column_stack([W, X])
        P = mm(H, H.T)

        def evaluate(r):
            D = np.sqrt(r)*W+np.sqrt(1-r)*V
            L = np.sqrt(1-r)*W-np.sqrt(r)*V
            Q = np.eye(m)-mm(L, L.T)-mm(Y, Y.T)
            F = mm(H.T, Q, H)
            return F, D

        F, D = evaluate(q)
        A = np.eye(n+k)-z*F
        tr = np.trace(mm(F-mm(F, F), np.linalg.inv(A))[:n, :n])*z/(q*(1-q))
        a = 1-z*q
        B = np.eye(m)-z*((1-q)/a*mm(V, V.T)+np.eye(m)-mm(W, W.T)
                         -mm(V, V.T)-mm(Y, Y.T))
        det = np.linalg.det(A)
        close(a**n*np.linalg.det(mm(X.T, B, X)), det)
        b, R = np.linalg.eigh(B)
        T = mm((R*np.sqrt(b)), R.T, X)
        T = np.linalg.qr(T)[0]
        direct = z/a*(n-np.linalg.norm(mm(T.T, V))**2)
        close(tr/z, direct/z)
        h = 1.e-20
        complex_det = np.linalg.det(np.eye(n+k)-z*evaluate(q+1j*h)[0])
        close(-np.log(complex_det).imag/(h*z), tr/z)
        new = n-np.linalg.norm(mm(X.T, V))**2
        echo = mm(np.eye(m)-P, np.eye(m)-2*mm(D, D.T), W)
        close(np.linalg.norm(echo)**2, 4*q*(1-q)*new)
        need(new-1.e-10 <= tr/z <= new/(1-z)+1.e-10, "bounds")
    print("arbitrary hidden mixtures, both z scales, echo and full derivative")


def twin_cycle():
    # Coordinates are already transported by the actual prefixes. Spin scalar.
    m = 10
    I = np.eye(m)
    W, V, Y, Z = I[:, :2], I[:, 2:4], I[:, 4:5], I[:, 5:6]
    root = W @ np.array([.6, .8])
    P0 = np.outer(root, root)
    def proj(A):
        return mm(A, A.T)
    U = np.zeros((5*m, 5*m))
    U[m:, :-m] = np.eye(4*m)
    U[:m, -m:] = np.roll(I, 1, axis=0)
    # The chosen root has all eigenfrequencies of this ten-cycle.
    need(np.linalg.matrix_rank(np.column_stack([np.roll(root, i) for i in range(m)])) == m,
         "full cyclic access")
    close(mm(U.T, U), np.eye(5*m))

    def F(q, early, R, S):
        q = np.array([q, 1-q])
        L = W*np.sqrt(1-q)-V*np.sqrt(q)
        D = W*np.sqrt(q)+V*np.sqrt(1-q)
        X = V if early else np.column_stack((Y, Z))
        Ps = [P0, proj(W), proj(W)+proj(mm(R, X)), proj(L)+proj(mm(S, Y)), 0*I]
        P = np.zeros_like(U, dtype=np.result_type(U, R, S))
        for i, A in enumerate(Ps):
            P[m*i:m*(i+1), m*i:m*(i+1)] = A
        close(mm(P, P), P)
        close(mm(Ps[2], W), W)
        close(mm(Ps[3], L), L)
        close(mm(Ps[3], D), 0*D)
        M = mm(np.eye(len(P))-P, U, P)
        return mm(M.T, M), np.array([np.trace(A) for A in Ps])

    q, z = .17, .37
    def cost(A):
        return -np.log1p(-z*np.linalg.eigvalsh(A)).sum()
    A, u = F(q, True, I, I)
    B, v = F(q, False, I, I)
    close(u, v)
    close(A.diagonal().reshape(5, m).sum(axis=1), B.diagonal().reshape(5, m).sum(axis=1))
    close(cost(A)-cost(B), np.log1p(z*z*q*(1-q)/(1-z)))
    close(cost(F(.21, True, I, I)[0]), cost(A))
    need(abs(cost(F(.21, False, I, I)[0])-cost(B)) > 1.e-4, "price without new rank")
    # Independent generator variations at both unfixed cuts.
    for early in (False, True):
        for first in (False, True):
            for i, j in product(range(2 if first else 4, m), repeat=2):
                if i >= j:
                    continue
                K = np.outer(I[:, i], I[:, j])-np.outer(I[:, j], I[:, i])
                base = F(q, early, I, I)[0]
                # Compute the analytic trace derivative by complex step.
                r = I + 1.e-20j*K
                slope = F(q, early, r if first else I, I if first else r)[0].imag/1.e-20
                close(np.trace(mm(np.linalg.inv(np.eye(len(U))-z*base), slope)), 0.)
    print("full five-stage twins, equal local traces, stationary auxiliary rotations")


def copy_gate():
    # Real unitaries before a reversible copy. The clean output is zero.
    for n in (2, 6, 10):
        for _ in range(3):
            U = ortho(n, n)
            copy = np.eye(2*n)[:, [2*i+i%2 for i in range(n)]]
            release = np.diag(np.arange(2*n) % 2)
            X = mm(copy, U)
            F = mm(X.T, release, X)
            close(mm(F, F), F)
            close(np.trace(F), n/2)
            q = F[0, 0]
            need(0 < q < 1 and abs(q*q-q) > 1.e-8, "minimal input differs")
    print("full issued space gives projectors, one input has mixed loss")


def car():
    create = []
    for i in range(4):
        A = np.zeros((16, 16), dtype=int)
        for j in range(16):
            if not j & (1 << i):
                A[j+(1 << i), j] = (-1)**bin(j % (1 << i)).count("1")
        create.append(A)
    N = sum(mm(a, a.T) for a in create)
    T = [mm(a, b.T) for a in create for b in create if a is not b]
    close(sum(mm(t.T, t) for t in T), mm(N, 4*np.eye(16)-N))
    need(np.where(N.diagonal() == 0)[0].tolist() == [0] and
         np.where(N.diagonal() == 4)[0].tolist() == [15], "two singleton blocks")
    eta = np.diag([1, -1, -1, -1])
    gamma = np.array([a+eta[i, i]*a.T for i, a in enumerate(create)])
    e = 4*np.eye(4, dtype=int)+rng.integers(-2, 3, size=(4, 4))
    need(abs(np.linalg.det(e)) > 1, "independent tags")
    g = mm(e.T, eta, e)
    steps = np.vstack((np.eye(4, dtype=int), -np.eye(4, dtype=int)))
    addr = set()
    for i, j, k in product(range(8), repeat=3):
        v = steps[i]+steps[j]+steps[k]
        addr.add(tuple(v % 7))
        B = np.einsum("ij,j,ikl->kl", e, v, gamma)
        q = np.einsum("i,ij,j->", v, g, v)
        need(np.array_equal(mm(B, B), q*np.eye(16, dtype=int)), "signed square")
    need(len(addr) == 96, "no address collision")
    print("CAR endpoint classes, 512 signed words, 96 addresses")


def lift():
    # Generic real entangled preparation; a separate component for each witness.
    d, k, sites = 96, 32, 7
    psi = rng.normal(size=(d, sites, 3, 5))
    psi /= np.linalg.norm(psi)
    a = psi[0]
    norm2 = lambda x: (x*x).sum(axis=(0, 3))
    def bank(x):
        return np.einsum("ijst,jst->i", x[1:1+k], x[0])
    shift = rng.normal(size=k)*1.e-3/d
    y = psi.copy()
    y[1:1+k] += shift[:, None, None, None]*a/(a*a).sum()
    m = norm2(psi)
    mu = m.sum(axis=1, keepdims=True)
    phi = np.log(m[:, :2]/m[:, 2:])+rng.normal(size=(sites, 2))*.005
    newp = np.exp(np.column_stack((phi, np.zeros(sites))))
    newp /= newp.sum(axis=1, keepdims=True)
    y[k+1:] *= np.sqrt(1+(mu*newp-norm2(y))/norm2(y[k+1:]))[None, :, :, None]
    close(np.linalg.norm(y), 1)
    close(bank(y)-bank(psi), shift)
    close(norm2(y), mu*newp)
    print("entangled preparation, exact simultaneous lift")


def previous_fact():
    # Build actual input columns; unlabelled tree includes coherent edge inputs.
    v, j = np.array([np.sqrt(p), p]), np.array([-p, np.sqrt(p)])
    pair = [np.kron(v, v), np.kron(j, j)]
    mu = np.array([.23, .36, .41])
    y = np.array([.07, -.12, .17])
    d = np.eye(len(y))
    def Q(x):
        return .25+.2*np.sin(x[0]-x[1])+.1*x[2]**2+.03*x[0]*x[1]*x[2]

    def word(i):
        z = np.array([1.])
        for a in range(3):
            z = np.kron(z, pair[int(a == i)])
        return z
    words = [word(i) for i in [-1, 0, 1, 2]]
    raw = [np.kron(x, v) for x in words]
    for i, k in ((1, 2), (2, 3)):
        raw.append(np.kron(words[i], [np.sqrt(p), 0])+np.kron(words[k], [0, p]))
    signs = np.array([[a in (1, 2) for a in u] for u in product(range(4), repeat=3)])
    inputs = np.array([np.kron(np.sqrt(mu), r) for r in raw])
    grad = np.array([Q(y+1j*1.e-20*r).imag/1.e-20 for r in d])
    err = []
    for t in (1/8, 1/32, 1/128, 1/512):
        plus = np.array([Q(y+w*t*r) for r in d])
        minus = np.array([Q(y-(1-w)*t*r) for r in d])
        weights = np.where(signs.T, minus[:, None], plus[:, None])
        b = inputs*np.sqrt(1-np.repeat(weights.flatten(), 2))
        G = mm(b, b.T)
        q = (mu*((1-w)*plus+w*minus)).sum()
        close(G.diagonal(), np.full(len(raw), 1-q))
        close(G[0, 1:4], -mu*w*(plus-minus))
        close(G[0, 4], p*G[0, 1]+p*p*G[0, 2])
        close(G[0, 5], p*G[0, 2]+p*p*G[0, 3])
        close(G[1, 4], p*(1-q))
        close(G[2, 4], p*p*(1-q))
        close(G[2, 5], p*(1-q))
        close(G[3, 5], p*p*(1-q))
        diff = (plus-minus)/t
        err.append(np.max(abs(diff-grad)))
    need(err[-1] < .05*err[0], "nonlinear directional limit")
    print("nonlinear history, all labelled and edge columns, derivative errors",
          *[f"{a:.5g}" for a in err])


if __name__ == "__main__":
    exact()
    hidden()
    twin_cycle()
    copy_gate()
    car()
    lift()
    previous_fact()
    print("declared histories, GR_closed=false")
