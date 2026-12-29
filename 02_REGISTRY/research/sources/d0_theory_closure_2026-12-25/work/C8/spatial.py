"""C8. Spatial waves, arbitrary passive components and a free length."""
from itertools import product

import numpy as np
import sympy as sp

from check import BASE, ETA, G, PAIRS, SKEW, site_rows, symbol, wedge
from birth import Trial, a, b, I

E = sp.eye(4)
STEP = 1/64


def angular(g, angles):
    t = sp.Matrix(angles)
    s = sp.Matrix([2*x/(1+x*x) for x in t])
    d = sp.diag(*[(1-x*x)/(1+x*x) for x in t])
    v = g.inv()*s
    w = g.inv()*(d-E)*s
    mu = s.dot(v)
    amplitude = sp.Matrix([0]*17+[-2*wedge(s, E[:, i])[j, k] if i < 3 else 0
                                 for i in range(4) for j, k in PAIRS]+list(-s))
    # Only the 17 frame/Phi and 18 active angular rows.
    H = symbol(g, t).row_join(amplitude)[:35, :]
    z = sp.Matrix(sp.symbols("z:3"))
    ell = sp.Symbol("ell")
    eq = [s[:3, 0].dot(z), (d*s)[:3, 0].dot(z)]
    for i, r in product(range(3), repeat=2):
        eq.append(4*ell*(mu*g.inv()[i, r]-v[i]*v[r])
                  -z[r]*(w[i]+(d[r, r]-d[i, i])*v[i])
                  -z[i]*(w[r]+(d[i, i]-d[r, r])*v[r])
                  -int(r == i)*z[r]*t[r]*mu)
    J = sp.Matrix(eq).jacobian([*z, ell])
    expected = sp.zeros(J.rows, H.cols)
    expected[:, 25:28] = J[:, :3]
    expected[:, 29] = J[:, 3]
    null = sp.Matrix.hstack(*H.nullspace())
    assert (expected*null).is_zero_matrix
    return J.rank(), J[[0, 1, 2, 6, 10], :].rank()


def ranks():
    x, y = sp.symbols("x y")
    z = (x, y, 1-x-y)
    lhs = sum(v*(1-v)/(sp.Rational(1, 2)-v) for v in z)
    assert sp.cancel(lhs-4*sp.prod(z)/sp.prod(1-2*v for v in z)) == 0
    for v in ((1, 0, 0), (1, -1, 0), (1, 2, 0), (1, 1, -1), (1, 2, 3)):
        assert angular(G, [*v, 0])[0] == 4
    A = sp.Rational(1, 4)
    H = sp.Matrix([[1, 0, A], [0, 2, A], [A, A, 1]])
    g = sp.diag(-H.inv(), 1)
    assert angular(g, [1, 1, 0, 0]) == (4, 3)
    assert angular(g, [0, 0, 2, 0]) == (4, 3)
    print("35 C2 rows imply (457) on seven exact tests, (458) exact")
    print("axis and two equal angles: three diagonal equations and two constraints rank 3, full rank 4")


def moment():
    # Passive source on the right, in the normalization of RECOVERY.
    g = G
    q = sp.symbols("l:6")
    L = sum((v*S for v, S in zip(q, SKEW)), sp.zeros(4))
    p = sp.Matrix([*sp.symbols("p:3"), 0])
    rhs = sp.Matrix([0]*18+[2*v for v in q]+list(3*p))
    sol = symbol(g, [0]*4)[17:, 1:].inv()*rhs
    X = sum((v*S for v, S in zip(sol[18:24, 0], SKEW)), sp.zeros(4))
    z = sol[24:, 0]
    U = X*g[:, 3]/g[3, 3]
    assert (4*U+z-2*g.inv()*L[:, 3]).is_zero_matrix
    assert (z-4*g.inv()*p+2*g.inv()*L[:, 3]/3).is_zero_matrix
    active = L.copy()
    active[3, :] = sp.zeros(1, 4)
    active[:, 3] = sp.zeros(4, 1)
    H = -g.inv()[:3, :3]
    read = (4*U+z)[:3, 0].jacobian(q)
    assert read.rank() == 3 and read[:, (0, 1, 3)].is_zero_matrix
    J = X[:3, :3].subs({q[i]: 0 for i in (2, 4, 5)})
    assert (J-g[3, 3]*H*active[:3, :3]*H/2).is_zero_matrix
    print("28x28 moment: arbitrary six passive entries and three gradients, (463) rank 3")


def tri(t):
    return np.abs(t-np.rint(t))


def f(j, t):
    return sum(2**(-m/2)*tri(2**m*t) for m in range(j))


