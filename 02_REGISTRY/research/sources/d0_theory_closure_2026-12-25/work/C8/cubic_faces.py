"""C8. Full oriented quadratic and cubic coefficients of the same stored record."""
from itertools import combinations, permutations, product

import numpy as np
import sympy as sp

from gauge_peaks import I, ETA, E0, Flat, T, U, V, alpha, beta, boost, eps, flow, site_rows

gamma = np.array([1, 0, 1])


def comm(x, y):
    return x*y-y*x


def cyclic(v):
    """Coefficient of t^3 in the product of four Cayley maps, averaged over origins."""
    total = 0
    for _ in range(4):
        v = v[1:]+v[:1]
        a = b = c = 0
        for p, q in zip(v, v[1:]+v[:1]):
            m = p-q
            c += b*m+a*m**2/2+m**3/4
            b += a*m+m**2/2
            a += m
        total += c
    return total/4


def exact_identity():
    v = list(sp.symbols("v:4", commutative=False))
    edge = sum(cyclic([x, y, sp.S.Zero, sp.S.Zero]) for x, y in zip(v, v[1:]+v[:1]))
    triple = sum(comm(v[j], comm(v[j-1], v[(j+1) % 4])) for j in range(4))/8
    assert sp.expand(cyclic(v)-edge-triple) == 0
    assert sp.expand(cyclic([v[0], v[1], sp.S.Zero, sp.S.Zero])
                     +cyclic([v[1], v[0], sp.S.Zero, sp.S.Zero])) == 0
    e, u, w = (sp.Matrix(y).applyfunc(sp.Rational) for y in (E0, U, V))
    eta = sp.diag(1, -1, -1, -1)
    assert comm(w, comm(w, u)) == u
    D = e.inv()*(u/8)*eta*e.inv().T
    value = -4*e.det()*D[0, 1]/64
    assert value == sp.Rational(1, 1024)
    print("Cyclic cubic identity in four free noncommuting variables and edge cancellation. Exact.")
    print("Center before metric perturbation. det(E), projection 01, cubic density/eps^3:",
          e.det(), D[0, 1], value)


def tents(x, i, offset):
    t = np.zeros(x.shape[:-1])
    for j in range(2, i+1):
        y = ((x[..., :3]*2**j-offset+2) % 4)-2
        t += 2.**(-2*j/3)*np.prod(np.maximum(0., 1-abs(y)*2**(j+2)), axis=-1)
    return eps*t


class Peaks(Flat):
    def frame(self, x):
        a = tents(x, self.i, alpha)
        b = tents(x, self.i, beta)+tents(x, self.i, gamma)
        return boost(a, U)@boost(b, V)

    def e(self, x):
        s = eps*flow(x[..., 0], self.i, 2/5)
        return self.frame(x)@(E0+s[..., None, None]*np.outer(E0[:, 3], I[0]))


def projected(A, M, r, t):
    return np.einsum("...i,...ij,...j->...", A[..., r, :], M@ETA, A[..., t, :])


def oriented():
    # All 48 oriented loops. Each base phase in a 4^3 period. No cyclic reduction.
    E = np.linalg.inv(E0)
    print("  ages  classes    cubic density/eps^3")
    for age, third in [(0, False), (0, True), (1, True), (2, True)]:
        def value(x):
            a = np.zeros(len(x))
            b = np.zeros(len(x))
            for j in range(age+1):
                def mark(offset):
                    return ((x-2**j*offset) % (4 << j) == 0).all(axis=1)*2.**(2*j/3)
                a += mark(alpha)
                b += mark(beta)+third*mark(gamma)
            return a[:, None, None]*U+b[:, None, None]*V
        n = 4 << age
        grid = np.indices((n, n, n)).reshape(3, -1).T
        total = 0.
        for (r, t), (s, u) in product(permutations(range(4), 2), product((-1, 1), repeat=2)):
            R, T0 = s*I[r, :3], u*I[t, :3]
            v = [value(grid+x) for x in (0, R, R+T0, T0)]
            a = np.zeros_like(v[0])
            b = a.copy()
            c = a.copy()
            for P, Q in zip(v, v[1:]+v[:1]):
                K = P-Q
                c += b@K+a@K@K/2+K@K@K/4
                b += a@K+K@K/2
                a += K
            f = projected(E, c, r, t)-projected(E, c, t, r)
            total -= 4*2*s*u*np.linalg.det(E0)*f.mean()/32
        print(f" {age:6} {2+int(third):8} {total:22.14g}")
        assert abs(total-third/1024) < 1.e-13


