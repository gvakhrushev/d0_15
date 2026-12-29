"""C8. Loss of rank for a free passive length, and recovery from child amplitudes."""

from itertools import product

import numpy as np
import sympy as sp

from check import ETA, EYE, PAIRS, SKEW, site_rows, symbol, wedge
from oblique import EPS, MU, NU, OFFSET, U, central, trig

H2 = sp.Matrix([[13, -1, 7], [-1, 5, -3], [7, -3, 13]])/4
H3 = sp.Matrix([[3, -1, -1], [-1, 1, 0], [-1, 0, 1]])
KEEP = [*range(35), 41, 42, 43, 44]


def metric(H, m, G=1):
    a = sp.Matrix([*m, 1])
    return sp.diag(-H.inv(), 0)+G*a*a.T


def block(g, angles):
    t = sp.Matrix([*angles, 0])
    s = sp.Matrix([2*x/(1+x*x) for x in t])
    length = sp.Matrix([0]*17 + [
        -2*wedge(s, EYE[:, i])[j, k] if i < 3 else 0
        for i in range(4) for j, k in PAIRS
    ] + list(-s))
    return symbol(g, t).row_join(length)


def pi2(g, a, b):
    """Retain the original midpoint letter at the third angle pi."""
    q = sp.Symbol("q", positive=True)
    H = block(g, [a, b, 1/q])[KEEP, :]
    col, row = sp.eye(30), sp.eye(39)
    for i in range(6):
        # cos(k2/2)/q tends to 1 on this branch.
        col[13+i, 13+i] = row[29+i, 29+i] = q
    H = (row*H*col).applyfunc(lambda v: sp.cancel(v).subs(q, 0))
    assert not H.has(sp.zoo, sp.nan)
    return H


def one_level(H, count):
    t = sp.Symbol("t", positive=True)
    g = metric(H, [0, 0, 0])
    k = [t]*count+[0]*(3-count)
    M = block(g, k)[KEEP, :].applyfunc(sp.cancel)
    ker = M.to_DM().to_field().nullspace().to_Matrix()
    assert ker.shape == (2, 30)
    y = next(row for row in ker.tolist() if row[-1] != 0)
    v = sp.Matrix([sp.factor(x/y[-1]) for x in y])
    assert (M*v).applyfunc(sp.cancel).is_zero_matrix
    Z = (v[25:28, :]*t).applyfunc(sp.cancel)
    assert Z == sp.Matrix([8, -8, 24] if count == 2 else [8, -4, -4])
    if count == 2:
        assert sp.cancel(v[14]+v[21]+v[25]/(2*(1+t*t))) == 0
    else:
        X = sum((v[19+i]*B for i, B in enumerate(SKEW)), sp.zeros(4))
        assert (X[:3, 3]+(1-t*t)/(1+t*t)*v[25:28, :]).applyfunc(sp.cancel).is_zero_matrix
    # Denominators of the constructed solution have no positive zero.
    for b in {sp.denom(x) for x in v}:
        assert sp.Poly(b, t).count_roots(0, sp.oo) == int(b.subs(t, 0) == 0)
    print("line", count, "39 rows, ell=1, every t>0, t*z =", list(Z))


def all_children(H, count, m, G=1):
    g = metric(H, m, G)
    t = sp.Rational(1, 2)
    c = (1-t*t)/(1+t*t)
    p = [2*t/(1-t*t)]*count+[0]*(3-count)
    parent = sp.Matrix.hstack(*block(g, p)[KEEP, :].nullspace())
    assert parent[-1, :].rank() == 1
    columns = []
    for eps in product((-1, 1), repeat=3):
        q = [t if a == 1 else -1/t for a in eps]
        if count == 2:
            q[2] = 0
        last_pi = count == 2 and eps[2] == -1
        A = pi2(g, *q[:2]) if last_pi else block(g, q)[KEEP, :]
        factors = [2*a*c for a in eps]
        if count == 2:
            factors[2] = 0 if last_pi else 2
        R = sp.diag(*([1]+[x for x in factors for _ in range(6)]+[2]*10+[1]))
        columns.extend([R*v for v in A.nullspace()])
    children = sp.Matrix.hstack(*columns)
    P = parent.row_join(-children)
    probe = parent[-1, :].row_join(sp.zeros(1, children.cols))
    assert P.rank() == P.col_join(probe).rank()
    if count == 2:
        # Even if all other letters are allowed to reset.
        small = P[[29, 25, 21, 14], :]
        assert small.rank() == small.col_join(probe).rank()
    print("line", count, "shift", list(m), "G", G, "parent rank", parent.cols,
          "child image rank", children.rank(), "old ell forced to zero")


def cyclic():
    a, b, c = sp.symbols("a b c")
    d = [a, b, c]
    M = sp.Matrix([[1, 2*x, 4*x*(2*x*x-1)] for x in d])
    assert sp.factor(M.det()-16*(b-a)*(c-a)*(c-b)*(a+b+c)) == 0
    # Compare the second equation in (884) at a child and at its double.
    u, v = 1-a, 1-b
    diff = a*((1+b)*v-2*(1+a)*u)-b*(1+a)*(v-2*u)
    assert sp.expand(diff-(a-b)*(v-2*(1+a)*u)) == 0
    assert sp.expand((1+a+b).subs(b, 2*a*a-1)-a*(1+2*a)) == 0
    lplus, lminus = (2-c)/4, (2+c)/4
    assert sp.expand(2*((1+c)*lplus-(1-c)*lminus)-c) == 0
    assert sp.expand(c-2*c*((1+c)*lplus+(1-c)*lminus)+c*(1-c*c)) == 0
    assert sp.expand(c+2*(lplus-lminus)) == 0
    print("cycle determinant and two mandatory signed transfers exact")


