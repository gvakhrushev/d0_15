"""C8. Stored transverse spikes and the passive ten components of a general first jet."""
from itertools import product

import numpy as np
import sympy as sp

from check import ETA, G, SKEW, site_rows, symbol
from mixer import first
from turns import Model, formula


def bump_terms(y, j, m):
    """Heights on grid j. Positions on a unit circle, distances in grid nodes."""
    step = 2**(j-m)
    d = abs((y % (2*step))-step)
    k = 2**(j-1)+step
    z = abs(y-k)
    b = np.minimum(z, 2**j-z)
    width = 2.**(j-3*m)
    return np.maximum(0., 1-d/width)+2.**(m/4)*np.maximum(0., 1-b/width)


def pulse(x, y, j):
    ans = np.zeros_like(x, dtype=float)
    for m in range(2, j+1):
        k = 2**(j+1-m)
        ans += 2.**(-m)*bump_terms(y, j, m)*np.cos(2*np.pi*(x % k)/k)
    return ans


def probes():
    for j in range(3, 12):
        n = 2**j
        i, k = np.arange(n)[:, None], np.arange(n)[None, :]
        arr = pulse(np.broadcast_to(i, (n, n)), k, j)
        ref = pulse(np.broadcast_to(2*i, (n, n)), 2*k, j+1)
        assert np.max(abs(arr-ref)) < 2e-15
        val = n*(np.roll(arr, -1, axis=0)-arr)
        high = (val*(-1)**i).mean(0)
        assert np.max(abs(high+2*bump_terms(k[0], j, j))) < 5e-12
        assert np.max(abs(high)) >= 1.99*(1+2**(j/4))
        gap = np.mean((np.roll(val, -1, axis=0)-val)**2)
        assert gap >= 7.99999
        if j in (4, 8, 11):
            print(f"j={j}: max high {abs(high).max():.6f}, "
                  f"L4 {np.mean(val**4)**.25:.6f}, squared difference {gap:.6f}")


class Changed(Model):
    def raw_e(self, x):
        a = super().raw_e(x)
        t = np.rint(x[..., :2]/self.h).astype(int)
        p = pulse(t[..., 0], t[..., 1], self.j)
        a[..., 1] += p[..., None]*(self.frame@np.array([0., 0., 1., 0.]))/16
        return a


def row_check():
    for j in (3, 4):
        f = Changed(j)
        n = 2**j
        x = f.h*np.array([(*u, 0) for u in product(range(n), repeat=3)])
        z = []
        for i in range(0, len(x), 80):
            ge = site_rows(f, x[i:i+80], f.h, ETA, (0, 15))[0]
            z.append(ge[..., 0])
        row = (np.concatenate(z)*f.e(x)[..., 0]).sum(-1)
        assert np.max(abs(row-formula(x, j))) < 1e-10
        assert np.max(abs(f.e(x)-Model(j).e(x))) > 1e-2
        print(f"j={j}, retained row with changed column at {len(x)} sites, "
              f"mean {row.mean():.8e}")


def stationary():
    e = sp.eye(4)
    for g in (G, sp.diag(-2, -3, -5, 7)):
        b = symbol(g, [0]*4)[17:, 1:].inv()
        theta = g[:, 3]
        checked = 0
        for i in range(3):
            q = e[:, i]
            out = -b*first(q).T
            for t in range(17):
                x = out[:, t]
                grad = q if t == 16 else sp.zeros(4, 1)
                assert g*x[24:, :] == 4*grad
                a = sp.eye(17)[:16, t].reshape(4, 4)
                z = (a.T*g+g*a)[:, 3]
                dtheta = q*z.T-z*q.T
                k3 = sum((x[j+18]*M for j, M in enumerate(SKEW)), sp.zeros(4))
                assert g*k3*g == -dtheta/2+theta*grad.T-grad*theta.T
                checked += 1
        print(f"passive entry {g[3, 3]}: {checked} exact jets, including all spatial shears")


if __name__ == "__main__":
    stationary()
    probes()
    row_check()
