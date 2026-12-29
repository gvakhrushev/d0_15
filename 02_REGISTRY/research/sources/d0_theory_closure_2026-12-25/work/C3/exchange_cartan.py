"""Exact component checks for the first-order curvature current in C3.

Orthonormal frame (-+++). A lower antisymmetric pair is stored once in
01,02,03,12,13,23 order. The last four slots encode coframe differences.
All grid calculations use small signed integers. The horizon check is symbolic.
"""

from itertools import combinations, permutations, product

import numpy as np
import sympy as sy

I = range(4)
P = list(combinations(I, 2))
ETA = (-1, 1, 1, 1)
BASIS = np.eye(4, dtype=np.int64)
EPS = np.zeros((4, 4, 4, 4), dtype=np.int64)
for perm in permutations(I):
    EPS[perm] = int(sy.LeviCivita(*perm))


def weyl(electric, magnetic):
    w = np.zeros((4, 4, 4, 4), dtype=np.int64)
    for i, j in product(range(1, 4), repeat=2):
        k, l = i % 3+1, (i+1) % 3+1
        s, t = j % 3+1, (j+1) % 3+1
        w[0, i, 0, j] = electric[i-1, j-1]
        w[k, l, 0, j] = w[0, j, k, l] = -magnetic[i-1, j-1]
        w[k, l, s, t] = -electric[i-1, j-1]
    w = w-w.swapaxes(2, 3)
    return w-w.swapaxes(0, 1)


def weyl_basis():
    z = np.zeros((3, 3), dtype=np.int64)
    for i, j in [(0, 0), (1, 1), (0, 1), (1, 2), (0, 2)]:
        a = z.copy()
        a[i, j] = a[j, i] = 1
        if i == j:
            a[2, 2] = -1
        yield weyl(a, z)
        yield weyl(z, a)


def generator(a, b):
    g = np.zeros((4, 4), dtype=np.int64)
    g[a, b] = ETA[a]
    g[b, a] = -ETA[b]
    return g


def action(w, g):
    return sum(np.moveaxis(np.tensordot(g, w, (0, k)), 0, k) for k in I)


G = np.array([generator(*ij) for ij in P])
STRUCT = np.array([[[ETA[i]*(a@b-b@a)[i, j] for i, j in P]
                    for b in G] for a in G])
Z0 = weyl(np.diag([-2, 1, 1]), np.zeros((3, 3)))
DZ = np.array([action(Z0, g) for g in G])
W = np.array(list(weyl_basis()))
# Coefficient of theta^p wedge K_A wedge q^i, in each component q^i_b.
DUAL = np.einsum("nacd,pbcd->napb", np.array([W[:, i, j] for i, j in P])
                 .transpose(1, 0, 2, 3), EPS)//2


def frame(a, b):
    """Static frame at R=1 and the equator. a=sqrt(f), b=m/(R*a)."""
    e = BASIS
    w = np.array([-b*e[0], 0*e[0], 0*e[0], -a*e[2], -a*e[3], 0*e[0]])
    gamma = np.einsum("ip,iab->abp", w, G)
    conn = np.zeros((10, 10, 4), dtype=np.int64)
    conn[:6, :6] = np.einsum("ip,ijb->bjp", w, STRUCT)
    conn[6:, 6:] = gamma
    conn[6:, :6] = -G.transpose(1, 0, 2)
    conn[:6, 6:] = a*b*np.array([Z0[i, j] for i, j in P])
    # Background Bianchi identity and source coefficients for the ten slots.
    B = 3*a*e[1, :, None, None, None, None]*Z0+np.einsum("mp,mabcd->pabcd", w, DZ)
    assert not np.einsum("pabcd,pcdq->abq", B, EPS).any()
    return gamma, conn, np.concatenate((DZ, -B))


def bel_source(source):
    """Coefficient of q^i_b from the two-form energy identity, T=e0."""
    out = np.zeros((10, 10, 4), dtype=np.int64)
    for i in range(1, 4):
        j, k = i % 3+1, (i+1) % 3+1
        out += np.einsum("np,pqcd,acd->naq", W[:, 0, i, 0], EPS, source[:, j, k])
        out -= np.einsum("np,pqcd,acd->naq", W[:, j, k, 0], EPS, source[:, 0, i])
    return out


def array(entries):
    out = np.zeros((10, 10, 4), dtype=np.int64)
    for i, j, p, v in entries:
        assert i < j and out[i, j, p] == 0
        out[i, j, p], out[j, i, p] = v, -v
    return out


