"""C8. Fourth-order test of one multiscale record (FOURTH_REPAIR_RU.md).

All identities and ranks use the rationals. Only the two final checks use
floats for the oriented loops and the stored record.
"""
from itertools import product

import numpy as np
import sympy as sp
from sympy.polys.matrices import DomainMatrix

from residue_cell import xyz, loops


I = np.eye(3, dtype=int)
e0, e1, e2 = I
nodes = np.arange(27).reshape((3,)*3)
plus = [np.roll(nodes, -1, axis=i).ravel() for i in range(3)]
minus = [np.roll(nodes, 1, axis=i).ravel() for i in range(3)]
sample = [0, 1, 4, 9, 10, 13, 18, 19, 22]
idx = 3*xyz[:, 0]+np.count_nonzero(xyz[:, 1:], axis=1)
one = sp.S.One
axes = (e1, e2)
signs = (-1, 1)
directions = [np.array(v) for v in product((-1, 0, 1), repeat=3)
              if next((k for k in v if k), 0) == 1]
zero = np.zeros(27, dtype=object)
blank = np.zeros((27, 3, 3), dtype=object)
origin = blank, zero, zero


def C(d):
    return np.array([0, -3*one/2, -3*one/2], dtype=object)[xyz@d % 3]


def S(d):
    return np.array([0, 1, -1], dtype=object)[xyz@d % 3]


def wave(trig, d, v):
    return trig(d)[:, None, None]*np.outer(v, d)


def family(a=0, b=0, u=0, v=0, c=1, d=1, x=0, y=0, z=0):
    c, d, z = map(sp.sympify, (c, d, z))
    r = u*e1+v*e2
    den = 4*d*d+3*z*z
    H = wave(C, e0, a*e0+r)+wave(S, e0, b*e0+(3*z/(4*d))*r)
    A = zero.copy()
    for j, (w, perp) in enumerate(((e1, e2), (e2, -e1))):
        H += wave(C, w, (-6*c+6*z-24*z**3/den)*w+(5*x-4*y)*perp)
        H += wave(S, w, (2*d-24*d*z*z/den)*e0)
        for q in signs:
            k = e0+q*w
            H += wave(C, k, x*q*perp)
            A += 3*c*(d*S(k)-z*C(k))
    for s in signs:
        h, g = e1+s*e2, e1-s*e2
        H += wave(C, h, c*h-x*s*g)
        for q in signs:
            k = e0+q*h
            pol = e0+q*one/2*h
            H += wave(C, k, z*pol-y*s*q*g)-wave(S, k, d*pol)
    return H, A, -5*A*one/9


def correction():
    H = blank.copy()
    for h in (e1-e2, e1+e2):
        H += wave(S, h, 3*e0)
        for q in signs:
            H += wave(S, e0+q*h, 10*one/3*e0)
    for w, q in product(axes, signs):
        H += wave(C, e0+q*w, -8*one/3*e0)-wave(S, e0+q*w, 3*e0)
    A = np.array([0, 12, 6, 60, 0, 84, 60, 18, -96], dtype=object)[idx]
    B = (np.array([0, 22, 86, -164, 62, -318, -116, -52, 594], dtype=object)
         [idx]*(one/9))
    return H, A, B


def delta(a, i):
    return (a[plus[i]]-a[minus[i]])*(one/2)


def cent(a, i):
    return (2*a+a[plus[i]]+a[minus[i]])*(one/4)


def cross(a, b):
    u, v = [1, 2, 0], [2, 0, 1]
    return a[:, u]*b[:, v]-a[:, v]*b[:, u]


def form(a, b):
    return np.stack([cross(a[:, :, (j+1) % 3], b[:, :, (j+2) % 3])
                     for j in range(3)], axis=2)


def dot(x, y):
    return np.sum(x*y, axis=-1)


def div(x):
    return sum(delta(x[:, :, i], i) for i in range(3))


def linear_cofactor(H):
    return np.trace(H, axis1=1, axis2=2)[:, None, None]*I-H.transpose(0, 2, 1)


