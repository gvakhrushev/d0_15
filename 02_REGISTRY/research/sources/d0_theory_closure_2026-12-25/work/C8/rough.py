"""C8. A rough oblique background with stored point peaks, (341)-(353)."""

from itertools import product

import numpy as np
import sympy as sp

from check import BASE, ETA, site_rows

I = np.eye(4)
A = np.outer(I[2], I[1]) - np.outer(I[1], I[2])
a = np.array([1., 1., 0., 0.])
w = I[0]+I[1]
assert (A@BASE[:, 3] == 0).all() and (A.T@ETA+ETA@A == 0).all()
assert w@ETA@BASE[:, 3] != 0 and np.linalg.norm(A@w) != 0


def turns(t):
    return I+np.sin(t)[..., None, None]*A+(1-np.cos(t))[..., None, None]*(A@A)


def levels(j, x):
    u = x[..., :3]
    t, f = np.zeros(u.shape[:-1]), np.zeros(u.shape[:-1])
    for m in range(1, j+1):
        radius = 2.**(-3*m-2)

        def layer(k):
            d = 2.**(-k)
            return np.maximum(0., 1-abs(u-d*np.rint(u/d))/radius).prod(-1)

        t += (layer(m)-layer(m-1))*2.**(-m)
        s = (2.**(m-1))*(x@a)
        f += 2.**(-(m-1)/4)*abs(s-np.rint(s))
    return t/4, BASE+(f/16)[..., None, None]*np.outer(w, a)


class Grid:
    def __init__(self, j, linear=False, frozen=None):
        self.j, self.linear, self.frozen = j, linear, frozen

    def data(self, p):
        t, F = levels(self.j, p)
        return (t if self.frozen is None else np.full_like(t, self.frozen)), F

    def e(self, p):
        t, F = self.data(p)
        return (I+t[..., None, None]*A if self.linear else turns(t))@F

    def K(self, p, r, sector):
        offset = (2.**(-self.j-1))*I[r]
        u, v = self.data(p-offset)[0], self.data(p+offset)[0]
        return (2*np.tan((u-v)/2))[..., None, None]*A

    def y(self, p, sector):
        return np.zeros(p.shape[:-1]+(4,))

    def phi(self, p, sector):
        return np.zeros(p.shape[:-1])


def cay(K):
    return np.linalg.solve(I-K/2, I+K/2)


def loops():
    for j in (4, 6, 8):
        h = 2.**(-j)
        mid = np.array([.5, 0., 0., 0.])
        nodes = np.concatenate((h*I[:3], mid[None], mid+h*I[:3], mid+2*h*I[:3]))
        rg, lg = Grid(j), Grid(j, True)
        for grid in (rg, Grid(j, True, .125), Grid(j, False, .125)):
            derivatives = site_rows(grid, nodes, h, ETA, (0, 15))
            assert all(np.isfinite(row).all() and np.max(abs(row)) < 1.e-8
                       for row in derivatives)
        ge, gk, gp, gy = site_rows(lg, nodes, h, ETA, (0, 15))
        assert np.isfinite(gk).all() and np.max(abs(gk*h)) > 1.e-6
        assert np.max(abs(gk[0]-gk[1])) < 1.e-9
        for grid in (rg, lg):
            finer = Grid(j+1, grid.linear)
            assert np.array_equal(grid.e(nodes), finer.e(nodes))
            for r in range(4):
                z = h*I[r]
                big = cay(grid.K(nodes+z/2, r, 0))
                left = cay(finer.K(nodes+z/4, r, 0))
                right = cay(finer.K(nodes+3*z/4, r, 0))
                assert np.max(abs(big-left@right)) < 1.e-14
        t, F = rg.data(nodes)
        G = np.swapaxes(F, -1, -2)@ETA@F
        B = np.swapaxes(F, -1, -2)@A.T@ETA@A@F
        for grid in (rg, lg):
            E = grid.e(nodes)
            expected = G+int(grid.linear)*(t*t)[..., None, None]*B
            assert np.max(abs(np.swapaxes(E, -1, -2)@ETA@E-expected)) < 1.e-14
        assert np.min(np.linalg.norm(B, axis=(1, 2))) > .1
        print("j", j, "two sectors: rotation & frozen rows zero, linear trial fails, storage and metrics checked")


def exact():
    t, r = sp.symbols("t r", real=True)
    k = sp.symbols("k", integer=True, positive=True)
    c = 2*sp.summation(7*(2**k-1)**2/8**(k+1), (k, 1, sp.oo))
    assert c == sp.Rational(5, 6)
    gen = sp.Matrix(A).applyfunc(int)
    metric = sp.diag(1, -1, -1, -1)
    F = sp.Matrix(4, 4, sp.symbols("e:16"))
    lin = (sp.eye(4)+t*gen)*F
    rot = (sp.eye(4)+sp.sin(t)*gen+(1-sp.cos(t))*gen**2)*F
    assert (rot-lin).subs(t, 0).is_zero_matrix
    assert (rot-lin).diff(t).subs(t, 0).is_zero_matrix
    assert (rot.T*metric*rot-F.T*metric*F).applyfunc(sp.trigsimp).is_zero_matrix
    B = F.T*gen.T*metric*gen*F
    assert (lin.T*metric*lin-F.T*metric*F-t*t*B).applyfunc(sp.expand).is_zero_matrix
    assert (lin.T*metric*lin).diff(t).subs(t, 0).applyfunc(sp.expand).is_zero_matrix
    assert c*4*t**2*B[0, 0].subs({F[1, 0]: r, F[2, 0]: 0})**2 == sp.Rational(10, 3)*t*t*r**4
    print("exact: rotation and linear trial agree to first order, extra squares 5/6 and 10/3")

    d = sp.Matrix(sp.symbols("d:3"))
    h = sp.Symbol("h")
    mean_fine = [h*d.dot(sp.Matrix(z)+sp.ones(3, 1)/2)/2 for z in product(range(2), repeat=3)]
    mean_coarse = h*sum(d)/2
    assert sp.expand(sum(mean_fine)/8-mean_coarse) == 0
    assert sp.expand((mean_fine[0]-mean_coarse)/h+sum(d)/4) == 0
    old, value = sp.symbols("old value")
    R, Rfine = old-value*mean_coarse, old-value*mean_fine[0]
    assert sp.expand((R-Rfine)/h+value*sum(d)/4) == 0
    print("exact: all eight child means, old-corner drift -sum(d)/4, R storage sign")


if __name__ == "__main__":
    exact()
    loops()
