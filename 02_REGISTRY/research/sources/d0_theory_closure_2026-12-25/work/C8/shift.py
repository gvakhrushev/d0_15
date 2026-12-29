"""C8. Paraxial gradient, shift test from both loop rows and frozen symbols."""

from itertools import product

import numpy as np
import sympy as sp

from check import BASE, ETA, G, I, PAIRS, SKEW, site_rows, symbol, wedge
from thirteen import oriented_matrix
from zero_rate import low


def factors(j):
    m = np.arange(1, j-1)

    def U(k):
        t = 2.**np.maximum(k, 2)
        return np.where(k >= 2, t*np.sin(2*np.pi/t), 0.)

    return (U(j-m)-U(j-3*m))/np.sqrt(m)


def flat_gradient():
    # Sum over the two transverse coordinates separately, since they enter
    # different components. Use actual sampled cosines before differencing.
    for j in range(4, 9):
        n = 2**j
        x, y = np.indices((n, n))
        sq = 0.
        for odd in range(2):
            a = np.zeros_like(x, dtype=float)
            b = a.copy()
            for m in range(1, j):
                if m % 2 != odd:
                    continue
                k, d = 2**(3*m), 2**m
                u = np.cos((2*np.pi/n)*((k*x+d*y) % n))/(d*np.sqrt(m))
                a += u
                b += (d/k)*u
            val = n/2*(np.roll(b, -1, 0)-np.roll(b, 1, 0)
                       -np.roll(a, -1, 1)+np.roll(a, 1, 1))
            sq += np.mean(val**2)
        vec = factors(j)
        assert abs(sq-vec@vec/2) < 1.e-9
    limit = 2*np.pi**2*np.log(3)
    print("Direct central curl N=16..256 vs (211); predicted quadratic limit %.9f" % limit)
    print("j, sum of squares, maximum single sine amplitude, last four squared / 2")
    for j in (12, 30, 60, 120, 240, 480):
        vec = factors(j)
        sq = vec@vec/2
        print("%3d %.9f %.9f %.9f" % (j, sq, max(abs(vec)), vec[-4:]@vec[-4:]/2))
        assert abs(sq-limit)*j < 23
        assert j*np.max(abs(vec))**2 < 120
        assert j*(vec[-4:]@vec[-4:]/2) < 100


def old_to_new():
    # A pi on a branch must use up a new nonzero coordinate.
    def length(p):
        if 1 not in p:
            assert any(p) and any(q not in (0, 1) for q in p)
            return 0
        children = [tuple(v/2+t for v, t in zip(p, k))
                    for k in product((0, 1), repeat=3)]
        return 1+max(length(child) for child in children)

    counts = [0]*4
    for w in product((0, 1, sp.Rational(1, 3), sp.Rational(7, 4)), repeat=3):
        if any(w):
            counts[length(tuple(map(sp.sympify, w)))] += 1
    assert sum(counts) == 63 and all(counts)
    print("Depth counts before the first pi-free node, 63 roots:", counts)


def linear_blocks():
    g = oriented_matrix()
    H = symbol(g, [0]*4)[17:, 1:]
    unit = sp.eye(4)
    v = sp.Matrix(sp.symbols("v0:4"))
    W = [wedge(unit[:, i], v) for i in I]
    val = sp.Matrix([B[i, j] for B in W for i, j in PAIRS]+list(4*v))
    rhs = sp.zeros(28, 1)
    rhs[24:, :] = 3*g*v
    assert (H*val-rhs).applyfunc(sp.expand).is_zero_matrix
    assert W[3][:3, :3].is_zero_matrix

    # In low(g) the free Q has six entries and the passive forcing
    # on the right is 2b. Here it is -2B, so b = -B.
    _, Q, z, W, b, val = low(g)
    rhs = sp.zeros(28, 1)
    rhs[18:24, 0] = 2*sp.Matrix([b[i, j] for i, j in PAIRS])
    assert (H*val-rhs).applyfunc(sp.cancel).is_zero_matrix
    assert (g*z+2*b[:, 3]/3).applyfunc(sp.cancel).is_zero_matrix
    assert (W[3][:3, :3]-Q[:3, :3]).applyfunc(sp.cancel).is_zero_matrix

    for metric in [G, sp.diag(-1, -2, -3, 4),
                   sp.Matrix([[0, 0, 0, 1], [0, -1, 0, 0], [0, 0, -1, 0], [1, 0, 0, 1]])]:
        mat = symbol(metric, [0]*4)[17:, 1:]
        H3 = -metric.inv()[:3, :3]
        assert H3.is_positive_definite
        for n in (0, 1, 3):
            rhs = sp.zeros(28, 1)
            rhs[18+n] = -2
            x = mat.inv()*rhs
            X = sum((x[18+i]*B for i, B in enumerate(SKEW)), sp.zeros(4))[:3, :3]
            B = SKEW[n][:3, :3]
            assert x[24:, 0].is_zero_matrix
            assert X == -metric[3, 3]*H3*B*H3/2
            assert sp.trace(X.T*B) < 0

        def block(s):
            cols = []
            for T in SKEW:
                S = metric*T
                items = list(T*metric[:, 3])
                for i in range(3):
                    value = wedge(S*s, unit[:, i])+wedge(s, S[:, i])
                    items += [value[r, t] for r, t in PAIRS]
                cols.append(sp.Matrix(items))
            return sp.Matrix.hstack(*cols)

        for k in ((0, 0, 1), (1, 1, 0), (3, -2, 4)):
            assert block(sp.Matrix([*k, 0])).rank() == 6
        assert block(sp.zeros(4, 1)).rank() == 3
    print("All 28 moment rows, shift sign and spatial block (218), Phi drops out")
    print("Three metrics, including singular spatial g-block: (220) rank 6 vs 3 at zero sine")


