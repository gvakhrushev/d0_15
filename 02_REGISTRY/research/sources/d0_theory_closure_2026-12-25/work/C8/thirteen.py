"""C8. Intersections of the 16 planes and the four-profile record (154)."""

from itertools import combinations, permutations, product

import numpy as np
import sympy as sp

from check import BASE, ETA, G, PAIRS, SKEW, site_rows, symbol, wedge

LINES = [(0, 1, 1), (1, 1, 1), (1, 1, 2), (1, 1, 3), (0, 1, 2)]
NORMALS = sorted({(i, e*j, f*k) for w in ((1, 1, 1), (1, 1, 2))
                  for i, j, k in permutations(w) for e, f in product((-1, 1), repeat=2)})


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def line_rule():
    # Generate possible exceptional directions, including k_i = +/- k_j.
    assert len(NORMALS) == 16
    axes = list(sp.eye(3).columnspace())
    cuts = axes + [a+c*b for a, b in combinations(axes, 2) for c in (-1, 1)]
    found = set()
    for n, cut in product(NORMALS, cuts):
        v = sp.Matrix(n).cross(cut)
        found.add(tuple(sorted(abs(int(x)) for x in v/sp.igcd(*v))))
    assert found == set(LINES)

    # Laurent identity on each plane, no division by a trigonometric polynomial.
    f, g = sp.symbols("f g", nonzero=True)
    dirs = [sp.Matrix(a) for a in product((-1, 0, 1), repeat=3) if a > (0, 0, 0)]
    cases = 0
    for a, b in combinations(dirs, 2):
        n = a.cross(b)
        roots = [f**i*g**j for i, j in zip(a, b)]
        raw = sum(t*(x-1/x) for t, x in zip(n, roots))
        old = sum(t*(x**2-1/x**2) for t, x in zip(n, roots))
        if not all(n):
            assert sp.expand(raw) == sp.expand(old) == 0
            continue
        extra = next((x+1/x for x, t in zip(roots, n) if abs(t) == 2), 2)
        M = sum(x+1/x for x in roots)+extra
        assert sp.expand(M*raw-old) == 0
        cases += 1

    # Verify the interpolation prescriptions on all eight preimage patches.
    p, x, y, z = sp.symbols("p x y z")
    k = sp.Matrix([x, y, z])
    table = [4*(1+sp.cos(p)), 8*sp.cos(p), 2*(1+2*sp.cos(p)+sp.cos(2*p)),
             2*(3*sp.cos(p)+sp.cos(3*p)), 2*(1+2*sp.cos(p)+sp.cos(2*p))]
    counts = []
    for v, law, high in zip(LINES, table, (0, -8, 0, -8, 0)):
        assert law.subs(p, 0) == 8 and law.subs(p, sp.pi) == high
        nums = []
        for b in product((0, 1), repeat=3):
            planes = [n for n in NORMALS if dot(n, v) == 0 and dot(n, b) % 2 == 0]
            nums.append(len(planes))
            for n in planes:
                idx = next((i for i in range(3) if abs(n[i]) == 2), None)
                extra = sp.cos(k[idx]) if idx is not None else sp.S.One
                exact = xreplace = extra
                if v == (0, 1, 1) and b[0] == 0:
                    xreplace = 1+(sp.cos(x)-1)*((y-z)**2-x*x)/(3*x*x)
                if v == (1, 1, 1) and len(planes) > 1:
                    xreplace = sp.cos((x+y+z)/3)
                if v == (1, 1, 3):
                    xreplace = sp.cos(z-x-y)
                if v == (0, 1, 2):
                    xreplace = sp.cos(y)
                # For the four-plane case lift y,z coherently, likewise 111.
                if len(planes) >= 3 and v in ((0, 1, 1), (1, 1, 1)):
                    assert dot(n, b) == 0
                rhs = sp.pi*dot(n, b)-n[0]*x-n[1]*y
                if xreplace != exact:
                    assert sp.simplify((xreplace-exact).subs(z, rhs/n[2])) == 0
                if b in ((0, 0, 0), tuple(i % 2 for i in v)):
                    q = p if not any(b) else p+sp.pi
                    actual = 2*(sum(sp.cos(i) for i in k)+extra)
                    assert sp.simplify(actual.subs(dict(zip(k, (i*q for i in v))))-law.subs(p, q)) == 0
        counts.append(sum(nums))
    # A multiplier that works on 111 is wrong on one of the 211 sheets.
    # k=(pi/3,pi/3,-pi/3), n=(2,-1,1) on that sheet.
    angles = (sp.pi/3, sp.pi/3, -sp.pi/3)
    n = (2, -1, 1)
    assert dot(n, angles) == 0
    c = sum(sp.cos(t) for t in angles)
    source = dot(n, [sp.sin(t) for t in angles])
    # Pick a nonsymmetric point if a sine vanishes on the first test line.
    assert source == 0
    angles = (sp.pi/3, 2*sp.pi/3, 0)
    c = sum(sp.cos(t) for t in angles)
    source = dot(n, [sp.sin(t) for t in angles])
    old = dot(n, [sp.sin(2*t) for t in angles])
    assert dot(n, angles) == 0 and source != 0
    assert 2*(c+1)*source != old == 2*(c+sp.cos(angles[0]))*source
    print("16 planes,", cases, "active pairs, exact (163), all 40 patches:", counts)
    print("Primitive directions and high multipliers:", list(zip(LINES, (0, -8, 0, -8, 0))))


