"""C8. Arbitrary continuous angle, three transverse probes and a hostile lattice."""
from itertools import product

import numpy as np
import sympy as sp

from angle import E, U, Grid, analytic, rot
from check import ETA, G, site_rows
from mixer import eliminated


def reduced_probes():
    # Work in T_E using the shear generator g a = b_1 b_0^t (kappa=1).
    q = sp.Matrix([*sp.symbols("q0:3"), 0])
    e = sp.eye(4)
    bg = sp.Matrix([[1, -3, 1, 3], [0, 1, -4, -5],
                    [0, 0, 1, 7], [0, 0, 0, 13]])
    for g in [G, sp.diag(-1, -1, -1, 1), bg.T*sp.diag(-2, -3, -5, 7)*bg]:
        assert g[3, 3] > 0
        S = g[:3, :3]-g[:3, 3]*g[3, :3]/g[3, 3]
        t = S[:, 2]
        shear = g.inv()*e[:, 1]*e[:, 0].T
        m = sp.Matrix.hstack(*(a.reshape(16, 1) for a in
                               [shear, e[:, 2]*e[:, 0].T, e[:, 2]*e[:, 1].T]))
        H = eliminated(g, q)
        assert H[:16, 16].is_zero_matrix
        C = sp.Matrix([[0, 0, 1], [0, -t[2], t[1]], [-t[2], 0, t[0]]])
        v = S.det()*m.T*H[:16, :16]*m[:, 0]
        assert (v-q[2]*C*q[:3, :]).applyfunc(sp.expand).is_zero_matrix
        assert C.det() == -t[2]**2 != 0
        print("passive entry", g[3, 3], "three probes, reduced determinant", C.det())


def cayley(x):
    return np.linalg.solve(np.eye(4)-x/2, np.eye(4)+x/2)


def inverse(x):
    return 2*(x-np.eye(4))@np.linalg.inv(x+np.eye(4))


class Perturbed:
    """Large pure increments are held fixed as t decreases. No field equations."""
    def __init__(self, n, t):
        rng = np.random.default_rng(715)
        b = (n, n, n)
        u, v, w = np.indices(b)
        col = rng.normal(size=(2, n, 4))/24
        self.frame = np.broadcast_to(E, b+(4, 4)).copy()
        chi = rng.normal(size=n)[u]/6+rng.normal(size=n)[v]/5+t*rng.normal(size=b)
        self.frame[..., 0] = (rot(chi)@(E[:, 0]+col[0, u])[..., None])[..., 0]
        self.frame[..., 1] += col[1, v]
        self.frame[..., 2] *= 1+rng.normal(size=n)[w, None]/16
        self.frame[..., 2] += rng.normal(size=n)[w, None]*E[:, 3]/15
        assert np.min(np.linalg.det(self.frame)) > 0.5
        self.n = n
        ref = np.broadcast_to(np.eye(4), b+(4, 4, 4)).copy()
        ref[..., 1, :, :] = rot(chi-np.roll(chi, -1, axis=1))
        self.k, self.val, self.ph = {}, {}, {}
        for a in (0, 15):
            x = rng.normal(size=ref.shape)/6
            residual = t*(x-x.swapaxes(-2, -1))@ETA
            self.k[a] = inverse(cayley(residual)@ref)
            self.val[a] = t*rng.normal(size=b+(4,))
            self.ph[a] = t*rng.normal(size=b)
        self.test = np.stack([(U@self.frame[..., 0, None])[..., 0],
                              np.broadcast_to(E[:, 2], b+(4,)),
                              np.broadcast_to(E[:, 2], b+(4,))], axis=-2)

    def index(self, p):
        return tuple(np.moveaxis(np.rint(p[..., :3]).astype(int) % self.n, -1, 0))

    def e(self, p):
        return self.frame[self.index(p)]

    def K(self, p, r, a):
        return self.k[a][self.index(p-np.eye(4)[r]/2)+(r,)]

    def y(self, p, a):
        return self.val[a][self.index(p)]

    def phi(self, p, a):
        return self.ph[a][self.index(p)]


def inner_test():
    n = 4
    x = np.array([(*q, 0) for q in product(range(n), repeat=3)], dtype=float)
    values = []
    for t in (0, 1/1024, 1/2048, 1/4096):
        grid = Perturbed(n, t)
        ge, gk, gp, gy = site_rows(grid, x, 1., ETA, (0, 15))
        assert all(np.isfinite(q).all() for q in (ge, gk, gp, gy))
        if not t:
            assert max(abs(q).max() for q in (ge, gk, gp, gy)) < 4e-14
            continue
        v = np.einsum("naf,nfa->na", grid.test.reshape(-1, 3, 4), ge[:, :, [0, 0, 1]])
        # A fixed horizontal probe fails to follow the reference along axis 1.
        control = ge[:, :, 0]@E[:, 1]
        values.append(np.r_[v.mean(0), control.mean()])
    a, b, c = values
    for ratio in (a/b, b/c):
        assert np.max(abs(ratio[:3]-4)) < 0.4 and abs(ratio[-1]-2) < 0.1
    print("64 sites, both sectors, halving residuals at fixed pure jumps")
    print("three ratios and control:", *(f"{v:.3f}" for v in b/c))


class Irregular(Grid):
    def angle(self, p):
        result = super().angle(p)
        for i in (0, 1):
            n = np.rint(p[..., i]*2**self.j).astype(np.int64)
            for m in range(self.j-1):
                k = 2**(self.j-m)
                result += np.sin(2*np.pi*(n % k)/k)/(32*(1+m)**2)
        return result


def unchanged():
    for j in (3, 4, 7, 10):
        q = Irregular(j, boosted=True)
        b = Grid(j)
        sites = (list(product(range(2**j), repeat=3)) if j <= 4 else
                 [(0, 0, 0), (3, -2, 1), (7, 14, -1), (-9, -11, 0)])
        x = b.h*np.array([(*u, 0) for u in sites])
        reference = analytic(b, x)
        parts = []
        for a in range(0, len(x), 96):
            ge = site_rows(q, x[a:a+96], q.h, ETA, (0, 15))[0]
            parts.append(ge[:, :, 2]@q.E[:, 2])
        row = np.concatenate(parts)
        assert np.allclose(row, reference, rtol=1e-10, atol=1e-9)
        if j <= 4:
            assert row.mean() > 0
        assert q.angle(b.h*np.eye(4)[0]) >= 1/(32*(j-1)**2)
        print("j", j, "unchanged angle row at", len(row), "sites")


if __name__ == "__main__":
    reduced_probes()
    inner_test()
    unchanged()
