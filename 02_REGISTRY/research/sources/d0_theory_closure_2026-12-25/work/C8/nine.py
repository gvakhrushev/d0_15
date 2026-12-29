"""C8. Exact mixed equations and dyadic transfer at nine coupled frequencies.

Integer arithmetic in F_1009 checks nonzero minors, not the implication for
all angles. See NINE_RU.md for the argument with the closed frequency sets.
"""
from itertools import product, combinations

import numpy as np

p = 1009
assert all(p % d for d in range(2, 32))
Q = next(q for q in range(2, p) if q**3 % p == 1)
z16 = next(z for z in range(2, p) if pow(z, 8, p) == p-1)
imag = pow(z16, 4, p)
eye = np.eye(4, dtype=np.int64)
pairs = list(combinations(range(4), 2))
skew = np.array([np.outer(eye[i], eye[j])-np.outer(eye[j], eye[i]) for i, j in pairs])
G = np.array([[-7, 1, 2, 1], [1, -6, 1, 2], [2, 1, -8, 3], [1, 2, 3, 5]], dtype=np.int64)
A = np.array([1, -1, 0, 0], dtype=np.int64)
B = np.array([0, -1, 1, 0], dtype=np.int64)
# Simultaneously multiply the two positive-frequency coefficients by 6.
U, V = 2*A-B, 2*B-A
star = np.zeros((6, 6), dtype=np.int64)
for i, (a, b) in enumerate(pairs):
    for j, (c, d) in enumerate(pairs):
        if len({a, b, c, d}) == 4:
            star[i, j] = (-1)**(a+b-1)
assert np.array_equal(star@star, np.eye(6))


def inv(x):
    return np.vectorize(lambda u: pow(int(u) % p, -1, p), otypes=[np.int64])(x)


