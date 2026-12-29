"""C8. An odd-order resonance of the stored record, and the translated obstruction."""
from fractions import Fraction
from itertools import product

import numpy as np
import sympy as sp

from check import ETA, BASE, site_rows, G, PAIRS, SKEW, symbol, wedge
from birth import Trial

a = np.array([1, -1, 0, 0])
b = np.array([0, -1, 1, 0])
c = np.array([1, 1, 1, 0])
u = (2*a-b)/3
v = (2*b-a)/3
T = np.array([1, 1, 1, -1])
Q = 2*np.pi/3
eps = .08
E = np.eye(4)
L = np.array([0, 0, 1, 0, 1, 1])


def phase(j, m, n):
    # For the level j, the value n is the integer index at the given node.
    scale = 2.**(-j)
    arg = scale*n-np.remainder((-1)**m*2.**(m-j)*n, 3.)
    return Q*arg


def profile(j, n, power):
    def tau(m):
        return m**(-power)

    def term(m):
        return np.cos(phase(j, m, n))-1.
    oldshape = n.shape
    n, inverse = np.unique(n, return_inverse=True)
    value = tau(j)*term(j)
    for m in range(1, j):
        value += (tau(m)-tau(m+1))*term(m)
    return value[inverse].reshape(oldshape)


class Record(Trial):
    def __init__(self, j, scale=-.25, phi=1/3, power=1.):
        super().__init__(j)
        self.scale, self.coef, self.power = scale, phi, power

    def argument(self, x):
        return np.rint(np.ldexp(x, self.j))

    def t(self, x):
        return eps**2*self.scale*profile(self.j, self.argument(x)@(a+b), 2*self.power)

    def e(self, x):
        n = self.argument(x)
        F = np.expm1(eps*profile(self.j, n@a, self.power))
        G = np.expm1(eps*profile(self.j, n@b, self.power))
        A = E+np.outer(u, a)*F[..., None, None]+np.outer(v, b)*G[..., None, None]
        return BASE@A*np.exp(self.t(x)[..., None, None]*T)

    def phi(self, x, sector):
        return self.coef*self.t(x)


def measured(record, nodes):
    h = 2.**(-record.j)
    x = nodes*h
    ee = record.e(x)
    ge, gk, gp, gy = site_rows(record, x, h, ETA, (0, 15))
    assert np.max(abs(ge)) == np.max(abs(gp)) == 0
    assert np.min(np.linalg.det(ee)) > 0
    tests = np.stack([ETA@ee@np.array(B, float)@np.swapaxes(ee, -1, -2)@ETA for B in SKEW])
    H = np.einsum('sxrab,kxab->sxrk', gk*h*h, tests)/np.linalg.det(ee)[None,:,None,None]
    z = 4*h*np.einsum('ska,kab->skb', gy, ee)/np.linalg.det(ee)[None,:,None]
    assert np.max(abs(H[0]-H[1])) == np.max(abs(z[0]-z[1])) == 0
    assert np.max(abs(H[:, :, :3])) < 1.e-12
    return H[0, :, 3], z[0]


