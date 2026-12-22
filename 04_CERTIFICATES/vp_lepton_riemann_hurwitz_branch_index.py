#!/usr/bin/env python3
"""Two totally ramified fibres give genus zero irrespective of degree."""
from fractions import Fraction as F

import sympy as sp

from vp_lepton_green_puiseux_operator import puiseux_exp
from vp_lepton_puiseux_uniqueness_obstruction import check_companions


def genus(n, defect):
    """Solve 2-2g = 2n-defect under the supplied cover assumptions."""
    result = F(2 - 2*n + defect, 2)
    if result.denominator != 1 or result < 0:
        raise ValueError("invalid genus")
    return int(result)


def main():
    # Two fully ramified fibres contribute 2(n-1). A different defect
    # can change the genus even for a connected cyclic cover.
    for n in range(2, 6):
        if n*puiseux_exp(n) != 1 or genus(n, 2*(n-1)) != 0:
            raise AssertionError(f"degree {n}")
    if genus(2, 4) != 1:
        raise AssertionError("lost dependence on the ramification data")
    print("FAIL_RH_FORCES_PAIR_43_REJECTED")
    try:
        puiseux_exp(F("206.7682830"))
    except ValueError:
        print("FAIL_PDG_MASS_INPUT_REJECTED")
    else:
        raise AssertionError("accepted a nonintegral degree")
    a, b, c = check_companions()
    lam = sp.Symbol("lam")
    for t in (1, 7, -3, sp.Rational(2, 5)):
        for m in (a, b, c):
            if m.subs(lam, t)**m.rows != t * sp.eye(m.rows):
                raise AssertionError("wrong cyclic power")
        if a.subs(lam, t) == b.subs(lam, t):
            raise AssertionError("lost the fixed-coordinate distinction")
    print("FAIL_BRANCH_INDEX_DETERMINES_OPERATOR_REJECTED for labelled matrices")
    print("PASS_LEPTON_RIEMANN_HURWITZ_BRANCH_INDEX")


if __name__ == "__main__":
    main()
