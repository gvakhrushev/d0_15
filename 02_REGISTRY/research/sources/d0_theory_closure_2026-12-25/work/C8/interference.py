"""C8. Four overlapping waves and separation of 192 ordered signed pairs."""
from collections import Counter
from itertools import product

import numpy as np
import sympy as sp

from check import BASE, ETA, site_rows
from birth import Trial
from helicity import I, T, index, cayley_value, actual

a, a1, b, b1 = axes = np.array([[1, 1, 0, 0], [1, -1, 0, 0],
                                  [1, -1, 1, 0], [1, 1, 1, 0]])
phase = a+b
v, e3 = I[1], I[3]
d = np.array([1, 0, 1, 0])
c = np.array([-1, 0, 1, 0])
W1 = np.outer(d, v)-np.outer(v, d)
W3 = np.outer(e3, d)-np.outer(d, e3)
rot = BASE@np.stack([0*W1, W1, 0*W1, W3])@BASE.T@ETA
square = np.trace(rot@rot, axis1=-1, axis2=-2)/2
bracket = (rot[1]@rot[3]-rot[3]@rot[1])@ETA
eps, mu = 1/8, 1/16


def signed_pairs():
    directions = [v for v in product((-1, 0, 1), repeat=3) if any(v)]
    pairs = []
    count = Counter()
    for u, w in product(directions, repeat=2):
        n = np.cross(u, w)
        if not all(n):
            continue
        pairs.append((u, w))
        k = tuple((x+y+1) % 3-1 for x, y in zip(u, w))
        count[sum(map(abs, u)), sum(map(abs, w)), sum(map(abs, k)), abs(int(k@n))] += 1
        # k0 in units of Q/16, modulo 48. All inverse images inherit the tests.
        key = tuple(x+16*y for x, y in zip(u, w))
        assert min(map(abs, key)) > 0 and max(map(abs, key)) < 24
        assert len(set(map(abs, key))) == 3
    assert len(pairs) == 192
    print("Signed ordered pairs by support sizes, output size and |normal.output|")
    print(sorted(count.items()))

    def lifts(depth):
        # Only offsets j+l-m > l have a nonzero fractional part after 2^l.
        # Enumerate 16 such offsets at once, with exact arithmetic.
        base = 1 << 16
        out = Counter()
        for u, w in pairs:
            for off in range(1, 17):
                A = (-1)**off * (base >> off)
                B = (-1)**depth * (1 << depth) * base
                out[tuple(int(A*x+B*y) % (3*base) for x, y in zip(u, w))] += 1
        for u, w in pairs:
            key = tuple((base//16*x+base*y) % (3*base) for x, y in zip(u, w))
            assert out[key] == 1
    for depth in (0, 1, 2, 3, 4, 15, 28, 31):
        lifts(depth)
    print("Unique mixed preimage at 8 depths x 16 offsets for each ordered pair")


def geometry():
    assert np.array_equal(phase, a1+b1)
    assert np.array_equal(np.cross(d[:3], v[:3]), c[:3])
    assert np.array_equal((phase+1) % 3-1, c)
    assert np.linalg.matrix_rank(axes) == 3
    for A, B, val in [(a, b, -3), (a1, b1, 3)]:
        assert np.cross(A[:3], B[:3])@c[:3] == val
    for A, B in [(a, b1), (a1, b)]:
        assert 0 in np.cross(A[:3], B[:3])
    r = sp.sqrt(3)
    u, z = sp.symbols("u z", real=True)
    for sig in (1, -1):
        s = sp.Matrix([-u/2+sig*r*z/2, u, r/2])
        assert sp.simplify(sp.Matrix([1, -1, -sig]).dot(s)
                           +3*u/2-sig*r*(z-1)/2) == 0
    x, y = sp.Matrix([-u/2+r*z/2, -u/2-r*z/2, r/2]), sp.Matrix([r*z/2-u/2, r*z/2+u/2, u])
    assert sp.Matrix([1, -1, -2]).dot(x) == (r*(z-1)).expand()
    assert sp.Matrix([-1, 1, 2]).dot(y) == 3*u
    print("Three mixed multipliers and the opposing signs of two coincident waves: exact")

    E = sp.Matrix([[sp.Rational(float(val)) for val in row] for row in BASE])
    Z = E.T*sp.diag(1, -1, -1, -1)*E
    D, V, B3 = sp.Matrix(d), sp.eye(4)[:, 1], sp.eye(4)[:, 3]
    P = D*V.T-V*D.T
    R = B3*D.T-D*B3.T
    test = P*Z*R-R*Z*P
    assert test[1, 3] == D.dot(Z*D) == -2
    F = sp.eye(4)-D*sp.Matrix(axes.sum(0)).T/72
    assert F.det() == sp.Rational(11, 12) and F.inv()[1, :] == V.T
    mean = -E.det()*F.det()*(F.inv()*test*F.inv().T)[1, 3]/256
    assert mean == sp.Rational(11, 1536)
    print("Exact mean from the two-polarization cofactor:", mean)


def shape(f):
    return (I+eps*((f.real@axes)[..., None, :]*d[:, None]
                 +((f.imag*np.array([1, 1, -1, -1]))@axes)[..., None, :]*v[:, None]))


def bias(m, delta):
    return delta*np.exp(1j*np.log(m))


def data(j, n, delta):
    y = n@axes.T
    f = np.zeros(y.shape, complex)
    tau = np.zeros(y.shape[:-1])
    prev = 1.
    for m in range(3, j+1):
        phi = 2*np.pi*index(m)*2.**(-j)
        modes = np.exp(1j*phi*y)
        t = m**-2
        s = (m+1)**-2 if m < j else 0.
        alpha, beta = bias(m, delta), bias(m+1, delta)
        f += (modes-1)*(t-s)
        f[..., 0] += (modes[..., 0]-1)*(alpha*t-beta*s)
        det = np.linalg.det(shape(f))
        tau -= 1.5*eps**2*((t*t*alpha/prev-s*s*beta/det)*modes[..., 0]*modes[..., 2]).imag
        prev = det
    return f, tau


class Four(Trial):
    def __init__(self, j, delta=0., tune=True, linked=True):
        super().__init__(j)
        self.delta, self.tune, self.linked = delta, tune, linked

    def data(self, x):
        n = np.rint(np.ldexp(x, self.j)).astype(np.int64)
        pos, rev = np.unique(n[..., :3].reshape(-1, 3), axis=0, return_inverse=True)
        f, tau = data(self.j, np.column_stack((pos, np.zeros(len(pos)))), self.delta)
        return (f[rev].reshape(n.shape), None, self.tune*tau[rev].reshape(x.shape[:-1]), None)

    def e(self, x):
        f, _, tau, _ = self.data(x)
        return BASE@shape(f)*np.exp(tau[..., None, None]*T)

    def phi(self, x, sector):
        return -self.data(x)[2]/9

    def K(self, x, r, sector):
        if not self.linked:
            return super().K(x, r, sector)
        h = 2.**(-self.j)
        arg = (2*np.pi*index(self.j))*(x@phase)
        return cayley_value(h*mu*np.cos(arg), square[r])[..., None, None]*rot[r]


def storage():
    def turn(u):
        return np.linalg.solve(I-u/2, I+u/2)
    n = np.random.default_rng(1037).integers(-10, 10, (80, 4))
    for j, delta in product(range(3, 9), [0., 1/3]):
        x = n*2.**(-j)
        old, new = Four(j, delta), Four(j+1, delta)
        assert np.max(abs(old.e(x)-new.e(x))) < 5.e-14
        assert np.max(abs(old.phi(x, 0)-new.phi(x, 0))) < 1.e-15
        for i in (1, 3):
            def R(rec, f):
                return turn(rec.K(x+(2.**(-j)*f)*I[i], i, 0))
            assert np.max(abs(R(old, .5)-R(new, .25)@R(new, .75))) < 5.e-14
    print("Stored frames, scales and products: both values of delta")


def torus(j):
    N = 1 << j
    n = np.indices((N, N, N)).reshape(3, -1).T
    return np.column_stack((n, np.zeros(len(n))))


def actions(j, profiles=data):
    n = torus(j)
    h = 2.**(-j)
    rec = Four(j)
    f, _ = profiles(j, n, 0.)
    fields = BASE@shape(f)

    def pos(x):
        data = np.rint(np.ldexp(x, j)).astype(np.int64) % (1 << j)
        return (((data[..., 0] << j)+data[..., 1]) << j)+data[..., 2]
    rec.e = lambda x: fields[pos(x)]
    rec.phi = lambda x, sector: np.zeros(x.shape[:-1])
    rows = []
    for nodes in np.array_split(n, len(n)//64):
        x = h*nodes
        E = rec.e(x)
        inv = np.linalg.inv(E)
        ge, gk, _, _ = site_rows(rec, x, h, ETA, (0, 15))
        de = (ge*E).sum((-1, -2))
        dk = np.zeros(len(x))
        for i in (1, 3):
            Ki = rec.K(x+I[i]*h/2, i, 0)
            dk -= (gk[:, :, i]*(ETA@Ki)).sum((0, 2, 3))
        H = -np.linalg.det(E)*(inv@bracket@inv.transpose(0, 2, 1))[:, 1, 3]
        pred = 2*H*(mu*np.cos((2*np.pi*index(j)*h)*(nodes@phase)))**2
        rows.append(np.stack([de, dk, pred, mu**2*H]))
    return np.hstack(rows).mean(axis=1)


def harmonics():
    print("Unlinked rows from the actual stencil, 10 fixed indices, step units x j^4")
    print(" j     balanced K    perturbed K    tuned K        tuned y")
    n = np.random.default_rng(1).integers(-9, 9, (10, 4))
    for j in (24, 64, 128):
        vals = []
        for delta, tune in ((0., False), (1/3, False), (1/3, True)):
            _, K, y = actual(Four(j, delta, tune, False), n)
            vals.append(np.max(abs(K))*j**4)
            if tune:
                vals.append(np.max(abs(y))*j**4)
            else:
                assert np.max(abs(y)) < 2.e-14
        assert vals[1] > .01 and .07 < vals[0]*j < .14
        assert vals[2]*j < .3 and vals[3]*j < .06
        print(f"{j:3d} "+' '.join(f"{z:14.8f}" for z in vals))


if __name__ == "__main__":
    signed_pairs()
    geometry()
    storage()
    harmonics()
    print("Both sectors and all 48 loop orientations on the full 3D torus")
    print(" j        e term        K term        full C6      quadratic    unmodulated")
    for j in (3, 4):
        frame, connection, pred, raw = actions(j)
        assert abs(raw-11/1536) < 1.e-14 and abs(pred-raw) < 1.e-14
        assert abs(frame+connection-pred) < 3.e-8
        scaled_error = (frame+connection-pred)*4**j
        assert abs(scaled_error-297/268435456) < 1.e-8
        print(f"{j:2d} {frame:13.9f} {connection:13.9f} {frame+connection:13.9f}"
              f" {pred:13.9f} {raw:13.9f}")
