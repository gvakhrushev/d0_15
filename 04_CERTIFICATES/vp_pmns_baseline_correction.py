#!/usr/bin/env python3
"""D0-PMNS-DELTA0-NUFIT-001. Cross-check the proposed formulas in Q(phi)."""
from fractions import Fraction as F

from golden_arithmetic import mul, powphi, value
from vp_pmns_delta0_nufit import VALUES, LEGACY


def shift(base, scale, x):
    return (base + scale*x[0], scale*x[1])


def main():
    if not __debug__:
        raise RuntimeError("Run this certificate with assertions enabled")
    delta = shift(0, F(1, 2), powphi(-3))
    s12 = shift(F(1, 3), -2, mul(delta, delta))
    s13 = shift(0, F(1, 4), powphi(-5))
    s23 = shift(F(1, 2), F(1, 2), delta)
    assert delta == (F(-3, 2), F(1)) and powphi(-5) == (F(-8), F(5))
    assert (s12, s13, s23) == ((F(-37, 6), 4), (-2, F(5, 4)), (F(-1, 4), F(1, 2)))
    assert all(abs(value(x)-y) < 1e-14 for x, y in zip((s12, s13, s23), VALUES))
    assert abs(value(s12) - 0.30547) < 1e-5
    assert abs(value(s13) - 0.02254) < 1e-4
    assert abs(value(s23) - 0.55902) < 1e-4
    # The fixed baseline alone and the change in degree at fixed coefficient
    # fail this comparison. Varying the coefficient is tested separately.
    assert abs(1/3 - LEGACY[0][0]) > 0.02
    assert abs(0.5 - LEGACY[2][0]) > 0.05
    assert abs(value(shift(F(1, 3), -2, delta)) - LEGACY[0][0]) > 0.1
    print("PASS_PMNS_BASELINE_CORRECTION", s12, s13, s23)


if __name__ == "__main__":
    main()
