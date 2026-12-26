"""C8. Exact symbols, dyadic profiles and an independent check in the physical rows."""
from collections import Counter
from itertools import combinations, product
from pathlib import Path
import sys

import numpy as np
import sympy as sp

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "B4-09"))
from rows import site_rows

I = range(4)
PAIRS = list(combinations(I, 2))
EYE = sp.eye(4)
SKEW = [EYE[:, a]*EYE[:, b].T - EYE[:, b]*EYE[:, a].T for a, b in PAIRS]
G = sp.Matrix([[-7, 1, 2, 1], [1, -6, 1, 2], [2, 1, -8, 3], [1, 2, 3, 5]])


def directions():
    all_axes = [a for a in product((-1, 0, 1), repeat=3) if a > (0, 0, 0)]
    p, q = sp.symbols("p q")
    normals, counts = set(), Counter()
    for a0, b0 in combinations(all_axes, 2):
        a, b = sp.Matrix(a0), sp.Matrix(b0)
        n = a.cross(b)
        k = p*a + q*b
        typ = tuple(sorted(map(abs, n)))
        cubic = sp.factor(n.dot(k.applyfunc(lambda x: x**3)))
        if not all(n):
            coeff = Counter()
            for c, v in zip(n, k):
                coeff[v] += c
                coeff[-v] -= c
            assert not any(coeff.values())
            counts["closed"] += 1
            continue
        normals.add(tuple(n if n[0] > 0 else -n))
        if typ == (1, 1, 1):
            assert sp.simplify(cubic/(3*p*q)) in {p+q, p-q, -p+q, -p-q}
        else:
            assert typ == (1, 1, 2)
            assert sp.simplify(cubic/(6*p*q)) in {p, q, -p, -q}
        counts["".join(map(str, typ))] += 1
    assert len(all_axes) == 13 and len(normals) == 16
    assert all(abs(n[i]) in (1, 2) for n in normals for i in range(3))
    print("13 directions, 78 pairs, 16 normals:", sorted(counts.items()))