# Coefficient table. Each row gives i, j, coframe index p and coefficient.
A = array([(1, 2, 1, -12), (1, 4, 0, -6), (2, 3, 0, 6), (3, 4, 1, -12)])
B = array([(0, 1, 3, 1), (0, 2, 2, -1), (0, 5, 0, -1), (1, 2, 1, 1),
           (1, 4, 0, 1), (2, 3, 0, -1), (3, 4, 1, 1), (3, 5, 2, 1), (4, 5, 3, 1)])
C = array([(1, 9, 0, -6), (2, 8, 0, 6), (3, 7, 3, -6), (3, 9, 1, -12),
           (4, 7, 2, 6), (4, 8, 1, 12), (5, 7, 1, 12)])
D = array([(1, 6, 3, -1), (2, 6, 2, 1), (3, 7, 3, -1),
           (4, 7, 2, 1), (5, 6, 0, 1), (5, 7, 1, -1)])
E = array([(7, 8, 3, 6), (7, 9, 2, -6), (8, 9, 1, -24)])
F = array([(7, 8, 3, -1), (7, 9, 2, 1), (8, 9, 1, 2)])


def table(a, b, k):
    return A+k*B+a*C+b*k*D+a*a*E+a*b*k*F


def radial(a, b, k):
    # R e1 derivative, including a^3 m/R^(3+number of coframe slots).
    return (3*(b-a)*A+(b*k-12*a)*B+4*(b-a)*a*C-(2*k+12)*a*b*D
            +5*(b-a)*a*a*E+((b-3*a)*k-12*a)*a*b*F)


def covariant_d(L, derivative, gamma, conn):
    x = derivative[:, :, :, None]*BASIS[1, None, None, None, :]
    x -= np.einsum("ijm,mps->ijps", L, gamma)
    x -= np.einsum("kjp,kis->ijps", L, conn)
    x -= np.einsum("ikp,kjs->ijps", L, conn)
    return np.array([x[:, :, b, a]-x[:, :, a, b] for a, b in P])


def check_static():
    # All entries have degree <=3 separately in a,b and <=1 in k.
    count = 0
    for a, b, k in product(range(4), range(4), range(2)):
        L = table(a, b, k)
        gamma, conn, source = frame(a, b)
        rhs = bel_source(source)
        assert np.array_equal(np.einsum("napq,aip->niq", DUAL, L[:6]), rhs)
        assert not covariant_d(L, radial(a, b, k), gamma, conn).any()
        # Check independence of the two tangential axes.
        c = np.zeros((10, 10), dtype=np.int64)
        c[:6, :6], c[6:, 6:] = STRUCT[5].T, G[5]
        rot = (np.einsum("kp,ijk->ijp", G[5], L)+np.einsum("ki,kjp->ijp", c, L)
               +np.einsum("kj,ikp->ijp", c, L))
        assert not rot.any()
        count += 1
    print("exact coefficient grid:", count, "points, 400 source and 270 exterior components each")
    print("SO(2) invariance, both Cartan cancellations and background Bianchi exact")
    gamma, conn, source = frame(1, 0)
    assert covariant_d(A+C+E, -3*A-4*C-5*E, gamma, conn).any()
    assert not np.array_equal(np.einsum("napq,aip->niq", DUAL, (4*B+C+E)[:6]),
                              bel_source(source))
    print("negative controls: deleting kernel term or principal term fails")


def check_radial():
    t = sy.symbols("t", positive=True)
    a, b, k = t, (1-t*t)/(2*t), 3+t**-2
    weights = (0, 0, 1, 1, 2, 2)
    co = [1, k, a, b*k, a*a, a*b*k]
    expected = [3*(b-a), b*k-12*a, 4*(b-a)*a, -(2*k+12)*a*b,
                5*(b-a)*a*a, ((b-3*a)*k-12*a)*a*b]
    for u, j, v in zip(co, weights, expected):
        diff = a*b*sy.diff(u, t)+(3*b-(3+j)*a)*u-v
        assert sy.cancel(diff) == 0
    print("radial coefficients: all 6 derivatives, k=3+1/f")


def check_primitive():
    # At a=1,b=0, k=4 the matrix of zero-forms has a short expression.
    _, conn, _ = frame(1, 0)
    L = table(1, 0, 4)
    M = np.zeros((10, 10), dtype=np.int64)
    for i, j, v in [(1, 2, 4), (3, 4, 2), (3, 9, 2), (4, 8, -2),
                    (5, 7, -4), (8, 9, 6)]:
        M[i, j], M[j, i] = v, -v
    weights = np.array([0]*6+[1]*4)
    powers = weights[:, None]+weights[None, :]+2
    for p in I:
        assert np.array_equal(-(p == 1)*powers*M-conn[:, :, p].T@M-M@conn[:, :, p],
                              L[:, :, p])
    print("cutoff primitive: six entries, all four directions exact")


