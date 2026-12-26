"""C8. Continuous profile with no positive Hoelder exponent, dyadic period-three limit."""

from fractions import Fraction
from itertools import product

import numpy as np
import sympy as sp

from check import BASE, ETA, G, SKEW, encode, site_rows, symbol
from unequal import A, B, N


def frequency(level):
    return (1+(1 if level % 2 else 2)*2**level)//3


def period_three():
    for j in list(range(1, 160))+[500, 2000]:
        n = 2**j
        p = frequency(j)
        assert 0 < p < n and (3*p-1) % n == 0
        assert all((frequency(j+i)-p) % n == 0 for i in [1, 2, 3, 17, 55])
        assert Fraction(1, j)-Fraction(1, j+1) == Fraction(1, j*(j+1))
        if j >= 6 and not j % 2:
            assert frequency(j-1) < p
            q = 2*np.pi*(p/n)
            assert abs(np.cos(q)-1-np.sin(q)) > .5
    for j in (32, 128, 512, 2048):
        err = 0
        for s in range(3):
            r, n = j+s, 2**(j+s)
            for k in [1, 2, -5]:
                def term(l):
                    return np.expm1(2j*np.pi*((frequency(l)*k % n)/n))
                actual = sum(term(l)/(l*(l+1)) for l in range(1, r))+term(r)/r
                expected = np.expm1(2j*np.pi*((1 if s % 2 else 2)*k % 3)/3)
                err = max(err, abs(j*actual-expected))
        assert err < 30/j
        print("Old sample, j=%d, error to discontinuous cycle < 30/j" % j)


def waves(t, w, j):
    f = sum(2.**(-m/4)*np.sin(2*np.pi*2**m*t) for m in range(j-1))
    g = sum(np.expm1(2j*np.pi*frequency(l)*w)/(l*(l+1)) for l in range(1, j))
    return f, g+np.expm1(2j*np.pi*frequency(j)*w)/j


def original_rows():
    I = np.eye(4)
    rng = np.random.default_rng(20261227)

    class Candidate:
        def e(self, x):
            f, z = waves(x@A, x@B, j)
            return BASE+(f[..., None, None]*np.outer(I[0], A)
                         + z.real[..., None, None]*np.outer(I[1], B)
                         + z.imag[..., None, None]*np.outer(I[2], B))/128

        def K(self, x, r, a):
            return np.zeros(x.shape[:-1]+(4, 4))

        def phi(self, x, a):
            return np.zeros(x.shape[:-1])

        def y(self, x, a):
            return np.zeros(x.shape)

    for j in [4, 6, 7, 8, 9, 10]:
        n = 2**j
        x = rng.integers(n, size=(7, 4))/n
        for old, new in zip(waves(x@A, x@B, j), waves(x@A, x@B, j+1)):
            assert np.max(abs(old-new)) < 1.e-11
        ge, gk, gp, gy = site_rows(Candidate(), x, 1/n, ETA, (0, 15))
        def mixed(y):
            f, z = waves(y@A, y@B, j)
            return f*z
        W = sum(m*(mixed(x+I[i]/n)-mixed(x-I[i]/n))*n/2
                for i, m in enumerate(N))
        expected = np.zeros_like(gk)
        expected[:, :, 3, 2, 3] = -W.real/(2*128**2)
        expected[:, :, 3, 1, 3] = W.imag/(2*128**2)
        expected -= np.swapaxes(expected.copy(), -1, -2)
        assert max(np.max(abs(y)) for y in [ge, gp, gy]) < 1.e-8
        assert np.max(abs(gk/n-expected)) < 1.e-9
        if j % 2 or j < 6:
            continue
        t = np.arange(n)/n
        f, z = waves(t, t, j)
        y = np.outer(f, z)
        W = sum(m*(np.roll(y, (-A[i], -B[i]), (0, 1))-np.roll(y, (A[i], B[i]), (0, 1)))*n/2
                for i, m in enumerate(N))
        signal = np.fft.fft2(W)[n//4, frequency(j)]/n**2
        q = 2*np.pi*frequency(j)/n
        coeff = n/2*2**(-(j-2)/4)*(np.cos(q)-1-np.sin(q))/j
        assert abs(signal-coeff) < 1.e-9
        assert np.mean(abs(W)**2) >= abs(signal)**2-1.e-9
        assert abs(signal)**2 >= 2**(3*j/2)/(8*j**2)
    print("Two independent passive components in the original rows: 6 levels, bound (115) at 6,8,10")


def compatibility():
    # (120) over Q at rational half-angle tangents. Eliminate all 29 columns.
    families = [[(1, 1), (1, 0), (0, 1)],
                [(0, 1), (1, -1), (-1, -1)],
                [(1, 0), (-1, 1), (-1, -1)]]
    p = sp.Rational(1, 7)
    for family, q in product(families, [sp.Rational(1, 4), sp.Rational(1, 10)]):
        outputs = []
        for sign in [1, -1]:
            t = [(a*sign*p+b*q)/(1-a*b*sign*p*q) for a, b in family]+[sp.S.Zero]
            H = symbol(G, t)
            outputs.append((H[:16, :]*H[16:, :].inv())[:, 19:25])
        assert sp.Matrix.vstack(*outputs).rank() == 6
        assert outputs[0].rank() < 6
    # In (1) of RECOVERY the RHS is half the passive block of the original H.
    for index in range(6):
        r = [int(index == i) for i in range(3)]
        v = [int(index == i+3) for i in range(3)]
        U = encode(G, 0, r, v, 0)
        X = sum((U[19+i]*L for i, L in enumerate(SKEW)), sp.zeros(4))
        Y = symbol(G, [1, 2, 3, 0])*U
        assert Y[17:35, :].is_zero_matrix
        L = sum((Y[35+i]*L/2 for i, L in enumerate(SKEW)), sp.zeros(4))
        assert X == G[3, 3]*G.inv()*L*G.inv()/2
    print("Six exact joint ranks in (120), failure with one sign, all six generators in (124)")


def storage():
    for order in (3, 5, 7, 9, 15):
        for residue in range(1, order):
            q = 2*np.pi*residue/order
            q1 = 2*np.pi*((residue*((order+1)//2)) % order)/order
            p = .377
            parent = np.array([p, q-p, -q-p])
            child = np.array([p/2, q1-p/2, -q1-p/2])
            assert np.linalg.norm(np.cross(np.sin(parent), np.sin(child))) > 1.e-5
            for shift in [0, 1]:
                k = child+shift*np.pi*np.array([1, -1, -1])
                assert np.max(abs(np.exp(2j*k)-np.exp(1j*parent))) < 1.e-12
                eps = np.exp(1j*(k-parent/2))
                assert np.max(abs(eps.imag)) < 1.e-12
                raw = (1+np.exp(-1j*parent))/2*(1+np.exp(1j*k))
                mid = 2*np.cos(parent/2)*eps*(1+np.exp(-1j*k))/2
                assert np.max(abs(raw-mid)) < 1.e-12
            c = np.cos(parent/2)
            assert min(abs(c[i]**2-c[(i+1) % 3]**2) for i in range(3)) > 1.e-4
    print("Signs and independence for both lifts in (126), all residues of orders 3,5,7,9,15")


if __name__ == "__main__":
    period_three()
    original_rows()
    compatibility()
    storage()
