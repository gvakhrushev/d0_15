"""C8. Exact transfer on both lifts of p*a+Q*b, and rotation-free projection."""
from itertools import product

import sympy as sp

from check import G, PAIRS, symbol, wedge


def determinants():
    r = sp.Symbol("r")
    d = 1+r*r
    w = (1-r*r)/d
    y = 2*r/d
    h = sp.sqrt(3)/2
    l, m = h*y-w/2, h*w+y/2
    # Separate evaluations at x, x+pi and 2x.
    parent = sp.Matrix([2*y*w, 2*m*l, h])
    child = [sp.Matrix([sign*y, sign*m, -h]) for sign in (1, -1)]
    C = sp.diag(w*w, l*l, sp.Rational(1, 4))
    kids = [sp.diag((1+sign*w)/2, (1+sign*l)/2, sp.Rational(1, 4)) for sign in (1, -1)]

    def clean(q):
        return sp.cancel(q, extension=sp.sqrt(3))

    def column(s, D):
        z = s.cross(D*s).applyfunc(clean)
        return z.col_join((D*z).applyfunc(clean))

    m1 = sp.Matrix.hstack(parent, *child)
    m2 = sp.Matrix.hstack(column(parent, C), *(column(s, D) for s, D in zip(child, kids)))
    expected = -sp.Rational(3, 2)*(3*y-4*y**3)
    assert clean(m1.det()-expected) == 0
    assert clean(m2[[0, 1, 3], :].det()-sp.sqrt(3)*expected**3/384) == 0
    assert clean(m2[:3, :].det()) == 0
    assert clean(m2[[0, 1, 3], :].subs(r, sp.Rational(1, 3)).det()) != 0
    print("Two exact determinants: -3*sin(3x)/2 and sqrt(3)/384 times its cube")
    print("With z alone, omitting W3, the second determinant is identically zero")


def boost_pairing():
    # Only columns 1:13 and 28, with indices of z0,z1,z2 zero.
    e = sp.eye(4)
    t0, t1, g = sp.symbols("t0 t1 g")
    s = sp.Matrix([2*t0/(1+t0*t0), 2*t1/(1+t1*t1), sp.sqrt(3)/2])
    vars_g = sp.symbols("g0:9")
    symg = sp.Matrix(4, 4, lambda i, j: g if i == j == 3 else vars_g[4*min(i, j)+max(i, j)-min(i, j)*(min(i, j)+1)//2])
    H = symbol(symg, [t0, t1, sp.sqrt(3), 0])
    active = (3, 5, 6, 9, 11, 12, 28)
    first = H[:17, active]
    last = H[[16+i for i in active], active]
    M = sp.Matrix(2, 2, sp.symbols("m0:4"))
    dirs = []
    for i in (0, 1):
        V = sp.Matrix([M[i, 0], M[i, 1], -M[i, :].dot(s[:2, :])/s[2]])
        dirs += list(V)
    dirs += [2*M.trace()]
    D = sp.Matrix(dirs).jacobian(list(M))
    assert (first*D).applyfunc(sp.cancel).is_zero_matrix
    pair = (D.T*last*D).applyfunc(sp.cancel)
    expected = 2*g*sp.Matrix([[2, 0, 0, 1], [0, 0, 1, 0], [0, 1, 0, 0], [1, 0, 0, 2]])
    assert pair == expected
    assert pair.det() == -48*g**4
    D[-1, :] = sp.zeros(1, 4)
    assert not (first*D).applyfunc(sp.cancel).is_zero_matrix
    print("Boost block for arbitrary t0,t1,g: determinant -48*g33^4; omitting z3 detected")


def projection():
    a = sp.Matrix([1, -1, 0, 0])
    b = sp.Matrix([0, -1, 1, 0])
    u = (2*a-b)/3
    v = (2*b-a)/3
    e = sp.eye(4)
    H = sp.Matrix(4, 4, sp.symbols("h:16"))

    def U(X):
        D = X.T*G+G*X
        return G.inv()*(D[:, 0]-D[0, 0]*a/2)

    def remove(X):
        K = (X-U(X)*a.T)*G.inv()
        return X-(K-K.T)*G/2-(b.dot(U(X)))*v*a.T

    M = remove(H).reshape(16, 1).jacobian(list(H))
    assert M.rank() == 9 and M*M == M
    assert M*(u*a.T).reshape(16, 1) == (u*a.T).reshape(16, 1)
    assert M*(v*a.T).reshape(16, 1) == sp.zeros(16, 1)
    for i, j in PAIRS:
        assert M*(wedge(e[:, i], e[:, j])*G).reshape(16, 1) == sp.zeros(16, 1)
    z = sp.Matrix(sp.symbols("z:4"))
    assert U(z*a.T) == z
    print("Sample metric: projector rank 9, all six rotations and v*a^t killed, u*a^t fixed")


def frequency_test():
    for n in (6, 24, 42, 96, 150, 354, 606):
        q = n//3
        bad = {0, n//2, q, n-q, n//2-q}
        assert {(2*x) % n for x in bad} == {0, q, n-q}
        for p in range(n):
            k = (p, (-p-q) % n, q)
            if p in bad:
                assert (0 in k or n//2 in k or p == q)
                continue
            assert 0 not in k and n//2 not in k
            lifted = set()
            for signs in product((0, 1), repeat=3):
                a, b, c = [x+s*n for x, s in zip(k, signs)]
                if (a+b+c) % (2*n) == 0 and c in {0, 2*q, 4*q}:
                    lifted.add((a, c))
            assert lifted == {(p, 4*q), (p+n, 4*q)}
        for offset in range(3):
            assert {(2*i+offset) % 3 for i in range(3)} == {0, 1, 2}
    print("Seven periods up to 606: two possible children, residual set {0,+Q,-Q}")


if __name__ == "__main__":
    determinants()
    boost_pairing()
    projection()
    frequency_test()