def boost_components(t, L):
    co = sy.eye(4)
    co[0, 0] = co[1, 1] = (t+1/t)/2
    co[0, 1] = co[1, 0] = (t-1/t)/2
    big = sy.eye(10)
    big[6:, 6:] = co
    for i, j in ((1, 3), (2, 4)):
        big[i, i] = big[j, j] = (t+1/t)/2
        big[i, j] = big[j, i] = -(t-1/t)/2
    out = {}
    for i, j in combinations(range(10), 2):
        for p in I:
            val = sum(L[u, v, z]*big[u, i]*big[v, j]*co[z, p]
                      for u in range(10) if big[u, i]
                      for v in range(10) if big[v, j] for z in I if co[z, p])
            val = sy.cancel(t**3*val)
            if val != 0:
                out[i, j, p] = val
    return out


def check_horizon():
    t = sy.Symbol("t")
    # t=sqrt(f), and the boost to regular null coordinates.
    out = boost_components(t, table(t, (1-t*t)/(2*t), 3+t**-2))
    for val in out.values():
        poly = sy.Poly(val, t)
        assert all(i % 2 == 0 for (i,), c in poly.terms())
    print("regular frame:", len(out), "nonzero coefficients, all polynomial in f")
    # The principal a-a response separately extends to all normal observers.
    for val in boost_components(t, A).values():
        assert all(0 <= i <= 6 and i % 2 == 0 for (i,), c in sy.Poly(val, t).terms())
    v = sy.eye(3)
    forms = [v.row(0)/2, v.row(0)/2, v.row(1), v.row(2)]
    x, y, z = sy.symbols("x y z")
    q = [sy.Matrix(1, 3, sy.symbols(f"u{i}_0:3")) for i in range(10)]
    q[6] = q[7] = sy.zeros(1, 3)
    q[3] = -q[1]-2*sy.Matrix([[0, x, y]])
    q[4] = -q[2]-2*sy.Matrix([[0, y, z]])
    flux = sum(val.subs(t, 0)*sy.Matrix.vstack(forms[p], q[i], q[j]).det()
               for (i, j, p), val in out.items())
    assert sy.expand(flux+q[0][0]*(x+z)-2*(x*z-y*y)) == 0
    m = sy.Symbol("m", positive=True)
    assert sy.cancel(2*(1/(4*m))**2-m/(2*m)**3) == 0
    print("null pullback = -w(l) tr(chi)+2 det(chi), shear cost = 2 kappa_0^2")


def check_polarization():
    # Compare source exchange in the two-form identity before using Weyl symmetry.
    spatial = np.eye(4, dtype=np.int64)
    two = np.array([np.outer(spatial[i], spatial[j])-np.outer(spatial[j], spatial[i])
                    for i, j in P])
    star = np.einsum("abcd,c,d,ncd->nab", EPS, ETA, ETA, two)//2
    assert np.array_equal(star[0], -two[-1])
    for u in [np.array([1, 0, 0, 0]), np.array([5, 3, 0, 4]), np.array([7, 1, 2, 3])]:
        val = (np.einsum("p,npa,abcd,mcd->nmb", u, two, EPS, star)
               -np.einsum("p,npa,abcd,mcd->nmb", u, star, EPS, two))
        assert np.array_equal(val, val.swapaxes(0, 1))
    # Verify the sign of i_P vol and of the derivative on a single Maxwell pair.
    e = sy.Matrix(sy.symbols("e:3"))
    b = sy.Matrix(sy.symbols("b:3"))
    de, db = [sy.Matrix(3, 4, sy.symbols(f"d{z}:12")) for z in ("e", "b")]

    def curl(d):
        return sy.Matrix([d[(i+2) % 3, (i+1) % 3+1]-d[(i+1) % 3, (i+2) % 3+1]
                          for i in range(3)])

    flux = -2*e.cross(b)
    div = 2*(e.dot(de[:, 0])+b.dot(db[:, 0]))
    div += sum(flux[i].diff(v[j])*dv[j, i+1] for i, j in product(range(3), repeat=2)
               for v, dv in ((e, de), (b, db)))
    rhs = 2*(e.dot(de[:, 0]+curl(db))+b.dot(db[:, 0]-curl(de)))
    assert sy.expand(div-rhs) == 0
    print("two-form polarization and signed Maxwell source exact")


if __name__ == "__main__":
    check_polarization()
    check_static()
    check_radial()
    check_primitive()
    check_horizon()
