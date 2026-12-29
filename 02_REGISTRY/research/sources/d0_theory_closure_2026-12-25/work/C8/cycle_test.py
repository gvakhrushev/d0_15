"""C8. A stored period-five phase, dyadic corners and two scalar tests."""
from itertools import product

import numpy as np
import sympy as sp

from birth import Trial, profile
from check import BASE, ETA, site_rows
from helicity import I, T, cayley_value
from interference import bracket, mu, rot, square

a, b, c, v = axes = np.array([[1, 1, 0, 0], [1, 0, 1, 0], [0, 1, 1, 0], [1, 0, -1, 0]])
eps = 1/64
chi = 4/(5+np.cos(2*np.pi/5))-1


def scalar_test():
    C, t, l = sp.symbols("c tau lambda")
    D = 2*C**2-1
    f = lambda x: 4/(5+x)-1
    g = lambda x: 2/(5+x)
    tau = [(2-o*C)*t/4 for o in (1, -1)]
    assert sp.expand(sum(tau)-t) == 0
    assert sp.expand(4*((1+C)*tau[0]-(1-C)*tau[1])-2*C*t) == 0
    # l stands for the parent's tan(p/2) times the J functional.
    meter = f(D)*t + g(D)*l
    for o, w in zip((1, -1), tau):
        J = (1+o/C)/4
        assert sp.cancel(J*o*C/(1+o*C)-sp.Rational(1, 4)) == 0
        meter -= (f(o*C)*w+g(o*C)*l/4)
    expected = (D**2+28*D+7)*t+6*(D-4)*l
    assert sp.cancel(2*(C**2-25)*(C**2+2)*meter-expected) == 0
    rows = sp.Matrix([[(2-o*C)*(C**2+o*28*C+7), 6*(o*C-4)] for o in (1, -1)])
    assert sp.expand(rows.det()-360*C*(C**2-7)) == 0
    print("011: two-generation determinant", sp.factor(rows.det()))

    x = sp.symbols('x:3')
    for i in range(3):
        z = [x[i], x[i]*x[(i+1) % 3], x[i]/x[(i+1) % 3]]
        m = x[i]
        assert sp.cancel(sum(z[j]*z[(j+1) % 3] for j in range(3))-m*sum(z)) == 0
    prod_sign = sp.prod(sum(w*z for w, z in zip(x, signs))
                        for signs in product((1, -1), repeat=3))
    assert all(all(k % 2 == 0 for k in term) for term in sp.Poly(prod_sign, x).monoms())
    assert abs(prod_sign.subs(dict.fromkeys(x, 1))) == 9
    print("111: common numerator and even denominator, small-angle identity and exceptional orders")
    p, q = sp.symbols("p q")
    r = -p-q
    assert all(sp.expand(z**3-(p*p+q*q+r*r)*z/2-p*q*r) == 0 for z in (p, q, r))
    normals = {tuple(n if n[0] > 0 else -n) for u, w in product(axes13(), repeat=2)
               if all(n := np.cross(u, w))}
    assert len(normals) == 16
    assert sorted({abs(sum(n)) for n in normals}) == [0, 1, 2, 3, 4]
    assert sum(sum(n) == 0 for n in normals) == 3
    assert all(sorted(map(abs, n)) == [1, 1, 2] for n in normals if sum(n) == 0)


def axes13():
    return [u for u in product((-1, 0, 1), repeat=3) if u > (0, 0, 0)]


def slopes():
    rho = 2**1.5
    limit = 4/((rho-1)*(2*rho-1)**2)
    print("Dyadic corner profiles. Mean square of the mixed row over h")
    for j in (3, 6, 10, 14):
        h = 2.**-j
        f = profile(j, np.arange(2**j)*h)
        z = np.roll(f, -1)-f
        A = h**2*(rho**j-1)/(rho-1)
        B = A-4*h**3*((2*rho)**j-1)/(2*rho-1)
        assert abs(np.mean(z*z)/A-1) < 1.e-12
        assert abs(np.mean(z*np.roll(z, 1))/B-1) < 1.e-12
        ans = (A*A-B*B)/(2*h)
        if j <= 10:
            arr = np.outer(z, z)
            actual = (arr-np.roll(arr, (1, 1), axis=(0, 1)))/2
            assert abs(np.mean(actual**2)/h-ans) < 1.e-12
        print(f"  {j:2}  {ans:.8f}")
    print(f"  limit {limit:.8f}")


