"""C8. The two scalar tests and a change of scale invisible to area."""

from itertools import product

import numpy as np
import sympy as sp

from check import BASE, ETA, G, PAIRS, site_rows, symbol, wedge

I = sp.eye(4)
b3 = I[:, 3]
SP = range(3)


def moment(g, D, s, p):
    L = (g*D+D.T*g)/2
    N = (g*D-D.T*g)/2
    h = g.inv()
    v = h*p
    X = [-s[i]*h*N*h+wedge(h*L[:, i], h*s)+wedge(I[:, i], v)
         for i in range(4)]
    return X, 4*v


def mixed(g, U, X, z):
    # Direct mixed columns of C2, SYMBOL 1, one unit spatial test gradient.
    def flux(s):
        Q = sp.trace(U)*s-U.T*s
        return sum(sp.trace(X[i].T*(-wedge(Q, I[:, i])+wedge(s, U.T[:, i])))
                   for i in range(4))-z.dot(Q)

    return sp.Matrix([flux(I[:, i]) for i in SP])


def scalars(g):
    H = -g.inv()[:3, :3]
    ga = H.inv()
    assert H.is_positive_definite
    U = b3*g[:, 3].T/g[3, 3]
    # Arbitrary spatial block including a rotation. Last column (0,0,0,d).
    C = sp.Matrix(3, 3, sp.symbols("c:9"))
    D = sp.zeros(4)
    D[:3, :3] = C
    D[3, :] = sp.Matrix(1, 4, sp.symbols("d:4"))
    s = sp.Matrix([*sp.symbols("s:3"), 0])
    p = sp.Matrix([*sp.symbols("p:3"), 0])
    X, z = moment(g, D, s, p)
    A = sp.trace(D)*s-D.T*s
    B = [2*(wedge(A, I[:, i])-wedge(s, D.T[:, i])) for i in range(4)]
    rhs = sp.Matrix([b[j, k] for b in B for j, k in PAIRS]+list(A+3*p))
    x = sp.Matrix([w[j, k] for w in X for j, k in PAIRS]+list(z))

    def zero(eq):
        assert eq.applyfunc(sp.expand).is_zero_matrix

    zero(symbol(g, [0]*4)[17:, 1:]*x-rhs)
    R = 2*H*(sp.trace(C)*sp.eye(3)-C.T)
    ga_dot = ga*C+C.T*ga
    area = sp.trace(H*ga_dot)*H-H*ga_dot*H
    zero((R+R.T)/2-area)
    zero(mixed(g, U, X, z)+R*s[:3, 0])
    zero(mixed(g, I-2*U, X, z)+4*H*s[:3, 0]*D[3, 3])
    assert (mixed(g, I, X, z)+4*H*s[:3, 0]*D[3, 3]).applyfunc(sp.expand) != sp.zeros(3, 1)
    # D contains the spatial frame and the shift/lapse jets. Verify (230)
    # for arbitrary spatial C and shift derivative w (normalizing lambda to one
    # by multiplying the shift derivative by sqrt(G)).
    m = g[:3, 3]/g[3, 3]
    w = sp.Matrix(sp.symbols("w:3"))
    D[3, :3] = w.T-m.T*C
    X, _ = moment(g, D, s, p)
    zero(X[3][:3, :3]+g[3, 3]*H*wedge(s[:3, 0], w-D[3, 3]*m)*H/2)


def projected_rank():
    # Active connection rows including the spatial parameter, before using
    # any information from the passive row. The rotation preserves b3.
    unit = sp.eye(3)
    skew = [wedge(unit[:, i], unit[:, j]) for i, j in ((0, 1), (0, 2), (1, 2))]
    shape = sp.diag(-1, 2, 3)+skew[0]
    assert sp.trace(shape)*unit-(shape+shape.T)/2 == sp.diag(5, 2, 1)

    def rank(C, s):
        def col(D):
            U = sp.trace(D)*s-D.T*s
            return sp.Matrix([item for j in SP
                              for item in wedge(U, unit[:, j])-wedge(s, D.T[:, j])])

        return sp.Matrix.hstack(*(col(D) for D in (C, *skew))).rank()

    cases = [sp.Matrix(v) for v in product((-1, 0, 1), repeat=3) if any(v)]
    assert all(rank(shape, v) == 4 for v in cases)
    assert rank(sp.diag(1, 0, 0), unit[:, 0]) == 3
    print("26 directions and a nonsymmetric spatial block: rank 4; single-axis stretch falls to 3")


