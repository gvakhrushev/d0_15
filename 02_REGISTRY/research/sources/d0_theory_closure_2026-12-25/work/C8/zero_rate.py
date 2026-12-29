"""C8. Exact identities at the meeting of the two daughter branches."""
from itertools import product

import sympy as sp

from check import G, PAIRS, SKEW, symbol, wedge
from thirteen import LINES, NORMALS, oriented_matrix

I = sp.eye(4)
e3 = I[:, 3]


def low(g):
    # Use J_star as free variable in (184) after T=0.
    coeff = sp.symbols("a0:6")
    Q = sum((a*L for a, L in zip(coeff, SKEW)), sp.zeros(4))
    t = g[3, 3]
    z = -4*Q*g*e3/(3*t)
    W = [(g[i, 3]*Q+wedge(Q*g[:, i], e3))/t+wedge(z/2, I[:, i]) for i in range(4)]
    b = 2*g*Q*g/t
    val = sp.Matrix([L[i, j] for L in W for i, j in PAIRS]+list(z))
    return coeff, Q, z, W, b, val


def check_low():
    g = oriented_matrix()
    c, Q, z, W, b, val = low(g)
    zero = lambda a: a.applyfunc(sp.cancel).is_zero_matrix
    assert zero(sum((L[:, i] for i, L in enumerate(W)), sp.zeros(4, 1)))
    assert zero(W[3]*g*e3/g[3, 3]+z)
    assert zero(W[3]-Q+wedge(z/4, e3))
    M = symbol(g, [0]*4)
    raw = M[17:, 1:]*val
    passive = 2*sp.Matrix([b[i, j] for i, j in PAIRS])
    assert zero(raw[:18, :]) and zero(raw[24:, :]) and zero(raw[18:24, :]-passive)

    # On the following exact low solution the simplified formula gives 4*z.
    diag = sp.diag(-1, -1, -1, 1)
    Z = I[:, 2]
    X = -wedge(Z, e3)
    w = [wedge(Z/2, I[:, i]) for i in range(3)]+[X]
    val = sp.Matrix([L[i, j] for L in w for i, j in PAIRS]+list(Z))
    raw = symbol(diag, [0]*4)[17:, 1:]*val
    assert raw[:18, :].is_zero_matrix and raw[24:, :].is_zero_matrix
    assert raw[18:24, :] == sp.Matrix([0, 0, 0, 0, 0, 3])
    assert -X*diag*e3 == Z and -4*X*diag*e3 != Z
    print("All 28 zero-frequency rows, general g: exact. The omitted W3 term changes z to 4z")


def high_limit(direction):
    # Sinuses in the first rows are scaled by 2 eps before taking the limit.
    e = sp.Symbol("eps")
    v = list(direction)+[0]
    g = oriented_matrix()
    tang = [-1/(e*i) if i % 2 else e*i for i in v]
    M = symbol(g, tang)[:41, 1:]
    M[:17, :] = M[:17, :]/(2*e)
    M = M.applyfunc(lambda val: sp.cancel(val).subs(e, 0))
    assert not M.has(sp.zoo, sp.nan)
    signs = [(-1)**i for i in v for _ in range(6)]+[1]*4
    return g, M*sp.diag(*signs)


def small_angles():
    # Y' obeys (184). At high frequency test the sign-changed Y' using
    # the actual e, Phi and 18 active K rows of C2, no high y row.
    singular = sp.Matrix([[0, 0, 0, 1], [0, -1, 0, 0], [0, 0, -1, 0], [1, 0, 0, 1]])
    assert singular.inv()[:3, :3] == -sp.eye(3)
    for v in LINES:
        g, mat = high_limit(v)
        for metric in (G, sp.diag(-1, -1, -1, 1), singular):
            a, Q, z, W, b, val = low(metric)
            high = mat.subs(dict(zip(g, metric)))[:35, :]*val
            direction = sp.Matrix([*v, 0])
            low_rows = sp.Matrix.vstack(*[W[i]*direction-direction[i]*z/2 for i in range(4)])
            assert low_rows.jacobian(a).rank() == 3
            assert low_rows.col_join(high).jacobian(a).rank() == 6
    print("Two branches: rank 3 before, rank 6 after high rows for all 5 directions x 3 metrics")


