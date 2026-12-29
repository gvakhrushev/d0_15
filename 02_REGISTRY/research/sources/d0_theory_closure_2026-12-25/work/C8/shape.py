"""C8. Change of shape, a second-order cancellation and dyadic continuation."""
from itertools import product

import numpy as np
import sympy as sp

from birth import Trial
from check import ETA, SKEW, site_rows, symbol
from helicity import I, Q, mu, cayley_value
from length import H3, KEEP, metric
from three_steps import fast
from two_factors import total

E = np.array([[0, 0, 0, 1], [-1, -1, -1, 0], [0, -1, 0, 0],
              [0, 0, -1, 0]], dtype=float)
g = metric(H3, [0, 0, 0])
C = sp.Matrix([[12, -4, 4], [-1, 14, -1], [1, 1, 10]])/12
B = np.array(sp.diag(C, 0), dtype=float)
e = np.array([1, 1, 1, 0])
a, b = e-[2, 0, 1, 0], e-[2, 1, 0, 0]
v = np.array([0, 7, -1, 0])/6
U, V = np.outer(e, a), np.outer(v, b)
root = sp.sqrt(3)


def kernel(t):
    h = symbol(g, [*t, 0])
    # The last column is the full spatial change, not a passive length.
    raw = sp.Matrix(list(sp.diag(C, 0)))
    h = h.row_join(sp.Matrix([0]*17+list(h[:16, 1:29].T*raw)))
    base = sp.Matrix.hstack(*h[KEEP, :].nullspace())
    return h, base


def exact():
    assert np.array_equal(E.T@ETA@E, np.array(g, dtype=float))
    assert np.linalg.det(E) == 1
    D = H3.inv()*C
    assert D == D.T and D.is_positive_definite and D.det() == sp.S(133)/144
    h, P = kernel([root]*3)
    assert P.shape == (30, 2)
    x = next(p for p in P.columnspace() if p[-1])
    x = (x/x[-1]).applyfunc(sp.simplify)
    Z = sp.Matrix([8, -3, -5])
    assert x[0] == -sp.S(1)/3 and x[25:28, :]*root == Z
    f = sp.Matrix([1, 1, 1]).cross(sp.Matrix([0, 7, -1])/6)
    assert f == sp.Matrix([-8, 1, 7])/6
    forcing = sp.zeros(45, 1)
    for i, row in enumerate((37, 39, 40)):
        forcing[row] = 3*root*f[i]/2
    assert (h*x-forcing).applyfunc(sp.simplify).is_zero_matrix
    print("45 exact cancellations, sqrt(3) z =", list(root*x[25:29, :]),
          "sqrt(3) K3 residual before adding the waves =", list(root*forcing[35:41, :]))
    def read(Q):
        return 4*Q[21, :]+Q[25, :]
    assert (read(P)-8*root*P[29, :]).applyfunc(sp.simplify).is_zero_matrix
    kids = []
    for sig in product((1, -1), repeat=3):
        q = [1/root if s == 1 else -root for s in sig]
        _, Dq = kernel(q)
        assert (read(Dq)+8*root*Dq[29, :]).applyfunc(sp.simplify).is_zero_matrix
        transfer = sp.diag(*([1]+[s for s in sig for _ in range(6)]+[2]*10+[1]))
        kids.extend((transfer*Dq).columnspace())
    print("4 W3[03]+z0, coefficients of sqrt(3) L: +8 parent, -8 every child.")
    m = sp.Matrix.hstack(P, *kids)
    probe = sp.Matrix([[*P[-1, :]]+[0]*len(kids)])
    assert m.rank() == m.col_join(probe).rank()
    print("Free six passive rows at all nine nodes. Rank before/after probing L:",
          m.rank(), m.col_join(probe).rank())
    values = []
    for j in range(4):
        X = sum((x[1+6*j+i]*A for i, A in enumerate(SKEW)), sp.zeros(4))
        values.append(E@np.array(X, dtype=float)@E.T@ETA*(2 if j < 3 else 1))
    return np.stack(values), E@np.array(x[25:29, 0], dtype=float).ravel()