def oriented_matrix():
    A, B, C, D, H, I, J, P, Q, R = sp.symbols("A B C D H I J P Q R")
    return sp.Matrix([[A, B, C, D], [B, H, I, J], [C, I, P, Q], [D, J, Q, R]])


def odd_and_even():
    t, a, x, y = sp.symbols("t a x y")
    g = oriented_matrix()
    phi = sp.Symbol("phi")
    unit = sp.eye(4)

    def at(W, z0):
        val = sp.zeros(29, 1)
        val[0] = phi
        for j in range(4):
            for i, (l, r) in enumerate(PAIRS):
                val[1+6*j+i] = W[j][l, r]
        val[25:, 0] = z0
        return val

    # 012. W1=0, angles 0,p,2p. Two more nonzero W are allowed.
    D1 = (1-t*t)/(1+t*t)
    u, v = unit[:, 0], unit[:, 3]
    w = sp.Matrix([0, -2*D1, 1, 0])
    coeff = sp.symbols("a0:9")
    W = [sp.zeros(4) for _ in range(4)]
    for i, j in enumerate([0, 2, 3]):
        W[j] = (coeff[3*i]*wedge(u, v)+coeff[3*i+1]*wedge(w, u)
                + coeff[3*i+2]*wedge(w, v))
    # Enforce T_2=0 to obtain a vector supported on {0,3}.
    T = sum((M[:, j] for j, M in enumerate(W)), sp.zeros(4, 1))
    sub = sp.solve([T[2]], [coeff[1]], dict=True)[0]
    W, T = [M.subs(sub) for M in W], T.subs(sub)
    Z = -2*T
    tangents = [0, t, 2*t/(1-t*t), 0]
    raw = symbol(g, tangents)*at(W, Z)
    assert raw[:17, :].applyfunc(sp.cancel).is_zero_matrix
    assert Z[1] == Z[2] == 0
    for r in range(3):
        rhs = -(W[3]*g)[r, 1]+Z[r]*(1-D1)*g[1, 3]/2
        assert sp.cancel(raw[17+6*r+PAIRS.index((1, 3))]/2-rhs) == 0

    # (162) on a pair of equal cosines and one different cosine.
    # tau_0=tau_1, tau_2=a, so s_0=s_1 and z_0=-z_1.
    T = -(1+D1)*sp.Matrix([x, -x, 0, 0])/4
    Z = sp.Matrix([x, -x, 0, 0])
    X = wedge(T, v)+y*wedge(unit[:, 0]-unit[:, 1], unit[:, 2])
    W = [sp.zeros(4) for _ in range(3)]+[X]
    tangents = [t, t, a, 0]
    raw = symbol(g, tangents)*at(W, Z)
    d = [(1-r*r)/(1+r*r) for r in map(sp.sympify, tangents)]
    sine = [2*r/(1+r*r) for r in map(sp.sympify, tangents)]
    A0 = -(1-D1)*Z/4
    for r, i in product(range(3), repeat=2):
        rhs = ((g*A0)[3]*int(i == r)-(X*g)[r, i]
               + Z[r]/2*((1-d[i])*g[i, 3]+tangents[r]*sine[i]*g[r, 3]/2))
        assert sp.cancel(raw[17+6*r+PAIRS.index((i, 3))]/2-rhs) == 0
    assert sp.cancel(-(1+D1)/4-(1-D1)/4) == -sp.Rational(1, 2)
    p, q, r = sp.symbols("p q r")
    V = sp.Matrix([[1, s, 2/(1+s)] for s in (p, q, r)])
    assert sp.cancel(V.det()*(1+p)*(1+q)*(1+r)-2*(q-p)*(r-p)*(r-q)) == 0
    print("012, K on (1,3), and (162): exact C2 rows, general symmetric metric")


