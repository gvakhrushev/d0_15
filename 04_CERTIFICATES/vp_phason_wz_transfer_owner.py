#!/usr/bin/env python3
"""Book 08 §08.51. The integer archive and normalized active sectors differ."""
from sympy import Rational, simplify, sqrt
from vp_logdet_window_scale_owner import LOWER, UPPER
from vp_connectivity_threshold_owner import ZONES


def main():
    def polynomial(x):
        return 160*x*x - 480*x + 359

    degrees = [sum(ZONES)-n for n in ZONES]
    if (any(polynomial(x) == 0 for x in degrees)
            or any(polynomial(root).expand() != 0 for root in (LOWER, UPPER))):
        raise AssertionError("Failed spectral separation or root control")
    a, b = simplify(LOWER/UPPER), simplify(UPPER/LOWER)
    if (a != Rational(361, 359)-12*sqrt(10)/359 or not a < 1 < b
            or simplify(a*b) != 1 or LOWER+UPPER != 3):
        raise AssertionError("The swapped roles must give distinct reciprocal ratios")
    print("PASS_PHASON_WZ_TRANSFER_NOGO", a, b)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
