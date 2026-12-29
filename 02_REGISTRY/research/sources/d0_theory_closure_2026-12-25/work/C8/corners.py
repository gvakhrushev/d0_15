"""C8. Atomic jumps of arbitrary phase on a 111 plane. Exact Laurent checks."""
from itertools import combinations

import numpy as np
import sympy as sp

from check import BASE, ETA, PAIRS, SKEW, site_rows
from birth import I, a, b, Trial

x, y, X, Y = sp.symbols("x y X Y")
Z = (X*Y, X, Y)
S = [z-1/z for z in Z] + [0]
C = [(1-z)**2/z for z in Z]
H = ((1-x+x*X)*(1-y+y*Y),
     (1-x+x*X*Y)*(1-x+y+(x-y)/Y),
     (1-y+y*X*Y)*(1-x+y+(x-y)*X))
U = sp.symbols("u:18")
J = [6*i+t for i in range(3) for t in (0, 1, 3)]
L = sp.Matrix([1, 1, -1, 2, 0, 2, -1, -1, 1])


def symbol():
    N = sum((U[6*i+t]*B*C[i]*H[i] for i in range(3)
             for t, B in enumerate(SKEW)), sp.zeros(4))
    rows = []
    for i, j, k in combinations(range(4), 3):
        f = S[i]*N[j, k]+S[j]*N[k, i]+S[k]*N[i, j]
        P = sp.Poly(sp.expand(X**4*Y**4*f), X, Y)
        if not rows:
            powers = [(v-4, w-4) for v, w in P.monoms()]
            bounds = [(0, 3), (-1, 3), (-2, 3), (-2, 2), (-2, 1), (-2, 0)]
            assert powers == [(3-m, h) for m, (l, r) in enumerate(bounds) for h in range(r, l-1, -1)]
        rows += P.coeffs()
    return sp.Matrix(rows).jacobian(U)


def determinants():
    M = symbol()
    A = M[:27, J]
    base = [0, 3, 9, 14, 24, 26, 4, 8]

    def det(mat):
        return sp.factor(mat.det(method='domain-ge'))

    F = y**5*(x-1)**3*(x-y)**5
    assert det(A[base+[23], :]) == F*(y-1)*(2*y-1)
    assert det(A[base+[1], :]) == -x*F*(2*x-1)
    for val, loc in [(0, [3, 14, 26, 8, 25, 1, 15, 19, 6]),
                     (x, [0, 9, 24, 4, 25, 1, 15, 19, 5])]:
        assert det(A[loc, :].subs(y, val)) == -2*x**7*(x-1)**3*(2*x-1)**2
    print("symbolic 9x9 minors: both interior and both boundary identities exact")
    M0 = M.subs({x: 0, y: 0})
    half = M.subs({x: sp.Rational(1, 2), y: 0})
    assert M0.rank() == 16 and half.rank() == 17
    assert (half[:, J]*L).is_zero_matrix and not (M0[:, J]*L).is_zero_matrix
    K = sp.Matrix.hstack(*M0.nullspace())
    for i in range(3):
        assert K[6*i:6*i+6, :].rank() == 2
        for h, ij in enumerate(PAIRS):
            if 3 in ij or i not in ij:
                assert K[6*i+h, :].is_zero_matrix
    print("ranks at the vertex and midpoint: 16 and 17, each of the three projections injective at vertex")