def coefficient(values, m):
    """Coefficient m after division by t^2, for the curve of triples values."""
    f, a, c = map(list, zip(*values))
    co = [sum(form(f[j], f[r-j]) for j in range(r+1)) for r in range(m+1)]
    G = co[m]+a[m][:, None, None]*I
    for j in range(m):
        G += a[m-1-j][:, None, None]*linear_cofactor(f[j])
    for j in range(m-1):
        G += a[m-2-j][:, None, None]*co[j]
    F = [np.tile(I, (27, 1, 1)).astype(object), *f]
    D = [F[0]]+[linear_cofactor(f[r])+(co[r-1] if r else 0) for r in range(m)]
    B = [a[r]+c[r]+sum(a[j]*c[r-2-j] for j in range(r-1)) for r in range(m+1)]
    W = [sum(B[j][:, None, None]*F[r-j] for j in range(r+1)) for r in range(m+1)]
    det = [sum(dot(F[r-j][:, :, 0], D[j][:, :, 0]) for j in range(r+1))
           for r in range(m+1)]
    dt = [det[r]+sum(a[j]*det[r-2-j] for j in range(r-1)) for r in range(m+1)]
    Y = np.zeros((27, 3), dtype=object)
    for r in range(m+1):
        for j in range(3):
            Y[:, j] -= dt[r]*delta(c[m-r], j)
            for i in range(3):
                if i != j:
                    loop = cent(delta(W[m-r][:, :, j], i), j)-cent(delta(W[m-r][:, :, i], j), i)
                    Y[:, j] += dot(D[r][:, :, i], loop)
    return sp.Matrix([*div(G).ravel(), *Y.ravel()])


def columns():
    for k in directions:
        for trig in (C, S):
            for v in I:
                yield wave(trig, k, v), zero, zero
    for j in (1, 2):
        for k in directions:
            for trig in (C, S):
                X = list(origin)
                X[j] = trig(k)
                yield tuple(X)


def projections():
    for k in directions:
        i = np.flatnonzero(k)[0]
        for j in range(3):
            if j == i:
                continue
            for f in (lambda v: C(v)+1, S):
                a = (f(k)[:, None]*(I[j]-k[j]*I[i])).ravel()
                yield sp.Matrix([0]*81+list(a))
                if k@k == 1:
                    yield sp.Matrix(list(a)+[0]*81)
    for j in range(3):
        yield sp.Matrix([0]*81+list(np.tile(I[j], 27)))


P = sp.Matrix.hstack(*projections()).T
base = family()
fix = correction()


def constant(X):
    return coefficient([X], 0).col_join(P*coefficient([X, origin], 1))


def exact_zero(col):
    for i, x in enumerate(col):
        assert sp.cancel(x) == 0, (i, x)


def branches():
    a, b, u, v, c, d, x, y, z = sp.symbols("a b u v c d x y z")
    # These are identities of rational functions. All denominators near base are nonzero.
    exact_zero(constant(family(a, b, u, v, c, d, 0, y, 0)))
    exact_zero(constant(family(a, b, u, v, c, d, 0, 0, z)))
    U = constant(family(a, b, u, v, c, d, x, 0, 0))
    exact_zero(U.diff(x).subs(x, 0))
    print("Both branches and the additional first variation vanish identically.")


def rank(M):
    return DomainMatrix.from_Matrix(M).rank()


def add(X, Y):
    return tuple(u+v for u, v in zip(X, Y))


def quadratic(X):
    return coefficient([(X[0], zero, zero)], 0).col_join(P*coefficient([X, origin], 1))


def ax(x=0, y=0, z=0):
    # Only the derivative in z is needed at base.
    if z:
        t = sp.Symbol("t")
        return tuple(np.vectorize(lambda u: sp.diff(u, t).subs(t, 0), otypes=[object])(s)
                     for s in family(z=t))
    return tuple(r-s for r, s in zip(family(x=x, y=y), base))


def tests():
    assert P.shape == (67, 162) and len(list(columns())) == 130
    assert not any(constant(base)) and not any(coefficient([base, fix], 1))
    fourth = coefficient([base, fix, origin], 2)
    peaks = max(map(abs, fourth[:81])), max(map(abs, fourth[81:]))
    assert peaks == (1050, sp.Rational(1223, 6))
    print("All 162 coefficients at orders 2 and 3 vanish. Fourth peaks:", *peaks)
    # The quadratic map is obtained after subtracting the constant and linear terms.
    jac = sp.Matrix.hstack(*[constant(add(base, v))-quadratic(v) for v in columns()])
    rhs = coefficient([base, origin], 1).col_join(P*coefficient([base, origin, origin], 2))
    xx, yy, zz = ax(x=1), ax(y=1), ax(z=1)
    def mix(U, V):
        return quadratic(add(U, V))-quadratic(U)-quadratic(V)
    extra = sp.Matrix.hstack(quadratic(xx), mix(xx, yy), mix(xx, zz), mix(yy, zz))
    full = sp.Matrix.hstack(jac, extra, rhs)
    ranks = tuple(rank(T) for T in (jac, jac.row_join(rhs), jac.row_join(extra), full))
    assert ranks == (121, 122, 125, 126)
    print("Ranks D, [D t], [D xx xy xz yz], [D xx xy xz yz t]:", *ranks)


