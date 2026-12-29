"""C8. Independent controls for plane-supported corrections, (354)-(374)."""
from itertools import product

import numpy as np
import sympy as sp

from check import EYE, G, SKEW, symbol, wedge
from coupling import transverse


def contraction(g, t):
    # Use all 16 coframe components and the eight transverse columns
    # annihilating the first 17 rows, with the zeroth angle fixed to zero.
    H = symbol(g, t)
    A = sp.Matrix(4, 4, sp.symbols("a:16"))
    X = transverse(t)*sp.Matrix(sp.symbols("a16:24"))
    z = X[18:22, 0]
    eq = sp.zeros(16, 1).col_join(H[:16, :].T*A.reshape(16, 1))+H[:, 7:]*X
    D = sp.diag(*[(1-u*u)/(1+u*u) for u in t])
    s = (D+EYE)*t
    assert not any(sp.expand(c) for c in eq[:17, :])
    P = (sp.trace(A)*g.inv()-(A*g.inv()+g.inv()*A.T))[:3, :3]
    B = g.inv()[:3, :3]
    L = B.det()*(sp.trace(B.inv()*P)*B.inv()-B.inv()*P*B.inv())
    u = g.inv()*s
    for r in range(3):
        val = sum([M*eq[17+6*r+i, 0] for i, M in enumerate(SKEW)], sp.zeros(4))
        beta = (g.inv()*(D-EYE)*s)[r]+t[r]/2*s.dot(u)
        x = sp.eye(3)[:, r].cross(s[:3, :])
        assert sp.expand((g.inv()*val*u)[r]+z[r]*beta-x.dot(L*x)) == 0

    basis = [sp.diag(1, 1, 1, -1)]+[EYE[:, 3]*EYE[:, i].T for i in range(3)]
    p, d = sp.symbols("p d")
    r = sp.Matrix([*sp.symbols("v:3"), 0])
    rep = d*basis[0]+EYE[:, 3]*r.T
    free = H[:16, :].T*rep.reshape(16, 1)+p*H[16, :].T
    assert free[:19, :].applyfunc(sp.expand).is_zero_matrix
    C = (D+EYE)/2
    y = sp.Matrix([s[i]*(2*d-(C.trace()-C[i, i])*(p+d)) for i in range(4)])
    assert (free[-4:, :]-y).applyfunc(sp.expand).is_zero_matrix
    passive = sum([M*free[19+i, 0] for i, M in enumerate(SKEW)], sp.zeros(4))
    assert (passive.subs(d, 0)-2*wedge(s, r)).applyfunc(sp.expand).is_zero_matrix
    assert sp.Matrix(list(P)).jacobian(list(A)).rank() == 6
    assert sp.Matrix.hstack(*[(g*e+e.T*g).reshape(16, 1) for e in basis]).rank() == 4
    assert all(P.subs(dict(zip(A, e))).is_zero_matrix for e in basis)


def factors():
    # Parent coordinates k=(u+v,u,v) or (v,u-v,-u-v).
    U, V, W = sp.symbols("U V W", nonzero=True)
    si = lambda z: (z-1/z)/(2*sp.I)
    co = lambda z: (z+1/z)/2
    lines = [(U*V, U, V), (V, U/V, 1/(U*V))]
    for line, m in zip(lines, (1, 2)):
        signs = [(a, b, c) for a, b, c in product((-1, 1), repeat=3)
                 if a**m*b*c == 1]
        assert len(signs) == 4
        bar = sp.zeros(3, 1)
        for e in signs:
            q = [z*s for z, s in zip(line, e)]
            zeta = 1 if m == 1 else co(q[0])
            bar += (sum(map(co, q))+zeta)*sp.Matrix(list(map(si, q)))/2
        delta = bar-sp.Matrix([si(z*z) for z in line])
        answer = (sp.zeros(3, 1) if m == 1 else
                  sp.Matrix([si(V**2), si(U**2)-si(V**2), -si(U**2)-si(V**2)]))
        assert (delta-answer).applyfunc(sp.cancel).is_zero_matrix
        assert not (bar/2-sp.Matrix([si(z*z) for z in line])).applyfunc(sp.cancel).is_zero_matrix
        if m == 1:
            Q = sp.Matrix([[1, *e] for e in signs])
            assert Q.T*Q == 4*EYE
        else:
            assert sp.Matrix.hstack(answer.subs({U: 1, V: 2}),
                                    answer.subs({U: 2, V: 1})).rank() == 2
    print("P9: half-step and 4 branches exact; 111 has zero mismatch, 211 spans two directions")

    p = sp.Matrix([U, V, W])
    diff = (1+sum(1-x for x in p))*sum(p)-4*sum(x*(1-x) for x in p)
    squares = sum((p[i]-p[j])**2 for i in range(3) for j in range(i))
    assert sp.expand(diff-p.dot(p)-squares) == 0
    # Losing the common zeroth moment in P8 defeats this growth bound.
    assert (diff-sum(p)).subs({z: sp.Rational(1, 10) for z in p}) < 0
    print("P8: growth minus sum(p^2) is sum of 3 squares; loss of zeroth moment fails")


