"""Exact C2 checks for WAVE_PLANES_RU.md, no input files, Python 3 + SymPy."""
from itertools import combinations, product

from sympy import (Matrix, Rational as Q, S, diag, expand, eye, factor, sqrt,
                   symbols, zeros)

I, J = range(4), range(3)
PAIRS = list(combinations(I, 2))
e = [eye(4)[:, j] for j in I]
G = Matrix([[-7, 1, 2, 1], [1, -6, 1, 2], [2, 1, -8, 3], [1, 2, 3, 5]])


def wedge(x, y):
    return x * y.T - y * x.T


F = [wedge(e[i], e[j]) for i, j in PAIRS]


def check_zero(v):
    assert all(expand(x) == 0 for x in v)


def free_part():
    """The combination L of the free fields and the two transmission weights."""
    s = Matrix([*symbols("s0:3"), 0])
    c = Matrix([*symbols("C0:3"), 1])
    A = Matrix(4, 4, symbols("a0:16"))
    p = symbols("p")
    U = A.trace() * s - A.T * s
    q = sum(c[i] * (A[i, i] + p) for i in I)
    Y = diag(*c) * (A.T * s + s * p) - q * s
    K = [-2 * (wedge(U, e[j]) - wedge(s, A[j, :].T)) for j in J]
    L = Matrix([-Y[i] + c[i] * sum(K[j][i, j] for j in J) / 2 for i in J])
    check_zero(L - q * s[:3, :] + (diag(*c) * s)[:3, :] * (A.trace() + p + A[3, 3]))
    for i, j in product(J, repeat=2):
        assert expand(K[j][i, 3] - 2 * (s[i] * A[j, 3] - int(i == j) * Y[3])) == 0
    x, y, b = symbols("x y b")
    assert expand(2*x*b*(x*x-y*y)/2 - 2*x*(x+y)*b*(x-y)/2) == 0
    print("free A,p and T transmission: exact")


def angular_row(j, i, m):
    """Upper triangular component i,m, as a signed row of the C2 matrix."""
    a, b = sorted((i, m))
    return 17 + 6*j + PAIRS.index((a, b)), (1 if i < m else -1)


def internal(g, s, c, t):
    """Rows e,Phi,K,y. Columns W0,W1,W2,W3,z. No A or p columns."""
    H = zeros(45, 28)
    for j in I:
        H[16, 24+j] = s[j] * (c[j] - sum(c))
        for i in I:
            H[4*i+j, 24+j] += s[i]*c[j]
            H[4*i+i, 24+j] -= s[j]*c[i]
    for j, b in product(I, range(6)):
        col, K = 6*j+b, F[b]
        M = K*g
        # 2[s T^t + rows (s^t W_i) - (s^t T) I], with T=K e_j.
        R = 2*(s*K[:, j].T + e[j]*s.T*K - s.dot(K[:, j])*eye(4))
        H[:16, col] = R.reshape(16, 1)
        for i in I:
            H[17+col, 24+i] += (2*c[i]-1)*M[j, i] - t[j]*s[i]*M[j, j]/2
            H[17+col, 24+j] -= (2*c[i]-1)*M[i, i] - t[j]*s[i]*M[i, j]/2
        H[41:, col] = H[17+col, 24:].T
        for d in range(6):
            P = 2*(M*F[d] - F[d]*g*K)
            for i in I:
                H[17+col, 6*i+d] = P[j, i]
    return H


def moments(H, c):
    L = -H[41:44, :]
    for i, j in product(J, repeat=2):
        if i != j:
            r, sign = angular_row(j, i, j)
            L[i, :] += sign*c[i]*H[r, :]/2
    return L


def column(W, z):
    return Matrix([B[i, j] for B in W for i, j in PAIRS] + list(z))


def diagonal():
    # The identity of D4 CRITICAL section 7, with its sign fixed by C2.
    s = Matrix([*symbols("s0:3"), 0])
    c = [*symbols("C0:3"), S.One]
    t = Matrix([*symbols("t0:3"), 0])
    a = Matrix(symbols("a0:3"))
    z = Matrix([*symbols("z0:3"), 0])
    g = diag(*(-a), 1)
    C = diag(*c[:3])
    W = [zeros(4)] * 3 + [wedge(-diag(*c)*z/2, e[3])]
    h = internal(g, s, c, t) * column(W, z)
    L = moments(h, c)
    right = diag(*a)*C*(3*C/2-eye(3))*z[:3, :] - C*s[:3, :]*t[:3, :].dot(diag(*a)*z[:3, :])/4
    law = {s[i]*t[i]: 2*(1-c[i]) for i in J}
    check_zero((L-right).applyfunc(lambda q: expand(q).subs(law)))
    # The part growing on a point cycle. Tangent x is arbitrary.
    x = symbols("x")
    for f in (2, 3):
        s, c, t, r = trig([x]*f + [S.Zero]*(3-f))
        z = e[2] if f == 2 else e[0] - e[1]
        u = diag(*c)*z/2
        W = [wedge(e[i], u) for i in J] + [zeros(4)]
        L = moments(internal(diag(-1, -1, -1, 1), s, c, t)*column(W, z), c)
        coeff = S.One if f == 2 else c[0]*r[0]
        assert all(factor(q) == 0 for q in L-coeff*z[:3, :])
    print("diagonal: C(3C/2-1), two equal active coordinates: 1, three: C cos")


