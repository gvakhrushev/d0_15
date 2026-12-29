"""A stored boost with a slowly moving phase on a curved three-space."""
import numpy as np
import sympy as sp

from curved_sign import Data, I, ETA, rough, wedge, z as b, d, b as a, c
from null_row import NullData, primitive, rows
from check import symbol, PAIRS, G, wedge as sk

base = NullData(1, 0).e(np.zeros(4))
g = base.T@ETA@base
T = g[:, 3]/np.sqrt(g[3, 3])
H = np.outer(T, T)-g
R = np.linalg.cholesky(H[:3, :3][::-1, ::-1])[::-1, ::-1].T
U, V, Z = np.hstack([R, np.zeros((3, 1))])
e0 = sum(np.outer(u, r) for u, r in zip([b, d, a, c], [U, V, Z, T]))
P, rho = wedge(a, c), T.copy()
rho[0] = 0.
J12, J13, J23 = [-wedge(u, v) for u, v in [(b, d), (b, a), (d, a)]]
assert np.max(abs(e0.T@ETA@e0-g)) < 1.e-12 and np.linalg.det(e0) > 0
assert U[1] == U[2] == V[2] == 0.


def profile(n, i):
    n = np.asarray(n, dtype=np.int64)
    q = np.abs(n)
    born = np.where(q == 0, 0, np.maximum(0, i-np.log2(np.maximum(1, q & -q))))
    return np.sqrt(2.)*np.sin(2*np.pi*np.cbrt(born)*n*(2.**(-i)))


class Boost(Data):
    def __init__(self, i, lam=1, amp=1):
        super().__init__(i)
        self.lam, self.amp = lam, amp

    def forms(self, x):
        q = np.sqrt(2)*self.lam*U[0]*primitive(x, self.i)
        return rough(x, self.i), np.cos(q), np.sqrt(2)*np.sin(q)

    def e(self, p):
        w, f, g1 = self.forms(p[..., 0])
        return (w[..., None, None]*np.outer(b, U)
                + f[..., None, None]*np.outer(d, V)
                + g1[..., None, None]*np.outer(a, V)
                + np.outer(a, Z)+np.outer(c, T))

    def K(self, p, r, sector):
        x = p[..., 0]-(np.asarray(r) == 0)*(self.h/2)
        w, f, _ = self.forms(x)
        u = self.amp*profile(np.rint(x/self.h).astype(np.int64), self.i)
        osc = (u*rho[r])[..., None, None]*P
        bg = (-Z[r][..., None, None]*J12
              - (f*V[r])[..., None, None]*J13
              + (w*U[r])[..., None, None]*J23)
        return self.h*(self.lam*bg+osc)

    def y(self, p, sector):
        s = profile(np.rint(p[..., 0]/self.h).astype(np.int64), self.i)
        return (-2*self.amp*s)[..., None]*a


def curvature():
    # Spatial forms have basis dU,dV,dZ. Keep the time coordinate passive.
    A = sp.eye(3)
    Ux, Vx, Zx = [A[:, j] for j in range(3)]
    f, g1, l = sp.symbols("F H L", nonzero=True)
    theta = [Ux, f*Vx, Zx+g1*Vx]
    C = [[sp.zeros(3, 1) for _ in range(3)] for _ in range(3)]
    C[0][1], C[0][2], C[1][2] = -l*Zx, -l*theta[1], l*Ux
    for j in range(3):
        for k in range(j):
            C[j][k] = -C[k][j]
    def deriv(t):
        return sk(Ux, t.diff(f)*(-l*g1)+t.diff(g1)*(2*l*f))
    ric = sp.zeros(3)
    for r in range(3):
        torsion = deriv(theta[r])
        for t in range(3):
            torsion += sk(C[r][t], theta[t])
        assert torsion == sp.zeros(3)
        for t in range(3):
            Rrt = deriv(C[r][t])
            for k in range(3):
                Rrt += sk(C[r][k], C[k][t])
            assert Rrt == (l**2 if 2 in (r, t) else -l**2)*sk(theta[r], theta[t])
            inv = sp.Matrix.hstack(*theta).inv()
            ric[t, :] += (inv*Rrt*inv.T)[r, :]
    assert ric == sp.diag(0, 0, 2*l*l)
    print("Torsion 0. Spatial Ricci in the coframe:", list(ric.diagonal()))