def residues():
    # True Fourier coefficients on a 2D grid. The equality case in (362)
    # is replicated on every sheet. Test also the shifted plane n.q=pi.
    rng = np.random.default_rng(20261226)
    nside = 32
    n = nside//2
    u, v = np.indices((n, n))
    for m in (1, 2):
        k0, k1, k2 = (u+v, u, v) if m == 1 else (v, u-v, -u-v)
        signs = [(i, j, k) for i, j, k in product(range(2), repeat=3)
                 if (m*i+j+k) % 2 == 0]
        fields = rng.normal(size=(2, n, n, 4))
        parent = fields.mean(-1)*2
        err = fields-parent[..., None]/2
        np.testing.assert_allclose(np.sum(fields**2, -1)-parent**2, np.sum(err**2, -1))
        assert np.mean(np.sum(err**2, -1)) > 1
        child = np.zeros((nside,)*3)
        for i, j, k in signs:
            child[(k0+i*n) % nside, (k1+j*n) % nside, (k2+k*n) % nside] = parent[0]/2
        for kid in (child, np.roll(child, n, axis=1)):
            expected = np.zeros((n,)*3)
            expected[k0 % n, k1 % n, k2 % n] = parent[0]
            old = np.fft.fftn(np.fft.ifftn(kid)[::2, ::2, ::2])*4
            np.testing.assert_allclose(old, expected, atol=1.e-12)
            np.testing.assert_allclose(np.sum(kid**2), np.sum(expected**2))
        assert not (child*np.roll(child, n, axis=1)).any()
    print("32^3 -> 16^3: saturation and coset warning; shifted planes can give the same old data")


def products():
    # The two coordinates of (374) are independent on every dyadic grid.
    # Compute the grid squares and test tightness on dyadic angular sets.
    for j in (5, 7, 9):
        N = 2**j
        x = np.arange(N)
        a = sum(2**(-d/2)*(1-2*((x >> (d-1)) % 2)) for d in range(1, j+1))
        W = (np.outer(a, a)-np.outer(np.roll(a, 1), np.roll(a, 1)))/2
        h = 1/N
        sq = ((1-h)**2-(-1/3-h+4*h*h/3)**2)/2
        np.testing.assert_allclose(np.mean(W**2), sq)
        c = np.abs(np.fft.fftn(W)/N**2)**2
        for d in (2, 3, 4):
            step = 2**(j-d)
            w = c[::step, ::step].sum()
            r = 2.**(-d)
            expected = ((1-r)**2-(-1/3-r+4*r*r/3)**2)/2
            np.testing.assert_allclose(w, expected)
            assert w/sq > (2.**d/N)**2
    print("5,7,9: dyadic masses at depths 2,3,4 agree with the exact finite moments, not uniform")


if __name__ == "__main__":
    null_axes = sp.ones(4)-sp.diag(1, 1, 1, 0)
    for g in (G, sp.diag(-1, -1, -1, 1), null_axes):
        assert (-g.inv()[:3, :3]).is_positive_definite
        for t in (sp.Matrix([-1, 2, 3, 0]), sp.Matrix([2, sp.Rational(1, 7), 1, 0])):
            contraction(g, t)
    print("P1-P4: 3 metrics x 2 rational angles, 24 symbolic inputs; ranks 6,4, P3 signs exact")
    factors()
    residues()
    products()
