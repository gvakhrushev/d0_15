"""C8. Retained axial modes. Adjugate, full variation, passive row and two grids."""

from itertools import product

import numpy as np
import sympy as sp

from check import BASE, ETA, I, SKEW, site_rows

V = (1, 2, 3)


def bivectors(s):
    return [sp.zeros(4)] + [
        sp.Matrix(4, 4, lambda r, t: sum(sp.LeviCivita(0, r, t, k)*s[k-1, i]
                                        for k in V)) for i in range(3)]


def symmetric(letters):
    a, b, c, d, e, f = letters
    return sp.Matrix([[a, b, d], [b, c, e], [d, e, f]])


def axial(metric, w, v, t):
    a, b, d, _, c, e, _, _, f = metric
    return symmetric(((2*w*d-t*a)/f, (w*e+v*d-t*b)/f, (2*v*e-t*c)/f, w, v, t))


def algebra():
    s = symmetric(sp.symbols("s0:6"))
    x = bivectors(s)
    z = symmetric(sp.symbols("z0:6"))
    d = sp.diag(0, z)
    total = sum((x[i]*d*x[j]-x[j]*d*x[i])[i, j] for i, j in product(V, repeat=2))
    assert sp.expand(total+2*(s.adjugate()*z).trace()) == 0
    assert sum((x[i][:, i] for i in I), sp.zeros(4, 1)).is_zero_matrix
    for i, j in product(V, repeat=2):
        assert (x[i]*d*x[j])[0, j] == 0
    print("symmetric S, D: ordered contraction = -2 adj(S):D; mixed axial entries vanish")

    a, b, c, u, v, f = sp.symbols("a b c d e G")
    w, y, t = sp.symbols("w y t")
    g = symmetric((a, b, c, u, v, f))
    s = axial(g, w, y, t)
    x = bivectors(s)
    g4 = sp.diag(0, g)
    p = sp.Matrix([sum((r*g4*x[j]-x[j]*g4*r)[3, j] for j in V)
                   for r in SKEW[3:]]).jacobian((w, y, t))
    assert sp.factor(p.det()-2*g.det()**2/f**3) == 0
    print("passive map (12,13,23): det = 2 det(g_V)^2/G^3")

    m = sp.Matrix([u, v])/f
    h = f*m*m.T-g[:2, :2]
    r = sp.Matrix([w, y])-t*m
    b3 = g[:, 2]
    test = -g-2*b3*b3.T/f
    form = -(s.adjugate()*test).trace()
    assert sp.factor(form-h.det()*t*t/f-(r.T*h.adjugate()*r)[0]) == 0
    print("spatial projection: det(H) t^2/G + v^T adj(H) v")
    # A pure trace loses the null projection. This choice is in the
    # polarization line S_i3=g_i0 with g_V=diag(-1,-1,1).
    gn = sp.diag(-1, -1, 1)
    sn = axial(gn, 1, 0, 1)
    assert (gn*sn.adjugate()).trace() == 0
    assert (sp.diag(1, 1, -3)*sn.adjugate()).trace() == -2
    print("negative control: scalar contraction 0, spatial -2")


def coefficients(e, s):
    g = e.T@ETA@e
    g3 = sp.Matrix(g[1:, 1:])
    x = np.array([np.array(u, float) for u in bivectors(axial(g3, *s))])
    return e@x@g@np.linalg.inv(e)


def density(e, s):
    g = e.T@ETA@e
    p = g[3, 3]
    m = g[1:3, 3]/p
    h = p*np.outer(m, m)-g[1:3, 1:3]
    v = s[:2]-s[2]*m
    return np.linalg.det(e)*np.linalg.det(h)*(s[2]**2/p+v@np.linalg.solve(h, v))/2


def reduced_gradient(ge, gk, e, k, a):
    # rows.py returns the skew difference of the gradient in eta*K.
    L = (a@k@ETA+k@ETA@a.T-np.trace(a)*k@ETA)@ETA
    return np.einsum("nij,nij->", ge, a@e)+.5*np.einsum("snrij,nrij->", gk, ETA@L)