def test_loops(rot, z):
    n = np.indices((3, 3, 3, 1)).reshape(4, -1).T
    class Local:
        def e(self, p):
            def y(u):
                return (np.cos(Q*(p@u))-1)[..., None, None]
            return E@(I+eps**2*y(e)*B)@(I+eps*(y(a)*U+y(b)*V))

        def phi(self, p, sector):
            return -eps**2*(np.cos(Q*(p@e))-1)/3

        def y(self, p, sector):
            return -eps**2*np.sin(Q*(p@e))[..., None]*z

        def K(self, p, r, sector):
            return -eps**2*np.sin(Q*(p@e))[..., None, None]*rot[r]
    print("Frozen leading terms of the tails, maxima in units eps^3:")
    for d in (6, 8, 10):
        eps = 2.**-d
        rows = site_rows(Local(), n, 1., ETA, (0, 15))
        err = [np.max(abs(r))/eps**3 for r in rows]
        print(d, " ".join(f"{v:.6f}" for v in err))
        assert max(err) < 100

phase = (I[2]-I[0]).astype(int)
d, u = I[0]+I[2], I[1]
W1 = np.outer(d, u)-np.outer(u, d)
W3 = np.outer(I[3], d)-np.outer(d, I[3])
rot = E@np.stack([0*W1, W1, 0*W1, W3])@E.T@ETA
square = np.trace(rot@rot, axis1=-1, axis2=-2)/2
bracket = (rot[1]@rot[3]-rot[3]@rot[1])@ETA


def tail(m):
    return np.sqrt(3/m)/64


def fields(j, n, return_F=False):
    x, y, w = n@a, n@b, n@e
    F = np.zeros(n.shape[:-1]+(4, 4))+I
    L = np.zeros(x.shape)
    for k in range(3, j+1):
        t, z = tail(k), (tail(k+1) if k < j else 0.)
        f, r, l = (fast(q, j, k).real-1 for q in (x, y, w))
        F += (t-z)*(f[..., None, None]*U+r[..., None, None]*V)
        L += (t*t-z*z)*l
    if return_F:
        return F[..., :3, :3]
    return E@(I+L[..., None, None]*B)@F, -L/3


class Record(Trial):
    def K(self, x, r, sector):
        n = np.rint(np.ldexp(x@phase, self.j))
        value = np.ldexp(mu*np.cos(Q*(n % 3)), -self.j)
        return cayley_value(value, np.where(square[r] == 0, 1., square[r]))[..., None, None]*rot[r]


def stored():
    rng = np.random.default_rng(1328)
    n = rng.integers(-1000, 1000, size=(61, 4))
    for j in range(3, 25):
        for old, new in zip(fields(j, n), fields(j+1, 2*n)):
            assert np.max(abs(old-new)) < 1.e-13
        for r in (1, 3):
            def R(i, t):
                p = np.ldexp(n.astype(float), -j)+t*np.ldexp(I[r], -j-2)
                X = Record(i).K(p, r, 0)
                return np.linalg.solve(I-X/2, I+X/2)
            assert np.max(abs(R(j, 2)-R(j+1, 1)@R(j+1, 3))) < 1.e-13
    print("Full infinite tails and product of both half-edges, grids 3 through 25.")


def norms():
    print("Free cofactors near zero, RMS divided by t_j^2:")
    n = np.indices((3, 3, 3, 1)).reshape(4, -1).T
    D = np.eye(4, dtype=int)[:3]
    sites = np.concatenate([n+x for x in np.vstack([D, -D])])
    target = 3*np.sqrt(3/2)*np.linalg.norm(np.cross(e[:3], v[:3]))/4
    for j in (3, 8, 32, 128, 512):
        delta = fields(j, sites, True)-I[:3, :3]
        cof = np.cross(delta[:, :, [1, 2, 0]], delta[:, :, [2, 0, 1]], axis=1)
        cof = cof.reshape(6, 27, 3, 3)
        N = np.einsum("insi->ns", cof[:3]-cof[3:])/2
        rms = np.linalg.norm(N)/np.sqrt(27)/tail(j)**2
        print(j, f"{rms:.7f}")
    assert abs(target-rms) < .01
    print(f"Limit {target:.7f}")


if __name__ == "__main__":
    test_loops(*exact())
    stored()
    norms()
    print("One whole torus per grid, 48 orientations and both meters.")
    print("  i  sites     full C6       (981)     e        K        Phi      y   (maxima)")
    for j in (3, 4, 5):
        total(j, field_fn=fields, record=Record, commutator=bracket, phase=phase)