def symmetric(X):
    # All 14 invariant gradient parameters. Keep also all eight values of
    # each scalar away from the origin, one per transverse orbit.
    a = blank.copy()
    a += wave(C, e0, X[0]*e0)+wave(S, e0, X[1]*e0)
    for pair, m in ((axes, 6), ((e1+e2, e1-e2), 10)):
        for w in pair:
            i = (m-2)//2
            a += wave(C, w, X[i]*w)+wave(S, w, X[i+1]*e0)
            for j in signs:
                k = e0+j*w
                a += wave(C, k, X[m]*e0+X[m+1]*j*w)
                a += wave(S, k, X[m+2]*e0+X[m+3]*j*w)
    return a, np.array([0, *X[14:22]], dtype=object)[idx], np.array([0, *X[22:]], dtype=object)[idx]


def identity():
    a, b, c, d = sp.symbols("a b c d")
    X = family(a, b, 0, 0, c, d)
    V = symmetric(sp.symbols("r0:30"))
    R = coefficient([X, V], 1)
    w = C(e1)+C(e2)+2
    left = sum(w[j]*coefficient4 for j, coefficient4 in
               enumerate(coefficient([X, V, origin], 2)[81::3]))
    g = [(5*d-3*c)/2, 4*d, -2*d, (d-3*c)/2, 8*d, -4*d, 3*(3*d-c)/2, 0, 0]
    y = [3*a+2*b-14*d, 3*a+2*b+4*d, -2*(3*a+2*b-5*d),
         4*(b-7*d), 4*(b+2*d), -4*(2*b-5*d), 0, 0, 0]
    right = sum(g[i]*R[3*j]+y[i]*R[81+3*j] for i, j in enumerate(sample))
    assert sp.expand(left-right) == -72*c*d**3
    print("Weighted fourth coefficient after subtracting the cubic rows: -72*c*d^3")


def raw(F, alpha, ratio):
    D = np.linalg.det(F)
    cof = D[:, None, None]*np.linalg.inv(F).transpose(0, 2, 1)
    G = np.asarray(div(cof*alpha[:, None, None]), dtype=float)
    W = F*(alpha*ratio)[:, None, None]
    Y = np.empty((27, 3))
    for j in range(3):
        y = -D*alpha*delta(ratio, j)
        for i in range(3):
            if i != j:
                l = cent(delta(W[:, :, j], i), j)-cent(delta(W[:, :, i], j), i)
                y += dot(cof[:, :, i], l)
        Y[:, j] = y
    return G, Y


def cell_ranks():
    from check import BASE, ETA, symbol

    g = sp.Matrix(BASE.T@ETA@BASE).applyfunc(sp.Rational)
    angular = symbol(g, [0]*4)[17:41, 1:25]
    assert (rank(angular), rank(angular[:, :18])) == (24, 18)
    # Keep the e and active K rows. Multiplying s by a common factor is
    # absorbed by scaling the e rows, A columns and gauge rows.
    for k in directions:
        L = symbol(g, [*k, 0])
        E = L[:16, 1:19]
        gauge = sp.Matrix.hstack(*[int(v)*sp.eye(6) for v in k])
        system = sp.BlockMatrix([[sp.zeros(16), E],
                                 [E.T, angular[:18, :18]],
                                 [sp.zeros(6, 16), gauge]]).as_explicit()
        assert rank(system) == 34-7
    print("Cell subsystem on BASE: full/active angular columns 24/18, fixed gauge rank 27.")


