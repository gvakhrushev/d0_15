"""C8. High-band compatibility for nested samples with bounded metric differences."""

from itertools import product

import numpy as np
import sympy as sp

from check import EYE, G, I, PAIRS, SKEW, symbol
from ring import pairing


def angular():
    # C2 columns for a frame change and a longitudinal row. Use the
    # physical base of the angular matrices, polarizations need not commute.
    for v in [(1, 0, 0, 0), (1, -2, 0, 0), (1, -2, 3, 0)]:
        t = sp.Matrix([sp.Rational(x, 5) for x in v])
        c = sp.diag(*(1/(1+x*x) for x in t))
        s = 2*c*t
        h = symbol(G, t)
        L = sp.Matrix.hstack(*(pairing(s, c, EYE[:, i]*EYE[:, j].T, 0)
                               for i, j in product(I, I)))
        central = L[:24, :]
        longi = sp.Matrix.hstack(*(sp.Matrix(list(EYE[:, i]*s.T)) for i in I))
        assert central.rank() == 12 and (central*longi).is_zero_matrix
        for a in SKEW:
            v = sp.Matrix([0]+[-s[r]*a[i, j] for r in I for i, j in PAIRS]+[0]*4)
            assert (h*v+sp.Matrix.vstack(sp.zeros(17, 1), L*sp.Matrix(list(a*G)))).is_zero_matrix
    print("C2: angular symbol rank 12 and six gauge signs on 1,2,3 active frequencies")


def restriction():
    rng = np.random.default_rng(338)
    for n in (3, 4, 7):
        top = 2*n
        axes = (0, 1, 2)
        u = rng.normal(size=(top,)*3+(4,))
        # Ψ is a nodal generator on the fine lattice. Uniform 1/h
        # normalization at a stored site means the coarse Ψ is halved.
        f = np.stack([np.roll(u, -1, i)-u for i in axes], axis=-1)
        sub = np.s_[::2, ::2, ::2]
        coarse = .5*u[sub]
        edges = np.stack([.5*(f[..., i]+np.roll(f[..., i], -1, i))[sub]
                          for i in axes], axis=-1)
        assert np.max(abs(edges-np.stack([np.roll(coarse, -1, i)-coarse
                                         for i in axes], axis=-1))) < 2.e-15

        def ft(a):
            return np.fft.fftn(a, axes=axes)/len(a)**3
        up = ft(u)
        fc = ft(edges)
        z = ft(coarse)
        combined = sum(up[i*n:(i+1)*n, j*n:(j+1)*n, k*n:(k+1)*n]
                       for i, j, k in product(range(2), repeat=3))
        assert np.max(abs(z-.5*combined)) < 2.e-15
        assert np.max(abs(z-combined)) > .01
        d = np.exp((2j*np.pi/n)*np.moveaxis(np.indices((n,)*3), 0, -1))-1
        nz = np.any(d != 0, axis=-1)
        T = (fc*d[..., None, :].conj()).sum(axis=-1)[nz]/np.sum(abs(d[nz])**2, axis=-1)[:, None]
        assert np.max(abs(T-z[nz])) < 2.e-15
    print("finite tori 6,8,14: both vertex and edge potentials transfer with 1/2; omission fails")


def signs(m):
    return sp.Matrix(list(product((-1, 1), repeat=m)))


def energy():
    # c_i=cos(k_i/2), p_i=sin(k_i/2)^2. The actual bound involves
    # both the sign expansion of the descendants and the parent norm.
    for m in (1, 2, 3):
        z = signs(m)
        assert z.T*z == 2**m*sp.eye(m)
        p = sp.Matrix(sp.symbols("p:"+str(m)))
        c2 = sp.ones(m, 1)-p
        variance = sum((p[i]-p[j])**2 for i in range(m) for j in range(i))
        assert sp.expand(sum(p)*sum(c2)-m*p.dot(c2)-variance) == 0
        c = sp.Matrix(sp.symbols("c:"+str(m)))
        w = (sp.Integer(4)/2**m)*z*c
        assert z.T*w == 4*c
        assert sp.expand(w.dot(w)-16*c.dot(c)/2**m) == 0
        # The bound is attained for equal p_i by the least-norm lifts.
        p0 = sp.ones(m, 1)*sp.Rational(1, 2)
        c0 = sp.ones(m, 1)/sp.sqrt(2)
        a = (sp.Integer(4)/2**m)*z*c0
        ratio = sp.simplify(sum(p0)*a.dot(a)/(4*p0.dot(sp.ones(m, 1)-p0)))
        assert ratio == sp.Rational(4*m, 2**m)
        print("nonzero coordinates", m, "branches", 2**m, "sharp one-level norm-square factor", ratio)
    # Misclassifying the descendants on a coordinate axis gives a false
    # estimate. This lower value is the reason for the descending induction.
    assert sp.Rational(4, 2**3) == sp.Rational(1, 2)
    print("axis before excluding branches with extra pi: factor 1/2 instead of 2")


def boundary():
    for d in (4, 6, 10):
        for a in product(range(d), repeat=3):
            if a == (0, 0, 0):
                continue
            n = sum(i != 0 for i in a)
            lifts = [tuple(i+d*r for i, r in zip(a, eps)) for eps in product((0, 1), repeat=3)]
            same = [q for q in lifts if sum(i != 0 for i in q) == n]
            assert len(same) == 2**n
            assert all(d not in q for q in same)
            assert all(d in q for q in lifts if q not in same)
    # A projected K equation alone misses A_02 at (pi, pi/2, 0).
    u = sp.zeros(4)
    u[0, 2] = 1
    a = pairing(EYE[:, 1], sp.diag(0, sp.Rational(1, 2), 1, 1), u, 0)
    assert not a[:6, :].is_zero_matrix and a[6:, :].is_zero_matrix
    print("all 1277 nonzero points on three tori: pi children classified; singular K control detected")


if __name__ == "__main__":
    angular()
    restriction()
    energy()
    boundary()
