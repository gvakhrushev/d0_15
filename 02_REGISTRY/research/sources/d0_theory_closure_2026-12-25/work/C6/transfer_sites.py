"""C6. Checks for (72), (74), (78)-(83) and the two-column record (84)."""
from itertools import combinations, product

import numpy as np
import sympy as sp

from sites import E, I, cross, eta, site_rows


def transfer():
    x, y = sp.symbols('x y')
    c = lambda z: (z+1/z)/2
    d = lambda z: (z-1/z)/2
    P = lambda a, b: d(a)*d(b)*(c(b)-c(a))/2
    T = 4*c(x)*c(y)*(c(x)+c(y))
    assert sp.expand(P(x**2, y**2)-2*T*P(x, y)) == 0
    assert T.subs({x: 1, y: 1})/2 == 4
    assert sp.expand(P(x**2, y**2)-T*P(x, y)) != 0
    for a, b in product((1, -1), repeat=2):
        assert d(a*x).subs(x, 1) == 0 and d(b*y).subs(y, 1) == 0
    print("exact: dyadic Laurent identity and low factor 4; missing scale fails")


def moments():
    # Coordinate skew matrices. Here X_r*g = E^-1 omega_r E.
    g = E.T*eta*E
    pairs = list(combinations(range(4), 2))
    trials = [I[:, i]*I[:, j].T-I[:, j]*I[:, i].T for i, j in pairs]
    X = [sum((a*B for a, B in zip(sp.symbols(f'x{r}_0:6'), trials)), sp.zeros(4))
         for r in range(4)]
    z = sp.Matrix(sp.symbols('z0:4'))
    v = g*z/4
    s = sp.Matrix([*sp.symbols('s0:3'), 0])
    # Build the coefficient of A by independent contraction with K.
    A = sp.Matrix(4, 4, sp.symbols('a0:16'))
    U = sp.trace(A)*s-A.T*s
    pairing = 0
    for r in range(4):
        for i, j in pairs:
            pairing -= X[r][i,j]*(U[i]*int(r==j)-U[j]*int(r==i)
                                  -s[i]*A[r,j]+s[j]*A[r,i])
    N = sp.Matrix(4, 4, lambda r,a: pairing.diff(A[r,a]))
    assert (N[3, :]-N.trace()*I[3,:]/2-s.T*X[3]).expand() == sp.zeros(1, 4)
    assert (N[3,:]-s.T*X[3]).expand() != sp.zeros(1, 4)
    # All K rows at the zero moment, given only the formal exterior derivative.
    D = {(i, j): -X[i]*g[:,j]+X[j]*g[:,i]-v[i]*I[:,j]+v[j]*I[:,i]
         for i in range(4) for j in range(4)}
    U = sp.Matrix([sum(D[i,j][j] for j in range(4)) for i in range(4)])
    for r in range(4):
        for (i, j), B in zip(pairs, trials):
            mech = sum(2*(B*g*X[k]-X[k]*g*B)[r,k] for k in range(4)) + (B*g*z)[r]
            free = -2*(U[i]*int(r==j)-U[j]*int(r==i)-D[i,j][r])
            assert sp.expand(free+mech) == 0
    Hy = sp.Matrix([sum((X[r]*g)[r,i] for r in range(4)) for i in range(4)])
    assert (U-Hy+3*v).expand() == sp.zeros(4, 1)
    for i in range(4):
        for j in range(4):
            dtheta = (g[3,:]*D[i,j]+g[j,:]*D[i,3]-g[i,:]*D[j,3])[0]
            assert sp.expand((g*X[3]*g)[i,j]+dtheta/2-g[3,i]*v[j]+g[3,j]*v[i]) == 0
    print("exact: (74), all 24 connection rows, passive form and y factor -3")


def rotation():
    # Pure frame perturbation at an arbitrary frequency. Sign of the link matters.
    H = sp.diag(cross(sp.Matrix(sp.symbols("v0:3"))), 0)
    A = E.inv()*H*E
    assert A.trace() == A[3, 3] == 0
    x = sp.symbols("p0:3")
    free = sum((p+1/p-2)*A[i,i]/4 for i,p in enumerate(x))
    w = [-(p-1)*A[i,i] for i,p in enumerate(x)]
    corr = sum((1-1/p)*w[i]/4 for i,p in enumerate(x))
    assert sp.expand(free+corr) == 0 and sp.expand(free) != 0
    print("exact: oblique field needs rotation correction; corrected symbol zero")


def profile():
    # Mixed shift in (83) under addition of a constant matrix.
    p = sp.symbols('p')
    count = 0
    for ell in product((-1,0,1), repeat=3):
        if ell == (0,0,0) or next(a for a in ell if a) < 0:
            continue
        count += 1
        for i, j in product(range(3), repeat=2):
            d = p**ell[i]-p**(-ell[i])
            diff = p**ell[j]+p**(-ell[j])-p**ell[i]-p**(-ell[i])
            assert sp.expand(ell[j]*d*diff) == 0
    assert count == 13
    print("exact: recentering on all 13 directions")


class Flat:
    def __init__(self, j):
        self.j = j
        self.e0 = np.array(E, dtype=float)

    def e(self, p):
        f = sampled(self.j, p[..., :2])
        b = np.broadcast_to(self.e0, p.shape+(4,)).copy()
        b[..., :, 0] += f[..., 0, None]*self.e0[:, 1]
        b[..., :, 1] += f[..., 1, None]*self.e0[:, 0]
        return b

    def phi(self, p, a):
        return np.zeros(p.shape[:-1])

    def K(self, p, r, a):
        return np.zeros(p.shape+(4,))

    def y(self, p, a):
        return np.zeros_like(p)


def sampled(j, x):
    q, c = .85, .01
    return c*(sum(q**l*np.cos(2*np.pi*2**l*x) for l in range(j))+q**j/(1-q))


def flat():
    q, c = .85, .01
    def delta(U, i):
        return (np.roll(U, -1, axis=i)-np.roll(U, 1, axis=i))/2
    def C(U, i):
        return (np.roll(U, -1, axis=i)+np.roll(U, 1, axis=i)+2*U)/4
    previous = 0
    for j in (5, 7, 9, 10):
        n = 2**j
        h = 1./n
        f = sampled(j, np.arange(n)*h)
        assert np.max(abs(f[::2]-sampled(j-1, np.arange(n//2)*2*h))) < 1e-14
        g = np.log(1-f[:,None]*f[None,:])
        v = delta(delta(C(g,1)-C(g,0),0),1)/h
        amp = abs(np.fft.fft2(v)[n//4,n//8])/n**2
        base = c*c*q**(2*j-5)/(16*h)
        assert base*(1-1e-8) <= amp <= 1.05*base and amp > previous
        previous = amp
        # The operator in (85) is independent of Q.
        aux = np.sin(4*g)+.23*g
        U = [(delta(C(g,i)-g-aux,i))/h for i in range(2)]
        assert np.max(abs(v-(delta(U[1],0)-delta(U[0],1)))) < 1e-12
        points = h*np.array([[a,b,1,0] for a,b in product(range(3), repeat=2)])
        rows = site_rows(Flat(j), points, h, np.array(eta,dtype=float), (0,15))
        assert all(np.max(abs(row)) < 1e-6 for row in rows)
        print(f"flat j={j}: all row groups below 1e-6, mixed amplitude {amp:.7f}")


if __name__ == "__main__":
    transfer()
    moments()
    rotation()
    profile()
    flat()
