"""C8. A common axial frequency on both transverse links and on link 3."""
from itertools import combinations, product

import numpy as np
import sympy as sp

from check import EYE, PAIRS, symbol, wedge
from curved_sign import Data, I, R, ETA, rough, z, d, b, c
from null_row import primitive, rows


# In these coordinates the normal and the tangent frame are orthonormal.
P = np.stack([d, b, c], axis=1)
eta3 = P.T@ETA@P
B0 = R[1:, 1:]
shift = np.linalg.solve(B0, R[1:, 0])
K0 = np.linalg.solve(B0, np.diag([1., -1., 0.])@B0)
eps = np.zeros((3, 3, 3))
for j in range(3):
    eps[j, (j+1) % 3, (j+2) % 3] = 1.
    eps[(j+2) % 3, (j+1) % 3, j] = -1.


def tr(M):
    return np.trace(M, axis1=-2, axis2=-1)


def T(M):
    return M.swapaxes(-2, -1)


def coeff(B, K):
    A = T(B)@eta3@B
    l = A[..., 2, 2]
    w = A@shift
    p = w/w[..., 2, None]
    L = p[..., :, None]*A[..., 2:3, :]
    U = (A-L-T(L))/l[..., None, None]
    J = np.linalg.inv(U)*np.linalg.det(U)[..., None, None]
    q = (tr(K@K)-tr(K)**2)/(2*tr(A@J))
    assert np.all(q > 0) and np.all(l > 0)
    return A, U, J, q


def step(Y):
    B, K = Y
    A, _, J, q = coeff(B, K)
    return np.array([B@K, -tr(K)[..., None, None]*K-2*q[..., None, None]*(J@A)])


def background(i, n0):
    # Values on dyadic vertices. Integrate the regular ODE in X.
    x = n0*2.**(-i)
    X = primitive(x, i)
    h = X[:, None, None]/16
    Y = np.repeat(np.array([B0, K0])[:, None], len(x), axis=1)
    for _ in range(16):
        m1 = step(Y)
        m2 = step(Y+h*m1/2)
        m3 = step(Y+h*m2/2)
        m4 = step(Y+h*m3)
        Y += h*(m1+2*m2+2*m3+m4)/6
    B, K = Y
    A, U, J, q = coeff(B, K)
    assert abs(A@K-T(A@K)).max() < 1.e-10
    assert abs(tr(A@J)-A[:, 2, 2]*np.linalg.det(U)).max() < 1.e-10
    F = P@B
    dy = np.hstack((shift[:, None], np.eye(3)))
    E = F@dy+rough(x, i)[:, None, None]*np.outer(z, I[0])
    v = T(F@K@dy)
    Omega = (z[:, None]*v[..., None, :]-v[..., :, None]*z)@ETA
    W = np.einsum("abc,nct->ntab", eps, U)
    W = np.concatenate([np.zeros_like(W[:, :1]), W], axis=1)
    pulse = np.sqrt(q)[:, None, None, None]*(F[:, None]@W@T(F)[:, None]@ETA)
    S = -q[:, None, None]*(2*ETA@F@J@T(F)-tr(A@J)[:, None, None]*I)
    D = np.sqrt(q)*np.linalg.det(A)/A[:, 2, 2]**2
    assert np.max(abs(tr(S)-2*q*tr(A@J))) < 1.e-11
    return E, Omega, pulse, S, D