def loops():
    # Periodic sample, noncommuting polarizations on consecutive slices.
    # Periodicity makes all starts and ends of each edge count once.
    n = 7
    e = BASE.copy()
    e[:3, 3] += np.array([.13, -.23, .16])
    g = e.T@ETA@e
    u = e[:, 3]
    a = np.eye(4)-np.outer(u, u@ETA)/g[3, 3]
    rng = np.random.default_rng(291)
    s = .5*rng.normal(size=(n, 3))
    omega = np.array([coefficients(e, v) for v in s])
    target = 2*sum(density(e, v) for v in s)
    assert target > 0
    points = np.zeros((n, 4))
    points[:, 0] = np.arange(n)
    frames = np.broadcast_to(e, (n, 4, 4))

    class Field:
        def e(self, p):
            return frames[np.rint(p[..., 0]/h).astype(int) % n]

        def phi(self, p, sector):
            return np.zeros(p.shape[:-1])

        def y(self, p, sector):
            return np.zeros_like(p)

        def K(self, p, r, sector):
            i = np.rint(p[..., 0]/h).astype(int) % n
            return factor*h*omega[i, r]

    errors = []
    for m in [32, 128, 512]:
        h = 1/m
        both = []
        for factor in (-1., 1.):
            ge, gk, _, _ = site_rows(Field(), h*points, h, ETA, (0, 15))
            both.append(reduced_gradient(ge, gk, frames, h*factor*omega, a))
        errors.append(abs(np.mean(both)/target-1))
    assert errors[-1] < 1e-5 and errors[0] > 150*errors[-1]
    print("48 oriented loops, two sectors, relative errors:", " ".join("%.2e" % v for v in errors))

    # Coefficient of omega in the passive equation is independent of
    # neighbor axial frames when omega_0 and y vanish.
    h = 1.
    frames = frames.copy()
    frames += .07*rng.normal(size=frames.shape)
    base = frames.copy()
    results = []
    for change in (False, True):
        if change:
            frames[1:] += .11*rng.normal(size=frames[1:].shape)
        rows = []
        eps = 1.e-5
        for factor in (-eps, eps):
            _, gk, _, _ = site_rows(Field(), points[:1], 1., ETA, (0, 15))
            rows.append(gk[:, 0, 3])
        results.append((rows[1]-rows[0])/(2*eps))
    assert np.max(abs(results[1]-results[0])) < 2.e-8
    frames = base
    e0 = base[0]
    g0 = e0.T@ETA@e0
    x = np.linalg.inv(e0)@omega[0]@ETA@np.linalg.inv(e0).T
    for r in SKEW:
        r = np.array(r, float)
        coeff = np.linalg.det(e0)*sum((r@g0@x[j]-x[j]@g0@r)[3, j] for j in I)/2
        check = .5*np.einsum("sij,ij->s", results[0], ETA@e0@r@g0@np.linalg.inv(e0))
        assert np.max(abs(coeff-check)) < 2.e-8, (coeff, check)
    print("passive coefficient from all six probes agrees in both sectors")
    saved = omega[:, 0].copy()
    omega[:, 0] = omega[:, 1]
    changed = []
    for factor in (-eps, eps):
        _, gk, _, _ = site_rows(Field(), points[:1], 1., ETA, (0, 15))
        changed.append(gk[:, 0, 3])
    bad = (changed[1]-changed[0])/(2*eps)
    assert np.max(abs(bad-results[0])) > .001
    omega[:, 0] = saved
    print("passive linear term insensitive to axial neighbors; omega_0 control detected")


def linear():
    # (297). One nonzero off-diagonal entry of A detects a factor of two.
    eta = np.diag([-1., -1., -1., 1.])
    k = np.zeros((4, 4, 4))
    k[1, 1, 2] = k[3, 2, 3] = 1.
    k = (k-np.swapaxes(k, -2, -1))@eta

    class Field:
        def e(self, p):
            u = np.broadcast_to(np.eye(4), p.shape+(4,)).copy()
            u[..., 0, 0] = 1+.2*np.sin(2*np.pi*p[..., 1])
            return u

        def phi(self, p, sector):
            return np.zeros(p.shape[:-1])

        def y(self, p, sector):
            return np.zeros_like(p)

        def K(self, p, r, sector):
            return factor*h*k[r]

    grid = Field()
    for n in (12, 24, 48):
        h = 1/n
        p = np.zeros((n, 4))
        p[:, 1] = h*np.arange(n)
        beta = np.cos(2*np.pi*p[:, 1])
        a = np.zeros((4, 4))
        a[1, 2] = 1
        L = (a@k@eta+k@eta@a.T)@eta
        eps = 1.e-4
        t = []
        for factor in (-eps, eps):
            ge, gk, _, _ = site_rows(grid, p, h, eta, (0, 15))
            de = np.einsum("nij,nij->n", ge, a@grid.e(p))
            dk = np.einsum("snrij,rij->n", gk, eta@L)*h*factor/2
            t.append(np.mean((de+dk)*beta))
        actual = (t[1]-t[0])/(2*eps)
        expected = -.2*np.pi*np.sinc(2/n)
        assert abs(actual-expected) < 1.e-8, (actual, expected)
    print("linear probe: two sectors -0.2 pi sinc(2/N), wrong half detected")


