#!/usr/bin/env python3
"""D0-GRAVASTAR-FORMATION-BRIDGE-001. Static junction examples only.

The formation calculation (https://arxiv.org/abs/2509.15302v2) constrains
initial compactness. It does not prescribe M/R=3/8 for a final reflector.
"""
from fractions import Fraction as F


def static_test(mass, radius, core_scale):
    outer = 1 - 2*mass/radius
    inner = 1 - (radius/core_scale)**2
    return outer, inner, 0 < outer < inner


def main():
    if not __debug__:
        raise RuntimeError("Run this certificate with assertions enabled.")
    mass, radius, core = F(1), F(8, 3), F(4)
    assert static_test(mass, radius, core) == (F(1, 4), F(5, 9), True)
    assert not static_test(mass, F(2), core)[2]
    assert not static_test(mass, radius, radius)[2]
    # Being outside 2M and below the core scale alone is insufficient.
    outer, inner, accepted = static_test(mass, radius, F(3))
    assert 0 < inner < outer and not accepted
    # The same static inequalities also admit a different compactness.
    assert static_test(mass, F(3), core)[2] and mass/F(3) != F(3, 8)
    print("Static lapse and shell-sign checks only. No collapse trajectory integrated.")
    print("PASS_GRAVASTAR_OS_ARREST")


if __name__ == "__main__":
    main()
