"""C8. An angle meeting the orthogonal position on a whole sheet."""
from itertools import product

import numpy as np
import sympy as sp

from oblique_angle import a, b, rot, Q, I, mu, rough, AMP, wave
from check import ETA, site_rows

boost = np.outer(I[0], I[3])+np.outer(I[3], I[0])
turn = np.outer(I[3], I[1])-np.outer(I[1], I[3])
time = np.outer(I[0], I[0])
slope = 1/8


def primitive(t):
    # t*r^2 as the new integration variable. Endpoint singularity removed.
    points, weights = np.polynomial.legendre.leggauss(24)
    r = (1+points)/2
    return t*np.sum(weights*r*np.sqrt(np.sin(t[..., None]*r**2)), axis=-1)


def cusp(z):
    target = slope*abs(np.asarray(z))
    lo, hi = np.zeros_like(target), np.ones_like(target)
    assert np.max(target) < .4
    for _ in range(54):
        mid = (lo+hi)/2
        inside = primitive(mid) < target
        lo, hi = np.where(inside, mid, lo), np.where(inside, hi, mid)
    assert np.max(abs(primitive(lo)-target)) < 5.e-15
    return lo


class Grid:
    def __init__(self, j):
        self.j, self.h, self.n = j, 2.**-j, 2**j
        self.angles = cusp(np.arange(self.n+1)*self.h)
        self.U = -rot(self.angles)@I[1]
        self.f = 1+rough(np.arange(self.n)*self.h, j)

    def e(self, p):
        i = np.rint(p[..., 0]*self.n).astype(int)
        x = np.rint((p@a)*self.n).astype(int) % self.n
        u = self.f[x][..., None]*self.U[abs(i)]
        return (np.outer(I[3], I[0])+u[..., None]*a
                +np.outer(I[2], b)+np.outer(I[0], I[3]))

    def K(self, p, r, sector):
        z = np.rint(self.n*(p-self.h*I[r]/2)[..., 0]).astype(int)
        t = mu*self.h*np.cos(Q*(z % 3))
        return (((r == 1)*2*np.tanh(t/2))[..., None, None]*boost
                +((r == 3)*2*np.tan(t/2))[..., None, None]*turn)

    def phi(self, p, sector):
        return np.zeros(p.shape[:-1])

    def y(self, p, sector):
        return np.zeros_like(p)


def stored(cls=Grid):
    def edge(grid, p, i):
        k = grid.K(p+grid.h*I[i]/2, i, 0)
        return np.linalg.solve(I-k/2, I+k/2)

    rng = np.random.default_rng(1412)
    g = cls(3)
    for j in range(3, 10):
        s = cls(j+1)
        p = g.h*rng.integers(-g.n+1, g.n, size=(400, 4))
        assert np.max(abs(g.e(p)-s.e(p))) < 5.e-15
        for i in range(4):
            r = edge(s, p, i)@edge(s, p+s.h*I[i], i)
            assert np.max(abs(edge(g, p, i)-r)) < 2.e-14
        g = s
    print(cls.__name__, "All four stored edge products and frame values: 400 sites per pair, levels 3 to 10.")


def rows():
    print("Joint C6 in three phases, all sites in X. Test at x0=h. Limit", mu**2/2)
    for j in range(3, 7):
        g = Grid(j)
        h = g.h
        p = h*np.array(list(product(range(3), range(g.n), [0], [0])))
        ge, gk, _, _ = site_rows(g, p, h, ETA, (0, 15))
        k = g.K(p+h*I[3]/2, 3, 0)
        full = (ge*(time@g.e(p))).sum(axis=(1, 2))-.5*np.einsum(
            "cmij,mij->m", gk[:, :, 3], ETA@k)
        t = mu*h*np.cos(Q*(np.rint(p[:, 0]*g.n).astype(int) % 3))
        d = np.cos(t)
        q = d*(1+d+(1-d)*np.cosh(t))+np.sin(t)**2*(np.cosh(t)-1)
        expected = q*np.sinh(t)*np.sin(t)/(2*h*h)
        assert np.max(abs(full-expected)) < 3.e-11
        check = np.sin(3*mu*h/2)/(2*h*h)
        assert np.max(abs(ge[g.n:2*g.n, 0, 1]-check)) < 3.e-11
        print(j, f"{full.mean():.11f} {check:.7f}")


