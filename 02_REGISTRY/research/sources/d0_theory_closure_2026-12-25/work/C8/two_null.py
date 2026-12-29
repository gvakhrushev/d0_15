"""C8. Two spatial directions in the same null line. TWO_NULL_RU.md."""
from itertools import product

import numpy as np
import sympy as sp

from curved_sign import I, ETA, rough, phase, wedge, Data
from null_row import NullData, rows
from check import G, SKEW, symbol


E = NullData(1, 0).e(np.zeros(4))
g = E.T@ETA@E
gi = np.linalg.inv(g)
r = (-g[2, 3]-np.sqrt(g[2, 3]**2-g[2, 2]*g[3, 3]))/g[2, 2]
m = r*I[2]+I[3]
k, xi = E@m, g@m
a = ETA@np.linalg.inv(E).T
J = wedge(k, a[:, 0])
curvature = -2./gi[0, 0]
d, rho, P = [], [], []
for j in (0, 1):
    v = a[:, 1-j]-gi[0, 1]/gi[j, j]*a[:, j]
    v /= np.sqrt(-v@ETA@v)
    d.append(v)
    p = xi-E.T@ETA@v
    p[j] = 0.
    rho.append(p)
    P.append(wedge(k, v))


class Two(Data):
    def __init__(self, i, lam=1, sign=(1., 1.)):
        super().__init__(i)
        self.lam = lam
        self.sign = sign

    def e(self, p):
        b = ((rough(p[..., 0], self.i)-1)[..., None]*I[0]
             + (self.lam*curvature*p[..., 0]**2)[..., None]*xi)
        return E+k[:, None]*b[..., None, :]

    def s(self, p, j):
        return self.sign[j]*phase(np.rint(p[..., j]/self.h).astype(np.int64))

    def K(self, p, r, sector):
        f = (2*self.lam*curvature*p[..., 0]*xi[r])[..., None, None]*J
        for j in (0, 1):
            f += (self.s(p, j)*rho[j][r])[..., None, None]*P[j]
        return self.h*f

    def y(self, p, sector):
        return (-2*(self.s(p, 0)+self.s(p, 1)))[..., None]*k


def exact():
    e = sp.Matrix(E).applyfunc(sp.Rational)
    mat = e.T*sp.diag(1, -1, -1, -1)*e
    c = mat.inv()
    u = (-mat[2, 3]-sp.sqrt(mat[2, 3]**2-mat[2, 2]*mat[3, 3]))/mat[2, 2]
    coord = sp.Matrix([0, 0, u, 1])
    x = mat*coord
    assert sp.simplify(coord.dot(x)) == 0
    assert x[2] != 0 and x[3] != 0
    screen = []
    for j in (0, 1):
        n = c[:, 1-j]-c[0, 1]/c[j, j]*c[:, j]
        n /= sp.sqrt(-n.dot(mat*n))
        p = x-mat*n
        p[j] = 0
        assert n[j] == 0 and p[2] == x[2]
        assert sp.simplify(p.dot(n)) == 1
        assert sp.simplify(p.dot(coord)) == 0
        assert sp.simplify(n.dot(x)) == 0
        assert sp.simplify(n.dot(mat*n)) == -1
        screen.append(n)
    assert sp.Matrix.hstack(*screen, coord).rank() == 3
    print("Exact two screen vectors and common null vector. xi_2 =", x[2])
    for b1, b2 in product([P[0], P[1], J], repeat=2):
        assert np.max(abs(b1@b2-b2@b1)) < 1.e-14
        for b3 in [P[0], P[1], J]:
            assert np.max(abs(b1@b2@b3)) < 1.e-14