def refinement_checks():
    # Test (13),(14) before the continuity step. All arrays are exact
    # integers, the lost factor 2 at each halving is budgeted in advance.
    def shift(w, i, r=1):
        return np.roll(w, -r, axis=i)

    def mixed(w):
        v = shift(w, 0)-w
        return shift(v, 1)-v

    def D(w):
        return len(w)*(shift(w, 0)+shift(w, 0, -1)-shift(w, 1)-shift(w, 1, -1))

    def grad(w):
        return np.array([len(w)*(shift(w, i)-shift(w, i, -1))//2 for i in range(2)])

    rng = np.random.default_rng(348)
    w = rng.integers(-10, 11, (7, 7))*64
    initial = mixed(D(w))
    assert np.any(initial)
    for j in range(4):
        n = len(w)
        c0, c1 = rng.integers(-4, 5, (2, n))*(64 >> j)
        v = rng.integers(-10, 11, (2*n, 2*n))*(64 >> j)
        v[1::2, ::2] = (w+shift(w, 0))//2+c0[None, :]
        v[::2, 1::2] = (w+shift(w, 1))//2+c1[:, None]
        a = grad(v)
        assert np.array_equal(grad(w), a[:, ::2, ::2])
        assert np.array_equal(D(v)[::2, ::2]-D(w), 4*n*(c0[None, :]-c1[:, None]))
        q = a[0]-a[1]
        difference = q[1::2, 1::2]-shift(shift(q, 0, -1), 1, -1)[::2, ::2]
        s = 2**j
        assert np.array_equal(initial, mixed(difference[::s, ::s]))
        assert np.array_equal(initial, mixed(D(v)[::2*s, ::2*s]))
        broken = v.copy()
        broken[1, 0] += 2
        assert not np.array_equal(grad(w), grad(broken)[:, ::2, ::2])
        w = v
    print("4 exact refinements: mixed difference survives, one bad midpoint detected")


def limit_form():
    # (20) on ker s, s=e_0. The 6 symmetric entries are followed by a
    # spacelike and a timelike component. Project after fixing the z-plane.
    g = sp.diag(-1, -1, -1, 1)
    sym = sp.symbols("b0:6")
    z1, z3 = sp.symbols("z1 z3")
    z = sp.Matrix([0, z1, 0, z3])
    B = sp.zeros(4)
    for val, (i, j) in zip(sym, [(i, j) for i in (1, 2, 3) for j in range(i, 4)]):
        B[i, j] = B[j, i] = val
    for i, j, k in product((1, 2, 3), repeat=3):
        B[i, j] -= sp.LeviCivita(i, j, k)*z[k]/4
    W = [sp.Matrix(4, 4, lambda i, j:
                   sum(sp.LeviCivita(0, i, j, v)*B[r, v] for v in (1, 2, 3))) for r in I]
    assert sum((W[i][:, i] for i in I), sp.zeros(4, 1)) == -z/2
    assert W[0].is_zero_matrix and all(w[:, 0].is_zero_matrix for w in W)
    assert sp.Matrix([W[3][i, j] for i, j in PAIRS]).jacobian(sym).rank() == 3
    D = sp.Matrix([w[a, b] for w in W for a, b in PAIRS] + list(z)).jacobian((*sym, z1, z3))
    H0 = symbol(g, [0]*4)[17:, 1:]
    Q = D.T*H0*D
    assert Q[:6, 6:].is_zero_matrix and Q[6:, :6].is_zero_matrix
    assert Q[:6, :6].det() == -1024 and Q[6:, 6:] == sp.diag(-3, 3)/4
    print("small frequencies: det_6 = -1024, two z entries -3/4, 3/4, rank W3 = 3")


def collision_test():
    # Exact Laurent coefficients in (24). Four output 3-forms. Multiplying
    # by x^2 y^2 clears the negative powers, all factors of 2i are common.
    x, y = sp.symbols("x y")
    roots = [x*y, x, y]
    s = [r-1/r for r in roots]+[0]
    c = [2-r-1/r for r in roots]
    L = sp.symbols("l0:18")

    def two_form(pair):
        return sum(c[t]*L[t*6+PAIRS.index(pair)] for t in range(3))

    expressions = []
    for axes in combinations(I, 3):
        f = sum((-1)**j*s[i]*two_form(tuple(a for a in axes if a != i))
                for j, i in enumerate(axes))
        expressions.extend(sp.Poly(sp.expand(x*x*y*y*f), x, y).coeffs())
    A = sp.Matrix(expressions).jacobian(L)
    K = sp.zeros(18, 2)
    for i, a, b in [(0, 0, -1), (1, -1, -1), (6, -1, 0), (9, -1, -1),
                    (13, 1, 0), (15, 0, 1)]:
        K[i, 0], K[i, 1] = a, b
    assert A.rank() == 16 and (A*K).is_zero_matrix
    for t in range(3):
        block = K[6*t:6*t+6, :]
        assert block.rank() == 2
        assert all(not any(block[r, :]) for r, pair in enumerate(PAIRS)
                   if t not in pair or 3 in pair)
    # The three scales have to be compared: with just one pattern a
    # nontrivial solution survives even if each unknown is a simple form.
    assert all(K[6*t:6*t+6, 0] != sp.zeros(6, 1) for t in range(3))
    print("111 collision: rank 16 of 18, both null modes seen in each block")


def harmonic_test():
    # Fourier sum at every nonzero frequency, modulo the cyclotomic
    # polynomial over Q. This also checks the sign and N^2 normalization.
    X = sp.Symbol("X")
    for j in (1, 2, 3, 4, 5):
        n = 2**j
        f = [min(i, n-i) for i in range(n)]
        modulus = sp.Poly(X**(n//2)+1, X)
        for p in range(1, n):
            terms = [0]*n
            for i, v in enumerate(f):
                terms[i*p % n] += 2*v
                terms[(i+1)*p % n] -= v
                terms[(i-1)*p % n] -= v
            terms[0] += 4*(p % 2)
            assert sp.Poly.from_list(terms[::-1], X).rem(modulus).is_zero
    for n, a, b in [((1, -1, -1), (1, 1, 0), (1, 0, 1)),
                    ((-2, -1, -1), (0, 1, -1), (1, -1, -1))]:
        a, b = sp.Matrix(a), sp.Matrix(b)
        assert a.cross(b) == sp.Matrix(n)
        assert len({(a[i], b[i]) for i in range(3)}) == 3
        assert all((a[i], b[i]) != (-a[j], -b[j]) for i, j in combinations(range(3), 2))
        for m in range(4):
            # k=(a+2b)*2pi/8. Check the entire fiber of M on the active
            # plane, including high-frequency preimages along the diagonals.
            M, N = 2**m, 8*2**m
            target = [int(t) for t in a+2*b]
            allowed = {tuple((k+8*r) % N for k, r in zip(target, rs))
                       for rs in product(range(M), repeat=3)
                       if sum(z*(k+8*r) for z, k, r in zip(n, target, rs)) % N == 0}
            mapped = {tuple(int(t) % N for t in (1+8*r)*a+(2+8*s)*b)
                      for r, s in product(range(M), repeat=2)}
            assert allowed == mapped and len(mapped) == M*M
    print("dyadic coefficients exact through 32, all M^2 aliases for 111 and 211 through M=8")


def moments():
    # f(t)=sum_m 2^(-m/2) dist(2^m t,Z). Each grid increment is in Q(sqrt(2)).
    for j in (3, 5, 7, 9):
        size = 2**j
        h = sp.Rational(1, size)
        r = sp.sqrt(2)
        seq = [h*sum(r**m*(1-2*((k >> (j-1-m)) & 1)) for m in range(j))
               for k in range(size)]
        v = sp.expand(sum(x*x for x in seq))
        c = sp.expand(sum(x*seq[k-1] for k, x in enumerate(seq)))
        assert v == 1-h and c == -sp.Rational(1, 3)-h+4*h**2/3
        assert seq[0].expand() == ((1+r)*(sp.sqrt(h)-h)).expand()
        assert (seq[1]-seq[0]).expand() == -sp.sqrt(2*h)
        print("profile j", j, "mean B/h 0, second moment", (v*v-c*c)/2)
    print("limit of second moments", sp.Rational(4, 9))


def symbol(g, t):
    # Direct rectangular C2 blocks. Rows: e, Phi, four K, y. Columns: p, four W, z.
    t = sp.Matrix(t)
    C = [1/(1+a*a) for a in t]
    s = [2*a*b for a, b in zip(t, C)]
    H = sp.zeros(45, 29)
    for i, j in product(I, I):
        H[4*i+j, 25+j] += s[i]*C[j]
        H[4*i+i, 25+j] -= s[j]*C[i]
    for i in I:
        H[16, 25+i] = H[41+i, 0] = -s[i]*(sum(C)-C[i])
    for r, (n, B) in product(I, enumerate(SKEW)):
        row = 17+6*r+n
        col = row-16
        M = B*g
        for j in I:
            for a in I:
                H[4*a+a, col] -= 2*s[j]*B[j, r]
                H[4*j+a, col] += 2*s[j]*B[a, r]
                H[4*r+a, col] += 2*s[j]*B[j, a]
            H[row, 25+j] += (2*C[j]-1)*M[r, j] - t[r]*s[j]*M[r, r]/2
            H[row, 25+r] -= (2*C[j]-1)*M[j, j] - t[r]*s[j]*M[j, r]/2
        for j in I:
            H[41+j, col] = H[row, 25+j]
        for q, (l, D) in product(I, enumerate(SKEW)):
            if r != q:
                H[row, 1+6*q+l] = 2*(M*D-D*g*B)[r, q]
    return H


def wedge(u, v):
    return u*v.T-v*u.T


def encode(g, p, R, V, x):
    # Equation (4). Column order for R is 12,20,01.
    B = sum((a*SKEW[i] for a, i in zip([R[2], -R[1], R[0]], (0, 1, 3))), sp.zeros(4))
    G33 = g[3, 3]
    m = g[:, 3]/G33
    X = B+wedge(sp.Matrix([*V, 0])-B*m, EYE[:, 3])
    u = X*m
    W = [m[i]*X+wedge(EYE[:, i], u+x*EYE[:, 3]/4)
         + wedge(X*g[:, i]/G33, EYE[:, 3]) for i in I]
    return sp.Matrix([p]+[w[a, b] for w in W for a, b in PAIRS]+[0, 0, 0, x])


def split_rows(M):
    return M[list(range(35))+list(range(41, 45)), :]


def block_checks():
    vals = sp.symbols("p r0 r1 r2 v0 v1 v2 x")
    p, R, V, x = vals[0], vals[1:4], vals[4:7], vals[-1]
    v = encode(G, p, R, V, x)
    for i in range(3):
        L = v[1+6*i:7+6*i, :].jacobian(vals[1:])
        control = sp.eye(7)[:, 3+i]-4*G[i, 3]/G[3, 3]*sp.eye(7)[:, 6]
        assert L.rank() == 6 and L*control == sp.zeros(6, 1)
    print("W_i: three rank-six maps and their exact kernels")
    for t in ([2, 3, 1, 0], [2, 3, 0, 0], [2, 2, 0, 0], [2, 2, 2, 0],
              [sp.sqrt(3), sp.sqrt(3), 0, 0], [sp.sqrt(3)]*3+[0], [2, 0, 0, 0]):
        t = sp.Matrix(t)
        H = symbol(G, t)
        F = split_rows(H)
        assert H[16:, :].rank() == 29 and F.rank() == 28
        U = F.nullspace()[0]
        assert U[25:28, :] == sp.zeros(3, 1)
        W3 = sum((U[19+j]*w for j, w in enumerate(SKEW)), sp.zeros(4))
        R3 = sp.Matrix([W3[1, 2], -W3[0, 2], W3[0, 1]])
        V3 = (W3*G[:, 3]/G[3, 3])[:3, :]
        s = sp.Matrix([2*a/(1+a*a) for a in t[:3]])
        assert R3 != sp.zeros(3, 1) and R3.cross(s) == sp.zeros(3, 1)
        assert V3.dot(s) == 0 and U == encode(G, U[0], R3, V3, U[-1])
        assert H[35:41, :]*U != sp.zeros(6, 1)
    print("one-level defect: 7 exact cases incl. 2pi/3. Filter needed on the axis")
    a, b = sp.symbols("a b", nonzero=True)
    assert sp.det(sp.Matrix([[a, -b], [b, -a]])) == b**2-a**2
    bp, bm = (1+1/a)/4, (1-1/a)/4
    assert sp.simplify(2*a*((1-a)*bp-(1+a)*bm)) == 1-a**2
    print("equal cosines: storage gives 1-c^2, parent requires 2*(1-c^2)")


def pullback(g, t):
    # t=tan(q/2) with q one of the child frequencies.
    t = sp.Matrix(t)
    parent = [2*a/(1-a*a) for a in t]
    V = split_rows(symbol(g, parent)).nullspace()[0]
    im = []
    for signs in product((-1, 1), repeat=sum(a != 0 for a in t)):
        eps = list(signs)+[1]*(4-len(signs))
        child = [t[i] if eps[i] > 0 else -1/t[i] for i in I]
        w = split_rows(symbol(g, child)).nullspace()[0]
        weights = [2*eps[i]*(1-t[i]**2)/(1+t[i]**2) for i in I for _ in PAIRS]
        im.append(sp.diag(*weights)*w[1:25, :])
    M = sp.Matrix.hstack(*im)
    r0, r1 = M.rank(), M.row_join(V[1:25, :]).rank()
    assert r1-r0 == (sum(bool(a) for a in t) > 1)
    print("edge storage, half-angle tangent", tuple(t), "ranks", r0, r1)


def threshold_test():
    # Exact first- and third-order obstruction in (11). Without the cubic
    # condition a nonzero common L survives both directions.
    for normal, a, b in [("111", (1, 1, 0), (1, 0, 1)),
                         ("211", (0, 1, -1), (1, -1, -1))]:
        a = sp.Matrix([*a, 0])
        b = sp.Matrix([*b, 0])
        q = [a+2*b, a-2*b]
        for g in (G, sp.diag(-1, -1, -1, 1)):
            M = sp.Matrix.hstack(*[(L*g.inv()*q[0]).col_join(L*g.inv()*q[1])
                                    for L in SKEW])
            C = sp.Matrix(2, 6, lambda i, j:
                          q[i].applyfunc(lambda t: t**3).dot(g.inv()*SKEW[j][:, 3]))
            assert M.rank() == 5 and M.col_join(C).rank() == 6
        print(normal, "two long directions: rank 5 without cubic condition, 6 with it")


ETA = np.diag([1., -1., -1., -1.])
BASE = np.array([[.0625, .125, .1875, 1.], [-1., .125, 0., 0.],
                 [.125, 1., .125, 0.], [0., .125, 1., 0.]])
assert np.linalg.det(BASE) > 0


def direct_rows():
    a, b = np.array([1, 1, 0, 0]), np.array([1, 0, 1, 0])
    u, v = BASE[:, 0]/16, BASE[:, 1]/16

    def profile(t):
        return sum(2**(-m/2)*abs((2**m*t+.5) % 1-.5) for m in range(j))

    class Grid:
        def __init__(self, active):
            self.active = active

        def e(self, p):
            return (BASE + profile(p@a)[..., None, None]*np.outer(u, a)
                    + self.active*profile(p@b)[..., None, None]*np.outer(v, b))

        def K(self, p, r, sector):
            return np.zeros(p.shape[:-1]+(4, 4))

        def y(self, p, sector):
            return np.zeros(p.shape[:-1]+(4,))

        def phi(self, p, sector):
            return np.zeros(p.shape[:-1])

    pivot = None
    for j in (4, 6, 8):
        h = 2.**(-j)
        nodes = h*np.array([[0, 0, 0, 0], [0, 0, 1, 0], [0, 3, 2, 0], [1, 1, 2, 0]])
        for active in (False, True):
            ge, gk, gp, gy = site_rows(Grid(active), nodes, h, ETA, (0, 15))
            gk *= h
            assert max(np.max(abs(v0)) for v0 in (ge, gp, gy, gk[:, :, :3])) < 1e-9
            if not active:
                assert np.max(abs(gk)) < 1e-9
                continue
            assert np.max(abs(gk[0]-gk[1])) < 1e-10
            t, w = nodes@a, nodes@b
            B = ((profile(t+h)-profile(t))*(profile(w+h)-profile(w))
                 - (profile(t)-profile(t-h))*(profile(w)-profile(w-h)))/(2*h)
            if pivot is None:
                pivot = gk[0, 1, 3]/B[1]
                assert np.max(abs(pivot)) > 1e-5
            assert np.max(abs(gk[0, :, 3]-B[:, None, None]*pivot)) < 1e-9
            assert B[0] == 0 and abs(B[1]) > 1
        print("two sectors, j", j, "only passive K remains, common coefficient to 1e-9")


def direct_symbol():
    # Midpoint phases. The test by gK is half the contraction with eta*dK.
    E = BASE
    g = E.T@ETA@E
    Einv = np.linalg.inv(E)
    gen = np.asarray([np.array(B, float) for B in SKEW])
    forms = np.asarray([ETA@E@B@g@Einv for B in gen])
    rng = np.random.default_rng(248)
    for t in ([2, 1, 3, 0], [2, 2, 0, 0], [3, 0, 0, 0]):
        H = np.asarray(symbol(sp.Matrix(g), t), float)
        k = 2*np.arctan(t)
        c = np.cos(k/2)
        z = rng.normal(size=29)
        X = np.einsum('rd,dab->rab', z[1:25].reshape(4, 6)/c[:, None], gen)
        delta_K = E@X@g@Einv

        class Mode:
            def e(self, p):
                return np.broadcast_to(E, p.shape[:-1]+(4, 4))

            def K(self, p, r, sector):
                return factor*np.cos(p@k)[..., None, None]*delta_K[r]

            def phi(self, p, sector):
                return factor*np.sin(p@k)*z[0]

            def y(self, p, sector):
                return factor*np.cos(p@k)[..., None]*(E@z[25:])

        terms = []
        for factor in (1e-6, -1e-6):
            ge, gk, gp, gy = site_rows(Mode(), np.eye(4)[[0, 3]], 1., ETA)
            # y at the origin modulo the passive axis, e and Phi at e0.
            rows = [*(E.T@ge[0]).ravel()/np.sin(k[0]), gp[0, 0]/np.sin(k[0])]
            rows.extend((.5*np.einsum('rij,bij->rb', gk[0, 1], forms)/c[:, None]**2).ravel())
            rows.extend(E.T@gy[0, 1])
            terms.append(np.array(rows))
        observed = (terms[0]-terms[1])/(2e-6)*4/np.linalg.det(E)
        assert np.max(abs(observed-H@z)) < 1e-6
    print("all 45 single-sector rows at a shifted E against site_rows: absolute error < 1e-6")


if __name__ == "__main__":
    directions()
    refinement_checks()
    moments()
    block_checks()
    for tangent in ([2, 0, 0, 0], [2, 3, 0, 0], [2, 2, 0, 0],
                    [2, 3, 4, 0], [2, 2, 2, 0]):
        pullback(G, tangent)
    threshold_test()
    limit_form()
    collision_test()
    harmonic_test()
    direct_symbol()
    direct_rows()
