#!/usr/bin/env python3
"""D0-DELTA-ALPHA-EXACT-001. Compute both expressions before subtracting."""

from fractions import Fraction as F

from golden_arithmetic import add, mul, positive, powphi, scale, value
from vp_pi0_discrete_angle import DELTA0, PI0


def signed_difference():
    top = add(scale(359, powphi(-2)), scale(-1, powphi(-5)))
    alg = add(scale(2048, mul(PI0, powphi(-8))), scale(F(2, 3), DELTA0))
    if top != (726, -364) or alg != (F(159739, 5), F(-294902, 15)):
        raise AssertionError("Inverse coupling changed")
    difference = add(top, scale(-1, alg))
    if difference != (F(-156109, 5), F(289442, 15)):
        raise AssertionError("Wrong signed difference")
    bound = powphi(-16)
    if bound != (1597, -987) or not (positive(scale(-1, difference)) and positive(add(bound, difference))):
        raise AssertionError("Expected -phi^-16 < top - alg < 0")
    return difference


if __name__ == "__main__":
    print("PASS_DELTA_ALPHA_EXACT", value(signed_difference()))