def growth():
    print("Cusp: angle(h)/h^(2/3), norm^2, h^(1/3)*norm^4 over [0,1].")
    for j in (3, 6, 9, 12):
        h = 2.**-j
        theta = cusp(h*np.arange(2**j+1))
        v = np.diff(theta)/h
        raw = theta[1]*h**(-2/3)
        print(j, f"{raw:.8f} {np.mean(v**2):.8f} {np.mean(v**4)*h**(1/3):.8f}")
    assert abs(raw-(1.5*slope)**(2/3)) < 1.e-7

class TwoAxial(Grid):
    def __init__(self, j):
        self.j, self.h, self.n = j, 2.**-j, 2**j
        t = self.h*np.arange(self.n)
        self.u = AMP*wave(t, 1/4, j)
        self.v = AMP*wave(t, 5/12, j)

    def e(self, p):
        ix = np.rint(p@a*self.n).astype(int) % self.n
        iy = np.rint(p@b*self.n).astype(int) % self.n
        u = -I[1]+self.u[ix][..., None]*I[3]
        v = I[2]+self.v[iy][..., None]*I[0]
        return (np.outer(I[3], I[0])+u[..., None]*a
                +v[..., None]*b+np.outer(I[0], I[3]))


def axial_test():
    print("Independent axial and temporal components: joint mean, test at x0=h.")
    for j in (3, 4):
        g = TwoAxial(j)
        n, h = g.n, g.h
        p = h*np.array(list(product(range(3), range(n), range(n), [0])))
        ge, gk, _, _ = site_rows(g, p, h, ETA, (0, 15))
        k = g.K(p+h*I[3]/2, 3, 0)
        full = (ge*(time@g.e(p))).sum(axis=(1, 2))-.5*np.einsum(
            "cmij,mij->m", gk[:, :, 3], ETA@k)
        t = mu*h*np.cos(Q*(np.rint(p[:, 0]*g.n).astype(int) % 3))
        d = np.cos(t)
        q = d*(1+d+(1-d)*np.cosh(t))+np.sin(t)**2*(np.cosh(t)-1)
        expected = q*np.sinh(t)*np.sin(t)/(2*h*h)
        check = np.sin(3*mu*h/2)/(2*h*h)
        assert abs(np.mean(full)-np.mean(expected)) < 3.e-12
        assert np.max(abs(ge[n*n:2*n*n, 0, 1]-check)) < 3.e-11
        print(j, f"{np.mean(full):.11f} {check:.7f}")
    print("The mixed axial minor at the quarter period, divided by h^(2/3).")
    for j in (3, 6, 9, 11):
        g = TwoAxial(j)
        f, p = g.u, g.v
        du = np.roll(f, -1)-f
        dv = np.roll(p, -1)-p
        z = np.exp(-.5j*np.pi*(np.arange(g.n) % 4))
        hh = .5*(np.mean(z*np.roll(du, 1))*np.mean(z*np.roll(dv, 1))
                 -np.mean(z*du)*np.mean(z*dv))
        if j <= 6:
            w = f[:, None]*p[None, :]
            N = sum((np.roll(w, (-i, -k), (0, 1))-np.roll(w, (i, k), (0, 1)))/2
                    for i, k in ((-1, -1), (1, 0), (0, 1)))
            assert abs(np.mean(N*z[:, None]*z[None, :])-hh) < 2.e-15
        assert abs(hh/g.h**(2/3)+1j*2**(1/3)*AMP**2) < 5.e-15
        print(j, f"{abs(hh)/g.h**(2/3):.12f}")
    c, x, y, j0 = sp.symbols("c x y j0")
    phase_rows = [j0-2*(x+y), j0-2*c*(x-y), j0-4*((1+c)*x+(1-c)*y)]
    assert sp.expand(phase_rows[2]-2*phase_rows[0]-2*phase_rows[1]+3*j0) == 0
    print("The three transfers force 3 J = 0: exact.")


