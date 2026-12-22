#!/usr/bin/env python3
"""Exact Book 04 §04.8 audit over Q(i, sqrt(3)).

Order-three action, choice of a row in M16 and choice of columns are
independent inputs. Keep the legacy right multiplication and the original
three negative controls so changes to either convention are visible.
"""
from sympy import I, Matrix, SparseMatrix, eye, kronecker_product, sqrt, zeros

from sedenion import TABLE, check
from vp_sedenion_brown_s3_scalar_extension import EPS_IMAGES, PSI_IMAGES

ONE = eye(16)
ZERO = zeros(16)
R = sqrt(3)


def left(row):
    m = zeros(16)
    for j, (sign, k) in enumerate(row):
        m[k, j] = sign
    return m


def images(table):
    return Matrix([[a + b * R for a, b in col] for col in table]).T


def clifford(L):
    for j, x in enumerate(L[1:9]):
        check(x.T == -x, ("transpose", j))
        for k, y in enumerate(L[1:9]):
            check(x*y + y*x == (-2*ONE if j == k else ZERO), ("Clifford", j, k))

    words = [ONE]
    for x in L[1:9]:
        words += [m*x for m in words]
    basis = SparseMatrix(Matrix.hstack(*(m.vec() for m in words)))
    check(basis.T * basis == 16*eye(256), "monomial Gram")
    for m in L[9:]:
        check(basis * (basis.T * m.vec()) == 16*m.vec(), "multivector expansion")
    check(L[1]*L[10] + L[10]*L[1] != ZERO, "wrong pair passed")
    print("PASS_CLIFFORD8_RELATIONS monomials=256 Gram=16I reconstructed=7")


def witt(L):
    a = [(-L[j] + I*L[j+4])/2 for j in range(1, 5)]
    f = ONE
    for j, x in enumerate(a):
        check(x.H == (L[j+1] + I*L[j+5])/2, ("adjoint", j))
        for k, y in enumerate(a):
            check(x*y + y*x == ZERO and x.H*y.H + y.H*x.H == ZERO, ("like CAR", j, k))
            check(x*y.H + y.H*x == (ONE if j == k else ZERO), ("mixed CAR", j, k))
        f = f*x*x.H
    check((a[0]+a[0].H)**2 == ONE, "deformed ladder should fail nilpotence")
    v = 2*f[:, 0]
    check(v.H*v == eye(1) and f == v*v.H, "vacuum factorization")
    check(all(x*v == zeros(16, 1) for x in a), "nonempty vacuum")

    # Ordered creation monomials on v. Left multiplication changes only
    # the column of v v*. Right multiplication by a4 changes its row.
    states = [v]
    for x in reversed(a):
        states += [x.H*c for c in states]
    check(Matrix.hstack(*states).H * Matrix.hstack(*states) == ONE, "Fock columns")
    B = Matrix.hstack(*(x for m, x in enumerate(states) if bin(m).count("1") % 2 == 0))
    u = a[3].H*v
    check(f*a[3] == v*u.H and B.H*u == zeros(8, 1), "legacy right action")

    # The proposed weak generator already lies in the complex color span.
    W = a[2].H*a[2] - a[1].H*a[1]
    C = a[1].H*a[2]
    check(W*C-C*W == -2*C and C*B != zeros(16, 8), "color bracket witness")
    print("PASS_WITT_CAR_ALGEBRA vacuum_rank=1 [W,C]=-2C")
    return v, u, B


def actions(L):
    P, E = images(PSI_IMAGES), images(EPS_IMAGES)
    check(P.T*P == P**3 == E**2 == ONE and E*P == P.T*E, "Brown action")
    for i in range(1, 8):
        # Conjugating left multiplication by an algebra automorphism
        # gives left multiplication by the transformed basis unit.
        check(P*L[i]*P.T == (-L[i]-R*L[i+8])/2, ("Brown", i))

    # The former four-term formula has an extra rotation in the L8 plane.
    T = (P*(-ONE + R*L[8])/2).expand()
    check(T.T*T == T**3 == ONE and T != P, "second action")
    check(T*L[8] == L[8]*T and P*L[8] == L[8]*P, "generator 8")
    for g, s in [(T, R), (T.T, -R)]:
        for i in range(1, 8):
            x, y = L[i], L[i+8]
            old = (x + s*y - s*x*L[8] - 3*y*L[8])/4
            check((g*x*g.T - old).expand() == ZERO, ("four-term formula", i))
    print("PASS_DISTINCT_ACTIONS P=Brown T=P(-I+sqrt(3)L8)/2")
    return P, E, T


def gram(g, B, U):
    """Hilbert-Schmidt Gram for the three translates of b u*.

    Columns b of B, u of U are separately orthonormal. Cyclic transport
    makes all off-diagonal blocks equal to H or its adjoint.
    """
    h = kronecker_product(B.H*g*B, (U.H*g*U).conjugate()).expand()
    d = eye(h.rows)
    return Matrix.vstack(Matrix.hstack(d, h, h.H), Matrix.hstack(h.H, d, h),
                         Matrix.hstack(h, h.H, d))


def exact_rank(G):
    # Hermitian G is diagonalizable. Count the zero roots of its
    # characteristic polynomial by scanning coefficients from x^0 up.
    check(G == G.H, "non-Hermitian Gram")
    for nullity, value in enumerate(reversed(G.charpoly().all_coeffs())):
        if value.expand() != 0:
            check(value.expand().is_Rational, "unresolved coefficient")
            return G.rows - nullity
    raise AssertionError("missing leading coefficient")


def audit_rows(v, u, B, P, E, T):
    U = Matrix.hstack(v, u)
    check(U.H*U == eye(2) and B.H*B == eye(8), "sector bases")
    for name, g, expected in [("Brown", P, (24, 46, 48)), ("four-term", T, (24, 48, 32))]:
        semi = gram(g, B, v)
        legacy = gram(g, B, U)
        # In a full ideal the left column is free. Only the row rank matters.
        rows = Matrix.hstack(v, g*v, g.T*v)
        got = exact_rank(semi), exact_rank(legacy), 16*exact_rank((rows.H*rows).expand())
        check(got == expected, (name, got))
        print("PASS_RANKS", name, "even, right-extended, full-ideal", got)
        # Replace the third sector by the mean of the first two.
        D = kronecker_product(Matrix([[2, 0, 1], [0, 2, 1], [0, 0, 0]])/2, eye(8))
        check(exact_rank(D.H*semi*D) == 16, "dependent third sector")

    # The unprojected vacuum orbit is cyclic. The reflected row lies outside its span.
    V = Matrix.hstack(v, P*v, P.T*v, E*v)
    check(exact_rank((V.H*V).expand()) == 4, "old reflection test")
    w = v + E*v
    check(w == ONE[:, 0] + I*ONE[:, 4] and E*w == w, "reflection-even row")
    W = Matrix.hstack(w, P*w, P.T*w)
    check(E*W == W[:, [0, 2, 1]] and P*W == W[:, [1, 2, 0]], "S3 on ideal rows")
    check(exact_rank((W.H*W).expand()) == 3, "three projected row lines")
    print("PASS_PROJECTED_ROW_IDEALS dimension=48 S3-stable choice=v+Ev")


def main():
    L = [left(row) for row in TABLE]
    clifford(L)
    v, u, B = witt(L)
    P, E, T = actions(L)
    audit_rows(v, u, B, P, E, T)
    print("HONEST_SCOPE matrix subspaces. Physical row selection and the D0 map remain open.")
    print("PASS_SEDENION_CLIFFORD8_CAR")


if __name__ == "__main__":
    main()