def direct_projections():
    # Check the two physical e variations on actual loops for sinusoidal
    # connections, without using the Fourier formula for those rows.
    E0 = sp.Matrix(BASE.tolist()).applyfunc(lambda q: sp.Rational(str(q)))
    eta = sp.diag(1, -1, -1, -1)
    g = E0.T*eta*E0
    u = E0[:, 3]
    assert g[3, 3] == 1
    H = -g.inv()[:3, :3]
    C = sp.Matrix([[2, 1, 0], [-1, 2, 0], [0, 1, 3]])
    R = 2*H*(sp.trace(C)*sp.eye(3)-C.T)
    assert ((R+R.T)/2).is_positive_definite
    s = sp.Matrix([1, 2, -1, 0])
    p = sp.Matrix([1, -2, 3, 0])
    D = sp.zeros(4)
    D[:3, :3] = C
    D[3, :] = sp.Matrix([[2, -1, 4, -2]])
    X, z = moment(g, D, s, p)
    A = u*u.T*eta
    tests = np.array([np.array(V*E0, float) for V in (A, I-2*A)])
    rhs = [R*s[:3, 0], 4*H*s[:3, 0]*D[3, 3]]
    expected = np.array([float(E0.det()/2*s[:3, 0].dot(q)) for q in rhs])
    om = np.stack([np.array(E0*w*g*E0.inv(), float) for w in X])
    yy = np.array(E0*z, float).ravel()
    phase = np.array(s, float).ravel()

    class Example:
        def e(self, x):
            return np.broadcast_to(BASE, x.shape[:-1]+(4, 4))

        def phi(self, x, t):
            return np.zeros(x.shape[:-1])

        def K(self, x, j, t):
            return h*np.sin(x@phase)[..., None, None]*om[j]

        def y(self, x, t):
            return np.sin(x@phase)[..., None]*yy

    errors = []
    for n in (64, 128, 256, 512):
        h = 1/n
        ge = site_rows(Example(), np.zeros((1, 4)), h, ETA, (0, 15))[0][0]
        observed = np.einsum('tij,ij->t', tests, ge)
        errors.append(np.max(abs(observed-expected)))
    assert all(3.9 < a/b < 4.1 for a, b in zip(errors, errors[1:]))
    assert errors[-1] < .00014
    assert abs(observed[0]-observed[1]) > 50
    print("Both projected loop rows, N=64..512, max errors", " ".join("%.7f" % u for u in errors))


def single_axis():
    # Change exactly one column. The complementary minors differentiated
    # in that direction stay fixed at the shifted background as well.
    def profile(x, j):
        return 1+sum(2.**(-((m+2)//3))*abs((2.**m*x+.5) % 1-.5)
                     for m in range(j))/64

    class Grid:
        def e(self, x):
            mat = np.broadcast_to(BASE, x.shape[:-1]+(4, 4)).copy()
            mat[..., :, 0] *= profile(x[..., 0], j)[..., None]
            return mat

        def K(self, x, i, t):
            return np.zeros(x.shape[:-1]+(4, 4))

        def y(self, x, t):
            return np.zeros(x.shape)

        def phi(self, x, t):
            return np.zeros(x.shape[:-1])

    for j in (4, 7, 10, 13):
        N = 2**j
        x = np.arange(N)/N
        t = profile(x, j)
        assert np.array_equal(t, profile(x, j+1))
        norm = np.mean((N*(np.roll(t, -1)-t))**2)
        expected = sum(4.**(m-(m+2)//3) for m in range(j))/64**2
        assert norm == expected
        pts = np.zeros((10, 4))
        pts[:, 0] = x[np.arange(10)*N//10]
        ge, gk, gp, gy = site_rows(Grid(), pts, 1/N, ETA, (0, 15))
        assert max(np.max(abs(q)) for q in (ge, gk/N, gy, gp)) < 1.e-9
    print("Degenerate area: sampled differential rows vanish; stored nodes and gradient square exact")


if __name__ == "__main__":
    for g0 in (G, sp.diag(-1, -2, -3, 4),
               sp.Matrix([[0, 0, 0, 1], [0, -1, 0, 0], [0, 0, -1, 0], [1, 0, 0, 1]])):
        scalars(g0)
    print("Three exact metrics, arbitrary spatial jets, (230)-(232) including shift and both fluxes")
    projected_rank()
    direct_projections()
    single_axis()
