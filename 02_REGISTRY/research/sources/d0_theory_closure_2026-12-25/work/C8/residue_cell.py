"""C8. The two coupled scalar corrections on (Z/3)^3, without Taylor truncation."""
from itertools import product

import numpy as np
import sympy as sp

from check import BASE, ETA, SKEW, site_rows
from birth import Trial
from interference import a, a1, b, b1, c, d, v

N = 27
xyz = np.indices((3, 3, 3)).reshape(3, -1).T
E = np.eye(N)
Q = 2*np.pi/3
positions = np.arange(N).reshape((3, 3, 3))
plus = [E[np.roll(positions, -1, axis=i).ravel()] for i in range(3)]
D = [(S-S.T)/2 for S in plus]
C = [(2*E+S+S.T)/4 for S in plus]
P = np.ones((N, N))/N
one = np.ones(N)


def maps(F, alpha):
    """Matrices of alpha*gamma and p*Y on scalar columns alpha and p."""
    inverse = np.linalg.inv(F)
    det = np.linalg.det(F)
    cof = inverse.transpose(0, 2, 1)*det[:, None, None]
    gamma = []
    Y = []
    for j in range(3):
        g = np.zeros_like(E)
        y = -alpha[:, None]*D[j]/alpha[None, :]
        for i in range(3):
            g -= D[i]*(F[:, :, j]@cof[:, :, i].T)/det[:, None]
            if i != j:
                y += C[j]@D[i]*(inverse[:, i, :]@F[:, :, j].T)
                y -= C[i]@D[j]*(inverse[:, i, :]@F[:, :, i].T)
        gamma.append(g)
        Y.append(y)
    return np.stack(gamma), np.stack(Y)


def scalar(A):
    return sum(d0@m for d0, m in zip(D, A))+P


def fit(F):
    gamma, _ = maps(F, one)
    alpha = np.linalg.solve(scalar(gamma), one)
    _, Y = maps(F, alpha)
    p = np.linalg.solve(scalar(Y), one)
    assert min(alpha.min(), p.min()) > .5
    assert max(abs(alpha.mean()-1), abs(p.mean()-1)) < 1.e-12
    return alpha, p, (gamma@alpha).T, (Y@p).T


def loops(F, alpha, p):
    """Read the two actual normalized rows by reverse differentiation of every loop."""
    h = 1/3
    x = np.column_stack((xyz, np.zeros(N)))*h
    base = BASE.copy()
    base[0, :3] = 0
    E0 = np.zeros((N, 4, 4))
    E0[:, :3, :3] = np.sqrt(alpha)[:, None, None]*F
    E0[:, 3, 3] = 1/np.sqrt(alpha)
    e = base@E0

    def at(x):
        ix = np.rint(x[..., :3]*3).astype(np.int64) % 3
        return positions[tuple(np.moveaxis(ix, -1, 0))]
    rec = Trial(0)
    rec.e = lambda x: e[at(x)]
    rec.phi = lambda x, sect: np.log(p/np.sqrt(alpha))[at(x)]
    ge, gk, gp, gy = site_rows(rec, x, h, ETA, (0, 15))
    assert np.max(abs(ge)) < 1.e-13 and np.max(abs(gp)) < 1.e-13
    tests = np.stack([ETA@e@np.array(B, float)@e.transpose(0, 2, 1)@ETA for B in SKEW])
    H = np.einsum('sxrab,kxab->sxrk', gk*h*h, tests)/np.linalg.det(e)[None, :, None, None]
    Z = 4*h*np.einsum('sxa,xab->sxb', gy, e)/np.linalg.det(e)[None, :, None]
    assert np.max(abs(H[0]-H[1])) == np.max(abs(Z[0]-Z[1])) == 0.
    assert np.max(abs(H[:, :, :3])) < 8.e-14
    assert np.max(abs(H[:, :, 3, [0, 1, 3]])) < 8.e-14
    assert np.max(abs(Z[:, :, 3])) < 8.e-14
    return alpha[:, None]*H[0, :, 3, :][:, [2, 4, 5]], p[:, None]*Z[0, :, :3]


