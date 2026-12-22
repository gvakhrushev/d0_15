#!/usr/bin/env python3
"""D0-GENERATIVE-DYNAMICS-001 (A.3). A threshold on the scalar geometric series."""
from fractions import Fraction as F

from golden_arithmetic import mul, positive, powphi, to_surd, value


def sub(x, y):
    return x[0] - y[0], x[1] - y[1]


def main():
    if not __debug__:
        raise RuntimeError("Run this certificate with assertions enabled.")
    floor = powphi(-16)
    assert to_surd(floor) == (F(2207, 2), F(-987, 2))
    assert abs(value(floor) - 0.000453103853785) < 1e-14
    print(f"PASS_LOOP_FLOOR_EXACT  phi^-16={value(floor):.12g}")
    weights = [powphi(-2*k) for k in range(10)]
    assert all(positive(sub(w, floor)) for w in weights[:8])
    assert weights[8] == floor and positive(sub(floor, weights[9]))
    tail = powphi(-17)
    assert positive(tail) and mul(tail, sub(powphi(0), weights[1])) == weights[9]
    print(f"PASS_THRESHOLD  k=8 equality, first below at k=9, tail={value(tail):.12g}")

    delta = (F(-156109, 5), F(289442, 15))  # topological minus algebraic
    magnitude = (-delta[0], -delta[1])
    assert positive(magnitude) and positive(sub(floor, magnitude))
    print(f"PASS_LOOP_FLOOR_NEGATIVE_CONTROLS  delta={value(delta):.12g}, 0 < |delta| < floor")
    print("PASS_LOOP_FLOOR_EPSILON")


if __name__ == "__main__":
    main()