def schur_rows():
    # 011 after moving the even axis to position 2. Recompute the identities
    # used to eliminate the high component for an arbitrary symmetric g.
    g = oriented_matrix()
    t = g[3, 3]
    m = g[:3, 3]/t
    p, q, r, d, f = sp.symbols("p q r d f")
    J = sp.Matrix([[0, 0, p], [0, 0, q], [-p, -q, 0]])
    U = sp.Matrix([-m[2]*p, -m[2]*q, r, 0])
    z = sp.Matrix([0, 0, d, f])
    X = sp.diag(J, 0)+wedge(U, e3)
    Q = X+wedge(z/4, e3)
    W2 = m[2]*Q+wedge(Q*g[:, 2]/t, e3)+wedge(z/2, I[:, 2])
    for i, k in product(range(2), repeat=2):
        assert sp.cancel((X*g)[k, i]-J[k, 2]*(g[2, i]-m[2]*g[3, i])) == 0
        goal = J[k, 2]*(m[2]*g[2, i]+(g[2, 2]/t-2*m[2]**2)*g[3, i])
        assert sp.cancel((W2*g)[k, i]-goal) == 0
    print("011: both Schur rows exact, including general shift")


def odd_schur():
    # In the all-odd case enforce v.z=0, z3=0, m.z=0 and X e3=-z/4.
    # Check the sum of the active K pairs (i,3) against the 45 x 29 matrix.
    for direction in ((1, 1, 1), (1, 1, 3)):
        g, M = high_limit(direction)
        v = sp.Matrix(direction)
        t = g[3, 3]
        m = g[:3, 3]/t
        z = (v.cross(m)*sp.Symbol("a")).col_join(sp.zeros(1, 1))
        a, b, c = sp.symbols("u b c")
        J = sp.Matrix([[0, a, b], [-a, 0, c], [-b, -c, 0]])
        X = sp.diag(J, 0)-wedge(z/4, e3)
        # T=0 on the low tuple. Set the three unknown W with this trace.
        W = [wedge(z/8, I[:, i]) for i in range(3)]+[X]
        assert sum((W[i][:, i] for i in range(4)), sp.zeros(4, 1)).expand().is_zero_matrix
        val = sp.Matrix([L[i, j] for L in W for i, j in PAIRS]+list(z))
        joint = (symbol(g, [0]*4)[:41, 1:]+M)*val/4
        for r, i in product(range(3), repeat=2):
            raw = joint[17+6*r+PAIRS.index((i, 3))]
            expected = -(X*g)[r, i]+t*z[r]*(m[i]/2+v[i]*m[r]/(4*v[r]))
            assert sp.cancel(raw-expected) == 0
    print("111,113: K pair signs, mixed column and tangent term agree with the direct symbol")


def interpolation():
    # Condition (190) can be tested purely on homogeneous quadratic forms.
    x = sp.Matrix(sp.symbols("x0:3"))
    c = sp.symbols("q0:6")
    Q = sp.Matrix([[c[0], c[1], c[2]], [c[1], c[3], c[4]], [c[2], c[4], c[5]]])

    def fits(normals):
        eqs = []
        for n in normals:
            goal = next((v*v for i, v in zip(n, x) if abs(i) == 2), 0)
            P = x.dot(Q*x)-goal
            P = P.subs(x[2], -(n[0]*x[0]+n[1]*x[1])/n[2])
            eqs.extend(sp.Poly(P, x[0], x[1]).coeffs())
        return sp.linsolve(eqs, c) != sp.EmptySet

    assert fits([n for n in NORMALS if max(map(abs, n)) == 1])
    for i in range(3):
        assert fits([n for n in NORMALS if abs(n[i]) == 2])
    assert fits([(1, 1, -1), (2, 1, -1)])
    assert not fits([(1, 1, -1), (1, -2, 1)])
    for n, b in product(NORMALS, product((0, 1), repeat=3)):
        if sum(i*j for i, j in zip(n, b)) % 2 == 0:
            sign = next(((-1)**b[i] for i in range(3) if abs(n[i]) == 2), 1)
            assert sign == (-1)**sum(b)
    print("Quadratic forms: compatible and incompatible families, signs on all incident planes")


def plane111():
    # For a point of the plane sinusoids s_i'=sin(k_i/2), cosines c_i=cos(k_i/2).
    # Combine the transfer of the column U and four orthogonality equations.
    e = [(a*b, a, b) for a, b in product((1, -1), repeat=2)]
    assert len(e) == 4 and all(a*b*c == 1 for a, b, c in e)
    T = sp.symbols("t0:3")
    C = sp.symbols("c0:3")
    U = sp.symbols("x0:3")
    for i in range(3):
        j, l = [d for d in range(3) if d != i]
        lhs = C[j]*C[l]*(T[i]*U[i]+T[j]*U[j]/C[l]+T[l]*U[l]/C[j])
        rest = sum(r*c*x for r, c, x in zip(T, C, U))
        assert sp.expand(lhs-rest-T[i]*(C[j]*C[l]-C[i])*U[i]) == 0
        for signs in e:
            assert signs[i]*signs[j] == signs[l]
    print("111: all four signs in (182) and the transverse column elimination")


if __name__ == "__main__":
    plane111()
    check_low()
    schur_rows()
    odd_schur()
    small_angles()
    interpolation()