def trig(x):
    t = [*x, S.Zero]
    c = [S.One/(1+y*y) for y in t]
    return Matrix([2*y*w for y, w in zip(t, c)]), c, t, [2*w-1 for w in c]


def local(x, extra):
    """Kernel basis and child transmission, always without z transmission."""
    s, c, t, r = trig(x)
    H = internal(G, s, c, t)
    # W0=0. Actual variables a=A_{sp,3}, W1,W2,W3,z.
    B = zeros(45, 3).row_join(H[:, 6:])
    B[44, :3] = s[:3, :].T
    rows = list(range(17)) + [44]
    for j, i in product(J, repeat=2):
        k, sign = angular_row(j, i, 3)
        assert sign == 1
        rows.append(k)
        B[k, j] += 2*s[i]
        if i == j:
            B[k, :3] -= 2*s[:3, :].T
    L = moments(B, c)
    A = B[rows, :]
    if extra:
        w = s[:3, :].cross((diag(*c)*s)[:3, :])
        A = A.col_join(w.T*L)
    N = Matrix.hstack(*A.nullspace())
    T = L[1:, :] - s[1:3, :]*L[0, :]/s[0]
    # These 23 values are enough. z is excluded in every transmission.
    P = N[:21, :].col_join(T*N)
    weights = [S.Half]*3 + [r[1]]*6 + [r[2]]*6 + [S.One]*6
    weights.extend(2*r[i]*(r[i]+r[0]) for i in (1, 2))
    return P, diag(*weights)*P


def rank(A):
    return len(A.rref()[1])


def test_tree(name, nodes, edges, extra, dim, nrows):
    data = [local(x, extra) for x in nodes]
    assert all(P.cols == dim for P, _ in data)
    M = zeros(len(edges)*23, dim*len(data))
    for j, (parent, children) in enumerate(edges):
        M[23*j:23*(j+1), dim*parent:dim*(parent+1)] = data[parent][0]
        for k in children:
            M[23*j:23*(j+1), dim*k:dim*(k+1)] = -data[k][1]
    rows = [23*j+i for j in range(len(edges)) for i in range(nrows)]
    assert rank(M[rows, :]) == M.cols
    print(name, "full rank", M.cols)
    if nrows == 23:
        without = rank(M[[i for i in rows if i % 23 < 21], :])
        short = rank(M[:23, :3*dim])
        assert without < M.cols and short == 13
        print("  before second step", short, "of 15, without T", without, "of", M.cols)


def twice(x):
    return 2*x/(1-x*x)


def point(v, x):
    y = twice(x)
    terms = [S.Zero, x, y, (x+y)/(1-x*y)]
    return [terms[i] for i in v]


def tests():
    x, y = Q(1, 5), Q(1, 3)
    for tag, child in [("111", [(x+y)/(1-x*y), x, y]),
                       ("211", [x, (y-x)/(1+x*y), (-x-y)/(1-x*y)])]:
        nodes = [[twice(z) for z in child]]
        for i, j in product((0, 1), repeat=2):
            signs = [i, j, (i+j) % 2 if tag == "111" else j]
            nodes.append([(-1/z if b else z) for z, b in zip(child, signs)])
        test_tree("plane "+tag, nodes, [(0, [1, 2, 3, 4])], False, 4, 21)
    for v in [(1, 1, 2), (1, 1, 3), (1, 2, 0)]:
        nodes = [point(v, z) for z in [twice(x), x, -1/x]]
        test_tree("line "+str(v), nodes, [(0, [1, 2])], True, 3, 21)
    x = Q(1, 7)
    for v in [(1, 1, 0), (1, 1, 1)]:
        u = twice(x)
        args = [twice(u), u, -1/u, x, -1/x, (x+1)/(1-x), (x-1)/(1+x)]
        nodes = [point(v, z) for z in args]
        test_tree("line "+str(v), nodes, [(0, [1, 2]), (1, [3, 4]), (2, [5, 6])], False, 5, 23)
        # Independent test at the most sensitive period.
        P, _ = local(point(v, sqrt(3)), False)
        cut = 3 + 6*sum(v[1:])
        assert rank(P[:cut, :]) == rank(P[cut:, :]) == P.cols == 5
        print("  period three: both projections injective")


if __name__ == "__main__":
    free_part()
    diagonal()
    tests()
