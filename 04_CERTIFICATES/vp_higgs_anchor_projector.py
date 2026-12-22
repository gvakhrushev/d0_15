#!/usr/bin/env python3
"""D0-EW-002. Normalizing a constant vector cannot fix its dimension."""
from sympy import Matrix, eye, simplify, sqrt

from vp_higgs_scalar_projector_constructive import check


def main():
    phi = (1 + sqrt(5))/2
    delta = (sqrt(5)-2)/2
    check(delta > 0 and simplify(2*phi**3*delta) == 1, "defect")
    for n in (1, 3, 3*13, 40):
        P = eye(n)
        v = Matrix([delta/sqrt(n)]*n)
        check(P*v == v and P.rank() == n, "assumed identity")
        check(simplify(v.dot(v) - delta**2) == 0, "constant norm")
        if n == 39:
            check(v[0] == delta/sqrt(39), "anchor component")
            check(simplify((2*v).dot(2*v) - delta**2) > 0, "wrong amplitude")
    print("PASS_HIGGS_ANCHOR_PROJECTOR normalized defect for 39 and other dimensions")


if __name__ == "__main__":
    main()
