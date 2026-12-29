"""C8. All thirteen directions on four links. See THIRTEEN_LAYERS_RU.md."""
from itertools import product

import numpy as np
import sympy as sp

from boost_wave import Data, I, ETA, a, b, c, d, R, T, g, primitive, rough, rows
from check import EYE, G, SKEW, wedge
from corner_drift import wave


# Coordinate labels of the three axes, six face and four body diagonals.
faces = [(j, l, s) for j in range(3) for l in range(j+1, 3) for s in (-1, 1)]
unit = np.eye(3, dtype=np.int64)
body = np.array([[1, p, q] for p, q in product((-1, 1), repeat=2)])
normals = np.vstack([unit, [unit[j]+s*unit[l] for j, l, s in faces], body])
# Wave along e_j lives on link j+1, wave along e_j +/- e_l on the remaining link.
links = np.array([1, 2, 0]+[3-j-l for j, l, s in faces]+[3]*4)
basis = np.column_stack([b, d, a])
target = np.diag([3., 1., 1., 1.])
assert not np.any(np.c_[normals, np.zeros(13)][np.arange(13), links])


def tr(X):
    return X.swapaxes(-1, -2)


def outer(x, y):
    return x[..., :, None]*y[..., None, :]


def spin(m, n):
    return (outer(m, n)-outer(n, m))@ETA


def spheres():
    # Exact exterior derivatives in dr_1,dr_2,dr_3.
    U = sp.eye(3)
    r = sp.Matrix(sp.symbols("r0:3"))
    f = 4/(4+r.dot(r))
    th = f*U
    v = -f*r/2
    def exterior(p):
        H = p.jacobian(r)
        return H.T-H
    def C(j, k):
        return v[k]*U[:, j]-v[j]*U[:, k]
    def zero(M):
        assert not any(M.applyfunc(sp.cancel))
    for i in range(3):
        zero(exterior(th[:, i])+sum((wedge(C(i, j), th[:, j]) for j in range(3)),
                                    sp.zeros(3)))
        for j in range(3):
            zero(exterior(C(i, j))+sum((wedge(C(i, k), C(k, j)) for k in range(3)),
                                      sp.zeros(3))-wedge(th[:, i], th[:, j]))
    # At the rational base, directly use the metric to compute B^-1 B^-t.
    g0 = sp.Matrix(g).applyfunc(sp.Rational)
    D = g0[3, 3]
    u = g0[:3, 3]
    H = (u*u.T/D-g0[:3, :3]).inv()
    assert H == -g0.inv()[:3, :3]
    for row in body:
        p = sp.Matrix(row).cross(u)
        assert p != sp.zeros(3, 1)
        H -= p*p.T/(32**2*D)
    gaps = [H[j, j]-sum(abs(H[j, k]) for k in range(3) if j != k) for j in range(3)]
    assert min(gaps) > sp.Rational(2, 5)
    assert min(abs(H[j, l]) for j, l, _ in faces) > sp.Rational(1, 16)
    print("Torsion zero. Spatial Riemannian metric: sectional curvatures +1. Rational diagonal margins:",
          *(f"{float(p):.6f}" for p in gaps))


class Record(Data):
    def __init__(self, i, amp=1., frozen=False):
        super().__init__(i)
        self.amp = amp
        self.frozen = frozen

    def geometry(self, x):
        s = x[..., 0] if not self.frozen else 0*x[..., 0]
        w = rough(s, self.i)
        dr = R*np.stack([w, 0*w+1, 0*w+1], axis=-1)[..., None, :]
        z = x[..., :3].copy() if not self.frozen else 0*x[..., :3]
        z[..., 0] = primitive(s, self.i)
        r = z@R.T
        f = 1/(1+np.sum(r*r, axis=-1)/4)
        dt = np.broadcast_to(T, x.shape).copy()
        dt[..., 0] *= w
        B = f[..., None, None]*dr
        E = outer(c, dt)
        E[..., :3] += basis@B
        return E, dt, B, dr, -f[..., None]*r/2

    def e(self, x):
        return self.geometry(x)[0]

    @staticmethod
    def columns(dt, B):
        u = np.cross(body, dt[..., None, :3])/32
        A = np.linalg.inv(B)
        H = A@tr(A)-tr(u)@u
        rest = np.diagonal(H, axis1=-1, axis2=-2).copy()
        fac = []
        for j, l, sign in faces:
            q = H[..., j, l]
            z = (np.abs(q)+1/16-sign*q)/2
            fac.append(np.sqrt(z)[..., None]*(unit[j]-sign*unit[l]))
            rest[..., j] -= z
            rest[..., l] -= z
        assert np.all(rest > 0)
        ax = (unit*np.sqrt(rest)[..., :, None])[..., [2, 0, 1], :]
        return np.concatenate([ax, np.stack(fac, axis=-2), u], axis=-2)@tr(B)@basis.T

    def amplitudes(self, x):
        n = np.rint(x[..., :3]/self.h).astype(np.int64)
        return self.amp*wave(n@normals.T, self.i)

    def y(self, x, sector):
        _, dt, B, _, _ = self.geometry(x)
        return -2*np.sum(self.columns(dt, B)*self.amplitudes(x)[..., None], axis=-2)

    def K(self, p, r, sector):
        x = p-self.h*I[r]/2
        E, dt, B, dr, v = self.geometry(x)
        mask = (np.asarray(r)[..., None] == links)
        y = self.columns(dt, B)*(mask*self.amplitudes(x))[..., None]
        # The second column is E_t with the time component removed on active links.
        n = np.einsum('...ij,...j->...i', E, I[r])
        n[..., 0] *= np.asarray(r) == 3
        tang = np.einsum('...ij,...j->...i', dr, I[r, :3])
        bg = basis@(outer(tang, v)-outer(v, tang))@basis.T
        return self.h*(bg+spin(y.sum(axis=-2), n))