def loop_rows():
    # Stress the estimates with independent letters changing by order one
    # over one step. These are local identities, not stored records.
    rng = np.random.default_rng(60501)
    generators = np.asarray([np.array(B, float) for B in SKEW])
    W = np.einsum("srk,kab->srab", rng.normal(size=(2, 4, 6)), generators)
    W_all = W.copy()
    y0 = rng.normal(size=(2, 4))
    slow = rng.normal(size=(3, 4, 4))/40
    unit = np.eye(4)
    nodes = rng.integers(-4, 5, (7, 4))
    axes = np.array([[1, 2, -2], [3, -2, 1], [1, 1, 2], [-2, 1, 3]])*(np.pi/4)

    def bg(p):
        return BASE+mode*np.einsum("...i,ijk->...jk", p[..., :3], slow)

    def phase(p):
        return (p[..., :3]/h)@axes.T

    def r(p):
        return .1*np.cos(phase(p))*np.array([1, 1, 1, 0])

    def omega(p, i, t):
        return np.cos(phase(p)[..., 3])[..., None, None]*(W[t//15, i]@ETA)

    def flux(p):
        E = bg(p)
        b = np.linalg.inv(E)
        L = sum(omega(p, 3, t) for t in (0, 15))
        X = b@L@ETA@np.swapaxes(b, -1, -2)
        return np.linalg.det(E)[..., None, None]*X[..., :3, :3]/2

    class Grid:
        def e(self, p):
            return bg(p)@(unit+unit[:, 3, None]*r(p)[..., None, :])

        def K(self, p, i, t):
            return factor*h*omega(p, i, t)

        def phi(self, p, t):
            return factor*h*np.sin(phase(p)[..., t//15])

        def y(self, p, t):
            return factor*np.sin(phase(p)[..., 2])[..., None]*y0[t//15]

    for mode in (0, 1):
        free_err, ext_err, lead = [], [], []
        for N in (32, 128, 512):
            h = 1/N
            p = h*nodes
            E = bg(p)
            g = np.swapaxes(E, -1, -2)@ETA@E
            forms = ETA@E[:, None]@generators@g[:, None]@np.linalg.inv(E)[:, None]
            factor = 0.
            ge, gk, gp, gy = site_rows(Grid(), p, h, ETA, (0, 15))
            actual = .5*h*np.einsum('snrij,nkij->snrk', gk, forms)
            curl = np.stack([(r(p+h*v)-r(p-h*v))/(2*h) for v in unit], axis=1)
            curl -= np.swapaxes(curl.copy(), -1, -2)
            target = np.zeros_like(actual)
            target[:, :, 3, :] = np.linalg.det(E)[:, None]/2*np.stack(
                [curl[:, i, j] for i, j in PAIRS], axis=-1)
            assert np.max(abs(ge))+np.max(abs(gp)) < 1.e-8
            free_err.append(max(np.max(abs(gy)), np.max(abs(actual-target))))
            predicted = -sum((flux(p+h*v)[:, i, :]-flux(p-h*v)[:, i, :])/(2*h)
                             for i, v in enumerate(unit[:3]))
            samples = []
            for factor in (1.e-4, -1.e-4):
                ge = site_rows(Grid(), p, h, ETA, (0, 15))[0]
                samples.append(np.einsum("ni,nij->nj", E[:, :, 3], ge)[:, :3])
            observed = (samples[0]-samples[1])/(2.e-4)
            ext_err.append(np.max(abs(observed-predicted)))
            lead.append(np.max(abs(predicted)))
        print("Varying E", mode, "free, test, leading norm at N=512:",
              "%.6f %.6f %.6f" % (free_err[-1], ext_err[-1], lead[-1]))
        assert lead[-1] > 250 and lead[-1] > 14*lead[0]
        if mode == 0:
            assert max(free_err) < 1.e-9 and max(ext_err) < 1.e-6
        else:
            assert min(free_err+ext_err) > 1.e-4 and max(free_err+ext_err) < .1
        # A wrong sign or discarding the second sector is detected.
        assert np.max(abs(observed+predicted)) > 200
        W[1] *= 0
        first_only = -sum((flux(p+h*v)[:, i, :]-flux(p-h*v)[:, i, :])/(2*h)
                          for i, v in enumerate(unit[:3]))
        assert np.max(abs(observed-first_only)) > 10
        W[:] = W_all
    print("Both sectors and varying background at N=32,128,512; negative sign/omission tests")


if __name__ == "__main__":
    flat_gradient()
    old_to_new()
    linear_blocks()
    loop_rows()
