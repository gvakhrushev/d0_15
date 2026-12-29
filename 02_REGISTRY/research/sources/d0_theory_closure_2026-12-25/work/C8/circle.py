"""C8: nonlinear change of polarization (279) and the two required tests."""
from itertools import product
from math import log, pi

from mpmath import besselj
import numpy as np
import sympy as sp

from check import BASE, ETA, EYE, G, I, PAIRS, SKEW, site_rows, symbol
from ring import pairing

B0, B1 = EYE[:, 0], EYE[:, 1]


def limits():
    for g in (G, sp.diag(-3, -1, -2, 1),
              sp.Matrix([[0, 0, 0, 1], [0, -1, 0, 0], [0, 0, -1, 0], [1, 0, 0, 1]])):
        Q = symbol(g, [0]*4)[17:, 1:]
        w = g.inv()*B1
        for axis, other in ((B1, B0), (B0, B1)):
            L = sp.Matrix.hstack(*(pairing(axis, EYE, EYE[:, i]*EYE[:, j].T, 0)
                                   for i, j in product(I, I)),
                                 pairing(axis, EYE, sp.zeros(4), 1)).T
            mat = L.row_join(sp.zeros(17, 1)).col_join(Q.row_join(L[16, :].T))
            assert mat.rank() == 29
            A = pairing(axis, EYE, w*other.T, 0)
            if axis == B1:
                sol = mat.gauss_jordan_solve(sp.zeros(17, 1).col_join(-A))[0]
                assert sol[6:12, 0].norm() != 0
                assert sol[:6, :].is_zero_matrix and sol[12:, :].is_zero_matrix
            else:
                A[24:, 0] = -A[24:, 0]/2
                full = mat.row_join(sp.zeros(17, 1).col_join(A))
                assert full.rank() == 30
                assert mat[:41, :].rank() == 25 and full[:41, :].rank() == 26
        print("Exact at g00 =", g[0, 0], "ranks: first 29/29, second 29/30, no y rows 25/26")
    x = sp.Symbol("x")
    alpha = sp.sin(x)/x-1
    beta = sp.sin(x)/x-(1+sp.cos(x))/2
    assert sp.limit(alpha/x**2, x, 0) == -sp.Rational(1, 6)
    assert sp.limit(beta/x**2, x, 0) == sp.Rational(1, 12)
    print("d(q)/a(q) -> -1/2")


def harmonics():
    # The first three terms of u, and Fourier coefficients of exp(i u).
    n = np.arange(2, 5)
    freq = np.stack([2**(n*n), 2**n], axis=1)
    amp = .25/(2**n*np.sqrt(n*np.log(n)))
    coeffs = np.array([[1j**a*float(besselj(a, u)) for a in range(-8, 9)] for u in amp])
    ix = np.array(list(product(range(17), repeat=3)))
    c = np.prod(coeffs[np.arange(3), ix], axis=1)
    return freq, amp, (ix-8)@freq, c


class Circle:
    # Coordinates Y as in (279), all points read from the same fixed truncation.
    def __init__(self):
        axes = BASE[:, 2:]
        self.fixed = axes@np.linalg.solve(axes.T@ETA@axes, axes.T@ETA@BASE[:, 0])
        self.a = BASE[:, 0]-self.fixed
        b = np.linalg.solve(BASE.T@ETA, np.eye(4)[1])
        self.b = b*np.sqrt((self.a@ETA@self.a)/(b@ETA@b))
        self.freq, self.amp, self.raw, self.c = harmonics()
        self.cache = {}

    def value(self, s, t):
        if (s, t) in self.cache:
            return self.cache[s, t]
        loc = np.array([s, t])
        u = np.cos(2*pi*((self.freq@loc) % 1))@self.amp
        value = np.exp(1j*u)
        k, l = self.raw.T
        fourier = self.c*np.exp(2j*pi*((self.raw@loc) % 1))
        assert abs(fourier.sum()-value) < 2.e-13
        # Differentiate the integral from 0 to s. Include zero k exactly.
        offset = self.c*np.exp(2j*pi*((l*t) % 1))
        active = k != 0
        deriv = ((fourier-offset)[active]*(l[active]/k[active])).sum()
        deriv += 2j*pi*s*(l[~active]*offset[~active]).sum()
        e = BASE.copy()
        e[:, 0] = self.fixed+self.a*value.real+self.b*value.imag
        e[:, 1] += self.a*deriv.real+self.b*deriv.imag
        w = self.b*value.real-self.a*value.imag
        response = e.T@ETA@w
        assert np.max(abs(response[[0, 2, 3]])) < 2.e-14 and abs(response[1]) > .1
        assert np.linalg.det(e) > 0
        self.cache[s, t] = e
        return e

    def e(self, x):
        return np.array([self.value(s, t) for s, t in x[..., :2].reshape(-1, 2)]).reshape(
            x.shape[:-1]+(4, 4))

    def K(self, x, i, sector):
        return np.zeros(x.shape[:-1]+(4, 4))

    def y(self, x, sector):
        return np.zeros_like(x)

    def phi(self, x, sector):
        return np.zeros(x.shape[:-1])

