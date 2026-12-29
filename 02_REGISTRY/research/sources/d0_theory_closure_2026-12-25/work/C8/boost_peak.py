"""Dispersed peaks. Exact finite identities in BOOST_PEAK_RU.md."""
import numpy as np
import sympy as sp

from check import G, SKEW, symbol
from boost_wave import Boost, I, ETA, P, a, rho, J13, rows


def shifts(x, i=1):
    return np.roll(x, -i)


def delta2(x):
    return shifts(x)-shifts(x, -1)


def lift(x):
    z = np.zeros(2*len(x), dtype=x.dtype)
    z[::2] = x
    return z


def halfsum2(x):
    return shifts(x)+shifts(x, -1)


def test_y():
    for j in range(3):
        p = sp.Symbol("p", real=True)
        k = [p if j == r else 0 for r in range(4)]
        B = symbol(G, k)
        for a, W in enumerate(SKEW):
            row = B[17+6*3+a, :]
            assert not any(row[1+6*t+a] for t in range(4))
            chi = (1-p*p)/(1+p*p)
            m = W*G
            predicted = m[3, :]+(chi-1)*(m[3, j]*sp.eye(4)[j, :]-m[j, j]*sp.eye(4)[3, :])
            assert not any((row[:, 25:]-predicted).applyfunc(sp.cancel))
    print("Passive component, 18 basis tests at a free axial frequency.")


def weights():
    for size in (13, 16, 19, 32):
        n = np.arange(size)
        p = (n*n+3*n+5) % 13-6
        c = shifts(p)-p
        d = 2*lift(c)
        b = halfsum2(lift(c))
        assert np.array_equal(d, 2*delta2(shifts(lift(p))))
        assert np.array_equal(b, delta2(halfsum2(shifts(lift(p)))))
        for l in range(2*size):
            y = np.arange(2*size) == l
            assert d@y == 2*(c@y[::2])
            assert b@y == c@(np.int64(y[1::2])+shifts(y[1::2], -1))
    print("Both lifts and their central primitives on even and odd periods.")


def refinement():
    for size in (11, 12, 32):
        x = np.arange(4*size)
        values = (x*x+7*x+9) % 31-15
        level = (x[::2]*5+3) % 11-5
        odd = level[1::2]
        B2 = 2*level[::2]-odd-shifts(odd, -1)
        Q = values[1::2]
        J2 = 2*level-Q-shifts(Q, -1)
        F = shifts(Q, -2)[::2]-shifts(Q, -1)[::2]
        assert np.array_equal(2*B2, shifts(F)-F+2*J2[::2]-halfsum2(J2)[::2])
    y = np.array([0, 1, 0, -1]*8)
    assert not any(halfsum2(y)[::2]) and np.linalg.norm(y) != 0
    print("Two further levels, exact difference in (1804); free odd injection control.")


def interpolation():
    # Store 2**depth times the interpolant as integers.
    x = np.zeros(65, dtype=np.int64)
    x[[0, 6, 22, 50, 63]] = [7, -4, 3, -9, 5]
    z = x
    for d in range(1, 10):
        t = np.arange(2*len(z), dtype=np.int64)
        q = (3*t*t-2*t+5) % 13-6
        adj4 = 2*q[::2]+halfsum2(q)[::2]
        w = 2*lift(z)+halfsum2(lift(z))
        assert w@q == adj4@z
        assert w@w <= 8*(z@z)
        assert sum(abs(w)) <= 4*sum(abs(z))
        base, offset = np.divmod(t, 2**d)
        assert np.array_equal(w, (2**d-offset)*x[base]+offset*shifts(x)[base])
        z = w
    print("Nine refinements of five scattered sites, exact adjoint, L1, L2, interpolation.")


def peak(n, i):
    q = np.abs(np.array(n, dtype=np.int64))
    l = np.where(q == 0, 0, np.maximum(0, i-np.log2(np.maximum(1, q & -q))))
    return np.where(q*2.**(-i) <= 2.**(-l/2), 2.**(l/4), 0.)


class Wall(Boost):
    def e(self, p):
        x = p[..., 0, None, None]
        R = I+np.sin(x)*J13+(1-np.cos(x))*(J13@J13)
        return R@Boost(self.i, 0).e(p)

    def K(self, p, r, sector):
        x = p[..., 0]-(np.asarray(r) == 0)*self.h/2
        u = peak(np.rint(x/self.h).astype(np.int64), self.i)
        return self.h*((self.amp*u*rho[r])[..., None, None]*P
                       - np.asarray(r == 0)[..., None, None]*J13)

    def y(self, p, sector):
        n = np.rint(p[..., 0]/self.h).astype(np.int64)
        return (-2*self.amp*peak(n, self.i))[..., None]*a


def moments():
    print("  i      mass   newest peak   L1 norm   L2 step")
    for i in [8, 12, 16, 20]:
        n = np.arange(-(1 << (i-2)), 1 << (i-2))
        x = n*2.**(-i)
        u = peak(n, i)
        assert np.array_equal(u, peak(2*n, i+1))
        mass = (u*u).sum()*2.**(-i)
        step = np.sqrt(((u-peak(n+1, i))**2).sum()*2.**(-i))
        core = (u[(n % 2 == 1) & (np.abs(x) <= 2.**(-i/2))]**2).sum()*2.**(-i)
        assert abs(core-1.) < 1.e-12
        print(f"{i:3}  {mass:8.5f}   {core:11.5f}  {abs(u).sum()*2.**(-i):8.5f}  {step:8.5f}")


def physical():
    print(" i  normalized errors: stored K   even part    peak angular  peak y")
    S = I-2*np.outer(a, a)
    for i in [6, 10, 14]:
        h = 2.**(-i)
        n = np.arange(-8, 9)
        x = np.zeros((len(n), 4))
        x[:, 0] = n*h
        F, F2 = Wall(i), Wall(i+1)
        assert np.array_equal(F.e(x), F2.e(x))
        assert np.array_equal(F.y(x, 0), F2.y(x, 0))
        link_error = 0.
        for r in range(4):
            def link(T, p):
                K = T.K(p+T.h*I[r]/2, r, 0)
                return np.linalg.solve(I-K/2, I+K/2)
            diff = link(F, x)-link(F2, x)@link(F2, x+F2.h*I[r])
            link_error = max(link_error, abs(diff).max()*h**(-9/4))
        assert link_error < .5
        inv = np.linalg.inv(F.e(x))
        W = inv@P@ETA@inv.swapaxes(-1, -2)
        assert abs(W[n == 0, :, 0]).max() < 1.e-12
        assert np.min(np.linalg.norm(W[n != 0, :, 0], axis=1)/abs(x[n != 0, 0])) > .5
        plus = rows(F, x)
        minus = rows(Wall(i, amp=-1), x)
        zero = rows(Wall(i, amp=0), x)
        u = peak(n, i)
        even = .5*(plus[3]+minus[3])-zero[3]
        error = abs(even-(u*u)[:, None, None]*S).max()*h**.5
        ang, y = (abs(plus[j]).max()*h**.25 for j in (4, 6))
        assert error < 5*h and min(ang, y) > .1
        print(f"{i:2}  {link_error:27.6f}  {error:10.7f}  {ang:14.6f}  {y:7.5f}")


if __name__ == "__main__":
    test_y()
    weights()
    refinement()
    interpolation()
    moments()
    physical()