def groups():
    # Coordinates (P+Q,P,Q). Test all three index allocations and both triangles.
    N = 64
    P, Q = np.indices((N, N))
    count = 0
    for slow in range(3):
        d = [0, 0, 0]
        d[slow] = 2
        ok = np.ones(P.shape, bool)
        for u, k in zip((P+Q, P, Q), d):
            ok &= u % (2**(k+1)) == 2**k
        p, q = P[ok], Q[ok]
        XX, YY = np.exp(2j*np.pi*p/N), np.exp(2j*np.pi*q/N)
        for cx, cy in ((1/11, 2/31), (1/7, 1/11), (2/3, 2/3), (5/32, 7/8)):
            ix, iy = int(N*cx), int(N*cy)
            rx, ry = N*cx-ix, N*cy-iy

            def interp(angle, t):
                j = np.floor(t)
                return np.exp(2j*np.pi*((angle*j) % N)/N)*(1+(t-j)*(np.exp(2j*np.pi*angle/N)-1))

            # Different representatives of the same centre modulo Lambda^perp.
            for a0, b0, u, v, j, k in (
                    (p, q, cx, cy, 1, 2), (p+q, -q, cx, cx-cy, 0, 2),
                    (p+q, p, cy, cx-cy, 0, 1)):
                y0 = interp(a0, N*u)*interp(b0, N*v)
                direct = XX**ix*YY**iy
                if j == 0 and k == 1:
                    direct *= interp(a0, ry)*interp(b0, rx-ry)
                elif j == 0 and k == 2:
                    direct *= interp(a0, rx)*interp(b0, rx-ry)
                else:
                    direct *= interp(a0, rx)*interp(b0, ry)
                assert max(abs(y0-direct)) < 2.e-13
                for shift in (1, 2, 3):
                    z = interp(a0, N*(u+shift/2**(d[j]+1)))*interp(b0, N*v)
                    assert max(abs(z-(-1)**shift*y0)) < 2.e-13
                    count += 1
    print("phase signs on three numerator classes, both orderings and boundary:", count, "shifts")


def exact_angle():
    def at(h, z):
        t = sum(S[i]*((-1)**i)*sum(C[k]*h[k]*L[3*k+2-i] for k in range(3)) for i in range(3))
        # X is primitive of order 2^z, Y=X^5. Clear negative powers by a monomial.
        D = X**(2**(z-1))+1
        t = sp.expand(X**32*t.subs(Y, X**5))
        return sp.rem(t, D, X)

    t = sum(S[i]*((-1)**i)*sum(C[k]*L[3*k+2-i] for k in range(3)) for i in range(3))
    assert sp.expand(t*X**2*Y**2+(X-1)**2*(Y-1)*(X*Y-1)*(X*Y**2-1)) == 0
    assert at([h.subs({x: sp.Rational(1, 2), y: 0}) for h in H], 6) == 0
    remainder = at([1, 1, 1], 7)
    assert remainder != 0
    print("P=1, Q=5, l=6: zero Laurent remainder; l=7 after removing X:", remainder)


def sampled(m, arg):
    return np.abs(arg*2**m-np.rint(arg*2**m))


def shift_test():
    for h in range(1, 9):
        N = 2**h
        i = np.arange(N)
        for theta in (0, 1/11, 7/16, 1/2, 25/31):
            v = sampled(0, i/N+theta)-sampled(0, theta)
            f = np.fft.fft(v)/N
            p = 2*np.pi*i[1::2]/N
            u = int(N*theta)
            t = N*theta-u
            T = np.exp(1j*p*u)*(1-t+t*np.exp(1j*p))
            assert max(abs(f[1::2]+T/(N**2*np.sin(p/2)**2))) < 2.e-14
            assert np.all(abs(f[2::2]) < 1.e-14)
    print("40 shifted grids through depth 8: odd coefficients (417), even nonzero frequencies absent")


c = a-b
n = np.array([1, -1, -1])
axes = (a, b, c)
d = np.array([-1, -1, 1, 0])
tau = 1/128
table = [((4*d, tau), (I[3], 0), (I[3], tau)),
         ((np.array([-2, 0, -2, 0]), 2*tau), (d, 0), (0*d, 0))]
kappa = 1/32


def waves(points, levels, physical):
    terms = []
    for i, axis in enumerate(axes):
        z = np.zeros(points.shape)
        for m in range(levels):
            u, theta = table[m % 2][i]
            t = points@axis+theta/(2**m)
            f = sampled(m, t)-sampled(0, theta)
            z += f[..., None]*u/((1+m)**2 if physical else 1)
        terms.append(z)
    return np.stack(terms, axis=-2)