def high_alias():
    # Work directly with the 45 x 29 matrix in W-variables and pass
    # to the high alias limit. The leading e,Phi rows are divided by eps.
    e = sp.Symbol("eps")
    g = oriented_matrix()
    diag = sp.diag(-1, -1, -1, 1)
    # g_sp singular, g invertible and (g^-1)_sp strictly negative.
    null = sp.Matrix([[0, 0, 0, 1], [0, -1, 0, 0], [0, 0, -1, 0], [1, 0, 0, 1]])
    assert null[:3, :3].det() == 0 and null.inv()[:3, :3] == -sp.eye(3)
    for v in LINES:
        t = [1/(i*e) if i % 2 else -i*e for i in v]+[0]
        H = symbol(g, t)
        cols = list(range(19 if all(i % 2 for i in v) else 25, 29))
        mat = H[:35, cols]
        mat[:17, :] = mat[:17, :]/e
        mat = mat.applyfunc(lambda val: sp.cancel(val).subs(e, 0))
        assert not mat.has(sp.zoo, sp.nan)
        for metric in (G, diag, null):
            num = mat.subs(dict(zip(g, metric)))
            assert num.rank() == len(cols)
        if len(cols) == 4:
            continue
        # Limit of the spatial and passive pairs, arbitrary shift and g_sp.
        rho = sp.Matrix(v)
        x, y, a, b, c = sp.symbols("x y a b c")
        Z = sp.Matrix([x, y, -(v[0]*x+v[1]*y)/v[2]])
        X = sp.Matrix([[0, a, b], [-a, 0, c], [-b, -c, 0]])
        G0, m = g[:3, :3], g[:3, 3]
        col = sp.Matrix([a, b, 0, c, 0, 0, *Z, 0])
        raw = mat*col
        # The e rows also contain X*v=0. The K identities below do not use it.
        parallel = {a: c*v[2]/v[0], b: -c*v[1]/v[0]}
        assert raw[:17, :].subs(parallel).expand().is_zero_matrix
        for r in range(3):
            E = sp.eye(3)[:, r]
            expected = -wedge(E, G0*Z)+Z[r]/v[r]*wedge(rho, G0*E)
            mixed = -E*m.dot(Z)/2+Z[r]*m+Z[r]*rho*m[r]/(2*v[r])-(X*G0)[r, :].T
            for j, (i, l) in enumerate(PAIRS):
                val = expected[i, l] if l < 3 else 2*mixed[i]
                assert sp.expand(raw[17+6*r+j]-val) == 0
            assert sp.expand((expected*Z)[r]-2*Z[r]*(G0*Z)[r]+Z.dot(G0*Z)) == 0
            assert sp.expand(mixed.dot(Z)-Z[r]*m.dot(Z)/2+(X*G0*Z)[r]) == 0
    print("High alias: exact reductions at 111 and 113. Five rank tests on each of three metrics")


def rotating_four():
    # Check (154) independently on a full three-torus, without using
    # a plane factorization to evaluate the sum of the six interactions.
    directions = np.array([[0, 1, 1], [1, 0, 1], [1, -1, 1], [-1, 1, 1]])
    basis = np.eye(4)
    rng = np.random.default_rng(731905)
    for j in (3, 4, 5):
        n = 2**j
        grid = np.stack(np.indices((n,)*3), axis=-1)/n
        pts = rng.integers(n, size=(10, 4))/n

        def waves(x, level, active=None):
            phases = (x[..., :3]@directions.T)*np.array([2, 2, -1, -1])
            return sum(2**(-r/4)*np.expm1(2j*np.pi*2**r*phases)
                       for r in (range(level) if active is None else [active]))

        def differences(z):
            rows = []
            for r, s in combinations(range(4), 2):
                w = (z[..., r].conj()*z[..., s]).imag
                m = np.cross(directions[r], directions[s])
                rows.append(n/2*sum(m[i]*(np.roll(w, -1, i)-np.roll(w, 1, i))
                                    for i in range(3)))
            return rows

        # A nonzero diagonal member would survive if its partner were omitted.
        diagonal = differences(waves(grid, j, j-3))
        assert np.max(abs(diagonal[1])) > 1
        assert np.max(abs(sum(diagonal)-diagonal[1])) > 1
        for r in range(j):
            assert np.max(abs(sum(differences(waves(grid, j, r))))) < 1.e-8

        W = sum(differences(waves(grid, j)))
        coeff = np.fft.fftn(W)[n//4, 0, n//2]/n**3
        assert abs(coeff+2**(5/4)*np.sqrt(n)) < 1.e-10
        assert np.mean(W**2) >= 2*abs(coeff)**2-1.e-9
        assert np.max(abs(waves(pts, j)-waves(pts, j+1))) < 1.e-10

        class Example:
            def e(self, x):
                z = waves(x, j)
                vectors = z.real[..., None]*basis[0]+z.imag[..., None]*basis[1]
                return BASE+(np.swapaxes(vectors, -1, -2)@np.pad(directions, ((0, 0), (0, 1))))/128

            def phi(self, x, t):
                return np.zeros(x.shape[:-1])

            def K(self, x, r, t):
                return np.zeros(x.shape[:-1]+(4, 4))

            def y(self, x, t):
                return np.zeros(x.shape)

        ge, gk, gp, gy = site_rows(Example(), pts, 1/n, ETA, (0, 15))
        assert max(np.max(abs(q)) for q in (ge, gp, gy)) < 1.e-8
        idx = tuple(np.rint(n*pts[:, :3]).astype(int).T)
        expected = np.zeros_like(gk)
        expected[:, :, 3, 2, 3] = -W[idx]/(2*128**2)
        expected -= np.swapaxes(expected.copy(), -1, -2)
        assert np.max(abs(gk/n-expected)) < 1.e-9
    print("Four profiles: diagonal sum cancels across planes, adjacent coefficient grows as sqrt(N)")
    print("Two sectors, physical rows at samples and FFT on N^3 for N = 8,16,32. One missing term detected")


if __name__ == "__main__":
    line_rule()
    odd_and_even()
    high_alias()
    rotating_four()