def site_test(depth):
    h = 2.**(-depth)
    eyes = np.eye(4)
    obj = Circle()
    x = np.random.default_rng(279+depth).integers(1 << depth, size=(5, 4))*h
    E = obj.e(x)

    def diff(points, i, k):
        return (obj.e(points+h*eyes[i])-obj.e(points-h*eyes[i]))[..., :, k]/(2*h)

    def smoothed(points, i, k):
        return (diff(points+h*eyes[k], i, k)+2*diff(points, i, k)
                +diff(points-h*eyes[k], i, k))/4

    def curl(points):
        return diff(points, 0, 1)-diff(points, 1, 0)

    ge, gk, gp, gy = site_rows(obj, x, h, ETA, (0, 15))
    assert max(np.max(abs(ge)), np.max(abs(gp))) < 1.e-9
    base = curl(x)
    avg = np.array([(base+curl(x+h*u))/2 for u in eyes])
    y = smoothed(x, 0, 1)-smoothed(x, 1, 0)
    skews = np.array([np.asarray(B, dtype=float) for B in SKEW])
    # A=xi b1^t, derivative in direction 0. Use (62) with C=I on
    # the distinct exact combinations for the K and y parts.
    pairing_matrix = np.asarray(sp.Matrix.hstack(
        *(pairing(B0, EYE, EYE[:, i]*B1.T, 0) for i in I)), dtype=float)
    err = 0.
    for a, e in enumerate(E):
        forms = ETA@e@skews@e.T@ETA
        expected = [pairing_matrix[6*i:6*i+6]@np.linalg.solve(e, avg[i, a]) for i in I]
        expected = np.r_[np.array(expected).ravel(), pairing_matrix[24:]@np.linalg.solve(e, y[a])]
        for idx in (0, 1):
            observed = np.r_[.5*h*np.einsum("rij,bij->rb", gk[idx, a], forms).ravel(),
                             e.T@gy[idx, a]]*4/np.linalg.det(e)
            assert np.isfinite(observed).all()
            err = max(err, np.max(abs(expected-observed)))
    assert err < 1.e-7 and np.linalg.norm(base-y) > 1.e-4
    print("j", depth, "nonzero difference between the two curls; 2 x 28 rows agree to 1e-7")

def coefficients():
    for l in (3, 4, 6, 8):
        q = 2*pi*2.**(-l)
        a, d = np.sinc(q/pi)-1, np.sinc(q/pi)-np.cos(q/2)**2
        assert a < 0 < d
        for m in (3, 5, 11):
            t = q*2.**(m-m*m)
            z = np.sinc(q/pi)-np.sinc(t/pi)
            u = np.sinc(q/pi)*np.cos(t/2)**2-np.sinc(t/pi)*np.cos(q/2)**2
            assert abs(z-a)+abs(u-d) < t*t+1.e-14
        print("l", l, "a %.9f d %.9f d/a %.8f" % (a, d, d/a))


if __name__ == "__main__":
    limits()
    for l in (10, 16, 19):
        site_test(l)
    coefficients()
