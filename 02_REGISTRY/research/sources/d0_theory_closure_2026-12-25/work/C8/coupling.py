"""C8. The unknown coframe is kept throughout the two-level test."""
from itertools import product
import sympy as sp

from check import EYE, G, I, PAIRS, symbol


def transverse(t):
    """(20), W_0=0. Last two parameters are the two admissible z modes."""
    C = [1/(1+r*r) for r in t]
    s = [2*r*c for r, c in zip(t, C)]
    Z = sp.Matrix([s[1]*s[2]*(C[1]-C[2]), s[0]*s[2]*(C[2]-C[0]),
                   s[0]*s[1]*(C[0]-C[1]), 0])
    assert s[0] and not Z.is_zero_matrix
    vals = sp.symbols("a b c d f g r u")
    a, b, c, d, f, g, r, u = vals
    z = Z*r+EYE[:, 3]*u
    B = sp.Matrix([[0, 0, 0, 0], [0, a, b, d], [0, b, c, f], [0, d, f, g]])
    for i, j, k in product(range(1, 4), repeat=3):
        B[i, j] -= sp.LeviCivita(i, j, k)*C[k]*z[k]/(4*s[0])
    # Keep row 3 equal to (0,d,f,g) by adding a symmetric matrix.
    for i, var in ((1, d), (2, f)):
        B[i, 3] -= B[3, i]-var
        B[3, i] = var
    W = [sum(sp.LeviCivita(i, j, m, n)*s[m]*B[q, n] for m, n in product(I, repeat=2))
         for q in (1, 2, 3) for i, j in PAIRS]
    return sp.Matrix(W+list(z)).jacobian(vals)


def block(g, t):
    H = symbol(g, t)
    D = transverse(t)
    top = H[:17, 7:]
    assert top*D == sp.zeros(17, 8) and top.rank() == 14 and D.rank() == 8
    D0 = D[:, [0, 1, 2, 6, 7]]
    assert D0[12:18, :].is_zero_matrix and D[12:18, :].rank() == 3
    return D0.T*H[23:, 7:]*D, D


def system(g, a, b):
    # tan(p/4)=1/3 and tan(q/4)=1/5. All sites lie off the 13 lines.
    x, y = sp.Rational(1, 3), sp.Rational(1, 5)
    child = [(i*x+j*y)/(1-i*j*x*y) for i, j in zip(a, b)]+[sp.S.Zero]
    parent = [2*v/(1-v*v) for v in child]
    L, D = block(g, parent)
    constraints, outputs = [L], [D]
    for i, j in product((0, 1), repeat=2):
        v = [u if (r*i+s*j) % 2 == 0 else -1/u
             for u, r, s in zip(child, a, b)]+[sp.S.Zero]
        L, D = block(g, v)
        weights = [(1-z*z)/(1+z*z) for z in v]
        pull = sp.diag(*([weights[1]]*6+[weights[2]]*6+[1]*10))
        constraints.append(L)
        # Common nonzero power of 2 absorbed into the four child amplitudes.
        outputs.append(-pull*D)
    return sp.diag(*constraints).col_join(sp.Matrix.hstack(*outputs))


def family_rank():
    for typ, a, b in [("111", (1, 1, 0), (1, 0, 1)),
                      ("211", (0, 1, -1), (1, -1, -1))]:
        M = system(G, a, b)
        assert M.shape == (47, 40) and M[:40, :].to_DM().to_field().det()
        print(typ, "47 x 40, first 40 rows nonsingular at shifted g")
    # At a different metric a child kernel survives, but the parent vanishes.
    A = system(sp.diag(-1, -1, -1, 1), (1, 1, 0), (1, 0, 1))
    assert A.rank() == 39 and A[:, 8:].rank() == 31
    print("111 control: rank 39, rank without parent 31, null mode has zero parent")


def fields(B):
    W = [sp.zeros(4)]+[sp.Matrix(4, 4, lambda i, j:
         sum(sp.LeviCivita(0, i, j, u)*B[r, u-1] for u in (1, 2, 3))) for r in range(3)]
    T = sum((W[i][:, i] for i in I), sp.zeros(4, 1))
    return sp.Matrix([w[i, j] for w in W for i, j in PAIRS]+list(-2*T))


