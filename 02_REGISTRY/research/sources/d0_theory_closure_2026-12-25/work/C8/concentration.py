"""C8. A signed mean on a plane, and a compensating length on the same planes."""
from itertools import product

import numpy as np
import sympy as sp

from angle import modulation, third, wave
from check import ETA, site_rows
from turns import A1, A2, C, D0, EPS, Model, S, area, direction, rotation, theta


A = B = 1/6
GAMMA = A+B


def centered(t):
    return (t+.5) % 1-.5


def cusp(t):
    s = centered(t)
    return np.sign(s)*abs(s)**A*(1-2*abs(s))


def correction(x, j):
    n = np.rint(x[..., :3]*2**j).astype(np.int64)
    r = 4*n[..., 2]+n[..., 0]
    y = abs(centered(x[..., 1]))
    f = np.zeros_like(y)
    for m in range(2, j+1):
        period = 2**(j+2-m)
        cut = np.maximum(0., 1-2**m*y)
        f += 2**(-m*GAMMA)*cut*np.sin(2*np.pi*(r % period)/period)
    return f


def params(x, j):
    return 1/7+EPS*modulation(x[..., 0], j)*cusp(x[..., 1]), -1/8+EPS*wave(x[..., 2], B, j)


class Plane(Model):
    def raw_e(self, x):
        z = np.broadcast_to(np.eye(4), x.shape+(4,)).copy()
        z[..., 0, :] = [1/8, -1/10, 1/16, 1.]
        z[..., 1:, 0] = direction(*params(x, self.j))@S
        z[..., 1:, 1] = (S@A1)*(1+correction(x, self.j)[..., None]/16)
        z[..., 1:, 2] = S@A2
        z[..., 1:, 3] = 0
        return self.frame@z

    def P(self, x, i):
        if i not in (1, 2):
            return np.broadcast_to(np.eye(3), x.shape[:-1]+(3, 3))
        y = x+self.h*np.eye(4)[i]
        return rotation(A2 if i == 1 else A1,
                        direction(*params(y, self.j)), direction(*params(x, self.j)))


def formula(x, j, linear=False):
    def z(y):
        return theta(*params(y, j))
    d = np.zeros(len(x))
    for s, t in product((-1, 1), repeat=2):
        e, f = 2.**(-j)*np.diag([0, s, t, 0])[1:3]
        h = z(x+e+f)-z(x+e)-z(x+f)+z(x)
        d += s*t*(h if linear else np.sin(h))
    return 2.*d*4**j/8


def original_rows():
    for j in (3, 4, 8):
        f, g = Plane(j), Plane(j+1)
        n = 2**j
        xyz = product(range(n), repeat=3) if j < 5 else product((0, 1), (0, 1, -1), (0, 5))
        x = f.h*np.array([(*u, 0) for u in xyz])
        assert np.max(abs(f.e(x)-g.e(x))) < 1e-14
        for i in range(3):
            p = g.P(x, i)@g.P(x+g.h*np.eye(4)[i], i)
            assert np.max(abs(f.P(x, i)-p)) < 3e-14
        z = []
        for i in range(0, len(x), 80):
            ge = site_rows(f, x[i:i+80], f.h, ETA, (0, 15))[0]
            z.append(ge[..., 0])
        actual = (np.concatenate(z)*f.e(x)[..., 0]).sum(-1)
        assert np.max(abs(actual-formula(x, j))) < 1e-9
        print(f"j={j} stored and tested on {len(x)} sites", end="")
        if j < 5:
            assert abs(formula(x, j, True).mean()) < 1e-11
            print(f", signed mean {actual.mean():.8e}")
        else:
            print()


def mean():
    # Exact grids. Each orientation has the same signed average.
    for j in range(4, 9):
        n = 2**j
        y = np.arange(n)/n
        q = -1/8+EPS*wave(y, B, j)[None, :]
        g = cusp(y)[:, None]
        remainder = 0.
        unsigned = 0.
        line = 0.
        for l in modulation(y, j):
            t = theta(1/7+EPS*l*g, q)
            d1 = np.roll(t, -1, axis=0)-t
            h = np.roll(d1, -1, axis=1)-d1
            assert np.max(abs(h)) < .1
            u = h*h
            remainder += (u*h*(-1/6+u*(1/120+u*(-1/5040+u/362880)))).sum()/n
            unsigned += (abs(h)**3).sum()/n
            line += (abs(h[[0, -1]])**3).sum()/n
        assert remainder < 0
        print(f"j={j} signed mean {remainder:.8e}, |angle|^3/h^2 {unsigned:.8e}, "
              f"fraction next to plane {line/unsigned:.5f}")
    # Diagnostics only. Bounds and signs of limits use the series.
    k = np.arange(1 << 18)
    m = 2*np.sum(((k+1)**A-k**A)**3)
    q = -1/8+EPS*wave(k/len(k), B, 18)
    integral = np.mean((D0/area(1/7, q)**3)**3)
    limit = -EPS**6/6*m*third(B, 50)*integral
    print(f"estimated limit {limit:.8e}, spatial third moment {m:.8f}")


def compensator():
    for j in (4, 6, 8, 10):
        n = 2**j
        x = np.zeros((n, 4))
        x[:, 2] = np.arange(n)/n
        # One transverse slice. On the plane the lower bound works for every x_0.
        for u in (0, 1, 15):
            x[:, 0] = u/n
            f = correction(x, j)
            df = np.roll(f, -1)-f
            c = np.fft.fft(df)[n//4]/n
            assert abs(abs(c)-2**(-GAMMA*(j-2))/np.sqrt(2)) < 2e-14
        # On the whole grid r = 4*n_2+n_0 attains 4*n values uniformly.
        # Use 4 representatives of the x_0 residue per x_2.
        x = np.zeros((n, n, 4))
        x[..., 1] = np.arange(n)[:, None]/n
        x[..., 2] = np.arange(n)[None, :]/n
        mass = 0.
        near = 0.
        for u in range(4):
            x[..., 0] = u/n
            f = correction(x, j)
            d = abs(np.roll(f, -1, axis=1)-f)**3
            mass += d.sum()/4
            near += d[0].sum()/4
        assert mass >= near >= 2**(2-1.5)-1e-11
        print(f"j={j} |increment|^3/h^2 {mass:.7f}, fraction on plane {near/mass:.5f}")


def determinant():
    # z_j are scalar products against the actual three spatial columns.
    unit = sp.Matrix([[1, sp.Rational(1, 7), sp.Rational(-1, 8)],
                      [sp.Rational(1, 7), 1, sp.Rational(3, 5)],
                      [sp.Rational(-1, 8), sp.Rational(3, 5), 1]])
    length = sp.diag(2, 3, 5)
    for gram in (unit, length*unit*length):
        e = sp.eye(4)
        w = gram.inv()*e[:3, :]
        z = e[:3, :]
        c = (1, sp.Rational(4, 5), sp.Rational(1, 2), 1)
        values = []
        for sign in (-1, 1):
            v = (0, sign*sp.Rational(4, 5), 1)
            m = sp.zeros(4)
            for i in (1, 2):
                m[i-1, :] = v[i]*(z[0, :]-gram[0, i]/gram[i, i]*z[i, :])
                t = (c[i]-sum(c))*e[3, :]
                for a in range(3):
                    t += (c[i]-c[a])*v[a]*w[a, :]
                m[i+1, :] = t
            values.append(m.det())
        assert all(values)
        print(f"exact determinants, S00={gram[0, 0]}: {values}")


if __name__ == "__main__":
    determinant()
    original_rows()
    mean()
    compensator()
