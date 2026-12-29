"""C8: changing the physical direction of the frequency packet (264)."""
from itertools import product
from math import log, pi

import numpy as np
import sympy as sp

from check import BASE, ETA, EYE, G, I, PAIRS, SKEW, site_rows, symbol
from ring import pairing

E0 = EYE[:, 0]
AXES = [EYE[:, 1], EYE[:, 2], EYE[:, 1]+EYE[:, 2], EYE[:, 1]-EYE[:, 2]]


def transverse():
    # Substitute the 28 inner unknowns and p before imposing the e rows.
    # The four columns correspond to e^{-1} w, in the actual frame.
    cases = 0
    for g, b in product([G, sp.diag(-1, -1, -1, 1),
                         sp.Matrix([[0, 0, 0, 1], [0, -1, 0, 0], [0, 0, -1, 0], [1, 0, 0, 1]])],
                        AXES):
        L = sp.Matrix.hstack(*(pairing(b, EYE, EYE[:, i]*EYE[:, j].T, 0)
                               for i, j in product(I, I)),
                             pairing(b, EYE, sp.zeros(4), 1)).T
        Q = symbol(g, [0]*4)[17:, 1:]
        A = sp.Matrix.hstack(*(pairing(b, EYE, EYE[:, i]*E0.T, 0) for i in I))
        mat = L.row_join(sp.zeros(17, 1)).col_join(Q.row_join(L[16, :].T))
        full = mat.row_join(sp.zeros(17, 4).col_join(A))
        assert mat.rank() == 29 and full.rank() == 32
        z = full.nullspace()[0]
        pol = z[29:, :]
        assert pol != sp.zeros(4, 1)
        assert sp.Matrix.hstack(g*pol, b).rank() == 1
        assert z[18:29, :].is_zero_matrix
        # If only the background is used, this nonzero choice passes.
        w = g.inv()*b
        v = sp.Rational(1, 8)*E0
        change = EYE+w*v.T
        assert change.det() != 0
        current = change.T*g*w
        assert current == b+(w.T*g*w)[0]*v
        assert sp.Matrix.hstack(current, b).rank() == 2
        cases += 1
    print("Exact lower block: 29 -> 32 with four polarizations, one surviving direction")
    print("Cases", cases, "background direction lost in the actual frame")


def unit(d):
    # 2^d sin(2 pi / 2^d), also for an aliased frequency.
    return np.where(d >= 2, 2*pi*np.sinc(np.exp2(1.-np.maximum(d, 2))), 0.)


def concentration(j):
    m = np.arange(2, j-1)
    c2 = 1./(m*np.log(m))
    p = m*m
    indices = p >= j
    sq = np.sum(c2*(unit(j-m)-unit(j-p))**2)/2
    return np.sum(c2[indices]), sq


def samples(j, x, b):
    n = 1 << j
    r = np.zeros(x.shape)
    e0 = np.eye(4)[0]
    for m in range(2, j+35):
        p = m*m
        phase = (((0 if p >= j else 1 << p)*x[..., 0]
                   +(0 if m >= j else 1 << m)*(x@b)) % n)*(2*pi/n)
        direction = e0*2.**(-m)+b*2.**(-p)
        r += np.cos(phase)[..., None]*direction/np.sqrt(m*log(m))
    return r


def free_rows(j, b):
    n = 1 << j
    eps = 1/8
    x = np.random.default_rng(264+j).integers(n, size=(8, 4))
    w = BASE@np.linalg.solve(BASE.T@ETA@BASE, b)

    class Frame:
        def e(self, grid):
            r = samples(j, np.rint(n*grid).astype(np.int64), b)
            return BASE+eps*w[:, None]*r[..., None, :]

        def K(self, grid, i, sector):
            return np.zeros(grid.shape[:-1]+(4, 4))

        def y(self, grid, sector):
            return np.zeros_like(grid)

        def phi(self, grid, sector):
            return np.zeros(grid.shape[:-1])

    r = samples(j, x, b)
    assert np.max(abs(r-samples(j+1, 2*x, b))) < 1.e-13
    E = Frame().e(x/n)
    assert np.min(np.linalg.det(E)) > 0
    ge, gk, gp, gy = site_rows(Frame(), x/n, 1/n, ETA, (0, 15))
    assert np.max(abs(ge))+np.max(abs(gp)) < 1.e-8
    # Second minors are exactly affine for this example. The y free row
    # is linear in the other sites when all local bases are kept at E.
    skews = np.array([np.array(q, dtype=float) for q in SKEW])
    for loc, (e, node) in enumerate(zip(E, x)):
        expected = np.zeros(28)
        xi = np.linalg.solve(e, eps*w)
        e0 = np.eye(4)[0]
        for m in range(2, j):
            p = m*m
            freq = b*(1 << m)+e0*(0 if p >= j else 1 << p)
            k = freq*(2*pi/n)
            angle = (freq@node % n)*(2*pi/n)
            A = np.outer(xi, 2.**(-m)*e0+2.**(-p)*b)/np.sqrt(m*log(m))
            s = np.sin(k)
            C = np.diag(np.cos(k/2)**2)
            z = A.trace()*s-A.T@s
            for i in I:
                wedge = lambda y, z: np.outer(y, z)-np.outer(z, y)
                L = -2*(wedge(z, np.eye(4)[i])-wedge(s, A[i]))
                expected[6*i:6*i+6] -= n*np.sin(angle+k[i]/2)*np.cos(k[i]/2)*np.array(
                    [L[a, c] for a, c in PAIRS])
            expected[24:] -= n*np.sin(angle)*(C@A.T@s-np.trace(C@A)*s)
        for sector in (0, 1):
            forms = ETA@e@skews@e.T@ETA
            actual = np.r_[.5*np.einsum("rij,bij->rb", gk[sector, loc]/n, forms).ravel(),
                           e.T@gy[sector, loc]]*4/np.linalg.det(e)
            assert np.max(abs(actual-expected)) < 2.e-8, (actual, expected)
    assert np.max(abs(gy)) > 1.e-4
    assert np.max(abs(gk[:, :, :3]/n)) > 1.e-4


if __name__ == "__main__":
    transverse()
    for a in AXES:
        for depth in (7, 11):
            free_rows(depth, np.array(a, dtype=int).ravel())
    print("Both sectors: old samples and all 28 free rows, 4 transverse directions")
    print("j        band mass       curl square")
    for j in (16, 64, 256, 4096, 65536, 1048576):
        mass, second = concentration(j)
        print("%7d  %.8f      %.8f" % (j, mass, second))
    print("limits   %.8f      %.8f" % (log(2), 2*pi**2*log(2)))
    assert abs(mass-log(2)) < .001 and abs(second-2*pi**2*log(2)) < .01