def check_positions(model, x):
    E, dt, B, dr, v = model.geometry(x)
    inv = np.linalg.inv(E)
    m = model.columns(dt, B)
    n = tr(E)[..., links, :].copy()
    n[..., 0] *= links == 3
    W = inv[:, None]@spin(m, n)@ETA@tr(inv)[:, None]
    assert np.max(abs(E[:, None]@W@I[links, :, None]-m[..., None])) < 1.e-12
    assert np.max(abs(W@np.c_[normals, np.zeros(13)][..., None])) < 1.e-12
    assert np.min(np.linalg.norm(m, axis=-1)) > 1.e-4
    assert np.max(abs(tr(m)@m-basis@basis.T)) < 1.e-12
    stress = 2*ETA@tr(m)@m+3*I
    assert np.max(abs(stress-target)) < 1.e-12
    assert np.max(abs(E[0].T@ETA@E[0]-g)) < 1.e-12


def records():
    print(" i   storage/h^(4/3)    frame         angle           Phi          y")
    for i in [10, 12, 14]:
        M, F = Record(i), Record(i+1)
        h = M.h
        x = np.zeros((49, 4))
        k = np.arange(49)
        x[:, :3] = h*np.stack([k, (k*7) % 47, -(k*13) % 41], axis=-1)
        check_positions(M, x)
        assert np.max(abs(M.e(x)-F.e(x))) < 1.e-12
        assert np.max(abs(M.y(x, 0)-F.y(x, 0))) < 1.e-12
        assert np.array_equal(M.amplitudes(x), F.amplitudes(x))
        assert np.all(np.max(abs(M.amplitudes(x)), axis=0) > 0.)
        diff = 0.
        for r in range(4):
            def rotation(A, p):
                K = A.K(p+A.h*I[r]/2, r, 0)
                return np.linalg.solve(I-K/2, I+K/2)
            pair = rotation(F, x)@rotation(F, x+F.h*I[r])
            diff = max(diff, np.max(abs(rotation(M, x)-pair))/h**(4/3))
        at = rows(M, x)
        a0, ang, phi, y = [np.max(abs(at[j])) for j in [0, 4, 5, 6]]
        print(f"{i:2}    {diff:12.8f}   {a0:11.5f}  {ang:11.7f}  {phi:11.6f}  {y:11.7f}")
        assert diff < 4. and min(ang, y) > .01


