"""C8. Rotating vector waves and the actual post-cancellation transfer."""

from itertools import product

import numpy as np
import sympy as sp

from check import BASE, ETA, site_rows
from unequal import A, B, N


def transfer_symbols():
    x, y = sp.symbols("x y", nonzero=True)
    for label, k, n, D, L, extra in [
        (111, (x*y, x, y), (1, -1, -1), (x-1)*(y-1)*(x*y-1)/(x*y),
         (1+x)*(1+y)*(1+x*y)/(x*y), 1),
        (211, (y, x/y, 1/(x*y)), (-2, -1, -1), (x-1)**2*(y-1),
         (1+x)**2*(1+y), (y+1)/(x*y))
    ]:
        assert sp.cancel(sum(c*(z-1/z) for c, z in zip(n, k))-extra*D) == 0
        assert sp.cancel(D.subs({x: x*x, y: y*y})-D*L) == 0
        assert L.subs({x: 1, y: 1}) == 8
        q_axis = L.subs(x, 1)
        p_axis = L.subs(y, 1)
        assert q_axis.subs(y, -1) == p_axis.subs(x, -1) == 0
        if label == 211:
            assert extra.subs(y, -1) == 0 and D.subs(y, -1) != 0
            assert L.subs(x, -1) == 0
        else:
            assert sp.cancel(D.subs(y, 1/x)) == 0
            assert sp.cancel(L.subs(y, -1/x)) == 0
    # The old edge is a sum. A difference instead, or reading the first half
    # only, fails even on the alternating endpoint mode.
    z = sp.Symbol("z")
    assert sp.expand((1+z)*(z-1)) == z*z-1
    assert (z-1).subs(z, -1) != (z*z-1).subs(z, -1)
    print("Both Laurent identities (141), three axial filters, pi and diagonal exceptions exact")


def signs():
    p, q = sp.symbols("p q", real=True)
    u = [(p+q)/2, p/2, q/2]
    c, s = [sp.cos(t) for t in u], [sp.sin(t) for t in u]
    for i, j, k in [(0, 1, 2), (1, 2, 0), (2, 0, 1)]:
        assert sp.trigsimp(c[i]-c[j]*c[k]-[-1, 1, 1][i]*s[j]*s[k]) == 0
    for i, j in product([1, -1], repeat=2):
        eps = [i*j, i, j]
        assert np.prod(eps) == 1
        eps = [j, i*j, i*j]
        assert eps[1] == eps[2]
    # Spatial vector of e_i wedge V is e_i cross V.
    m = sp.Matrix(sp.symbols("m0:3"))
    r = sp.Matrix(sp.symbols("r0:3"))
    V = m.cross(r)
    R = sp.Matrix([[0, r[2], -r[1]], [-r[2], 0, r[0]], [r[1], -r[0], 0]])
    assert R*m == V
    for i in range(3):
        assert (m[i]*r+sp.eye(3)[:, i].cross(V)-r[i]*m).expand().is_zero_matrix
    print("Signs, zero-shift transfer and spatial vector identity (146): exact")


def discrete_filters():
    rng = np.random.default_rng(771912)
    coeffs = [{-1: 2, 0: 4, 1: 2}, {0: 2, 1: 4, 2: 2}, {0: 4, 1: 4}]
    n = 128
    for c in coeffs:
        def symbol(v):
            return sum(b*np.exp(1j*k*v) for k, b in c.items())
        f = rng.normal(size=n)
        old = sum(b*np.roll(f, -k) for k, b in c.items())[::2]
        fine, coarse = np.fft.fft(f)/n, np.fft.fft(old)/(n//2)
        index = np.arange(1, n//4)
        v = 2*np.pi*index/n
        u = symbol(v)
        recovered = (coarse[index]-symbol(v+np.pi)*fine[index+n//2])/u
        assert np.max(abs(recovered-fine[index])) < 1.e-12
        assert np.max(abs(coarse[index]/u-fine[index])) > .01
        for length in [2, 5, 15]:
            band = np.arange(1, 51)/100
            scaled = 1.
            for i in range(1, length+1):
                scaled = scaled*8/symbol(band*2.**-i)
            assert np.max(abs(scaled)) < 1.1
    print("All three two-branch transfers (153) recovered. Dropping one alias changes the answer")


def waves(t, j, only=None):
    ks = range(j) if only is None else (only,)
    return sum(2.**(-i/4)*np.expm1(2j*np.pi*2**i*t) for i in ks)


def diagonal():
    rng = np.random.default_rng(508)
    I = np.eye(4)
    for j in [4, 5, 6, 8]:
        n = 2**j
        pts = rng.integers(n, size=(7, 4))/n
        z = np.arange(n)/n

        def row(f):
            return sum(m*(np.roll(f, (-A[i], -B[i]), (0, 1))
                          -np.roll(f, (A[i], B[i]), (0, 1)))*n/2
                       for i, m in enumerate(N))

        for k in range(j):
            v = waves(z, j, k)
            wedge = np.outer(v.conj(), v).imag
            assert np.max(abs(row(wedge))) < 1.e-10
            if k == 0:
                d = np.roll(v, -1)-v
                assert np.max(abs(np.outer(d.conj(), d).imag)) > 1.e-6
        v = waves(z, j)
        W = row(np.outer(v.conj(), v).imag)
        coeff = np.fft.fft2(W)[n//4, -n//8]/n**2
        target = -(np.sqrt(2)-1)*2**(5/4)*np.sqrt(n)/2
        assert abs(coeff-target) < 1.e-11
        assert np.mean(W**2) >= 2*target**2-1.e-9

        class Candidate:
            def e(self, x):
                f, g = waves(x@A, j), waves(x@B, j)
                return BASE+(f.real[..., None, None]*np.outer(I[0], A)
                             + f.imag[..., None, None]*np.outer(I[1], A)
                             + g.real[..., None, None]*np.outer(I[0], B)
                             + g.imag[..., None, None]*np.outer(I[1], B))/128

            def K(self, x, r, t):
                return np.zeros(x.shape[:-1]+(4, 4))

            def phi(self, x, t):
                return np.zeros(x.shape[:-1])

            def y(self, x, t):
                return np.zeros(x.shape)

        ge, gk, gp, gy = site_rows(Candidate(), pts, 1/n, ETA, (0, 15))
        assert max(np.max(abs(y)) for y in [ge, gp, gy]) < 1.e-8
        ij = np.rint(n*np.stack([pts@A, pts@B])).astype(int) % n
        expected = np.zeros_like(gk)
        expected[:, :, 3, 2, 3] = -W[tuple(ij)]/(2*128**2)
        expected -= np.swapaxes(expected.copy(), -1, -2)
        assert np.max(abs(gk/n-expected)) < 1.e-9
        assert np.max(abs(waves(pts@A, j)-waves(pts@A, j+1))) < 1.e-10
    print("All diagonal pairs vanish, adjacent modes survive. Two sensors, original rows and FFT at 4 levels")


if __name__ == "__main__":
    transfer_symbols()
    signs()
    discrete_filters()
    diagonal()