def transfer():
    rng = np.random.default_rng(303)
    for n in (5, 8, 16):
        a = rng.integers(-99, 100, (2*n, 2*n, 2*n), dtype=np.int64)
        q = rng.integers(-13, 14, (2*n, 2*n))
        s = np.s_[::2, ::2, ::2]

        def d(x, i):
            return np.roll(x, -1, axis=i)-np.roll(x, 1, axis=i)

        on_old = d(a[s], 0)
        fine = d(a, 0)
        assert np.array_equal(on_old, (np.roll(fine, 1, 0)+np.roll(fine, -1, 0))[s])
        assert not np.array_equal(on_old, 2*fine[s])
        for i in (1, 2):
            # (4 1_even-even - 1) D_i commutes with sampling modulo
            # summation by parts. The parity mask itself is not constant.
            weight = -np.ones((2*n, 2*n), dtype=int)
            weight[::2, ::2] += 4
            shifted = np.roll(weight, 1, axis=i-1)
            lhs = np.sum(d(a, i)*weight*q, (1, 2))
            rhs = -np.sum(a*shifted*d(q, i-1), (1, 2))
            assert np.array_equal(lhs, rhs) and np.any(rhs != 0)
            assert np.max(abs(lhs+np.sum(a*weight*d(q, i-1), (1, 2)))) > 0
        b = rng.integers(-25, 25, (n, 6))
        even_twice = b+np.roll(b, 1, axis=0)
        delta = b-np.roll(b, 1, axis=0)
        assert 4*np.sum(b*b)-np.sum(even_twice**2) == np.sum(delta**2)
    print("two grids: exact midpoint, shifted parity mask and norm increment, 3 sizes")


def retained():
    n = np.arange(2**18)
    birth = np.zeros_like(n)
    print("level, slow wave energy, step difference, transfer residual, sign residual")
    for j in range(1, 18):
        m = 2**j
        birth[1:m:2] = j
        k = n[:m]
        f = np.sin(2*np.pi*np.cbrt(birth[:m])*k/m)
        signs = (-1.)**birth[:m]
        if j > 1:
            assert np.array_equal(f[::2], old)
            assert np.array_equal(signs[::2], old_signs)
            r = old[1:]-(f[1:-1:2]+f[3::2])/2
            rs = old_signs[1:]-(signs[1:-1:2]+signs[3::2])/2
            assert np.max(abs(rs)) == 2
            if j in (5, 9, 13, 17):
                print(j, "%.6f %.6f %.6f %.6f" % (
                    np.mean(f*f), np.mean(np.diff(f)**2)**.5,
                    np.mean(r*r)**.5, np.mean(rs*rs)**.5))
        old, old_signs = f, signs
        birth[:2*m:2] = birth[:m].copy()
    assert np.mean(old**2) > .4

    # Exactly stored transverse exponentials on rough axial data.
    # A Cayley parameter of size h*A alone would not give this identity.
    z = coefficients(BASE, np.array([.2, -.4, .7]))[3]
    x = .3*z
    def expm(a):
        term = out = np.eye(4)
        for r in range(1, 24):
            term = (term@a)/r
            out = out+term
        return out

    def cayley(a):
        return np.linalg.solve(np.eye(4)-a/2, np.eye(4)+a/2)

    assert np.max(abs(expm(x)-expm(x/2)@expm(x/2))) < 1.e-14
    assert np.max(abs(cayley(x)-cayley(x/2)@cayley(x/2))) > 1.e-6
    print("transverse products: exponentials stored, plain h*A Cayley mismatch detected")


if __name__ == "__main__":
    algebra()
    loops()
    linear()
    transfer()
    retained()
