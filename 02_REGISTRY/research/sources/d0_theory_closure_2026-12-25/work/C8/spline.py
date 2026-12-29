"""C8. Bilinear splines: stored central derivatives and quadratic rows.

All arrays in grid_tests use dyadic rationals representable exactly in float64.
Fourier identities are tested separately in the prime field of order 1009.
Only the last comparison with site_rows is numerical.
"""
from itertools import product

import numpy as np
import sympy as sp

from check import BASE, ETA, PAIRS, SKEW, site_rows, symbol
from birth import Trial
from nine import star, p, z16

axes = range(3)
cyclic = [(r, (r+1) % 3, (r+2) % 3) for r in axes]


def shift(F, r, offset=1):
    return np.roll(F, -offset, axis=r)


def dc(F, r):
    return (shift(F, r)-shift(F, r, -1))/2


def dd(F, r):
    return shift(F, r)+shift(F, r, -1)-2*F


def jump(F, r):
    return F-shift(F, r, -1)


def wedge(P, Q):
    return np.stack([P[..., i]*Q[..., j]-P[..., j]*Q[..., i] for i, j in PAIRS], -1)


def tensor(F, m, piecewise=()):
    """Grid values at substep 1/m. Average step functions at breakpoints."""
    result = F.copy()
    for r in axes:
        n = len(F)*m
        indexes = np.arange(n)//m
        w = (np.arange(n) % m).astype(float)/m
        if r in piecewise:
            indexes -= (w == 0)
            w = np.where(w == 0, .5, 0.)
        w = w.reshape([n if i == r else 1 for i in range(F.ndim)])
        result = (1-w)*np.take(result, indexes, axis=r, mode='wrap')+w*np.take(
            result, indexes+1, axis=r, mode='wrap')
    return result


def gradient(F, m):
    # Three coordinate derivatives, mean of the two slopes on each face.
    G = np.zeros((m*len(F),)*3+(4, 4))
    U = tensor(F, m)
    for r in axes:
        G[..., r] = tensor(shift(F, r)-F, m, (r,))
        assert np.array_equal(G[..., r], m*dc(U, r))
    return G


def free_rows(G):
    """Twice the signed quadratic cofactors, and the whole y row."""
    K = np.zeros(G.shape[:3]+(6,))
    Y = np.zeros(G.shape[:3]+(4,))
    for r, a, b in cyclic:
        K -= 2*dc(wedge(G[..., a], G[..., b]), r)@star.T
    for r, a, b in product(axes, repeat=3):
        v = dc(G[..., b, r], a)
        w = dc(G[..., b, a], r)
        assert np.array_equal(v, w)
        Y[..., r] -= G[..., a, b]*(dd(v, r)-dd(w, a))/4
    return K, Y


def data():
    N = 4
    F = np.zeros((N, N, N, 4))
    x, y, z = np.indices(F.shape[:3])
    tent = lambda t: 2-abs(t % 4-2)
    F[..., 2] = tent(x)*tent(y)
    F[..., 3] = tent(z)*tent(y+1)
    rng = np.random.default_rng(221)
    T = np.zeros_like(F)
    for r in axes:
        shape = [N]*3+[2]
        shape[r] = 1
        T[..., [r, 3]] += rng.integers(-9, 10, shape)
    return F, T


def knots(F):
    """All densities at r-knots, indexed by cells in axes a,b."""
    for r, a, b in cyclic:
        # f = d_b F_a, j = d_a F_b.
        P = shift(F, a)-F
        Q = shift(F, b)-F
        G = shift(P, r)-P
        L = shift(Q, r)-Q
        g, l = G[..., b], L[..., a]
        A = Q[..., a]*jump(g, r)
        B = P[..., b]*jump(l, r)
        H = jump(l*g, r)
        T = jump(l, r)*jump(g, r)
        R = jump(wedge(G, L), r)
        yield r, a, b, R, A, B, H, T


def grid_tests():
    for j, F in enumerate(data()):
        last = None
        for m in (1, 2, 4, 8):
            G = gradient(F, m)
            if last is not None:
                assert np.array_equal(last, G[::2, ::2, ::2])
            last = G
            K, Y = free_rows(G)
            predicted = np.zeros_like(K)
            for r, a, b, R, A, B, H, T in knots(F):
                D = tensor(R, m, (a, b))
                cut = np.arange(m*len(F)) % m != 0
                np.moveaxis(D, r, 0)[cut] = 0
                predicted -= D@star.T/(m*m)
            assert np.array_equal(predicted, K)
            if j == 0:
                assert not np.any(Y)
                assert not np.any(K[..., 1:])
                assert np.mean(K[..., 0]**2) == (2*m-1)**2/m**7
    print("Exact storage at four nested levels, knot formula for all six rows")
    print("Staggered pair: mean squares 1, 9/128, 49/16384, 225/2097152")