def cross_checks():
    F = np.broadcast_to(np.eye(3), (N, 3, 3)).copy()
    G, Y = maps(F, one)
    g = scalar(G)
    y = scalar(Y)
    for u in product((-1, 0, 1), repeat=3):
        n = sum(map(abs, u))
        mode = np.exp(1j*Q*(xyz@u))
        for mat, eigen in [(g, 3*n/4), (y, 3*n/4*(3-3*(n-1)/4))]:
            assert np.max(abs(mat@mode-(eigen if n else 1)*mode)) < 1.e-13
    print("Two real operators, all 27 Fourier eigenvalues at the constant frame")
    rng = np.random.default_rng(1056)
    for u in product((-1, 0, 1), repeat=3):
        if u > (0, 0, 0):
            F += .018*np.outer(rng.normal(size=3), u)*rng.normal(size=3)[xyz@u % 3, None, None]
    alpha, p, G, Y = fit(F)
    for v0, r in [(alpha, p), (np.exp(.1*rng.normal(size=N)), np.exp(.1*rng.normal(size=N)))]:
        gm, ym = maps(F, v0)
        g0, y0 = loops(F, v0, r)
        assert np.max(abs((gm@v0).T-g0)) < 1.e-13
        assert np.max(abs((ym@r).T-y0)) < 1.e-13
    for L in [G, Y]:
        assert np.max(abs(sum(D[i]@L[:, i] for i in range(3)))) < 8.e-14
        assert np.max(abs(L)) > 1.e-6
    neg = positions[tuple((-xyz % 3).T)]
    u, r, gm, ym = fit(F[neg])
    assert max(np.max(abs(u-alpha[neg])), np.max(abs(r-p[neg]))) < 1.e-13
    assert max(np.max(abs(gm+G[neg])), np.max(abs(ym+Y[neg]))) < 1.e-13
    print("All 13 waves, 48 orientations and both sectors: exact factors up to roundoff")
    print("Both projected rows vanish. Full rows survive and reverse sign under inversion.")


def exact_cubic():
    # Both the unperturbed and the unequal four-wave cell at the origin.
    z = sp.sqrt(3)/2
    directions = [sp.Matrix(u[:3]) for u in (a, a1, b, b1)]
    d0, v0 = sp.Matrix([1, 0, 1]), sp.Matrix([0, 1, 0])
    eps = sp.Symbol("delta", real=True)
    eye = sp.eye(3)
    w = [eye[:, i] for i in range(3)]

    def site(n):
        return tuple(int(i) % 3 for i in n)

    def si(u):
        return [0, z, -z][int(u) % 3]

    def co(u):
        return [0, -sp.Rational(3, 2), -sp.Rational(3, 2)][int(u) % 3]

    L1, L2, L3 = {}, {}, {}
    for node in product(range(3), repeat=3):
        n = sp.Matrix(node)
        R = sp.zeros(3)
        for j, u in enumerate(directions):
            h = u.dot(n)
            R += (d0*co(h)+v0*si(h)*(1 if j < 2 else -1))*u.T*(1+eps if not j else 1)
        scalar2 = -3*eps*si((directions[0]+directions[2]).dot(n))
        L1[node] = R.trace()*eye-R.T
        L2[node] = R.cofactor_matrix()+eye*scalar2
        L3[node] = scalar2*L1[node]

    def div(M, n):
        return sum(((M[site(n+u)]-M[site(n-u)])*u/2 for u in w), sp.zeros(3, 1)).expand()

    for n in map(sp.Matrix, xyz):
        assert div(L1, n).is_zero_matrix and div(L2, n).is_zero_matrix
    curl = sum((u.cross(div(L3, u)-div(L3, -u))/2 for u in w), sp.zeros(3, 1))
    return curl.applyfunc(sp.factor)


def cubic_control():
    curl = exact_cubic()
    delta, = curl.free_symbols
    assert curl == sp.Matrix([-9*delta*(delta+3)/4, 9*delta**2/4, 9*delta**2/8])
    assert curl.subs(delta, sp.Rational(1, 3)) == sp.Matrix([-20, 2, 1])/8
    print("All 27 nodes: zero first and tuned second coefficients for arbitrary real delta")
    print("Curl of the cubic coefficient at zero:", tuple(curl))
    for change in [0., 1/3]:
        first = np.zeros((N, 3, 3))
        for j, u in enumerate((a, a1, b, b1)):
            f = np.exp(1j*Q*(xyz@u[:3]))-1
            w = d[:3]+(-1j if j < 2 else 1j)*v[:3]
            first += np.real(f[:, None, None]*np.outer(w, u[:3]))*(1+change if not j else 1)
        for z in (1/32, 1/64, 1/128):
            F = np.eye(3)+z*first
            alpha, p, G, Y = fit(F)
            if not change:
                assert max(np.max(abs(x)) for x in (alpha-1, p-1, G, Y)) < 1.e-13
            else:
                assert min(np.max(abs(x)) for x in (G, Y)) > z**3/3
                assert np.max(abs(alpha-1)) > z**2/3
    print("Three amplitudes: full cancellation at balance, two surviving rows at delta=1/3")


if __name__ == "__main__":
    cross_checks()
    cubic_control()
