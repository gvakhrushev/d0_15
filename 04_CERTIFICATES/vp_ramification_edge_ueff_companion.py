#!/usr/bin/env python3
"""D0-EDGE-RAMIFICATION-001. A seven-dimensional companion example."""
import sympy as sp
from vp_lepton_puiseux_uniqueness_obstruction import check_companions


def main():
    z, lam = sp.symbols("z lam")
    a, _, b = check_companions()
    if (a.rows, b.rows) != (4, 3):
        raise AssertionError("wrong cycle sizes")
    for m in (a, b):
        roots = sp.roots(m.charpoly(z).as_expr().subs(lam, 0), z)
        if roots != {0: m.rows} or not (m.subs(lam, 0)**m.rows).is_zero_matrix:
            raise AssertionError("expected one root with full multiplicity at zero")
    # The shifts are supplied for this comparison.
    u = sp.diag(a + sp.eye(4), b + sp.eye(3)/2)
    expected = ((z - 1)**4 - lam)*((z - sp.Rational(1, 2))**3 - lam)
    if (u.charpoly(z).as_expr() - expected).expand() != 0:
        raise AssertionError("wrong shifted determinant")
    print("PASS_BLOCK_DETERMINANT_EXACT_FACTORIZATION")
    control = sp.diag(1, 2, 3, 4)
    if (control**4).is_zero_matrix or sp.roots(control.charpoly(z).as_expr(), z) != {
            1: 1, 2: 1, 3: 1, 4: 1}:
        raise AssertionError("expected four distinct roots")
    print("PASS_DIAGONAL_HOLONOMY_NO_BRANCH_NEGATIVE_CONTROL")
    print("The embedding into the edge dynamics and physical labels remain open.")


if __name__ == "__main__":
    main()