def half(x):
    return x*((p+1)//2) % p


def sc(root):
    other = inv(root)
    return half((other-root)*imag), half(other+root)


def row_reduce(matrix, stop=None):
    X = matrix % p
    assert X.dtype == np.int64
    pivots = []
    for j in range(X.shape[1] if stop is None else stop):
        i = len(pivots)
        ids = np.flatnonzero(X[i:, j])
        if not len(ids):
            continue
        k = ids[0]+i
        X[[i, k]] = X[[k, i]]
        X[i] = X[i]*pow(int(X[i, j]), -1, p) % p
        active = np.flatnonzero(X[:, j])
        active = active[active != i]
        X[active] = (X[active]-X[active, j, None]*X[i]) % p
        pivots.append(j)
    return X, pivots


def kernel(X):
    R, pivots = row_reduce(X)
    free = [j for j in range(X.shape[1]) if j not in pivots]
    N = np.eye(X.shape[1], dtype=np.int64)[:, free]
    N[pivots] = -R[:len(pivots), free]
    assert not np.any(X@N % p)
    return N


def solve(W, H):
    Y, pivots = row_reduce(np.column_stack([W, H]), W.shape[1])
    assert W.shape[0] == W.shape[1] == len(pivots)
    X = Y[:, W.shape[1]:]
    assert not np.any((W@X-H) % p)
    return X


def symbol(g, s, c):
    """First 17 rows and lower block in variables W1,W2,W3,z (W0=0)."""
    assert s[0] and np.unique(c[:3][s[:3] != 0]).size >= 2 and np.all((1+c) % p)
    C = half(1+c)
    t = s*inv(1+c) % p
    L = np.zeros((17, 22), dtype=np.int64)
    H = np.zeros((22, 22), dtype=np.int64)
    for i, j in product(range(4), repeat=2):
        L[4*i+j, 18+j] += s[i]*C[j]
        L[4*i+i, 18+j] -= C[i]*s[j]
    L[16, 18:] = -s*(sum(C)-C)
    M = skew@g % p
    for k, r in enumerate([1, 2, 3]):
        rows = slice(6*k, 6*k+6)
        for j in range(4):
            for a in range(4):
                L[4*a+a, rows] -= 2*s[j]*skew[:, j, r]
                L[4*j+a, rows] += 2*s[j]*skew[:, a, r]
                L[4*r+a, rows] += 2*s[j]*skew[:, j, a]
            H[rows, 18+j] += c[j]*M[:, r, j]-half(t[r]*s[j]*M[:, r, r])
            H[rows, 18+r] -= c[j]*M[:, j, j]-half(t[r]*s[j]*M[:, j, r])
        for l, q in enumerate([1, 2, 3]):
            X = M[:, r, :]@skew[:, :, q].T
            H[rows, 6*l:6*l+6] = 2*(X-X.T)
    H[18:, :18] = H[:18, 18:].T
    assert not np.any((H-H.T) % p)
    return L % p, H % p


def response(g, s, c):
    L, H = symbol(g, s, c)
    N = kernel(L)
    assert N.shape == (22, 8)
    W = N.T@H % p@N % p
    # A common sign is immaterial to transfer. The last ten entries
    # are the six W3 rows (full normalization) and the four z rows.
    X = N@solve(W, N[12:].T) % p
    assert not np.any(L@X % p)
    assert not np.any((N.T@H % p@X-N[12:].T) % p)
    return X


def lin(s, c, D):
    C = half(1+c)
    return (C*(D.T@s)-s*(C@np.diag(D))) % p


def interaction(s, c, t, f, d, v):
    """Each column is the coefficient for one component of zeta.

    s,c are sin/cos of the output, t,f of the incoming variable.
    d,v describe the fixed wave with direction d and polarization v.
    """
    D = np.outer(v, d) % p
    q = np.cross(t[:3], d[:3])@s[:3] % p
    wedge = np.array([v[j]*eye[i]-v[i]*eye[j] for i, j in pairs])
    passive = -2*q*(star@wedge % p)
    C = half(1+f)
    # Column l of Z is lin(t,f, D @ (eye[l] * t^T)).
    Z = np.outer(t*(C*(t@v) % p), d)-np.outer(t, d)*((C*t)@v)
    y = np.outer(lin(s, c, D)-lin(t, f, D), -t)-Z
    return np.vstack((passive, y)) % p


def orbit(root, kind):
    """kind=0 gives the whole torus. Other masks use 2*(m%2)+(n%2)."""
    q = np.array([*root, 1], dtype=np.int64)
    a = np.array([pow(Q, int(t), p) for t in A])
    b = np.array([pow(Q, int(t), p) for t in B])
    offsets = np.array([a**i % p*b**j % p for i, j in product(range(3), repeat=2)])
    signs = [np.array([*v, 1]) % p for v in product((1, -1), repeat=3)
             if (v[0]*v[1])**(kind//2)*v[2]**(kind % 2) == 1]
    parent = q*q % p*offsets % p
    children = [q*d % p*inv(offsets) % p for d in signs]
    assert all(np.array_equal(u*u % p, parent) for u in children)
    return np.vstack([parent, *children])


def matrix(root, kind, g=G, ratio=1):
    pts = orbit(root, kind)
    n = len(pts)
    assert n == (81 if kind == 0 else 45)
    width = 4*n
    sin, cos = np.array([sc(z) for z in pts]).transpose(1, 0, 2)
    constraints = []
    solutions = []
    for i, (s, c) in enumerate(zip(sin, cos)):
        # One constraint from the first-order y row.
        R = half(1+c)
        line = np.zeros(width, dtype=np.int64)
        line[4*i:4*i+4] = (sum(R)-R)*s % p
        constraints.append(line)
        F = response(g, s, c)
        J = np.zeros((10, width), dtype=np.int64)
        start = i-i % 9
        x, y = divmod(i % 9, 3)
        for axis, (d, v) in enumerate(((A, U), (B, ratio*V % p))):
            for sign in (1, -1):
                l = (x+sign) % 3 if axis == 0 else x
                m = (y+sign) % 3 if axis == 1 else y
                k = start+3*l+m
                assert i//9 == k//9 and i != k
                expected = np.array([pow(Q, int(j), p) for j in d])
                assert any(np.array_equal(pts[k]*off % p, pts[i])
                           for off in (expected, inv(expected)))
                J[:, 4*k:4*k+4] = interaction(s, c, sin[k], cos[k], d, v)
        solutions.append(F@J % p)

    for i in range(9):
        first = np.zeros((3, 4, width), dtype=np.int64)
        first[:, :, 4*i:4*i+4] = sin[i, :3, None, None]*eye[None, :, :]
        second = solutions[i].copy()
        for k in range(i+9, n, 9):
            first[:, :, 4*k:4*k+4] = -sin[k, :3, None, None]*eye[None, :, :]
            factors = np.repeat([2*cos[k, 1], 2*cos[k, 2], 2, 2], [6, 6, 6, 4])
            second -= solutions[k]*factors[:, None]
        constraints.extend(first.reshape(-1, width))
        constraints.extend(second)
    return np.array(constraints, dtype=np.int64) % p


# Only one nonsingular point per residue class is needed. The first
# column is the mask, the second is in sixteenths of a turn.
witnesses = (
    (1, (1, 3, 0)),
    (1, (1, 2, 10)),
    (1, (1, 6, 6)),
    (1, (1, 2, 2)),
    (1, (1, 6, 14)),
    (2, (1, 15, 2)),
    (2, (1, 3, 6)),
    (2, (1, 7, 2)),
    (2, (1, 1, 5)),
    (2, (1, 7, 3)),
    (2, (1, 3, 2)),
    (3, (1, 1, 14)),
    (3, (1, 1, 10)),
    (3, (1, 1, 6)),
    (3, (1, 1, 2)),
)


def coverage():
    cases = [(m, n) for m, n in product(range(16), repeat=2) if (m | n) & 1]
    covered = set()
    for kind, (x, y, z) in witnesses:
        hits = {(m, n) for m, n in cases if 2*(m % 2)+n % 2 == kind
                and (m*(x+y)+n*z) % 16 == 0}
        assert hits
        covered.update(hits)
    assert set(cases) == covered and len(cases) == 192
    print("All 192 possible primitive (m,n) residues modulo 16 covered")


def verify_symbol():
    # Independent Q-valued C2 entries from check.py, including all K-y terms.
    import check
    roots = [(3, 11, 7), (9, 7, 19), tuple(pow(z16, j, p) for j in (1, 15, 2))]
    assert np.array_equal(G, np.asarray(check.G, dtype=np.int64))
    for root in roots:
        s, c = sc(np.array([*root, 1], dtype=np.int64))
        L, H = symbol(G, s, c)
        expected = check.symbol(check.G, list(map(int, s*inv(1+c) % p)))
        block = expected[list(range(17))+list(range(23, 45)), 7:]
        values = [(int(x.p)*pow(int(x.q), -1, p)) % p for x in block]
        assert np.array_equal(np.array(values).reshape(39, 22), np.vstack((L, H)))
    print("Three 39 x 22 blocks agree with rational C2 symbol")


def pencil(root, kind):
    # Keep all independent first-order constraints at the witness. Any
    # further constraint over C would only reduce the unknown space.
    M = matrix(root, kind, ratio=0)
    N = matrix(root, kind, ratio=1)
    n = M.shape[1]//4
    rows = np.arange(n, len(M)).reshape(9, 34)
    first = np.r_[0:n, rows[:, :12].ravel()]
    second = rows[:, 12:].ravel()
    assert np.array_equal(M[first], N[first])
    T = kernel(M[first])
    assert T.shape[1] > 0 and not kernel(N).shape[1]
    C = M[second]@T % p
    D = (N-M)[second]@T % p
    return C, D


def project(C, D, seed):
    """Maximal minor after taking integer linear combinations of the rows.

    Return det(C'+(1+x)D')/det(C'+D') in ascending powers of x, by
    Newton's identities. Each step in the lifting argument uses only the
    integer projection and the pivot indices chosen here.
    """
    size = C.shape[1]
    assert size < p
    rng = np.random.default_rng(seed)
    R = rng.integers(0, p, (len(C), len(C)), dtype=np.int64)
    _, pivots = row_reduce(((R@(C+D)) % p).T)
    assert len(pivots) == size
    R = R[pivots]
    W = R@(C+D) % p
    Y = R@D % p
    M = solve(W, Y)
    X = M
    ans, traces = [1], []
    for i in range(1, size+1):
        traces.append(int(np.trace(X)) % p)
        a = sum((-1)**j*traces[j]*ans[-1-j] for j in range(i))
        ans.append(a*pow(i, -1, p) % p)
        X = X@M % p
    # A direct check of the value at x=2.
    scalar = lambda coeff: sum(int(v)*pow(2, j, p) for j, v in enumerate(coeff)) % p
    assert scalar(ans)*det(W) % p == det(W+2*Y)
    return ans


def det(matrix):
    X = matrix % p
    value = 1
    for j in range(len(X)):
        ids = np.flatnonzero(X[j:, j])
        if not len(ids):
            return 0
        k = ids[0]+j
        if k != j:
            X[[j, k]] = X[[k, j]]
            value = -value
        value = value*int(X[j, j]) % p
        factors = X[j+1:, j, None]*pow(int(X[j, j]), -1, p) % p
        X[j+1:] = (X[j+1:]-factors*X[j]) % p
    return value


def pair_of_minors(root, kind, zero, infinity):
    from sympy import Poly, Symbol
    x = Symbol("x")
    C, D = pencil(root, kind)
    size = C.shape[1]
    common, degrees = None, []
    for seed in (163, 319):
        P = Poly.from_list(project(C, D, seed)[::-1], x, modulus=p)
        assert P.degree() <= size-infinity
        P, rem = P.div(Poly((x+1)**zero, x, modulus=p))
        assert rem.is_zero
        degrees.append(P.degree())
        common = P if common is None else common.gcd(P)
    # No common remaining zero at infinity.
    assert max(degrees) == size-zero-infinity
    return size, common.degree(), common


def endpoint_checks(z, root, kind):
    """Special two-angle witnesses used for the endpoint factors."""
    pts = orbit(root, kind)
    if kind == 1 and z == (1, 3, 0):
        assert np.all(pts[::3, 2] == 1)
    if kind == 2 and z == (1, 15, 2):
        assert np.all(pts[::3, 0]*pts[::3, 1] % p == 1)
        for k in range(9, len(pts), 9):
            for y in (1, 2):
                sig = np.array([sc(r)[0][:3] for r in pts[k+y:k+9:3]])
                skew3 = np.cross(sig[:, None], sig[None, :])@A[:3] % p
                X = (sig@U[:3] % p)[:, None]*skew3 % p
                assert len(row_reduce(X)[1]) == 2


def exact():
    print("Field", p, "order-3 root", Q, "order-16 root", z16)
    verify_symbol()
    coverage()
    print("mask, witness, first nullity, endpoint factors, residual gcd degrees")
    for kind, z in [(0, (3, 11, 7)), *witnesses]:
        root = z if kind == 0 else tuple(pow(z16, k, p) for k in z)
        if kind == 0:
            zero, infinity = 12, 12
        elif kind == 2:
            zero, infinity = (27 if z == (1, 15, 2) else 6), 6
        elif kind == 1 and z == (1, 3, 0):
            zero, infinity = 21, 0
        else:
            zero, infinity = 0, 0
        endpoint_checks(z, root, kind)
        size, degree, P = pair_of_minors(root, kind, zero, infinity)
        degrees = [degree]
        if degree:
            more = (9, 7, 19) if kind == 0 else tuple(pow(v, 3, p) for v in root)
            assert kind == 0 or (kind == 2 and zero == 6)
            n2, degree2, T = pair_of_minors(more, kind, zero, infinity)
            assert n2 == size
            P = P.gcd(T)
            degrees.extend((degree2, P.degree()))
        assert P.degree() == 0
        print(kind, z, size, (zero, infinity), tuple(degrees))
    print("No common residual projective zero, all 16 tests")


def mixed_original():
    """A separate numerical check against the signed, oriented loops."""
    from check import BASE, ETA, SKEW, PAIRS, site_rows
    from birth import Trial

    tests = np.array([ETA@BASE@np.array(H, float)@BASE.T@ETA for H in SKEW])
    errors = []
    for angle in ([1., 1.72, -.27, 0.], [2.51, 1.53, -2., 0.]):
        k = np.array(angle)
        s = np.sin(k)
        c = np.cos(k/2)**2
        L = (sum(c)-c)*s
        for d, v in [(A, U), (B, V)]:
            for zeta in [np.array([1., 2., 3., .76]), np.array([0., 0., 0., 1.])]:
                zeta -= L*(zeta@L)/(L@L)
                P = np.outer(zeta, s)
                D = np.outer(v, d)
                phi = -zeta@s
                q = 2*np.pi/3*d
                sigma = np.sin(k+q)
                triple = np.cross(s[:3], d[:3])@sigma[:3]
                polar = np.array([np.linalg.det(np.column_stack([eye[i], eye[j], zeta, v]))
                                  for i, j in PAIRS])
                K = -2*triple*polar

                def linear(r, X):
                    C = np.cos(r/2)**2
                    return C*(X.T@np.sin(r))-np.sin(r)*(C@np.diag(X))

                Y = phi*linear(k+q, D)-linear(k, D@(P+phi*eye))

                class Mode(Trial):
                    def e(self, x):
                        return BASE@(eye+h*c1*f1(x@k)[..., None, None]*P
                                     +h*c2*f2(x@q)[..., None, None]*D)

                    def phi(self, x, sector):
                        return h*c1*f1(x@k)*phi

                result = np.zeros(10)
                h = 1.e-4
                modes = [(np.cos, np.sin), (np.sin, np.cos)]
                for (f1, f2), (c1, c2) in product(modes, product([-1, 1], repeat=2)):
                    ge, gk, gp, gy = site_rows(Mode(0), np.zeros((1, 4)), 1., ETA)
                    assert np.max(abs(gk[:, :, :3])) < 2.e-14
                    rot = 2*np.einsum('ij,rij->r', gk[0, 0, 3], tests)
                    last = 4*BASE.T@gy[0, 0]
                    result += np.r_[rot, last]*c1*c2/(4*h*h*np.linalg.det(BASE))
                errors.append(np.max(abs(result-np.r_[K, Y])))
    assert len(errors) == 8 and max(errors) < 1.e-6
    print("Eight mixed derivatives of loop rows agree to 1e-6 (numerical only)")


if __name__ == "__main__":
    exact()
    mixed_original()
