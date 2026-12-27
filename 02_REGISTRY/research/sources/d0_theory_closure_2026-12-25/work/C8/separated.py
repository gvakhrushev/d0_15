"""C8. The separated pair, exact derivative at a line, and two limits."""
from itertools import combinations

import mpmath as mp
import numpy as np
import sympy as sp

from angle import AMP, Grid, coefficient
from check import ETA, G, site_rows, symbol
from mixer import directions


def two_branches(alpha, beta, m, n, j):
    # First consecutive pair of harmonics for f and p.
    def cube(j, s, scale):
        x = mp.pi*mp.power(2, s-j)
        a = 2*mp.sin(x)*mp.power(2, -s*scale)
        b = 2*mp.sin(x/2)*mp.power(2, -(s-1)*scale)
        return 3*a*b*b/4

    return 2*mp.mpf(AMP)**3/12*mp.power(2, 2*j)*cube(j, m, alpha)*cube(j, n, beta)


def moments():
    mp.mp.dps = 60
    r = mp.mpf(1)/6
    f = 3*mp.sqrt(2)*(2**(1+r)*mp.sin(mp.pi/8))**2/4
    p = 3*2*mp.pi*(2*mp.pi*2**(r-1))**2/4
    limit = 2*mp.mpf(AMP)**3*f*p/48
    for size in [1, 10, 100, 1000]:
        m, n = 5*size, 3*size
        first = two_branches(r, r, m, n, m+2)
        gap = two_branches(r, r, m, n, 2*m)
        if size >= 10:
            assert abs(first/limit-1) < mp.mpf("1e-10")
        assert gap < 2**(-4*mp.mpf(m))
        print("pair", m, n, "leading cubic:", mp.nstr(first, 10), mp.nstr(gap, 6))
    print("positive subsequential limit for c=2:", mp.nstr(limit, 12))


def exact_transversal():
    from mixer import first
    lower_inv = symbol(G, [0]*4)[17:, 1:].inv()
    gi = G.inv()
    D = [sp.Matrix([*v, 0]) for v in directions]
    L = [first(a)[:16, :] for a in D]
    E = [x*lower_inv*x.T for x in L]
    count = 0
    for i, j in combinations(range(len(D)), 2):
        cross = L[i]*lower_inv*L[j].T
        derivative = cross+cross.T
        for u, v in ((i, j), (j, i)):
            M = (gi*D[v]*D[u].T).reshape(16, 1)
            tangent = (gi*D[v]*D[v].T).reshape(16, 1)
            assert (E[u]*M).is_zero_matrix
            result = derivative*M
            assert result == -E[u]*tangent and not result.is_zero_matrix
            count += 1
    print(count, "ordered pairs: zero on the line, nonzero derivative, exact")


def frequencies():
    # Nonprimitive pairs included. Representatives are half-open residues.
    total = 0
    for m, n in ((5, 5), (5, 3), (15, 5)):
        j = m+4
        half = 2**(j-1)
        vals = np.array([0]+[sign*2**i for i in range(j) for sign in (-1, 1)])
        u, v = np.meshgrid(vals-2**m, vals-2**n)
        other = (u != 0) | (v != 0)
        for a, b in combinations(directions, 2):
            for d, e in ((a, b), (b, a)):
                delta = u[other, None]*d+v[other, None]*e
                reduced = (delta+half) % (2*half)-half
                assert np.min(np.max(abs(reduced), axis=1)) >= 2**(n-2)
                total += 1
    print(total, "frequency separations including the last grid index")


class Example(Grid):
    def angle(self, p):
        def f(x, k):
            return sum(2**(-i/6)*np.sin(2*np.pi*2**i*x) for i in (k-1, k))
        modulation = np.cbrt(1+np.sin(2*np.pi*p[..., 2])/16)
        return AMP*f(p[..., 0], 5)*f(p[..., 1], 3)*modulation


def grid_rows():
    for j in (7, 10):
        g = Example(j, boosted=True)
        h = g.h
        x = h*np.array([[0, 0, 0, 0], [3, 2, 1, 0], [5, 7, -2, 0], [1, 1, 4, 0]])
        e = site_rows(g, x, h, ETA, (0, 15))[0]
        exact = np.zeros(len(x))
        for i in (-1, 1):
            for k in (-1, 1):
                u, v = i*h*np.eye(4)[0], k*h*np.eye(4)[1]
                arg = g.angle(x+u+v)-g.angle(x+u)-g.angle(x+v)+g.angle(x)
                exact -= coefficient()*i*k*np.sin(arg)/(8*h*h)
        assert np.max(abs(e[:, :, 2]@g.E[:, 2]-exact)) < 1e-8
        r = np.arange(2**j)*h
        x0 = r[:, None, None]*np.eye(4)[0]+r[None, :, None]*np.eye(4)[1]
        t = g.angle(x0)
        d = np.roll(np.roll(t, -1, 0), -1, 1)-np.roll(t, -1, 0)-np.roll(t, -1, 1)+t
        actual = -coefficient()*np.mean(np.sin(d)-d)/(2*h*h)
        cubic = float(two_branches(1/6, 1/6, 5, 3, j))
        assert 0.995 < actual/cubic < 1.00001
    print("first pair, j=7,10: both sectors and both period means at x2=0")


if __name__ == "__main__":
    exact_transversal()
    frequencies()
    grid_rows()
    moments()