def bracket(u, v):
    vals = []
    for i, j in PAIRS:
        m, l = sorted(set(range(4))-{i, j})
        vals.append(int(sp.LeviCivita(i, j, m, l))*(u[..., m]*v[..., l]-u[..., l]*v[..., m]))
    return np.stack(vals, axis=-1)


def mix(points, level, physical):
    h = 2.**(-level)
    acc = 0
    for r in range(3):
        def term(sign):
            u, v, w = np.moveaxis(waves(points+sign*h*I[r], level, physical), -2, 0)
            return bracket(u, v)-bracket(u, w)-bracket(v, w)
        acc += n[r]*(term(1)-term(-1))/2
    return acc


def joint_modes():
    for level in (6, 7):
        N = 2**level
        m = np.indices((N, N)).reshape(2, -1).T
        points = np.zeros((N*N, 4))
        points[:, 1:3] = m/N
        vals = mix(points, level, False)
        coeff = np.fft.fftn(vals.reshape((N, N, 6)), axes=(0, 1))/N**2
        i, j = m.T
        sel = (i % 2 == 1) & ((i+j) % 4 == 2)
        u, v = i[sel], j[sel]
        k = 2*np.pi*np.column_stack([u+v, u, v])/N
        sk = np.sin(k)
        H0 = np.exp(1j*k[:, 1])
        H1 = H0
        if level == 6:
            H0 = (1+H0)/2
            H1 = (1+np.exp(1j*k[:, 0]))*(1+np.exp(-1j*k[:, 2]))/4
        Lhat = ((1-np.cos(k))*np.column_stack([H0, H1, H0]))@np.array(L, float).reshape(3, 3)
        D = -1/(N**2*np.sin(k/2)**2)
        D[:, 0] *= 4
        factor = -.5j*N**2*(sk@n)*np.prod(D, axis=1)
        expected = np.zeros((len(u), 6), complex)
        expected[:, [0, 1, 3]] = factor[:, None]*Lhat
        assert np.max(abs(coeff[u, v]-expected)) < 1.e-13
        wedge = (sk[:, 0]*Lhat[:, 2]-sk[:, 1]*Lhat[:, 1]+sk[:, 2]*Lhat[:, 0])
        probe = (u == 1) & (v == 5)
        assert np.max(abs(coeff[1, 5])) > 1.e-6
        if level == 6:
            assert np.max(abs(wedge)) < 1.e-13
        else:
            assert abs(abs(wedge[probe].item())-2.3081604267e-5) < 1.e-13
        print("l =", level, "checked all", len(u), "angles, nonzero mixed mode at P=1,Q=5")


class Record(Trial):
    def e(self, p):
        values = waves(p, self.j, True)
        return BASE@(I+kappa*values.swapaxes(-2, -1)@np.array(axes))


def physical_loops():
    tests = np.stack([ETA@BASE@np.array(B, float)@BASE.T@ETA for B in SKEW])
    for j in (4, 7, 10):
        N = 2**j
        t = np.random.default_rng(410+j).integers(N, size=(24, 4))/N
        assert np.array_equal(Record(j).e(t), Record(j+1).e(t))
        E, K, phi, y = site_rows(Record(j), t, 1/N, ETA, (0, 15))
        H = np.einsum('sxab,kab->sxk', K[:, :, 3]/N**2, tests)/np.linalg.det(BASE)
        expected = -kappa**2*mix(t, j, True)
        assert np.max(abs(H-expected)) < 1.e-12 and np.max(abs(H)) > 1.e-9
        assert np.max(abs(K[:, :, :3]/N**2)) < 1.e-12
        assert np.max(abs(y/N)) < 1.e-11
        assert np.max(abs(E)) == np.max(abs(phi)) == 0
    print("physical loops, old sites and 6 projections in each sector: j=4,7,10")


if __name__ == "__main__":
    determinants()
    exact_angle()
    shift_test()
    groups()
    joint_modes()
    physical_loops()