RHO, KAPPA, DELTA = 1/32, 1/80, 1/64


class Candidate:
    def __init__(self, H, count, j):
        self.count = count
        self.j, self.n = j, 2**j
        A = np.array(H.inv(), dtype=float)
        self.b = np.zeros((4, 3))
        self.b[1:] = -np.linalg.cholesky(A).T
        self.det = np.linalg.det(np.column_stack([self.b, U]))
        self.gamma = np.sqrt(A[0, 0]*A[2, 2]-A[0, 2]**2)
        a, _, b = self.b.T
        self.gen = (np.outer(a, b)-np.outer(b, a))@ETA
        assert self.det > 0

    def read(self, x):
        return trig(self.j, np.rint(self.n*x).astype(int))

    def e(self, x):
        f, _, v, p = self.read(x)
        w = x[..., 0]+x[..., 2]
        tau = x[..., :self.count].sum(-1)
        L, C, P = [np.zeros_like(w) for _ in range(3)]
        for m in range(self.j):
            angle = 2*np.pi*2**m
            C += 2.**(-m/4)*(np.cos(angle*w)-1)
            L += 2.**(-m/2)*(np.cos(angle*tau)-1)
            if m:
                P += (np.cos(angle*x[..., 0])-1)/m**2
        E = np.zeros(x.shape+(4,))
        E[..., :, :3] = self.b
        E[..., :, 0] += DELTA*P[..., None]*self.b[:, 0]
        E[..., :, :2] += (EPS*f[..., None]*self.b[:, 1])[..., None]
        E[..., :, 0] += KAPPA*C[..., None]*self.b[:, 2]
        E[..., :, 2] += KAPPA*C[..., None]*self.b[:, 2]
        E[..., 0, :3] = OFFSET
        E[..., 0, 0] += NU*p
        E[..., 0, 2] += NU*v
        E[..., 0, 3] = 1+RHO*L
        return E

    def omega(self, x):
        _, s, v, _ = self.read(x)
        return MU*s*v

    def K(self, x, i, sector):
        K = 2*np.tan(self.omega(x)*self.gamma/(2*self.n))/self.gamma
        return (K*(i == 3))[..., None, None]*self.gen

    def phi(self, x, sector):
        return np.zeros(x.shape[:-1])

    def y(self, x, sector):
        return np.zeros_like(x)


def rows(H, count):
    for j in (3, 5, 8):
        n = 1 << j
        f, f2 = Candidate(H, count, j), Candidate(H, count, j+1)
        x = np.random.default_rng(877+j).integers(n, size=(6, 4))/n
        E = f.e(x)
        assert np.min(np.linalg.det(E)) > .1
        assert np.max(abs(E-f2.e(x))) < 1.e-12

        def rot(K):
            return np.linalg.inv(np.eye(4)-K/2)@(np.eye(4)+K/2)

        one, two = rot(f.K(x, 3, 0)), rot(f2.K(x, 3, 0))
        assert np.max(abs(one-two@two)) < 1.e-12
        ge, _, _, _ = site_rows(f, x, 1/n, ETA, (0, 15))

        def sine(i, step):
            q = f.omega(x+np.eye(4)[i]*step/n)-f.omega(x)
            return n*np.sin(f.gamma*q/n)/f.gamma

        f1 = EPS*f.read(x)[0][:, None]*np.array([1, 1, 0])+np.array([0, 1, 0])
        expected = -f.det*(np.cross(f1, E[:, 0, :3])*central(sine, j)).sum(-1)
        measured = (ge[:, 0, :]*E[:, 0, :]).sum(-1)
        assert np.max(abs(expected-measured)) < 2.e-8
        assert np.max(abs(measured)) > 1.e-6
    print("raw derivative, two sectors, all 48 orientations, stored nodes and rotations, line", count)


def harmonics():
    for j in (3, 5, 7):
        n = 1 << j
        x = np.arange(n)/n
        C = sum(2.**(-m/4)*(np.cos(2*np.pi*(2**m)*x)-1) for m in range(j))
        L = sum(2.**(-m/2)*(np.cos(2*np.pi*(2**m)*x)-1) for m in range(j))
        plus, minus = [np.roll(C, s)-C for s in (-1, 1)]
        mixed = n/2*(np.outer(plus, plus)-np.outer(minus, minus))
        v = np.fft.fft2(mixed)[n//4, n//4]/(n*n)
        u = np.fft.fft(np.roll(L, -1)-L)[n//2]/n
        assert abs(v+1j*np.sqrt(n)) < 1.e-12
        assert abs(u+2*np.sqrt(2/n)) < 1.e-12
    print("two predicted Fourier coefficients j=3,5,7")


def main():
    for H, n in [(H2, 2), (H3, 3)]:
        one_level(H, n)
        for m in ([0, 0, 0], [1, 2, 3], [1, 0, 0]):
            all_children(H, n, m)
        rows(H, n)
    cyclic()
    harmonics()


if __name__ == "__main__":
    main()
