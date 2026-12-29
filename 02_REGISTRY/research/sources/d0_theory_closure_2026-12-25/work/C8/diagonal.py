"""C8. Compare two stored realizations of exactly the same diagonal cusp."""
from itertools import product

import numpy as np
import sympy as sp

from check import ETA, G, site_rows, symbol
from mixer import first
from turns import S


GAMMA = 1/3
EPS = 1/16


def profile(t):
    u = abs((t+.5) % 1-.5)
    return EPS*u**GAMMA*(1-2*u)


def gram_frame(a, i):
    j, k = [r for r in range(3) if r != i]
    normalize = lambda x: x/np.linalg.norm(x, axis=-1)[..., None]
    u = normalize(a[..., j])
    w = normalize(np.cross(u, a[..., k]))
    return np.stack((u, np.cross(w, u), w), -1)


def zeta(f):
    # Columns [e0 + f e1, (1+f)e1, e2 + f e1] in the positive spatial basis.
    return np.pi/2-np.arctan(f/np.sqrt(1+f*f))


class Diagonal:
    def __init__(self, j, reference):
        self.h, self.n, self.reference = 2.**(-j), 2**j, reference
        self.frame = np.eye(4)
        self.frame[:2, :2] = [[5/4, 3/4], [3/4, 5/4]]
        a = np.broadcast_to(np.eye(3), (self.n, 3, 3)).copy()
        t = np.arange(self.n)*self.h
        a[:, 1, :] += profile(t)[:, None]
        self.scale = np.linalg.norm(a[..., 0], axis=1)
        e = np.zeros((self.n, 4, 4))
        e[:, 0, :] = [1/8, -1/10, 1/16, 1.]
        e[:, 1:, :3] = S@a
        self.table = self.frame@e
        self.conn = np.zeros((self.n, 4, 4, 4))
        self.rot = np.broadcast_to(np.eye(3), (self.n, 4, 3, 3)).copy()
        if reference:
            for i in range(3):
                b = gram_frame(a, i)
                p = b@np.roll(b, -1, axis=0).swapaxes(1, 2)
                self.rot[:, i] = p
                k = np.zeros((self.n, 4, 4))
                k[:, 1:, 1:] = 2*S@(p-np.eye(3))@np.linalg.inv(p+np.eye(3))@S
                self.conn[:, i] = self.frame@k@np.linalg.inv(self.frame)

    def index(self, x):
        return np.rint(x[..., :3].sum(-1)*self.n).astype(int) % self.n

    def e(self, x):
        return self.table[self.index(x)]

    def K(self, x, r, a):
        return self.conn[self.index(x-self.h*np.eye(4)[r]/2), r]

    def phi(self, x, a):
        return np.zeros(x.shape[:-1])

    def y(self, x, a):
        return np.zeros_like(x)


def row(t, h):
    f = lambda x: zeta(profile(x))
    val = 0.
    for s, u in product((-1, 1), repeat=2):
        k = f(t+h*(s+u))-f(t+h*s)-f(t+h*u)+f(t)
        val = val+s*u*np.sin(k)
    return val/(4*h*h)


def physical():
    for j in (4, 6, 8):
        m = Diagonal(j, False)
        g, g2 = Diagonal(j, True), Diagonal(j+1, True)
        x = np.arange(m.n)[:, None]*m.h*np.eye(4)[0]
        assert np.array_equal(m.e(x), g.e(x)) and np.array_equal(g.e(x), g2.e(x))
        assert np.max(abs(g.rot-g2.rot[::2]@g2.rot[1::2])) < 3e-15
        high = 0.
        z = []
        for i in range(0, len(x), 64):
            y = x[i:i+64]
            for a in site_rows(m, y, m.h, ETA, (0, 15)):
                assert np.isfinite(a).all()
                high = max(high, np.max(abs(a)))
            ge = site_rows(g, y, g.h, ETA, (0, 15))[0]
            z.append(ge[..., 0])
        assert high < 2e-10
        actual = (np.concatenate(z)*g.table[..., 0]).sum(-1)/g.scale
        assert np.max(abs(actual-row(x[:, 0], m.h))) < 1e-9
        assert actual.mean() > 0
        print(f"j={j} all {m.n} phases: identity 74 rows < 2e-10, "
              f"reference signed mean {actual.mean():.8e}")


def average():
    for j in (5, 8, 11, 14, 17):
        n = 2**j
        t = np.arange(n)/n
        a = zeta(profile(t))
        d = np.roll(a, -1)-2*a+np.roll(a, 1)
        assert abs(d).max() < .1
        u = d*d
        # Four signed translates of the same second difference, linear mean zero.
        val = n*np.sum(d*u*(-1/6+u*(1/120+u*(-1/5040+u/362880))))
        print(f"j={j} reference signed mean {val:.8e}")
    i = np.arange(1, 1 << 15)
    limit = 8+2*np.sum(((i+1)**GAMMA-2*i**GAMMA+(i-1)**GAMMA)**3)
    print(f"estimated coefficient {limit:.8f}, limit {EPS**3*limit/6:.8e}")


def transverse_test():
    e = sp.eye(4)
    for g in (G, sp.diag(-2, -3, -5, 7)):
        inv = symbol(g, [0]*4)[17:, 1:].inv()
        count = 0
        for v in product((-1, 0, 1), repeat=3):
            if v <= (0, 0, 0):
                continue
            l = sp.Matrix((*v, 0))
            p = next(i for i in range(3) if v[i])
            b = e[:, p]
            assert l.dot(b) == 1
            w = sp.Matrix.hstack(*(e[:, i]-l[i]*b for i in range(4) if i != p))
            r = sp.Matrix.hstack(b, w).inv()[1:, :]
            # Six deformations supported on the three transverse columns.
            cols = []
            for s in range(3):
                for t in range(s, 3):
                    m = (sp.eye(3)[:, s]*sp.eye(3)[t, :])
                    a = g.inv()*r.T*((m+m.T)/2)*r
                    assert w.T*(a.T*g+g*a)*w == m+m.T
                    cols.append(sp.Matrix([*a, 0]))
            cols.append(sp.eye(17)[:, 16])
            h = sp.Matrix.hstack(*cols)
            tests = h.T*first(l)
            assert (tests*inv*tests.T).det() != 0
            count += 1
        print(f"passive metric {g[3, 3]}: {count} exact transverse tests, rank 7")


if __name__ == "__main__":
    transverse_test()
    physical()
    average()
