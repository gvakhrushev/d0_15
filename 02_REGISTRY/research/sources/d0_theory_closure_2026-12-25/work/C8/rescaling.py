"""C8. Free reciprocal scale, passive length and all three spatial rows of K3."""
from itertools import product

import numpy as np
import sympy as sp

from check import EYE, ETA, BASE, PAIRS, SKEW, encode, symbol, wedge, site_rows
from length import H2, H3, block, metric
from helicity import Record, a, b, c, normal

KEEP = [i for i in range(45) if i not in (35, 36, 38)]


def extended(g, angles):
    t = sp.Matrix([*angles, 0])
    h = block(g, angles)
    s = sp.Matrix([2*q/(1+q*q) for q in t])
    C = [1/(1+q*q) for q in t]
    scale = sp.Matrix([0]*35+[-4*wedge(s, EYE[:, 3])[i, j] for i, j in PAIRS]+[
        s[i]*(2-sum(C)+C[i]) for i in range(4)])
    raw = sp.Matrix([*sp.diag(1, 1, 1, -1)])
    assert (h[:16, 1:29].T*raw-scale[17:, :]).applyfunc(sp.cancel).is_zero_matrix
    return h.row_join(scale)


def compare(g, angles, last_pi=False):
    if not last_pi:
        return extended(g, angles)[KEEP, :]
    u = sp.Symbol("u", positive=True)
    M = extended(g, [angles[0], angles[1], 1/u])[KEEP, :]
    L, R = sp.eye(42), sp.eye(31)
    for i in range(6):
        L[29+i, 29+i] = R[13+i, 13+i] = u
    return (L*M*R).applyfunc(lambda v: sp.cancel(v).subs(u, 0))


def one_level():
    t = sp.Symbol('t', nonzero=True, real=True)
    g = metric(H2, [1, 1, 1])
    r = 3*(1+t*t)/t**3
    v = encode(g, (1/t**2-1)/2, [r, r, 0], [0, 0, 0], 4/t)
    v = sp.Matrix([*v, 0, 1])
    H = extended(g, [t, t, 0])
    ans = (H*v).applyfunc(sp.factor)
    assert ans[KEEP, :].is_zero_matrix
    assert ans[35, 0] != 0
    assert (ans[35:41, :]/2).subs(t, 1) == sp.Matrix([sp.S(3)/2, 1, 0, 6, 0, 0])
    assert not (H*v-H[:, -1])[KEEP, :].applyfunc(sp.cancel).is_zero_matrix
    print("One level, arbitrary nonzero tan(p/2): 42 exact zeros with scale 1 and x=4/t")


def transfer(H, count, m):
    g = metric(H, m)
    t = sp.S(1)/2
    p = [2*t/(1-t*t)]*count+[0]*(3-count)
    c = (1-t*t)/(1+t*t)
    parent = sp.Matrix.hstack(*compare(g, p).nullspace())
    columns = []
    for sig in product((1, -1), repeat=3):
        q = [t if s > 0 else -1/t for s in sig]
        last_pi = count == 2 and sig[2] < 0
        if count == 2:
            q[2] = 0
        child = compare(g, q, last_pi)
        factors = [2*s*c for s in sig]
        if count == 2:
            factors[2] = 0 if last_pi else 2
        move = sp.diag(*([1]+[v for v in factors for _ in range(6)]+[2]*10+[1, 1]))
        columns.extend(move*w for w in child.nullspace())
    if not columns:
        children = sp.zeros(31, 0)
    else:
        children = sp.Matrix.hstack(*columns)
    combined = parent.row_join(-children)
    probes = parent[-2:, :].row_join(sp.zeros(2, children.cols))
    rank = combined.rank()
    assert combined.col_join(probes).rank() == rank
    if H == H2 and m == (1, 1, 1):
        assert parent[-1, :].rank() == 1
        reduced = combined[[0]+list(range(19, 31)), :]
        assert reduced.col_join(probes).rank() > reduced.rank()
        print("Dropping the 18 active rotation transfers restores the scale")
    print("line", count, "m", m, "free scales before", parent[-2:, :].rank(),
          "after all eight children", 0)