def exact_test():
    r = sp.sqrt(3)
    e = sp.eye(4)
    H = symbol(G, [r, r, r, 0])[:17, 1:]
    z = sp.Matrix([T[i]*e[i, j] for i, j in product(range(4), repeat=2)]+[sp.Rational(1, 3)])
    test = H.T*z
    assert test == sp.Matrix([0]*18+list(-2*r*sp.Matrix(L))+[0]*4)
    assert H.T*(z-sp.eye(17)[:, 16]/3) != test
    assert (r/4)**2/2 == sp.Rational(3, 32)
    assert 2*(1+3*sp.cos(2*sp.pi/3)) == -1
    print("Q=2pi/3: full C2 scale response matches (479), mean square 3/32")

    # Angles in units of one turn. The first and third coordinates fix
    # the two signed frequencies. Enumerate short and long dyadic tails.
    def num(m):
        return (1-(-2)**m)//3
    for j in range(1, 36):
        mask = (1 << j)-1
        assert all((num(j)-num(m)) & mask == 0 for m in range(j, j+55))
        assert all((num(j)-num(m)) & mask for m in range(j-1))
    for s in range(35):
        lifts = []
        for i, j, d in product((-1, 1), (-1, 1), range(s+1, s+56)):
            x, y = Fraction(i, 3 << d), Fraction(j, 3)
            if x*2**s % 1 == Fraction(1, 12) and y*2**s % 1 == Fraction(1, 3):
                lifts.append((i, j, d))
        assert lifts == [(1, (-1)**s, s+2)]
    coeff = sp.expand(-sp.I*r/2*(sp.exp(sp.I*sp.pi/2)-1)/4)
    assert coeff == sp.expand(r*(1+sp.I)/8)
    print("35 levels x 55 tail offsets: one lift, coefficient sqrt(3)*(1+i)/8")

    # The three spatial sine vectors span because (sin p,cos p,1)
    # are affinely independent at three distinct points of the circle.
    assert sp.Matrix([[1, 0, 0], [sp.Rational(1, 2), -r/2, 0], [0, 0, r/2]]).det() == -sp.Rational(3, 4)
    sigma = sp.Matrix([1, -1, r, 0])/2
    ell = sp.Matrix(c)-sigma*(sigma.dot(sp.Matrix(c))/sigma.dot(sigma))
    m = sp.Matrix([*sigma[:3, :].cross(ell[:3, :]), 0])
    W = [-m[i]*wedge(ell, m)/m.dot(m) for i in range(3)]+[wedge(ell, e[:, 3])]
    B = sp.Matrix([w[i, j] for w in W for i, j in PAIRS]+[0]*4)
    H0 = symbol(G, [2-r, -2-r, r, 0])
    assert (H0[:17, 1:]*B).applyfunc(sp.simplify).is_zero_matrix
    assert B[18:24, :].dot(sp.Matrix(L)) == ell.dot(ell).simplify() == sp.Rational(12, 5)
    half = B.copy()
    half[18:24, 0] = half[18:24, :]/2
    assert not (H0[:17, 1:]*half).applyfunc(sp.simplify).is_zero_matrix
    B[:18, 0] = sp.zeros(18, 1)
    assert not (H0[:17, 1:]*B).applyfunc(sp.simplify).is_zero_matrix
    print("Probe (494): 17 exact zeros and pairing 12/5, detects half normalization and B0=B1=B2=0")


def mixed(nodes):
    def f(n):
        x = n@a
        d = sum(np.cos((Q/2**i)*(x+3))-np.cos((Q/2**i)*x) for i in range(1, 45))
        return d*(np.cos(Q*(n@b))-1.)
    return -sum(f(nodes+w)-f(nodes-w) for w in E[:3])/2


def numerical():
    rng = np.random.default_rng(473)
    nz = rng.integers(-25, 26, (16, 4))
    nz[:, 3] = 0
    exact = mixed(nz)[:, None]*L
    assert np.max(abs(exact)) > .1
    print("Node checks (scaled by j^2/eps^2), last column in translated units")
    print(" j   no T      K       y       y, no Phi   translated error")
    for j in (20, 40, 80, 160, 320):
        rec = Record(j)
        x = nz*2.**(-j)
        assert np.max(abs(rec.e(x)-Record(j+1).e(x))) < 4.e-14
        assert np.max(abs(rec.t(x)-Record(j+1).t(x))) < 1.e-14
        H0, y0 = measured(Record(j, scale=0), np.vstack((nz, nz+3*E[0])))
        H, y = measured(rec, nz)
        _, ybad = measured(Record(j, phi=0), nz)
        assert np.max(abs(y0)) < 1.e-12
        t = 1/j
        w = t-1/(j+1)
        endpoints = (H0[len(nz):]-H0[:len(nz)])*3/(eps**2*t*w)
        err = np.max(abs(endpoints-exact))
        controls = [np.max(abs(z))/(eps*t)**2 for z in [H0, H, y, ybad]]
        if j == 320:
            assert controls[0] > .36 and max(controls[1:3]) < .01
            assert controls[3] > .09 and err < .03
        print(f"{j:3} "+' '.join(f"{z:8.4f}" for z in [*controls, err]))
    print("Global samples: j   (478) error   K   y")
    for j in (20, 30, 40):
        N = 2**j
        n = rng.integers(0, N, (32, 4))
        n[:, 3] = 0
        H0, _ = measured(Record(j, scale=0), n)
        H, y = measured(Record(j), n)
        expected = ((-1)**(j+1)*np.sin(Q)*np.sin(phase(j, j, n@(a+b)))/2)[:, None]*L
        errs = [H0*(j/eps)**2-expected, H*(j/eps)**2, y*(j/eps)**2]
        assert max(np.max(abs(z)) for z in errs) < 4./j
        print(j, *(f"{np.max(abs(z)):.4f}" for z in errs))


if __name__ == "__main__":
    exact_test()
    numerical()