def wave(x, i):
    n = abs(np.rint(x[..., 0]*(1 << i)).astype(np.int64))
    k = np.rint(np.log2(np.maximum(1, n & -n))).astype(np.int64)
    birth = np.where(n == 0, 0, np.maximum(0, i-k))
    N = np.ceil(np.exp2((2*birth)//3)*np.exp2((2*birth % 3)/3))
    return np.sqrt(2)*np.cos(2*np.pi*N*(x[..., 1]+x[..., 2]))


class Dual(Data):
    def __init__(self, i):
        super().__init__(i)
        self.ids = np.arange(-9, 10)
        self.frames, self.base, self.pulse, self.source, self.D = background(i, self.ids)
        self.amp = None

    def at(self, x):
        index = np.rint(x[..., 0]/self.h).astype(np.int64)-self.ids[0]
        assert np.all((0 <= index) & (index < len(self.ids)))
        return index

    def e(self, x):
        return self.frames[self.at(x)]

    def K(self, x, r, sector):
        p = x-self.h*I[r]/2
        t = self.at(p)
        u = wave(p, self.i)[..., None, None] if self.amp is None else self.amp
        return self.h*(self.base[t, r]+u*self.pulse[t, r])


def observed(E, ang):
    g = T(E)@ETA@E
    tau = g[:, :, 3]/g[:, 3:4, 3]
    Z = E[:, :, 1:3]-E[:, :, 3:4]*tau[:, None, 1:3]
    D = Z[:, :, :1]@T(Z[:, :, 1:2])
    return np.einsum('nt,ntij,nij->n', tau, ang[0], ETA@(D-T(D))@ETA)/(2*np.linalg.det(E))


def trial():
    print(" i    storage    h_frame      y        projected   backgr.   C6-even   trace    odd-error")
    for i in [8, 11, 14]:
        M, N = Dual(i), Dual(i+1)
        h = M.h
        x = np.zeros((25, 4))
        x[:, 0] = h*np.tile(np.arange(-2, 3), 5)
        x[:, 1] = h*np.repeat(np.arange(-2, 3), 5)
        x[:, 2] = h*(np.arange(25) % 7)
        E = M.e(x)
        assert abs(E-N.e(x)).max() < 1.e-11
        assert np.array_equal(wave(x, i), wave(x, i+1))
        err = 0.
        for r in range(4):
            def turn(A, p):
                G = A.K(p+A.h*I[r]/2, r, 0)
                return np.linalg.solve(I-G/2, I+G/2)
            diff = turn(M, x)-turn(N, x)@turn(N, x+I[r]*N.h)
            err = max(err, abs(diff).max()/h**(4/3))
        out = rows(M, x)
        ids = M.at(x)
        y = np.max(abs(out[6]))
        proj = abs(observed(E, out[4])+M.D[ids]*wave(x, i)).max()
        C, observations = [], []
        for M.amp in [0., 1., -1.]:
            test = rows(M, x)
            C.append(test[3])
            observations.append(observed(E, test[4]))
        odd = (observations[1]-observations[2])/2
        linear = abs(odd+M.D[ids]).max()
        lam = (T(E)@ETA@E)[:, 3, 3]
        # Dropping one power of g33 would not be detected by a loose bound on the wave.
        wrong = abs(odd+M.D[ids]*lam).max()
        assert linear < h*h and wrong > .001
        quad = (C[1]+C[2])/2-C[0]
        bg = abs(C[0]+M.source[ids]).max()
        balance = abs(quad-M.source[ids]).max()
        frame = h*abs(out[0]).max()
        print(f"{i:2} {err:10.6f} {frame:10.6f} {y:9.6f} {proj:11.6f} "
              f"{bg:9.6f} {balance:9.6f} {tr(M.source)[9]:8.4f}   {linear:10.3e}")
        assert np.isfinite(proj+frame+bg+y+balance+err)

        assert err < 3 and max(frame, y, bg, proj) < 9*h**(1/3)
        assert balance < h and np.max(abs(out[5])) < 1.e-11
        assert np.max(abs(observed(E, out[4]))) > .1


def zero(expr):
    assert not any(sp.Matrix(expr).applyfunc(sp.cancel)), expr


def symbols():
    e = EYE
    g = sp.Matrix(4, 4, lambda i, j: sp.Symbol("g%d%d" % tuple(sorted([i, j]))))
    u, v, w, l = g[:, 3]
    A = g[1:, 1:]
    X = sp.Symbol("x")
    t = sp.Symbol("t", nonzero=True)
    trig = {X: (1-t*t)/(1+t*t)}
    h0, h1, h2 = sp.symbols("H0 H1 H2")
    H = sp.Matrix([h0, h1, h2])
    a0, b0, c0, p, q, k, d0, o, f = sp.symbols("a b c p q k d o f")
    Z = [e[:, j]-g[j, 3]*e[:, 3]/l for j in range(3)]
    basis = [wedge(e[:, j], e[:, r]) for j, r in [(2, 1), (2, 3), (1, 3)]]
    W = [sp.zeros(4)]+[sum((x*M for x, M in zip(coeff, basis)), sp.zeros(4))
                        for coeff in [(a0, b0, c0), (p, q, k), (d0, o, f)]]
    m = sum((W[j][:, j] for j in range(4)), sp.zeros(4, 1))
    vec = [0]+[M[j, r] for M in W for j, r in PAIRS]
    z0 = sp.Matrix(vec).col_join(-2*m)
    rows0 = symbol(g, [t, 0, 0, 0])*z0
    zero(rows0[:17, :])
    angular = rows0[17:41, :].reshape(4, 6)/2
    samples = [PAIRS.index((j, 3)) for j in range(3)]
    active = -angular[:3, samples]+h0*sp.eye(3)-H*e[:3, 0].T
    y3 = rows0[-1]+h0
    zero([active[1, 1]+active[2, 2]+y3-3*h0])
    m1, m2 = m[1:3, 0]
    sol = {h0: 0, b0: (d0*g[1, 1]+v*(o-a0))/l, c0: (w*a0-d0*g[1, 2]+v*f)/l,
           k: (-g[2, 2]*d0+w*(f+p))/l, q: (d0*g[1, 2]+o*w-p*v)/l,
           h1: u*(1-X)*m1+u*f-d0*g[0, 2], h2: u*(1-X)*m2+u*o+d0*g[0, 1]}
    zero([j.subs(sol).subs(trig) for j in list(active)+[y3]])
    zero([(g*m)[3].subs(sol)])
    pivots = sp.Matrix([active[j, r] for j, r in product([1, 2], range(3))]+[y3])
    det = pivots.jacobian([h0, h1, h2, b0, c0, k, q]).det().factor()
    assert sp.cancel(det**2-9*l**8) == 0
    S = g[:3, :3]-g[:3, 3]*g[3, :3]/l
    def obs(j, r):
        D = wedge(Z[j], Z[r])
        return (g[3, :]*angular*sp.Matrix([D[i, s] for i, s in PAIRS]))[0]
    zero([obs(1, 2).subs(sol).subs(trig)+2*d0*A.det()/l])
    for j in (1, 2):
        rhs = u*(S[j, 1]*f+S[j, 2]*o)
        zero([(obs(0, j)-rhs).subs(sol).subs(trig).subs(d0, 0)])
    gam = sp.Matrix(3, 3, lambda j, r: (W[r]*g)[j, 3]-(W[3]*g)[j, r])
    n = sp.Matrix([0, u*f-d0*g[0, 2], u*o+d0*g[0, 1]])
    zero(gam.subs(sol)+n*e[:3, 0].T)
    print("C2. Free variables a, p, d, o, f. Minor:", det,
          "Projected 12 component: -2*d*det(A)/g33.")

    hidden = {a0: g[0, 1]/u, p: g[0, 2]/u, d0: 1, o: -g[0, 1]/u, f: g[0, 2]/u}
    def fixed(M):
        return M.subs(sol).subs(hidden)
    zero(fixed(m))
    zero(fixed(rows0[41:, :]))
    zero(fixed(active))
    zero(fixed(H))
    zero(fixed(gam))
    zero([(obs(1, 2)/(2*l)).subs(sol).subs(hidden).subs(trig)+A.det()/l**2])
    U = sp.Matrix([[fixed(W[t1])[i, j] for t1 in (1, 2, 3)]
                   for i, j in [(2, 3), (3, 1), (1, 2)]])
    p0 = g[1:, 0]/u
    zero(l*U-A+p0*A[2, :]+A[:, 2]*p0.T)
    zero([(A*U.adjugate()).trace()-l*U.det()])
    # The complete quadratic term on the transverse triple, general test.
    def sym(letter):
        return sp.Matrix(3, 3, lambda i, j: sp.Symbol(letter+"%d%d" % tuple(sorted([i, j]))))
    F, D = sym("f"), sym("d")
    B = [sp.Matrix(3, 3, lambda i, j:
                   sum(sp.LeviCivita(i, j, j1)*F[j1, n] for j1 in range(3)))
         for n in range(3)]
    Q = sum((B[r]*D*B[t1]-B[t1]*D*B[r])[r, t1] for r, t1 in combinations(range(3), 2))
    zero([Q+(D*F.adjugate()).trace()])
    R0 = sp.Matrix(R).applyfunc(sp.Rational)
    G = R0.T*sp.diag(-1, -1, -1, 1)*R0
    val = dict(zip(g, G))
    assert A.det().subs(val) == sp.Rational(60025, 65536)
    assert (l*U.det()).subs(val) == sp.Rational(8575, 144)
    print("Common wave. m, Gamma, all 4 readings zero. Quadratic = -tr(D adj(U)).")
    print("Before perturbation: det(A)=60025/65536, g33*det(U)=8575/144.")
    r = sp.symbols("r", positive=True)
    plus, minus = (1+1/r)/2, (1-1/r)/2
    zero([plus+minus-1, r*(plus-minus)-1])
    print("Two children for each surviving component at r=1/2:",
          tuple(a.subs(r, sp.Rational(1, 2)) for a in [plus, minus]))


if __name__ == "__main__":
    symbols()
    trial()
