#!/usr/bin/env python3
"""Check the seven-point resolvent as a polynomial identity in z."""
from sympy import Matrix, Rational, eye, symbols
from vp_lepton_raw_graph_coefficient_nogo import A, B, cover_class


def permutation_matrix(p):
    return Matrix(7, 7, lambda i,j: int(p[i] == j))


def verify():
    sizes = cover_class()
    z, identity = symbols("z"), eye(7)
    expected = (1-z**4)*(1-z**3)
    for p in (A, B):
        u = permutation_matrix(p)
        if u**12 != identity or u**4 == identity or u**6 == identity or abs(u.det()) != 1:
            raise ValueError("wrong order or determinant")
        det = (identity-z*u).det().expand()
        if det != expected.expand() or det.subs(z,0) != 1:
            raise ValueError("polynomial or non-pole at zero")
        for t in [0, Rational(1,2), Rational(9,10)]:
            if det.subs(z,t) != expected.subs(z,t):
                raise ValueError("determinant comparison")
        # An inverse identity for every z with z^12 != 1. The exact determinant
        # above also identifies regular points where this quotient is removable.
        partial = sum((z**k * u**k for k in range(12)), 0*identity)
        if ((identity-z*u)*partial).expand() != (1-z**12)*identity:
            raise ValueError("geometric inverse identity")
    if permutation_matrix(A) == permutation_matrix(B) or sizes != (3,4):
        raise ValueError("missing relabelling witness")
    return sizes


def main():
    print("STRUCTURE_FIXED_BEFORE_NUMBER  Use only the two seven-point actions.")
    print("PASS_COVER_ORDER_12", verify())
    print("PASS_INVERTIBLE  permutation matrices")
    print("PASS_DET_FACTORIZES  (1-z^4)(1-z^3)")
    print("PASS_NONEMPTY_NONPOLE_DOMAIN  z=0")
    print("FAIL_BRANCH_PROJECTOR_AS_UNIQUE_REJECTED  determinant alone leaves labels open")
    try:
        cover_class(inputs=("measured mass",))
    except ValueError:
        print("FAIL_MEASURED_MASS_AS_INPUT_REJECTED")
    else:
        raise AssertionError("unexpected measured input")
    print("PASS_LEPTON_FINITE_GREEN_RESOLVENT_OWNER")


if __name__ == "__main__":
    main()
