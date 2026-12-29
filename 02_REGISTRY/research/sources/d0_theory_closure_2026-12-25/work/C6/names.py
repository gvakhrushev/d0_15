"""C6: controls for the frame, the matter equations and the transport test."""
from itertools import combinations, product
from pathlib import Path
import sys

import numpy as np
import sympy as sp

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "B4-09"))
from rows import site_rows, cayley

I = np.eye(4)
eta = np.diag([1., -1., -1., -1.])
E = I[:, [1, 2, 3, 0]].copy()
E[:, 3] *= -1
B = E.copy()
B[1:, :3] = [[1.0, 0.13, -0.05], [0.07, 1.05, 0.04], [0.09, 0.08, 0.95]]
J = np.zeros((4, 4))
J[2, 3], J[3, 2] = -1, 1


def symbols():
    # Formal check of (37), after summing the two orientations separately.
    A = sp.Matrix(4, 4, sp.symbols("a:16"))
    y = sp.Matrix(sp.symbols("z:4"))
    e = sp.Matrix([[1, 2, 1, -6], [3, 1, 0, 2], [1, -2, 3, 1], [0, 1, 3, -1]])
    b = e.inv()
    for r in range(4):
        v = 0
        for t in range(4):
            B = b[r, :].T*b[t, :]-b[t, :].T*b[r, :]
            v += ((A*e[:, t]).T*B*y)[0]
        assert sp.expand(v-(b[r, :]*(A-sp.trace(A)*sp.eye(4))*y)[0]) == 0

    # Exterior multiplication in the basis of the coframe.
    pairs = list(combinations(range(4), 2))
    T = sp.Matrix(4, 6, sp.symbols("u:24"))
    def component(i, j, k):
        if j == k:
            return 0
        return (1 if j < k else -1)*T[i, pairs.index(tuple(sorted((j, k))))]
    out = []
    for a, b in pairs:
        for i, j, k in combinations(range(4), 3):
            out.append(sum(component(a, p, q)*int(r == b) - component(b, p, q)*int(r == a)
                           for p, q, r in ((i, j, k), (j, k, i), (k, i, j))))
    assert sp.Matrix(out).jacobian(list(T)).rank() == 24
    print("exact: flux (37), exterior map rank 24")


def interpolation():
    # Linear term of one dyadic subdivision. Arbitrary corner data.
    vertices = list(product(range(2), repeat=3))
    coeff = {}
    for x in product(range(3), repeat=3):
        coeff[x] = sp.Matrix([sp.prod(1-abs(sp.Rational(t, 2)-s) for t, s in zip(x, v))
                               for v in vertices])
    for x, i in product(coeff, range(3)):
        if x[i] == 2:
            continue
        y = list(x)
        y[i] += 1
        left = list(x)
        left[i] = 0
        right = list(x)
        right[i] = 2
        assert 2*(coeff[tuple(y)]-coeff[x]) == coeff[tuple(right)]-coeff[tuple(left)]
    assert 2*(coeff[1, 0, 1]-coeff[0, 1, 1]) != coeff[2, 1, 1]-coeff[0, 1, 1]
    print("exact: 54 child edges, taking just one face parent fails")


class Checker:
    def __init__(self, j, bad=False):
        self.h, self.a = 2.**(-j), 2.**(-j)/(j+1)
        self.bad = bad
    def e(self, p):
        return np.broadcast_to(B, p.shape[:-1]+(4, 4))
    def K(self, p, r, a):
        x = np.rint(p/self.h - I[r]/2).astype(int)
        n = x[..., 1] + (x[..., 0]//2 if self.bad else x[..., 0])
        return ((1-2*(n % 2))*(r == 0)*self.a)[..., None, None]*J
    def phi(self, p, a):
        return np.zeros(p.shape[:-1])
    def y(self, p, a):
        return np.zeros(p.shape[:-1]+(4,))


def residual(g, x, h):
    return np.array([np.max(np.abs(t)) for t in site_rows(g, x, h, eta, (0, 15))])


def checker():
    for j in (4, 6, 8, 10):
        g, f = Checker(j), Checker(j+1)
        h = g.h
        x = h*np.array([[i, k, 0, 0] for i, k in product(range(4), range(2))])
        R = cayley(g.a*J, np.ones(()))[0]
        U = cayley(f.a*J, np.ones(()))[0]
        assert np.max(abs(U@U.T-I)) < 1e-14
        q = np.linalg.norm(R@R-I)/np.sqrt(2)/h
        assert 1 < q*(j+1) < 2.01
        orig = residual(g, x, h)
        changed = residual(Checker(j, True), x, h)
        assert orig.max()*(j+1)**2 < 50
        assert changed.max() > .01/(h*(j+1))
        print("checker j=%d loop/h %.5f; (j+1)^2 max %.4f; bad max %.3f"
              % (j, q, orig.max()*(j+1)**2, changed.max()))


class Matter:
    # Spatial x is coordinate 0. Two different nonzero scalar gradients.
    def __init__(self, h, wrong=False):
        self.h, self.wrong = h, wrong
    def q(self, a):
        return (7 if a == 0 else 1)/15
    def e(self, p):
        x = p[..., 0]
        return E*np.stack([np.ones_like(x)]+[x**(1/3)]*3, axis=-1)[..., None, :]
    def K(self, p, r, a):
        x = p[..., 0]
        u = E[:, r].T
        w = -E[:, 0]
        F = (u[..., :, None]*w[None, :]-w[:, None]*u[..., None, :])@eta
        return self.h*(1/3+self.q(a))*x[..., None, None]**(-2/3)*F
    def phi(self, p, a):
        return self.q(a)*np.log(p[..., 0])
    def y(self, p, a):
        return (-4*self.q(a)/p[..., 0])[..., None]*E[:, 0]*(-1 if self.wrong else 1)


def matter():
    p = sp.Rational(1, 3)
    q, v = sp.Rational(7, 15), sp.Rational(1, 15)
    assert 3*p == 1 and 3*p*(1-p) == 3*(q*q+v*v)
    x = sp.Symbol("x", positive=True)
    assert sp.diff(x**(1+2*q)*sp.diff(-x**(-2*q)/(2*q), x), x).simplify() == 0
    print("exact: Ric_xx x^2 = 2/3, harmonic coordinate derivative x^(-29/15)")
    pts = np.array([[1., 0, 0, 0], [1.25, 0, 0, 0]])
    previous = None
    for j in (4, 5, 6, 7):
        h = 2.**(-j)
        a = residual(Matter(h), pts, h)
        bad = residual(Matter(h, True), pts, h)
        if previous is not None:
            assert a.max() < .6*previous
        assert bad.max() > 1.
        previous = a.max()
        print("matter j=%d max %.5f, wrong y %.3f" % (j, previous, bad.max()))


if __name__ == "__main__":
    symbols()
    interpolation()
    checker()
    matter()