def check_rows():
    print("  i    raw rows, maximum       storage")
    for i in (6, 8, 10):
        F, H = Peaks(i), Peaks(i+1)
        grid = np.indices((4, 4, 4)).reshape(3, -1).T
        x = np.column_stack((grid, np.zeros(len(grid))))*F.h
        x = np.vstack((x, 2*x, 4*x+F.h*I[1]))
        raw = site_rows(F, x, F.h, ETA, (0, 15))
        assert all(np.isfinite(v).all() for v in raw)
        err = max(abs(v).max() for v in raw)
        store = abs(F.e(x)-H.e(x)).max()
        assert np.isfinite(store)
        for r in range(4):
            def turn(M, p):
                K = M.K(p+M.h*I[r]/2, r, 0)
                return np.linalg.solve(I-K/2, I+K/2)
            gap = abs(turn(F, x)-turn(H, x)@turn(H, x+H.h*I[r])).max()
            assert np.isfinite(gap)
            store = max(store, gap)
        print(f" {i:2} {err:20.5g} {store:13.5g}")
        assert np.isfinite([err, store]).all() and err < 1.e-5 and store < 1.e-10




def periods():
    # All cells of the original, non-linear periodic record. With scalar test I
    # each reverse orientation gives exactly the same contraction, to every order.
    print("  i      quadratic/eps^3       cubic/eps^3    exact row/eps^3")
    for i in (3, 4, 5):
        F = Peaks(i)
        n = 1 << i
        grid = np.indices((n, n, n)).reshape(3, -1).T
        x = np.column_stack((grid, np.zeros(len(grid))))*F.h
        e = F.e(x)
        det = np.linalg.det(e)
        b = np.linalg.inv(e)
        # Data per orientation on an edge: K, group and group derivative
        # with respect to a common scale.
        def edge(r):
            k = F.K(x+F.h*I[r]/2, r, 0)
            a = np.linalg.inv(I-k/2)
            R = a@(I+k/2)
            return np.stack([k, R, a@k@a], axis=1)
        edges = [edge(r) for r in range(3)]
        def move(r):
            return np.ravel_multi_index(((grid+np.eye(3, dtype=int)[r]) % n).T, (n, n, n))
        def back(K):
            return ETA@T(K)@ETA
        shift = [move(r) for r in range(3)]
        sums = np.zeros(3)
        for r, t in combinations(range(3), 2):
            j, k = shift[r], shift[t]
            v = [edges[r], edges[t][j], back(edges[r][k]), back(edges[t])]
            for corners in [np.arange(len(grid)), j, k[j], k]:
                b0 = b[corners]
                A = np.zeros_like(b0)
                B = A.copy()
                C = A.copy()
                Q = np.broadcast_to(I, b0.shape)
                dQ = A.copy()
                for entry in v:
                    W, R, dR = entry[:, 0], entry[:, 1], entry[:, 2]
                    dQ = dQ@R+Q@dR
                    Q = Q@R
                    C += B@W+A@W@W/2+W@W@W/4
                    B += A@W+W@W/2
                    A += W
                for l, M in enumerate([-2*B, -4*C, -2*dQ+2*(Q-I)]):
                    f = projected(b0, M, r, t)-projected(b0, M, t, r)
                    sums[l] += (det[corners]*f).mean()/(8*F.h**2*eps**3)
                v = v[1:]+v[:1]
        print(f" {i:2} {sums[0]:20.10f} {sums[1]:18.10f} {sums[2]:18.4g}")
        assert np.isfinite(sums).all() and abs(sums[-1]) < 1.e-6
        assert sums[0] < -5.e-4 and sums[1] > 5.e-4


if __name__ == "__main__":
    exact_identity()
    oriented()
    check_rows()
    periods()