def mask(j, n):
    return np.cos(2*np.pi*((pow(2, -j, 5)*(n@v)) % 5)/5)


def tuning(j, n):
    values = 0.
    r = (j+3)//4
    for k in range(r):
        den = 5*(1 << (j-4*k))
        values += 4.**(-k)*np.cos((2*np.pi/den)*((n@v) % den))
    return eps**2*(values+4.**(-r)*(4/3)*mask(j, n))


def fields(j, n):
    angles = (n@axes[:3].T)*(2.**-j)
    G = np.zeros(n.shape[:-1]+(4,))
    G[..., :3] = eps*profile(j, angles)
    F = I+G[..., :, None]*axes
    t = tuning(j, n)
    return BASE@F*np.exp(T*t[..., None, None]), chi*t


class Record(Trial):
    def K(self, x, r, sector):
        n = np.rint(np.ldexp(x, self.j)).astype(np.int64)
        angle = np.ldexp(mu*mask(self.j, n), -self.j)
        return cayley_value(angle, np.where(square[r] == 0, 1., square[r]))[..., None, None]*rot[r]


def storage():
    n = np.random.default_rng(1190).integers(-100, 101, size=(80, 4))
    turn = lambda K: np.linalg.solve(I-K/2, I+K/2)
    for j in range(1, 13):
        x = n*2.**(-j)
        for X, Y in zip(fields(j, n), fields(j+1, n*2)):
            assert np.max(abs(X-Y)) < 1.e-13
        old, new = Record(j), Record(j+1)
        for r in (1, 3):
            d = I[r]*2.**(-j-2)
            R = lambda rec, f: turn(rec.K(x+f*d, r, 0))
            assert np.max(abs(R(old, 2)-R(new, 1)@R(new, 3))) < 1.e-13
    print("Sampled all stored values and active rotation products through 12 refinements")


def complete(j):
    # Quotient by unit translations with k_0-k_2 divisible by five.
    N, h = 1 << j, 2.**(-j)
    n = np.indices((5*N, N, N, 1)).reshape(4, -1).T
    E0, P0 = fields(j, n)
    def index(x):
        k = np.rint(np.ldexp(x, j)).astype(np.int64)
        u = (k[..., 0]-N*(k[..., 2]//N)) % (5*N)
        return ((u*N+k[..., 1] % N)*N+k[..., 2] % N)
    rec = Record(j)
    rec.e = lambda x: E0[index(x)]
    rec.phi = lambda x, sector: P0[index(x)]
    assert np.max(abs(rec.e(h*n)-E0)) == 0
    out = []
    for block in np.array_split(n, (len(n)+127)//128):
        x = h*block
        E = rec.e(x)
        inv = np.linalg.inv(E)
        ge, gk, _, gy = site_rows(rec, x, h, ETA, (0, 15))
        de = (ge*E).sum((-1, -2))
        dk = np.zeros(len(x))
        for i in (1, 3):
            Ki = rec.K(x+I[i]*h/2, i, 0)
            dk -= (gk[:, :, i]*(ETA@Ki)).sum((0, 2, 3))
        H = -np.linalg.det(E)*(inv@bracket@inv.transpose(0, 2, 1))[:, 1, 3]
        assert np.min(H) > 0
        pred = 2*H*(mu*mask(j, block))**2
        out.append(np.stack([de, dk, pred, np.max(abs(gy), axis=(0, 2))]))
    result = np.hstack(out)
    de, dk, target, _ = result.mean(axis=1)
    assert abs(de+dk-target) < .02*h**2
    print(f"{j:3} {len(n):6} {de+dk:12.8f} {target:12.8f} {np.max(result[3]):12.5f}")


if __name__ == '__main__':
    scalar_test()
    slopes()
    storage()
    print("Whole cell, 48 oriented loops, both meters")
    print("  j  sites       full C6        (981)       max|gy|")
    for j in (1, 2, 3):
        complete(j)
