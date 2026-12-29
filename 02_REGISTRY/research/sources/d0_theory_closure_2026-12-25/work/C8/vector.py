"""C8. Rotating polarizations in a single stored multiscale coframe."""
from itertools import product

import numpy as np
import sympy as sp

from check import BASE, ETA, site_rows


def sign_lines():
    """All exceptional ratios from zero components and equal moduli."""
    r = sp.Symbol("r")
    for name, k, expected in [
        ("111", [r+1, r, 1], {-1, 1, -2, -sp.Rational(1, 2)}),
        ("211", [1, r-1, -r-1], {-2, -1, 1, 2}),
    ]:
        V = sp.Matrix(3, 3, lambda i, j: k[i]**(2*j+1))
        f = sp.factor(V.det())
        roots = set(sp.solve(f, r))-{0}
        assert roots == expected
        print(name, "nonzero real ratios:", sorted(roots))


def rotating_factor():
    e1 = sp.Matrix([0, 1, 0, 0])
    e3 = sp.Matrix([0, 0, 0, 1])
    U, V = e1+sp.I*e3, e1-sp.I*e3
    assert sp.Matrix.hstack(U, V).rank() == 2
    assert sp.Matrix.hstack(U, V.conjugate()).rank() == 1
    x, y = sp.symbols("x y", real=True)
    s = sp.Matrix([sp.sin(y), sp.sin(x-y), -sp.sin(x+y), 0])
    for W in (U, V):
        assert sp.trigsimp((W.T*s)[0].subs(x, y)) == 0
        assert sp.trigsimp((W.T*s)[0].subs(x, 4*y)) == sp.sin(3*y)
    n = sp.Matrix([-2, -1, -1, 0])
    xi = sp.Matrix([1, 0, -2, 0])
    assert sp.trigsimp((s[0]*xi[2]-s[2]*xi[0]-n.dot(s)).subs(x, y)) == 0
    assert sp.trigsimp(n.dot(s).subs(x, 4*y).expand(trig=True)
                       + 2*sp.sin(y)*(1-sp.cos(4*y))) == 0
    print("211: circular pair hides the difference, sum survives, ratio 4 obstructed")


def physical_blocks():
    # In each block the two phases share a period. Check the proposed
    # correction in the actual rows both before and after its sign is flipped.
    a = np.array([0, 1, -1, 0])
    b = np.array([1, -1, -1, 0])
    I = np.eye(4)
    points = np.array([[0., 0., 0., 0.], [1., 1., 0., 0.],
                       [0., 1., 1., 0.], [.7, .4, .2, 0.]])

    class Grid:
        def e(self, p):
            t, w = p@a, p@b
            F = (np.cos(t)-1)[..., None]*I[1]-np.sin(t)[..., None]*I[3]
            B = (np.cos(w)-1)[..., None]*I[1]+np.sin(w)[..., None]*I[3]
            R = np.sin(t+w)[..., None]*I[3]
            e = I+eps*(F[..., None]*a+B[..., None]*b)+sgn*eps**2*R[..., None]*(a+b)
            return BASE@e

        def K(self, p, r, sector):
            return np.zeros(p.shape[:-1]+(4, 4))

        def y(self, p, sector):
            return np.zeros(p.shape[:-1]+(4,))

        def phi(self, p, sector):
            return np.zeros(p.shape[:-1])

    values = {}
    for sgn, eps in product((0, 1, -1), (.1, .05, .025)):
        ge, gk, gp, gy = site_rows(Grid(), points, .73, ETA, (0, 15))
        assert max(np.max(abs(z)) for z in (ge, gp, gy, gk[:, :, :3])) < 1e-10
        assert np.max(abs(gk[0]-gk[1])) < 1e-12
        values[sgn, eps] = gk[:, :, 3]
    for eps in (.1, .05):
        assert np.max(abs(values[0, eps]-4*values[0, eps/2])) < 1e-12
        assert np.max(abs(values[-1, eps]-8*values[-1, eps/2])) < 1e-12
        assert np.max(abs(values[-1, eps])) > 1e-6
        assert np.max(abs(values[1, eps])) > np.max(abs(values[0, eps]))
    print("physical blocks in both sectors: ratio 4 before, 8 after, wrong sign rejected")


def stored_series():
    # Test cross-frequency coefficient of the leading mixed term (27)
    # directly on all nested vertices. The analytic proof allows every R.
    old = None
    for j in range(6, 10):
        N = 2**j
        m = np.arange(j)
        phases = 2*np.pi*((np.arange(N)[:, None]*2**m) % N)/N
        amp = 2.**(-m/2)
        F, G = (np.cos(phases)-1)@amp, np.sin(phases)@amp
        Q = np.sin(phases)@(amp**2)
        new_samples = np.stack([F, G, Q])
        if old is not None:
            assert np.max(abs(new_samples[:, ::2]-old)) < 1e-13
        old = new_samples
        cross = F[:, None]*G[None, :]+G[:, None]*F[None, :]
        row = np.zeros_like(cross)
        for n, dt, dw in [(-2, 0, 1), (-1, 1, -1), (-1, -1, -1)]:
            row += n*(np.roll(cross, (-dt, -dw), (0, 1))
                      - np.roll(cross, (dt, dw), (0, 1)))/2
        coeff = np.fft.fft2(row)/N  # divide by N^2, multiply by h^{-1}
        p, q = 2*np.pi/16, 2*np.pi/64
        exact = -32*np.sin(q)*(1-np.cos(p))
        assert abs(coeff[N//16, N//64]-exact) < 1e-11
        print("dyadic series, j", j, "stored, coefficient at ratio 4: %.8f" % exact)


if __name__ == "__main__":
    sign_lines()
    rotating_factor()
    physical_blocks()
    stored_series()
