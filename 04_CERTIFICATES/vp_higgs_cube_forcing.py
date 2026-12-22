#!/usr/bin/env python3
"""Book 04.6.M1. Geometry and a comparison with two frozen inputs in GeV."""
from sympy import Matrix, Rational, simplify, sqrt

from vp_higgs_scalar_projector_constructive import check


def main():
    x, y, z = Matrix.eye(3).columnspace()
    face = (x+y).norm()/x.norm()
    check(face == sqrt(2) and (x+y+z).norm() == sqrt(3), "face and body diagonals")
    # Equal edges alone do not impose a square.
    tilted = x/2 + sqrt(3)*y/2
    check(tilted.norm() == x.norm() and (x+tilted).norm() != face, "orthogonality control")
    m_z, m_h = Rational("91.1876"), Rational("125.25")
    tree = face*m_z
    residual = simplify(1-m_h/tree)
    check(tree-m_h > 1 and Rational(2, 100) < residual < Rational(4, 100), "frozen comparison")
    print("PASS_HIGGS_CUBE_FORCING face/edge=sqrt(2) under the square-cell assignment")
    print("sqrt(2) m_Z =", tree.evalf(12), "GeV. Fractional shortfall =", residual.evalf(10))
    print("The mass assignment and any running correction require separate derivations.")


if __name__ == "__main__":
    main()