def pointwise():
    x0 = BASE.copy()
    x0[0, :3] = 0
    n = 4
    h = 1/n
    k = np.arange(n**3).reshape(n, n, n)
    v = np.moveaxis(np.indices(k.shape), 0, -1)
    x = np.column_stack((v.reshape(-1, 3), np.zeros(n**3)))*h
    rng = np.random.default_rng(1023)
    # Enforce the exact central closure of F with three arbitrarily phased 1D waves.
    F = np.broadcast_to(np.eye(3), (len(x), 3, 3)).copy()
    for direction in [a, b, np.array([1, 1, 0, 0])]:
        u = rng.normal(size=3)*.08
        profile = rng.normal(size=n)
        F += np.outer(u, direction[:3])*profile[(x@direction*n).astype(int) % n, None, None]
    scale, length, phi = rng.normal(size=(3, len(x)))*.2
    r = rng.normal(size=(len(x), 3))*.2

    def field(shift):
        E = np.zeros((len(x), 4, 4))
        E[:, :3, :3] = np.exp(scale)[:, None, None]*F
        E[:, 3, :3] = shift*np.exp(-scale)[:, None]*r
        E[:, 3, 3] = np.exp(length-scale)
        return x0@E

    def pos(p):
        ix = np.rint(p[..., :3]*n).astype(int)
        return k[tuple(np.moveaxis(ix % n, -1, 0))]

    def response(shift):
        E = field(shift)
        rec = Record(2, boost=False)
        rec.e = lambda p: E[pos(p)]
        rec.phi = lambda p, sector: phi[pos(p)]
        _, gk, _, gy = site_rows(rec, x, h, ETA)
        tests = np.stack([ETA@E@np.array(B, float)@E.transpose(0, 2, 1)@ETA for B in SKEW])
        H = np.einsum("xrab,kxab->xrk", gk[0]*h*h, tests)/np.linalg.det(E)[:, None, None]
        y = 4*h*np.einsum('xa,xab->xb', gy[0], E)/np.linalg.det(E)[:, None]
        return H, y

    H0, y0 = response(0.)
    H, y = response(1.)
    assert np.max(abs(y0-y)) < 5.e-13
    assert np.max(abs(H0[:, :3]-H[:, :3])) < 5.e-13
    assert np.max(abs(H0[:, 3, [2, 4, 5]]-H[:, 3, [2, 4, 5]])) < 5.e-13
    assert np.max(abs(H0[:, 3, [0, 1, 3]])) < 5.e-13

    def central(Y):
        return sum((Y[np.roll(k, -1, axis=i).ravel(), :, i]
                    -Y[np.roll(k, 1, axis=i).ravel(), :, i])/2 for i in range(3))

    ax = -np.linalg.solve(F, central(np.cross(F, r[:, None, :]))[..., None])[..., 0]
    gamma = H0[:, 3, [2, 4, 5]]
    predicted = np.exp(-length[:, None])*(ax+np.cross(gamma, r))
    actual = H[:, 3, [3, 1, 0]]*np.array([1., -1., 1.])
    assert np.max(abs(predicted-actual)) < 6.e-13
    assert np.max(abs(predicted-ax*np.exp(-length[:, None]))) > .01
    assert np.max(abs(predicted-ax)) > .01
    print("4^3 grid, both changing scales: exact r independence of active K and y, passive factor and cross term")

    # Read out the integrated first-order angular term in a pure shift test.
    omega = rng.normal(size=(len(x), 3))
    gen = np.zeros((len(x), 4, 4))
    for j, i in enumerate((3, 1, 0)):
        gen += np.array(SKEW[i], float)*([1, -1, 1][j]*omega[:, j])[:, None, None]
    E = field(1.)
    ggen = E@gen@E.transpose(0, 2, 1)@ETA
    direction = field(1.)-field(0.)

    def probe(t):
        rec = Record(2, boost=False)
        rec.e = lambda p: E[pos(p)]
        rec.phi = lambda p, sector: phi[pos(p)]
        rec.K = lambda p, i, sector: (i == 3)[..., None, None]*t*ggen[pos(p)]
        ge, _, _, _ = site_rows(rec, x, h, ETA)
        return (ge*direction).sum()*h*h
    dt = 1.e-4
    def slope(t):
        return (probe(t)-probe(-t))/(2*t)
    observed = (4*slope(dt/2)-slope(dt))/3
    expected = .5*np.sum(np.linalg.det(E)*np.exp(-length)*(omega*ax).sum(-1))
    assert abs(observed-expected) < 5.e-9 and abs(expected) > .01
    print("e-row shift test with fixed physical K: integrated coefficient and sign verified")


def transverse():
    from oblique import skew
    from tuning import ax, pack, zero
    A = sp.diag(*sp.symbols('A B C'))
    G, j, x, t, P, Z = sp.symbols('G j x t P Z')
    m = sp.Matrix(sp.symbols('m:3'))
    E = sp.eye(3)
    q = [*sp.symbols('q:2'), 0]
    s = sp.Matrix([2*k/(1+k*k) for k in q])
    L = sp.diag(*[2*k*k/(1+k*k) for k in q])*m
    w = sp.Matrix([0, 0, t])
    V = sp.Matrix([-s[1]*Z, s[0]*Z, P])
    J = ax(j*s)
    Ji = [m[i]*J+wedge(E[:, i], V+w/2) for i in range(3)]
    Vi = [m[i]*V-J*A[:, i]/G+x*E[:, i]/4-L[i]*w/2 for i in range(3)]
    M = m.col_join(sp.Matrix([1]))
    g = sp.diag(-A, 0)+G*M*M.T
    W = [skew(k, v, m) for k, v in zip([*Ji, J], [*Vi, V])]
    out = symbol(g, [*q, 0])*pack(W, [*w, x-m.dot(w)])
    zero(out[:35])
    gamma = sp.Matrix([out[i]/2 for i in (37, 39, 40)])
    zero(gamma+2*A*(V+w/4)-G*x*L/2)
    zero([out[44]-G*(L.dot(V)+3*x/4)])
    print("Two active sines, arbitrary diagonal A and shift: gamma and y3 identities exact")


def side_frequency():
    p = sp.pi/6
    n = sp.Matrix(normal)
    k = (p*sp.Matrix(a)+2*sp.pi*sp.Matrix(b)/3)
    s = k.applyfunc(sp.sin)
    assert n.dot(s[:3, :]) == sp.S(3)/2-sp.sqrt(3)
    assert sp.Matrix.hstack(s, sp.Matrix(c)).rank() == 2
    assert len(set(k[:3, :].applyfunc(sp.cos))) == 3
    assert all(v != 0 for v in s[:3])
    print("First uncompensated side frequency: three different cosines, n.s=3/2-sqrt(3), rank(s,c)=2")


if __name__ == "__main__":
    one_level()
    for pattern, count in [(H2, 2), (H3, 3)]:
        for shift in [(1, 1, 1), (0, 0, 0), (1, -1, 0)]:
            transfer(pattern, count, shift)
    transverse()
    pointwise()
    side_frequency()