def rank_tests():
    H0 = symbol(G, [0]*4)[17:45, 1:]
    assert H0.rank() == 28
    eye = sp.eye(4)
    for k in range(4):
        z0 = eye[:, k]
        w = sp.Matrix([sk(eye[:, t], z0)[m, n]/4 for t in range(4) for m, n in PAIRS])
        residual = H0*w.col_join(z0)
        assert not any(residual[:24, :])
        assert any(residual[24:, :])
    print("Zero frequency. H(C,Y)=0 in 24 angular rows. Whole rank:", H0.rank())
    for i in (4, 8):
        x = np.zeros((5, 4))
        x[:, 0] = np.arange(5)*2.**(-i)
        E = Boost(i).e(x)
        B = np.linalg.inv(E)
        W = B@P@ETA@B.swapaxes(-1, -2)
        assert np.max(abs(W[:, 0, :])) < 1.e-12
        gW = W@E.swapaxes(-1, -2)@ETA@E
        N = gW[:, 1:3, 3, None]*rho[1:3]-rho[3]*gW[:, 1:3, 1:3]
        assert np.max(abs(N)) < 1.e-12
        assert np.max(abs(E@W@rho-a)) < 1.e-12
        assert np.min(abs((gW@W@rho)[:, 3])) > .5
    print("Pure boost: N=0, nonzero passive W g W rho.")


def link_test():
    for i in (6, 9, 12):
        F, G2 = Boost(i), Boost(i+1)
        x = np.zeros((37, 4))
        x[:, 0] = np.arange(-18, 19)*F.h
        assert np.array_equal(F.y(x, 0), G2.y(x, 0))
        assert np.max(abs(F.e(x)-G2.e(x))) < 1.e-13
        for r in range(4):
            def link(B, y0):
                K = B.K(y0+B.h*I[r]/2, r, 0)
                return np.linalg.solve(I-K/2, I+K/2)
            diff = link(F, x)-link(G2, x)@link(G2, x+G2.h*I[r])
            assert abs(diff).max() < 2.*F.h**(4/3)
    print("Both sides of zero: 37 nodes, y and e unchanged, four links within 2 h^(4/3).")


def drifting():
    print(" i   <u^2>     <up>   rms step")
    for i in (6, 10, 14, 18):
        n = np.arange(-(1 << (i-2)), 1 << (i-2))
        u = profile(n, i)
        w = np.sqrt(2)*np.sin(2*np.pi*np.cbrt(i)*n*2.**(-i))
        step = np.mean((profile(n+1, i)-u)**2)**.5
        assert np.array_equal(profile(n*2, i+1), u)
        print(f"{i:2}  {np.mean(u*u):7.5f}  {np.mean(u*w):7.5f}  {step:7.5f}")


def contractions():
    S = I-2*np.outer(a, a)
    assert np.trace(S) == 2
    print(" i   quadratic error   curvature error     max angle    max y")
    for i in (6, 10, 14):
        x = np.zeros((32, 4))
        x[:, 0] = (np.arange(32)-16)*2.**(-i)+1/8
        u = profile(x[:, 0]*2.**i, i)
        plus = rows(Boost(i, 1, 1), x)
        minus = rows(Boost(i, 1, -1), x)
        base = rows(Boost(i, 1, 0), x)
        isolate = (plus[3]+minus[3])/2-base[3]
        q = abs(isolate-u[:, None, None]**2*S).max()
        r = abs(base[3]+S).max()
        angle, y = (abs(plus[t]).max() for t in (4, 6))
        assert q < 2*2.**(-i) and r < 2*2.**(-i/3)
        assert angle > .1 and y > .05
        print(f"{i:2}   {q:15.8f}   {r:15.8f}   {angle:11.6f}  {y:7.5f}")


if __name__ == "__main__":
    curvature()
    rank_tests()
    link_test()
    drifting()
    contractions()