def pure_electric():
    """Limiting contracted rows with zero spatial rotations."""
    H = symbol(sp.diag(-1, -1, -1, 1), [0]*4)[17:, 1:]
    a, b, c, x, y, z = sp.symbols("a b c x y z")
    X = fields(sp.Matrix([[a, b, 0], [c, x, 0], [y, z, 0]]))
    test = fields(sp.Matrix([[a, b, c], [x, y, z], [0, 0, 0]]))
    assert X[-4:, :] == sp.Matrix([0, 2*z, -2*y, -2*b+2*c])
    assert test[-4:, :] == sp.Matrix([0, -2*z, 2*c, -2*b+2*x])
    assert (test.jacobian((a, b, c, x, y, z)).T*H*X).expand() == (
        2*sp.Matrix([-x, 2*b-c, y, -b+2*c, -a, z]))
    print("211: limiting equations tested on three indices, z plane free")


def shift_form():
    """The general g on the three-dimensional kernel of a spatial covector."""
    a, b, u, d, v, c = sp.symbols("a b u d v c")
    g = sp.diag(-1, 0, 0, 0)
    g[1:, 1:] = sp.Matrix([[a, b, u], [b, d, v], [u, v, c]])
    H = symbol(g, [0]*4)[17:, 1:]
    r, l, m, n, w = sp.symbols("r l m n w")
    A, B, C, D, E, F = sp.symbols("A B C D E F")
    X = fields(sp.Matrix([[l, m, 0], [n, w, 0], [0, 0, r]]))
    test = fields(sp.Matrix([[A, B, C], [D, E, F], [0, 0, 0]]))
    row = (test.jacobian((A, B, C, D, E, F)).T*H*X).expand()
    assert row == 2*sp.Matrix([-c*w-d*r, b*r+2*c*m-c*n, -2*m*v+n*v+u*w,
                              b*r-c*m+2*c*n, -a*r-c*l, l*v+m*u-2*n*u])
    sol = {m: -r*b/c, n: -r*b/c, l: -r*a/c, w: -r*d/c}
    assert (row.subs(sol)-2*r/c*sp.Matrix([0, 0, b*v-d*u, 0, 0, b*u-a*v])).applyfunc(sp.simplify).is_zero_matrix
    # Even when d = 0, the row with coefficient a*v-b*u is needed.
    assert (b*u-a*v).subs({b: 0, u: 0, a: -1, v: 1}) != 0
    print("111: limiting contracted rows at general g, including d=0")

def node_filter():
    """The four signs in the 111 plane, with Z orthogonal to s and C*s."""
    x, y = sp.Rational(1, 3), sp.Rational(1, 5)
    child = [(x+y)/(1-x*y), x, y]
    parent = [2*t/(1-t*t) for t in child]

    def modal(t):
        C = [1/(1+r*r) for r in t]
        s = [2*r*c for r, c in zip(t, C)]
        D = sp.diag(*C)
        s = sp.Matrix(s)
        Z = s.cross(D*s)
        return Z.col_join(D*Z)

    columns = []
    for i, j in product((0, 1), repeat=2):
        q = [t if sign % 2 == 0 else -1/t for t, sign in zip(child, (i+j, i, j))]
        columns.append(modal(q))
    sub = sp.Matrix.hstack(*columns)
    assert sub*sp.ones(4, 1) == sp.zeros(6, 1)
    assert sub.rank() == 3 and sub.row_join(modal(parent)).rank() == 4
    p, q = sp.symbols("p q")
    s = sp.Matrix([p+q, p, q])
    Z = s.cross(s.applyfunc(lambda t: t**3))
    assert (Z - p*q*(p+q)*sp.Matrix([-p+q, p+2*q, -2*p-q])).expand().is_zero_matrix
    assert sp.expand(Z.dot(sp.Matrix([1,-1,-1]))) == 0
    print("111: metric-free z storage ranks 3 -> 4, transverse limit in n-perp")


if __name__ == "__main__":
    family_rank()
    pure_electric()
    node_filter()
    shift_form()