def check_alias():
    # Test Phi, the visible h*e coefficients of y and the missing angular terms.
    # No division by cos(pi/2). The K row uses the raw X-variable.
    s = sp.symbols("s", nonzero=True)
    t = sp.symbols("t", positive=True)
    for axis in (0, 1):
        others = [x for x in (0, 1, 2) if x != axis]
        for mask in product([0, 1], repeat=2):
            high = [v for v, bit in zip(others, mask) if bit]
            angles = [sp.S.Zero]*4
            angles[axis] = s
            for v in high:
                angles[v] = t
            sub = symbol(G, angles)[:, -4:]
            phi = (sub[16, :]*(1+s*s)/(2*s)).applyfunc(lambda a: sp.limit(a, t, sp.oo))
            assert phi[axis] == -3+len(high)
            assert all(phi[j] == 0 for j in range(4) if j != axis)
            for j in others+[3]:
                if j in high:
                    continue
                term = (sub[4*axis+j, :]*(1+s*s)/(2*s)).applyfunc(lambda a: sp.limit(a, t, sp.oo))
                assert term == sp.eye(4)[j, :]
            for j in high:
                found = False
                for index, B in enumerate(SKEW):
                    q = sub[17+6*j+index, :]/t
                    lim = q.applyfunc(lambda a: sp.limit(a, t, sp.oo))
                    expected = sp.zeros(1, 4)
                    expected[axis] = -s*(B*G)[j, j]/(1+s*s)
                    expected[j] = s*(B*G)[axis, j]/(1+s*s)
                    assert not any((lim-expected).applyfunc(sp.cancel))
                    found |= expected[j] != 0
                assert found
    print("Two axial symbols, eight parity choices, and all missing y components.")


def samples(i):
    n = np.indices((8, 8)).reshape(2, -1).T
    x = np.zeros((len(n), 4))
    x[:, :2] = n*2.**(-i)+[.125, -.25]
    return x


def stored():
    for i in (6, 9, 12):
        x = samples(i)
        a1, a2 = Two(i), Two(i+1)
        assert np.array_equal(a1.e(x), a2.e(x))
        assert np.array_equal(a1.y(x, 0), a2.y(x, 0))
        for j in range(4):
            def link(data, p):
                mat = data.K(p+data.h*I[j]/2, j, 0)
                return np.linalg.solve(I-mat/2, I+mat/2)
            assert np.max(abs(link(a1, x)-link(a2, x)@link(a2, x+a2.h*I[j]))) < 5.e-14
    print("All four old links from the two new links, both signs and the stored frame.")


def weights():
    n = np.arange(-4*8*64, 4*8*64, dtype=np.int64)
    s = phase(n)
    ca = lambda v: 8*(np.abs(v) % 8 == 1)*phase(v)
    def ff(v):
        return (v % 2)*(ca((v-1)//2)+ca((v+1)//2))
    chi = lambda c: (c(n-1)+c(n+1))/2
    assert phase(np.array([-16, -14])).sum() == -2
    assert ca(np.array([-15]))[0] == 0
    # Keep the full block, including zero, and account for the two cut ends
    # when moving the averaging operator from one factor to the other.
    raw = [float(np.mean(s*v)) for v in (ca(n), chi(ca), ff(n), chi(ff))]
    assert raw == [1., -4/len(n), 0., .5-4/len(n)]
    for m0 in (n[n < 0], n[n >= 0]):
        ch = (phase(m0-1)+phase(m0+1))/2
        t0 = (phase(2*m0-1)+phase(2*m0+1))/2
        t1 = (phase(2*m0-2)+phase(2*m0+2)+2*phase(2*m0))/4
        obs = [float(np.mean(ca(m0)*v)) for v in (phase(m0), ch, t0, t1)]
        assert obs == [1., 0., 0., .5]
    print("Each half-axis, coefficients via c:", obs)
    print("One interval through zero, raw endpoint discrepancy:", raw[1])


def run():
    target = np.outer(ETA@k, k)
    print(" i  lam   signs  max total   error mean   max omega   max y")
    for i in (6, 8, 10, 12):
        x = samples(i)
        cases = [(0, (1, 1)), (1, (1, 1))]
        if i in (6, 12):
            cases += [(0, (1, 0)), (0, (0, 1)), (1, (0, 0))]
        for lam, sign in cases:
            a1 = Two(i, lam, sign)
            frame, v, w, full, angle, phi, y = rows(a1, x)
            assert all(np.isfinite(v).all() for v in (frame, v, w, full, angle, phi, y))
            ref = (2*sum(sign)-4*lam)*target
            err = np.max(abs(full.mean(0)-ref))
            peak = np.max(abs(full))
            assert err < 5*2.**(-i/3)
            if lam and sign == (1, 1):
                assert peak > 1 and np.max(abs(y)) > .1 and np.max(abs(angle)) > .1
            print(f"{i:2}    {lam}    {sign[0]}{sign[1]}    {peak:9.5f}  {err:11.7f}   "
                  f"{np.max(abs(angle)):8.5f}   {np.max(abs(y)):8.5f}")


if __name__ == '__main__':
    exact()
    check_alias()
    stored()
    weights()
    run()