def isolate():
    # One constant column at a time. Gamma is compared to the nine angular
    # rows on the first meter before the two-meter full contraction is summed.
    class Single(Record):
        def amplitudes(self, x):
            return np.broadcast_to(self.amp, x.shape[:-1]+(13,))

    x = np.zeros((1, 4))
    E = Record(10).e(x)[0]
    Inv = np.linalg.inv(E)
    total = np.zeros((4, 4))
    sq = err = 0.
    for index, amp in enumerate(np.eye(13)):
        M = Single(10, amp=amp, frozen=True)
        res = rows(M, x)
        total += res[3][0]
        W = Inv@M.K(M.h*I[3]/2, 3, 0)@ETA@Inv.T/M.h
        gamma = -(W@g)[:3, :3]
        H = np.zeros((3, 3))
        for t, l in product(range(3), repeat=2):
            D = outer(E[:, 3], E[:, l])-outer(E[:, l], E[:, 3])
            H[t, l] = np.sum(res[4][0, 0, t]*(ETA@D@ETA))/(2*np.linalg.det(E))
        H -= np.trace(H)*np.eye(3)/3
        assert abs(np.trace(gamma)) < 1.e-12
        delta = np.max(abs(H+gamma/2))
        assert delta < 1.e-7
        if index >= 9:
            assert np.linalg.norm(gamma) > .001
            err = max(err, delta)
        sq += np.sum(gamma**2)
    coeff = T[3]**2*(T[:3]@T[:3])**2/128
    assert abs(sq-coeff) < 1.e-15
    assert err < 1.e-11 and np.max(abs(total-target)) < 2.e-6
    print("13 isolated columns. Full error:", f"{np.max(abs(total-target)):.10f}",
          "sum Gamma^2:", f"{sq:.12f}", "passive projection verified.")


def mean_test():
    i = 7
    M = Record(i, frozen=True)
    x = np.array(list(product(range(8), repeat=3)))
    x = np.c_[x, np.zeros(len(x))]*M.h
    u = M.amplitudes(x)
    assert np.max(abs(M.amplitudes(x+8*M.h*I[0])-u)) < 1.e-12
    q = u[:, 0]@u[:, 0]/len(x)
    assert np.max(abs(u.T@u/len(x)-q*np.eye(13))) < 1.e-12
    lag = (u[:, 0]@M.amplitudes(x+M.h*I[0])[:, 0])/len(x)
    E, dt, B, dr, v = M.geometry(np.zeros(4))
    m = M.columns(dt, B)
    H = np.c_[normals, np.zeros(13)]
    n = np.where(H == 0, q, lag)*(m@np.linalg.inv(E).T)@E.T
    pred = ETA@(m.T@n+n.T@m)-np.trace(m@ETA@n.T)*I
    # Keep the same 8^3 grid while changing the amplitude, to separate
    # the quadratic coefficient from the higher even powers of Cayley.
    data = []
    for scale in [1., .5]:
        actual = np.zeros((4, 4))
        for amp in (scale, -scale):
            for y in np.array_split(x, 8):
                actual += rows(Record(i, amp=amp, frozen=True), y)[3].sum(0)/(2*len(x)*scale**2)
        data.append(actual)
        err = abs(actual-pred).max()
        print("Frozen 8^3, scale:", scale, "mean squares and lag:", f"{q:.6f}", f"{lag:.6f}",
              "trace:", f"{np.trace(actual):.7f}", "error:", f"{err:.9f}")
        assert err < 20*(M.h*scale)**2
    extrap = (4*data[1]-data[0])/3
    err = abs(extrap-pred).max()
    print("Cancel next even power. Trace:", f"{np.trace(extrap):.8f}",
          "max error in 16 entries:", f"{err:.10f}")
    assert err < 1.e-6


def ranks():
    # (1926), independently allow all six passive entries.
    g0 = G.copy()
    g0[0, 1] = g0[1, 0] = 3
    u = g0[:3, 3]
    e, h = EYE, EYE[:, 3]
    def tf(Y):
        return sp.Matrix(list(Y-Y.trace()*sp.eye(3)/3))
    comp = [tf(-(W*g0)[:3, :3]) for W in SKEW]
    for t in range(3):
        j, k = ids = [i for i in range(3) if i != t]
        T0, B, v0, lam = e[:, t], g0[t, t], u[t], g0[3, 3]
        d0, p = sp.zeros(4, 1), sp.zeros(4, 1)
        d0[j], d0[k] = g0[ids, ids].adjugate()*u[ids, :]
        for s in (-1, 1):
            q = s*e[:, k]-e[:, j]
            p -= q*d0.dot(q)*(g0[j, t]-s*g0[k, t])/(2*(u[j]-s*u[k]))
        X1 = -wedge(p, T0)+wedge((2*v0*p+B*d0)/lam, h)
        X2 = wedge(v0*T0/lam, h)
        cols = [(X*g0)[:3, 3] for X in [X1, X2]]
        rank = sp.Matrix.hstack(*[tf(y*T0[:3, :].T) for y in cols], *comp).rank()
        det = sp.Matrix.hstack(*cols, g0[:3, :3].adjugate()*u).det()
        assert rank == 8 and det == [5451, -11408, -225][t]
        print("Link", t, "determinant", det, "rank including arbitrary passive:", rank)


if __name__ == "__main__":
    spheres()
    ranks()
    records()
    isolate()
    mean_test()
