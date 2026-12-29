"""C8. Alternating amplitudes, exact checks of fibre, concentration and return weights."""
from fractions import Fraction as F
from itertools import product
import numpy as np
import sympy as sp
from check import BASE, ETA, site_rows
from unequal import A, B, C, N


def slope(j):
    # Switch after lengths with ratios tending to infinity.
    r, next_boundary = 1, 4
    while j >= next_boundary:
        r = 4-r
        next_boundary *= next_boundary
    return r


def powers(length):
    f, g = [0], [0]
    for j in range(length):
        s = slope(j)
        f.append(f[-1]+s)
        g.append(g[-1]+4-s)
    return f, g


def exact_switch():
    f, g = powers(65536)
    assert all(f[j]+g[j] == 4*j for j in range(len(f)))
    for j in [4, 16, 256, 65536]:
        print("End of block", j, "effective exponents", F(f[j], 4*j), F(g[j], 4*j))
    assert min(f[65536], g[65536]) < (1+.01)*65536
    assert min(f[256], g[256]) < 1.12*256
    for j in range(3, 39):
        n, p = 2**j, 2**(j-2)
        matches = [(u, k) for u in [-1, 1] for k in range(j-1) if u*2**k % n == p]
        assert matches == [(1, j-2)]
        assert F(1, 4)*F(1, 2**((f[j-2]+g[j-2])//4)) == F(1, n)
    # Each of the two individual groups is subcritical along infinitely many blocks.
    # The product stays on the critical line at every scale.
    print("Integer exponents: exact compensation through j=65536; unique labels at 3..38")


def profiles(x, j):
    u, v = powers(j)
    f, g, r = (np.zeros(x.shape[:-1]) for _ in range(3))
    for m in range(j-1):
        f += 2.**(-u[m]/4)*np.sin(2*np.pi*2**m*(x@A))
        g += 2.**(-v[m]/4)*np.sin(2*np.pi*2**m*(x@B))
        r += (2.**(-max(u[m], v[m])/4)*np.sin(2*np.pi*2**m*(x@C))
              * np.cos(2*np.pi*2**(m//4)*(x@A)))
    return f, g, r


def rows():
    rng = np.random.default_rng(7778)
    J = np.eye(4)

    class State:
        def e(self, x):
            f, g, r = profiles(x, j)
            return BASE+(f[..., None, None]*np.outer(J[0], A)
                         + g[..., None, None]*np.outer(J[1], B)
                         + r[..., None, None]*np.outer(J[2], C))/128

        def K(self, p, r, a):
            return np.zeros(p.shape[:-1]+(4, 4))

        def phi(self, p, a):
            return np.zeros(p.shape[:-1])

        def y(self, p, a):
            return np.zeros(p.shape)

    for j in (4, 5, 8, 10):
        n, h = 2**j, 2.**(-j)
        x = h*rng.integers(0, n, size=(5, 4))
        for old, new in zip(profiles(x, j), profiles(x, j+1)):
            assert np.max(abs(old-new)) < 1.e-11
        k = h*site_rows(State(), x, h, ETA, (0, 15))[1]
        def fg(y):
            f, g, _ = profiles(y, j)
            return f*g

        w = sum(nx*(fg(x+h*J[i])-fg(x-h*J[i]))/(2*h) for i, nx in enumerate(N))
        assert np.max(abs(k[:, :, 3, 2, 3]+w/(2*128**2))) < 1.e-9
        assert np.max(abs(w)) > .1

    # The torus average reduces exactly to its two independent coordinates.
    f, g = powers(12)
    for j in (4, 5, 7, 9):
        n, p = 2**j, 2**(j-2)
        x = np.arange(n)/n
        def series(scale):
            return sum(2.**(-scale[m]/4)*np.sin(2*np.pi*2**m*x) for m in range(j-1))
        fg = np.outer(series(f), series(g))
        w = np.zeros_like(fg)
        for i in range(3):
            step = A[i], B[i]
            w += N[i]*n/2*(np.roll(fg, tuple(-v for v in step), (0, 1))
                           -np.roll(fg, step, (0, 1)))
        assert abs(np.fft.fft2(w)[p, p]/n**2-2j) < 1.e-10
        assert np.mean(w*w) >= 8-1.e-9
    print("Two sensors, direct passive row with third wave and full two-coordinate FFT: bound 8")


def repeat():
    # Why one return ratio need not detect the original combination.
    q = sp.Matrix([F(1, 2), F(1, 3), 1, F(1, 2), 0])
    x = sp.Matrix([1, 0, -F(1, 2), 0, 0])
    assert q.dot(x) == 0 and sum(x[:4]) != 0
    T = sp.Matrix(3, 5, lambda i, j: q[j]**(i+1))
    assert T.rank() == 3
    assert T.col_join(sp.Matrix([[1, 1, 1, 1, 0]])).rank() == 3
    assert T.col_join(sp.Matrix([[1, 1, 1, 1, 1]])).rank() == 4
    # Check the transfer of one increment through the correlation.
    rng = np.random.default_rng(791)
    for n, step in product((17, 41, 64), (1, 3, -6)):
        f, g = rng.integers(-13, 14, (2, n))
        def corr(a, b):
            return np.array([a@np.roll(b, k) for k in range(n)])
        v = corr(f, g)
        assert np.array_equal(np.roll(v, -2*step)-2*np.roll(v, -step)+v,
                              corr(np.roll(f, -step)-f, np.roll(g, step)-g))
    print("One return can miss a group; powers restore the active sum; correlation identity exact")


if __name__ == "__main__":
    exact_switch()
    rows()
    repeat()