def commutator():
    C, S, D, T = sp.symbols("C S D T")
    V, W = sp.Matrix(boost.astype(int)), sp.Matrix(turn.astype(int))
    h = sp.zeros(4)
    for s, t in product((-1, 1), repeat=2):
        r = lambda i: sp.eye(4)+(C-1)*V*V+i*S*V
        q = lambda i: sp.eye(4)+(1-D)*W*W+i*T*W
        h += s*t*r(s)*q(t)*r(-s)*q(-t)/4
    assert sp.expand(h-sp.Matrix([[0, S*T*(D+C*(1-D)), 0, 0],
                                 [S*T, 0, 0, 0], [0]*4, [0]*4])) == sp.zeros(4)
    assert (time*V+V*time-V) == sp.zeros(4) and time*W+W*time == sp.zeros(4)
    print("Signed integral over all plaquette orientations: exact matrix identity.")


def curvature():
    # Full spatial Ricci at a general jet of the coefficient g_xy=r.
    idx = range(3)
    r = sp.Symbol('r')
    dr = sp.symbols('rx ry rz')
    ddr = sp.Matrix([[sp.Symbol(f'r{min(i,j)}{max(i,j)}') for i in idx] for j in idx])
    M = sp.Matrix([[0, 1, 0], [1, 0, 0], [0, 0, 0]])
    H = sp.eye(3)+r*M
    P = H.inv()
    def diff(f, k):
        return f.diff(r)*dr[k]+sum(f.diff(dr[i])*ddr[i,k] for i in idx)
    def christoffel(a, i, j):
        return sum(P[a, b]*(M[i, b]*dr[j]+M[j, b]*dr[i]-M[i, j]*dr[b])/2
                   for b in idx)
    G = {k: christoffel(*k) for k in product(idx, repeat=3)}
    def component(i, j):
        return sp.cancel(sum(diff(G[a,i,j], a)-diff(G[a,i,a], j)
                      +sum(G[a,a,b]*G[b,i,j]-G[a,j,b]*G[b,i,a] for b in idx)
                      for a in idx))
    R = sp.Matrix(3, 3, component)
    assert R == R.T
    # Tangential Einstein equations have no horizontal derivatives, even weakly.
    E = R-H*sp.trace(P*R)/2
    assert sp.cancel(E[0,0]-E[1,1]) == 0
    assert sp.cancel(sp.trace(P[:2,:2]*E[:2,:2])+R[2,2]) == 0
    for f in E[:2,:2]:
        assert sp.cancel(f).free_symbols.issubset({r, dr[2], ddr[2,2]})
    s, c, u, v = sp.symbols("s c u v")
    change = {r: s, dr[2]: c*u, ddr[2,2]: c*v-s*u**2}
    def reduce(f):
        numer = sp.cancel(f).as_numer_denom()[0]
        assert sp.rem(numer, c**2+s**2-1, c) == 0
    reduce(R[2,2].subs(change)-s*v/c-u**2/2)
    reduce((E[0,1]-r*E[0,0]).subs(change)+c*v/2)
    source = sp.Symbol("sum_phi_z_squared")
    assert sp.cancel((c*u**3+2*s*u*v).subs(v, c*(3*source-u**2/2)/s)-6*c*u*source) == 0
    print("General three-variable jet: both Ricci identities and the derivative of sin(angle)*speed^2.")


if __name__ == "__main__":
    commutator()
    curvature()
    stored()
    growth()
    rows()
    stored(TwoAxial)
    axial_test()
