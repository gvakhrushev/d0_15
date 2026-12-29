"""C8. The actual frame variation of one stored dyadic angle."""
from itertools import product

import numpy as np

from check import ETA, site_rows


E = np.array([[1/8, -1/10, 1/16, 1.], [-1., 1/8, 0., 0.],
              [1/4, 1., 0., 0.], [1/12, -1/9, 1., 0.]])
U = np.zeros((4, 4))
U[1, 2], U[2, 1] = 1., -1.
A, B = 1/4, 5/12
AMP = 1/64


def rot(t):
    return (np.eye(4)+np.sin(t)[..., None, None]*U
            +(1-np.cos(t))[..., None, None]*(U@U))


def wave(t, alpha, j):
    # All further terms vanish at dyadic sites of this grid.
    x = np.rint(t*2**j).astype(np.int64)
    return sum(2**(-alpha*m)*np.sin(2*np.pi*(x % 2**(j-m))/2**(j-m))
               for m in range(j-1))


def third(alpha, j):
    c = lambda r: 2*2**(alpha*r)*np.sin(np.pi/2**r)
    return (3/4)*sum(c(r)**2*c(r-1) for r in range(3, j+1))


def modulation(t, j):
    return np.cbrt(1+wave(t, 1/3, j)/16)


class Grid:
    def __init__(self, j, boosted=False):
        self.frame = np.eye(4)
        if boosted:
            self.frame[:2, :2] = [[5/4, 3/4], [3/4, 5/4]]
        self.U = self.frame@U@np.linalg.inv(self.frame)
        self.E = self.frame@E
        assert abs(coefficient(self.E, self.U)-2) < 1e-13
        self.j = j
        self.h = 2.**(-j)

    def angle(self, p):
        return (AMP*wave(p[..., 0], A, self.j)*wave(p[..., 1], B, self.j)
                *modulation(p[..., 2], self.j))

    def e(self, p):
        out = np.broadcast_to(E, p.shape[:-1]+E.shape).copy()
        out[..., :, 0] = rot(self.angle(p))@E[:, 0]
        return self.frame@out

    def K(self, p, r, sector):
        z = self.h*np.eye(4)[1]/2
        t = (r == 1)*(self.angle(p-z)-self.angle(p+z))
        return (2*np.tan(t/2))[..., None, None]*self.U

    def y(self, p, sector):
        return np.zeros_like(p)

    def phi(self, p, sector):
        return np.zeros(p.shape[:-1])


def coefficient(frame=E, generator=U):
    v, w = np.linalg.inv(frame)[:2]
    minor = np.linalg.det(frame)*(np.outer(v, w)-np.outer(w, v))
    return np.sum(minor*(generator@ETA))


def analytic(grid, x, linear=False):
    f, g = x[..., 0], x[..., 1]
    value = np.zeros_like(f)
    for i, k in product((-1, 1), repeat=2):
        u = wave(f+i*grid.h, A, grid.j)-wave(f, A, grid.j)
        v = wave(g+k*grid.h, B, grid.j)-wave(g, B, grid.j)
        arg = AMP*modulation(x[..., 2], grid.j)*u*v
        value += i*k*(arg if linear else np.sin(arg))
    return -coefficient()*value/(8*grid.h**2)


def check_storage():
    def edge(grid, x, i):
        K = grid.K(x+grid.h*np.eye(4)[i]/2, np.array(i), 0)
        return np.linalg.solve(np.eye(4)-K/2, np.eye(4)+K/2)

    assert np.linalg.det(E) > 0 and abs(coefficient()-2) < 2e-15
    assert np.allclose(U@E[:, 2:], 0.) and np.allclose(U.T@ETA+ETA@U, 0.)
    for j in range(3, 9):
        a, b = Grid(j), Grid(j+1)
        x = a.h*np.array(list(product(range(8), range(8), [0], [0])))
        assert np.max(abs(a.e(x)-b.e(x))) < 2e-15
        for i in range(4):
            old = edge(a, x, i)
            via = edge(b, x, i)@edge(b, x+b.h*np.eye(4)[i], i)
            assert np.max(abs(old-via)) < 2e-15
        p, q = a.h*np.eye(4)[:2]
        cell = (edge(a, x, 0)@edge(a, x+p, 1)
                @np.linalg.inv(edge(a, x+q, 0))@np.linalg.inv(edge(a, x, 1)))
        mixed = a.angle(x+p+q)-a.angle(x+p)-a.angle(x+q)+a.angle(x)
        assert np.max(abs(cell-rot(-mixed))) < 2e-15
        z = a.h*np.eye(4)[2]
        other = edge(a, x, 1)@np.linalg.inv(edge(a, x+z, 1))
        assert np.max(abs(other-np.eye(4))) > 1e-9
    print("six refinements, 64 sites each: frame, products and holonomy agree")


def check_operators():
    for j in (3, 4, 5, 6, 8, 10):
        grid = Grid(j, boosted=(j % 2 == 0))
        triples = list(product(range(2**j), repeat=3)) if j <= 4 else [
            (0, 0, 0), (1, 1, 1), (3, 2, -5), (5, 3, 6), (1, -2, 3)]
        x = grid.h*np.array([[i, k, l, 0] for i, k, l in triples])
        expected = analytic(grid, x)
        parts = []
        for start in range(0, len(x), 96):
            ge, gk, gp, gy = site_rows(grid, x[start:start+96], grid.h, ETA, (0, 15))
            for v in (ge, gk, gp, gy):
                assert np.all(np.isfinite(v))
            assert np.max(abs(gp)) < 1e-9
            if not start:
                assert np.max(abs(gy)) > 1e-4
            parts.append(ge[:, :, 2]@grid.E[:, 2])
        actual = np.concatenate(parts)
        assert np.allclose(expected, actual, rtol=1e-11, atol=3e-10)
        if j <= 4:
            assert abs(analytic(grid, x, True).mean()) < 5e-13
            print(f"full 3D rows j={j}, mean={actual.mean():.10e}, "
                  f"local value at 0={actual[0]:.6f}")
        else:
            print(f"full rows j={j}, local value at 0={actual[0]:.6f}")


def check_moment():
    prefactor = coefficient()*AMP**3/12
    for j in range(3, 14):
        n = 2**j
        assert abs((modulation(np.arange(n)/n, j)**3).mean()-1) < 1e-14
        avg = []
        for alpha in [A, B]:
            samples = wave(np.arange(n)/n, alpha, j)
            d = (np.roll(samples, -1)-samples)*n**alpha
            avg.append(np.mean(d**3))
            assert abs(avg[-1]-third(alpha, j)) < 1e-11
        if j in (4, 7, 10, 13):
            print(f"j={j}, cubic contribution={prefactor*avg[0]*avg[1]:.10e}")
        if j <= 9:
            sites = np.zeros((n, n, 4))
            sites[..., :2] = np.moveaxis(np.indices((n, n)), 0, -1)/n
            a = analytic(Grid(j), sites)
            assert abs(a.mean()-prefactor*avg[0]*avg[1]) < 0.02*prefactor*avg[0]*avg[1]
    print(f"limit estimated at 50 terms: {prefactor*third(A, 50)*third(B, 50):.10e}")


if __name__ == "__main__":
    check_storage()
    check_operators()
    check_moment()
