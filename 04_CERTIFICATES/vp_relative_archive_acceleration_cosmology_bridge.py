#!/usr/bin/env python3
"""D0-IM-COSMO-001. Test the two recurrences in Q(phi) and sample the envelopes."""
import math

from golden_arithmetic import mul, positive, powphi, value
from vp_phason_thawing import archive, saturated, second_difference


def check_recurrence(exponent):
    if exponent not in (-1, 1):
        raise ValueError("expected contraction or its growth control")
    a, b = powphi(0), (0, 0)
    for n in range(21):
        r = archive(n) if exponent < 0 else mul(powphi(-1), saturated(n))
        if not positive(a) or mul(a, r) != b:
            raise AssertionError(f"B/A disagrees at n={n}")
        increment = mul(powphi(-2), a)
        b = tuple(x+y for x, y in zip(b, increment))
        a = mul(powphi(exponent), a)


def main():
    check_recurrence(-1)
    check_recurrence(1)
    for n in range(19):
        if second_difference(archive, n) != powphi(n-2):
            raise AssertionError("incorrect second difference")
        control = mul(powphi(-1), second_difference(saturated, n))
        if not positive(powphi(n-2)) or not positive(tuple(-x for x in control)):
            raise AssertionError("wrong discrete curvature sign")
    rate = math.log(value(powphi(1)))
    for i in range(100):
        s = 5*i/99
        if not rate**2*math.exp(s*rate) > 0 > -rate**2*math.exp(-s*rate):
            raise AssertionError("wrong envelope sign")
    print("PASS_RELATIVE_ARCHIVE_DISCRETE_ACCELERATION_POSITIVE")
    print("PASS_RELATIVE_ARCHIVE_CONTINUUM_ACCELERATION_POSITIVE for the exponential extension")


if __name__ == "__main__":
    main()
