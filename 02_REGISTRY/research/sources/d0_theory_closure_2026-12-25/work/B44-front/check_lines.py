"""B44. Three real directions, straight products and one list per active level."""
from fractions import Fraction as Q
from itertools import product

import sympy as sp


def gram():
    """The missing-column argument uses the real Lorentz signature twice."""
    v = sp.Matrix(sp.symbols("v:3"))
    n = sp.Matrix(sp.symbols("n:3"))
    z = sp.Symbol("z")
    X = sp.Matrix([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    for signs in product((-1, 1), repeat=3):
        if sum(t > 0 for t in signs) > 1:
            continue
        W = sp.diag(*signs)
        eps = -W.det()
        H = sp.diag(*signs, eps)
        K = W*X
        D = (z*sp.eye(3)+K).col_join(n.T)
        U = sp.eye(4)[:, :3]
        assert U.T*H*D+D.T*H*U == 2*z*W
        target = (z*z-eps*(v.T*W*v)[0])*W + eps*((W*v)*(W*v).T+n*n.T)
        assert (D.T*H*D-target).expand().is_zero_matrix
    print("Lorentz Gram: both types of nonsingular triples, all 4 diagonal placements")

    I = sp.eye(4)
    H = sp.zeros(4)
    for i in range(4):
        for j in range(i, 4):
            H[i, j] = H[j, i] = sp.Symbol(f"h{i}{j}")
    A = H.adjugate()
    for w in (I[:, 0], I[:, 1], I[:, 0]+I[:, 1]):
        J = sp.Matrix.hstack(w, I[:, 2], I[:, 3])
        nu = sp.Matrix([-w[1], w[0], 0, 0])
        assert sp.expand((J.T*H*J).det()-(nu.T*A*nu)[0]) == 0
    # The inverse has four null coordinate normals and inertia (1,3).
    Hinv = sp.ones(4)-I
    assert Hinv.eigenvals() == {sp.Integer(3): 1, sp.Integer(-1): 3}
    G = Hinv.inv()
    values = []
    for w in (I[:, 0], I[:, 1], I[:, 0]+I[:, 1]):
        J = sp.Matrix.hstack(w, I[:, 2], I[:, 3])
        values.append((J.T*G*J).det())
    assert values == [0, 0, sp.Rational(2, 3)]
    print("3 candidate triples: cofactor identities; all coordinate normals null, sum gives 2/3")


def products():
    # Positive and negative words have the same start. Edges do not commute.
    I = sp.eye(4)
    H = sp.diag(1, -1, -1, -1)

    def generator(k):
        i = k % 3+1
        mat = I.copy()
        mat[0, 0] = mat[i, i] = sp.Rational(5, 3)
        mat[i, 0] = mat[0, i] = sp.Rational(4, 3)*(-1 if k % 2 else 1)
        return mat

    for m in (1, 4, 16, 64):
        a = {k: generator(k) for k in range(-m, m)}
        b = {k: H*a[k].T*H for k in a}
        assert all(a[k]*b[k] == I for k in a)
        assert a[-1]*a[0] != a[0]*a[-1]
        F = {0: I}
        for k in range(m):
            F[k+1] = F[k]*a[k]
            F[-k-1] = F[-k]*b[-k-1]
        total = sp.zeros(4)
        for k in range(1-m, m):
            total += (m-abs(k))*F[k]*(a[k]+b[k-1]-2*I)
        assert F[m]+F[-m]-2*I == total
        assert sum(m-abs(k) for k in range(1-m, m)) == m*m
    print("Two-sided products: 1,4,16,64 edges, triangular weights sum to m^2")


def schedule():
    # The variable vector stays at the base of a group. No varying direction
    # is moved through the triangular sum of finer-level readings.
    block = [(i, a, v) for i in range(4) for a, v in
             ((15, "w"), (15, 2), (15, 3), (0, 0), (0, 1), (0, 2), (0, 3))]
    assert len(set(block)) == len(block) == 28
    for j, (i, a, v) in enumerate(block):
        assert i == j//7
        assert (v == "w") == (j % 7 == 0)
        if a == 0:
            assert v in range(4)
    # Each fixed column uses a list with zero zeroth and first moments.
    I = sp.eye(4)
    for i, _, v in block:
        options = (I[:, 0], I[:, 1], I[:, 0]+I[:, 1]) if v == "w" else (I[:, v],)
        for col in options:
            lists = ((1, col), (-1, col), (0, -2*col))
            assert sum((x for _, x in lists), sp.zeros(4, 1)).is_zero_matrix
            assert sum((t*I[:, i]*x.T for t, x in lists), sp.zeros(4)).is_zero_matrix
    print("4 groups of 7: adaptive column first, 6 fixed afterwards. Both moments zero")
    prev_end = 0
    for s in range(9, 97):
        start, last, l = s*s, (s+1)**2, 2*s*s-s
        assert prev_end < l and last < l
        prev_end = l+27
        total = Q(0)
        for j in range(start, last+1):
            # Exponents to base two, then a direct rational check at smaller scales.
            exponent = 4*(l-j)-3*l+2*j
            assert exponent == l-2*j and exponent < 0
            total += Q(1, 2**(-exponent))
            if s < 13:
                m, h = 4**(l-j), Q(1, 4**j)
                d = Q(1, 8**l)
                assert m*m*d/h == Q(1, 2**(2*j-l))
                assert sum(Q(1, 2**r) for r in range(l-j)) < 2
        assert total < Q(4, 3*2**s)
        assert 2*(l+3*last)-5*l == 15*s+6
    print("Sparse levels: disjoint blocks, s=9..96. Error sum < 4/3 * 2^(-s), count exponent 5/2")


if __name__ == "__main__":
    gram()
    products()
    schedule()