def loop_shift(F, alpha, ratio):
    from residue_cell import BASE, ETA, SKEW, Trial, positions, site_rows

    h = 1/3
    x = h*np.column_stack((xyz, np.zeros(27)))
    e = np.zeros((27, 4, 4))
    J = BASE[1:, :3]@np.array([[1., .003, -.001], [0., 1., .002], [0., 0., 1.]])
    e[:, 1:, :3] = np.sqrt(alpha[:, None, None])*(J@F)
    e[:, 0, :3] = (BASE[0, :3]+.02*xyz)/np.sqrt(alpha[:, None])
    e[:, 0, 3] = 1.17/np.sqrt(alpha)
    beta = {0: ratio, 15: ratio*(1+.001*xyz[:, 0])}

    def at(x):
        ix = np.rint(x[..., :3]/h).astype(int) % 3
        return positions[tuple(np.moveaxis(ix, -1, 0))]

    rec = Trial(0)
    rec.e = lambda x: e[at(x)]
    rec.phi = lambda x, sect: np.log(np.sqrt(alpha)*beta[sect])[at(x)]
    ge, gk, gp, gy = site_rows(rec, x, h, ETA, (0, 15))
    tests = np.stack([ETA@e@np.array(B, float)@e.transpose(0, 2, 1)@ETA for B in SKEW])
    D = np.linalg.det(e)[None, :, None]
    H = np.einsum("sxrab,kxab->sxrk", gk*h*h, tests)/D[..., None]
    Z = 4*h*np.einsum("sxa,xab->sxb", gy, e)/D
    assert max(np.max(abs(t)) for t in (ge, gp, H[:, :, :3], Z[:, :, 3],
                                       gk[:, :, 3].mean(axis=1))) < 2.e-13
    for i, b in enumerate(beta.values()):
        G, Y = raw(F, alpha, b)
        X = alpha[:, None]*H[i, :, 3, :][:, [2, 4, 5]]
        W = (alpha*b)[:, None]*Z[i, :, :3]
        det = np.linalg.det(F)
        assert np.max(abs(det[:, None]*W-Y)) < 3.e-14
        assert np.max(abs(det[:, None]*X+np.einsum("nji,nj->ni", F, G))) < 3.e-14
    print("Varying shift, new J, different sectors: rows and passive mean checked.")


def loop_check():
    t = 1/128
    H, A, B = [np.asarray(s+t*v, dtype=float) for s, v in zip(base, fix)]
    H = I+t*H
    alpha, ratio = 1+t*t*A, 1+t*t*B
    G, Y = raw(H, alpha, ratio)
    # Compare the two polynomial rows with all 48 loops in both sectors.
    U, V = loops(H, alpha, alpha*ratio)
    det = np.linalg.det(H)
    assert np.max(abs(det[:, None]*V-Y)) < 2.e-14
    assert np.max(abs(det[:, None]*U+np.einsum("nji,nj->ni", H, G))) < 2.e-14
    print("Both polynomial rows checked against the 48 oriented loops and both sectors.")
    loop_shift(H, alpha, ratio)


eps = 2.**-13


def amp(i):
    return eps*i**(-1/6)


def lift(table, power, i, nodes):
    # All younger modes are summed as a single exact telescoping tail.
    freqs = (xyz+1) % 3-1
    val = np.asarray(table, dtype=float).reshape(27, -1)
    cf = np.fft.fftn(val.reshape(3, 3, 3, -1), axes=(0, 1, 2)).reshape(27, -1)/27
    tail = tuple((((-1)**i*nodes) % 3).T)
    out = val[np.arange(27).reshape(3, 3, 3)[tail]]*amp(i)**power
    for m in range(3, i):
        z = nodes*((-2)**m/2.**i)
        E = np.exp((2j*np.pi/3)*(z@freqs.T))
        out += (E@cf).real*(amp(m)**power-amp(m+1)**power)
    return out.reshape((len(nodes), *np.shape(table)[1:]))


def record(i, pts):
    from shared_tones import BASE

    def add(j, p):
        return lift(base[j], p, i, pts[:, :3])+lift(fix[j], p+1, i, pts[:, :3])

    F = I+add(0, 1)
    alpha = 1+add(1, 2)
    beta = 1+add(2, 2)
    out = np.zeros((len(pts), 4, 4))
    out[:, 1:, :3] = np.sqrt(alpha[:, None, None])*(BASE[1:, :3]@F)
    out[:, 0, :] = BASE[0]/np.sqrt(alpha[:, None])
    return out, np.log(beta)+np.log(alpha)/2


def spatial():
    from shared_tones import total, Record, bracket, w0, I as units

    for X, norms in zip((base, fix), ((8, 12, one*20/3), (one*65/3, 96, 66))):
        assert tuple(max(map(abs, v.ravel())) for v in X) == norms
        for v in X:
            assert not np.any(v[0])
    for i in (3, 6, 12):
        sites = np.column_stack((xyz, np.zeros(27, dtype=int)))
        for a, b in zip(record(i, sites), record(i+1, 2*sites)):
            assert np.max(abs(a-b)) < 2.e-15
    print("Storage on old sites checked, including the scalar readings.")
    print("Full C6 trial before comparisons at the rational reference BASE.")
    print("  i  sites     full C6       (981)     e        K        Phi      y   (maxima)")
    for i in (3, 4, 5):
        total(i, field_fn=record, record=Record, commutator=bracket, phase=w0-2*units[0])


if __name__ == "__main__":
    cell_ranks()
    tests()
    branches()
    identity()
    loop_check()
    spatial()