def field(X):
    mult = 2**20
    test = X*mult
    assert np.array_equal(test, np.rint(test)) and np.max(abs(test)) < 2**46
    return test.astype(np.int64) % p*pow(mult, -1, p) % p


def spectrum(F):
    n = len(F)
    omega = pow(z16, -16//n, p)
    assert 16 % n == 0
    mat = np.array([[pow(omega, i*j, p) for j in range(n)] for i in range(n)])
    value = field(F)
    for i in range(3):
        M = np.moveaxis(value, i, 0)
        Y = mat@M.reshape(n, -1) % p
        value = np.moveaxis(Y.reshape(M.shape), 0, i)
    return value*pow(n**3, -1, p) % p


def predictions(F, m):
    n = m*len(F)
    h = pow(m, -1, p)
    roots = [pow(z16, i*(16//n), p) for i in range(n)]
    c = np.array([0]+[(1+x)*pow(2*(x-1), -1, p) % p for x in roots[1:]])
    delta = np.array([(2-x-pow(x, -1, p)) % p for x in roots])
    co = (1-delta*pow(2, -1, p)) % p
    ii = (n, n, n)
    K = np.zeros(ii+(6,), dtype=np.int64)
    Y = np.zeros(ii+(4,), dtype=np.int64)
    for r, a, b, R, A, B, H, T in knots(F):
        terms = [spectrum(x) for x in [R, A, B, H, T]]
        for point in product(range(1, n), repeat=3):
            x, y, z = (point[i] for i in (r, a, b))
            idx = tuple(i % len(F) for i in point)
            # Two independent jumps in a,b convert cell values to coefficients.
            factor = (1-pow(roots[y], -m, p))*(1-pow(roots[z], -m, p))
            factor = factor*c[y]*c[z] % p
            U, v, w, f, t = (e[idx] for e in terms)
            K[point] -= (pow(h, 5, p)*factor % p)*(star@U)
            first = c[x]*((delta[y]-delta[x])*v+(delta[z]-delta[x])*w)
            d = (delta[y]+delta[z])*pow(int(delta[x]), -1, p) % p
            second = -(co[x]+d)*f-delta[x]*c[x]*t
            Y[point+(r,)] = -(pow(h, 4, p)*factor*pow(4, -1, p) % p)*(
                first+h*(second % p))
    return K % p, Y % p


def fourier():
    count = 0
    for F in data():
        for m in (1, 2, 4):
            K, Y = free_rows(gradient(F, m))
            for direct, predicted in zip((K, Y), predictions(F, m)):
                assert np.array_equal(spectrum(direct)[1:, 1:, 1:], predicted[1:, 1:, 1:])
            count += (m*len(F)-1)**3
    print("Exact Fourier identities at", count, "triples with nonzero components")


def small_form():
    """W3-W3, W3-z3 responses at small angle in the transverse basis."""
    sym = sp.symbols("b0:6")
    z, z3 = sp.symbols("z z3")
    B = sp.zeros(4)
    for coeff, (i, j) in zip(sym, [(i, j) for i in range(1, 4) for j in range(i, 4)]):
        B[i, j] = B[j, i] = coeff
    vec = sp.Matrix([0, z, 0, z3])
    for i, j, k in product(range(1, 4), repeat=3):
        B[i, j] -= sp.LeviCivita(i, j, k)*vec[k]/4
    W = [sp.Matrix(4, 4, lambda i, j:
                   sum(sp.LeviCivita(0, i, j, v)*B[r, v] for v in (1, 2, 3)))
         for r in range(4)]
    assert sum((w[:, r] for r, w in enumerate(W)), sp.zeros(4, 1)) == -vec/2
    D = sp.Matrix([w[a, b] for w in W for a, b in PAIRS]+list(vec)).jacobian(
        (*sym, z, z3))
    g = sp.diag(-1, -1, -1, 1)
    Q = D.T*symbol(g, [0]*4)[17:, 1:]*D
    assert Q[:6, :6].det() == -1024 and Q[:6, 6:].is_zero_matrix
    assert Q[6:, 6:] == sp.diag(-3, 3)/4
    # With z_sp forced to zero retain only z3 and six symmetric entries.
    ids = [0, 1, 2, 3, 4, 5, 7]
    P = D[18:, ids]*Q[ids, ids].inv()*D[18:, ids].T
    assert P[:6, :6] == sp.diag(0, 0, 0, 1, -1, -1)/4
    assert P[:6, 6:].is_zero_matrix
    print("Small-angle restricted inverse: W3 signs (+,-,-)/4, mixed z3 block zero")


def polynomial_tests():
    x = sp.symbols("x0:3")
    X = sp.Matrix(x)
    T = sp.Matrix([s**3 for s in x])
    Z = X.cross(T)
    assert sp.gcd_list(list(Z)) == 1
    for f in (0, 1):
        a = sp.symbols("a0:6")
        poly = sum(Z[r]*(a[2*r]*(x[b]**2-x[r]**2)+a[2*r+1]*(x[c]**2-x[r]**2)
                         if f == 0 else a[r]*x[r]**2)
                   for r, b, c in cyclic)
        J = sp.Matrix(sp.Poly(poly, *x).coeffs()).jacobian(a)
        assert J.rank() == (6 if f == 0 else 3)
    # Hostile control for the cubic obstruction. A multiple of s itself
    # does vanish after projection, but s cubed gives a nonzero remainder.
    for H in [sp.eye(3), sp.Matrix([[5, 1, 2], [1, 6, -1], [2, -1, 8]])]:
        Q = (X.T*H*X)[0]
        R = (X.T*H*T)[0]
        assert sp.rem(R, Q, *x) != 0
        assert sp.rem((X.T*H*X)[0], Q, *x) == 0
    print("Primitive direction polynomial, y tests of ranks 6 and 3, cubic pole controls")


def flat_control():
    # With no offset the jumps of the product of the slopes vanish.
    F, _ = data()
    F[..., 3] = shift(F[..., 3], 1, -1)
    x = np.array(list(product(range(4), repeat=3)))
    x = np.column_stack([x, np.zeros(len(x))])
    for m in (1, 2, 4):
        G = gradient(F, m)
        K, Y = free_rows(G)
        assert not np.any(K) and not np.any(Y)
        assert not any(np.any(X) for row in knots(F) for X in row[3:])

        class Grid(Trial):
            def e(self, point):
                coords = np.moveaxis(point[..., :3].astype(int) % len(G), -1, 0)
                return BASE@(np.eye(4)+G[tuple(coords)]/8)

        for output in site_rows(Grid(0), x, 1., ETA, (0, 15)):
            assert np.max(abs(output)) < 1.e-12
    # Test (592) also with two nonconstant active shears on disjoint strips.
    n = 8
    x, y, z = np.indices((n, n, n))
    T = np.zeros((n, n, n, 4))
    T[..., 0] = (y == 1)*(z == 2)
    T[..., 1] = (x == 3)*(z == 6)
    assert not any(np.any(X) for row in knots(T) for X in row[3:])
    count = 0
    for m in (1, 2, 4):
        A = gradient(T, m)
        for r, a, b in product(axes, repeat=3):
            J = dd(dc(A[..., b, r], a), r)-dd(dc(A[..., b, a], r), a)
            assert not np.any(J[..., None]*A[..., :3, b])
            count += np.count_nonzero(J)
    assert count > 0
    print("Aligned pair: exact knot cancellation and both full loop sectors below 1e-12")
    print("Two active strips:", count, "nonzero brackets with zero active column")


def loops():
    tests = np.array([ETA@BASE@np.asarray(H, float)@BASE.T@ETA for H in SKEW])
    for F, m in zip(data(), (1, 2)):
        G = gradient(F, m)
        N = len(G)
        K, Y = free_rows(G)
        t = 2.**-14
        x = np.array(list(product(range(min(N, 4)), repeat=3)))
        sites = tuple(x.T)
        x = np.column_stack([x, np.zeros(len(x))])

        class Grid(Trial):
            def e(self, point):
                coords = np.moveaxis(point[..., :3].astype(int) % N, -1, 0)
                return BASE@(np.eye(4)+eps*G[tuple(coords)])

        A = np.zeros((len(x), 10))
        for eps in [t, -t]:
            ge, gk, gp, gy = site_rows(Grid(0), x, 1., ETA)
            assert np.max(np.abs(gk[:, :, :3])) < 1.e-12
            B = 2*np.einsum('nij,rij->nr', gk[0, :, 3], tests)
            z = 4*gy[0]@BASE
            A += np.column_stack([B, z])/(2*t*t*np.linalg.det(BASE))
        err = np.max(np.abs(A-np.column_stack([K[sites], Y[sites]])))
        assert err < 2.e-6
    print("128 sites: signed loop derivatives agree with free rows (numerical)")


if __name__ == "__main__":
    grid_tests()
    fourier()
    small_form()
    polynomial_tests()
    loops()
    flat_control()