class Spatial(Trial):
    def __init__(self, j, mode):
        super().__init__(j)
        self.mode = mode

    def e(self, x):
        F = (BASE+STEP*(np.outer(BASE[:, 1], a)*f(self.j, x@a)[..., None, None]
                        +np.outer(BASE[:, 2], b)*f(self.j, x@b)[..., None, None]))
        if self.mode == 1:
            # The spatial part and the length stay fixed.
            F[..., 0, :3] += STEP*np.sin(2*np.pi*x[..., [1, 2, 0]]*np.array([1, 7, 2]))
        if self.mode == 2:
            # One rough scalar on each of four different oblique directions.
            Q = np.array([[3, 2, -1, 1], [-1, 3, 1, 4], [2, -2, 3, 5], [0, 0, 0, 0]])
            t = x@Q
            F[..., 0, :] += STEP*sum(2**(-m/5)*tri(2**m*t) for m in range(self.j))
        return F


def passive(record, x, h):
    E = record.e(x)
    F = E[:, 1:, :3]
    r = E[:, 0, :3]
    lam = E[:, 0, 3]
    j = record.j
    t, w = x@a, x@b
    difference = lambda t, u: f(j, t+h*u)-f(j, t)
    W = (difference(t, 1)*difference(w, 1)-difference(t, -1)*difference(w, -1))/(2*h)
    coeff = -STEP**2*W/((1+STEP*f(j, t))*(1+STEP*f(j, w)))
    rhs = np.zeros((len(x), 3))
    for i in range(3):
        for sign in (-1, 1):
            P = record.e(x+sign*h*I[i])
            rhs -= sign*np.cross(P[:, 1:, :3], (P[:, 0, :3]-r)[:, None, :])[:, :, i]/(2*h)
    axial = np.linalg.solve(F, rhs[:, :, None])[:, :, 0]
    out = np.zeros((len(x), 6))
    out[:, 2] = coeff
    out[:, 0] = axial[:, 2]+coeff*r[:, 1]
    out[:, 1] = -axial[:, 1]+coeff*r[:, 2]
    out[:, 3] = axial[:, 0]
    out[:, (0, 1, 3)] /= lam[:, None]
    return out


def original_rows():
    for j in (4, 7, 9):
        h = 2.**(-j)
        x = np.random.default_rng(j+449).integers(2**j, size=(30, 4))*h
        fixed = []
        for mode in range(3):
            rec = Spatial(j, mode)
            E = rec.e(x)
            assert np.array_equal(E, Spatial(j+1, mode).e(x))
            assert np.min(np.linalg.det(E)) > 0
            ef, K, pf, y = site_rows(rec, x, h, ETA, (0, 15))
            assert np.max(abs(ef)) == np.max(abs(pf)) == 0
            if mode < 2:
                assert np.max(abs(y)) < 1.e-9 and np.max(abs(K[:, :, :3])*h) < 1.e-9
            else:
                assert np.max(abs(K[:, :, :3])*h) > 1.e-3
            theory = passive(rec, x, h)
            actual = []
            for skew in SKEW:
                test = ETA@E@np.asarray(skew, float)@np.swapaxes(E, -1, -2)@ETA
                actual.append(h*np.einsum("pnab,nab->pn", K[:, :, 3], test)/np.linalg.det(E))
            observed = np.stack(actual, axis=-1)
            assert np.max(abs(observed-theory[None])) < 1.e-9
            fixed.append(theory)
        for ix in (1, 2):
            assert np.max(abs(fixed[ix][:, (2, 4, 5)]-fixed[0][:, (2, 4, 5)])) == 0
            assert np.max(abs(fixed[ix]-fixed[0])) > 1.e-4
        assert np.max(abs(fixed[0][:, 2])) > 1.e-5
    print("nine records, two sectors: retained sites, all six passive entries, shift and length controls")


def corrected_test():
    # Finite Fourier counterpart of (471); odd size avoids real Nyquist modes.
    n = 13
    k = np.fft.fftfreq(n)*n
    q = np.stack(np.meshgrid(k, k, k, indexing="ij"), axis=-1)
    norm2 = np.maximum(np.einsum("...i,...i->...", q, q), 1.)
    def projection(v):
        freq = np.fft.fftn(v, axes=(0, 1, 2))
        along = np.einsum("...i,...i->...", freq, q)/norm2
        freq -= along[..., None]*q
        freq[0, 0, 0] = 0.
        return np.fft.ifftn(freq, axes=(0, 1, 2)).real

    rng = np.random.default_rng(471)
    A = rng.uniform(-.05, .05, (n, n, n, 3, 3))
    w = rng.normal(size=q.shape)
    perturb = lambda v: np.einsum("...ij,...j->...i", A, v)
    assert np.linalg.norm(projection(perturb(w))) > 1.
    correction = np.zeros_like(w)
    for _ in range(20):
        correction = -projection(perturb(w+correction))
    v = w+correction+perturb(w+correction)
    assert np.max(abs(projection(v-w))) < 1.e-13
    assert np.linalg.norm(v) <= np.linalg.norm(w)*1.4
    print("finite projection: 13^3 slots, naive change detected, projected test error < 1e-13")


if __name__ == "__main__":
    ranks()
    moment()
    original_rows()
    corrected_test()
