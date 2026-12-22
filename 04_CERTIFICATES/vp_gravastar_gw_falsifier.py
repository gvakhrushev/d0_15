#!/usr/bin/env python3
"""D0-GRAVASTAR-GW-FALSIFIER-001. Light travel in a chosen exterior cavity.

The reflecting surface is an extra assumption. An upper bound on the
initial stellar compactness does not select a final reflecting radius.
"""
import math


def r_star(radius, mass):
    if not (mass > 0 and radius > 2*mass):
        raise ValueError("Only the exterior coordinate is used.")
    return radius + 2*mass*math.log(radius/(2*mass) - 1)


def delay(mass, radius):
    if radius > 3*mass:
        raise ValueError("Surface outside the assumed cavity.")
    return 2*(r_star(3*mass, mass)-r_star(radius, mass))


def main():
    if not __debug__:
        raise RuntimeError("Run this certificate with assertions enabled.")
    target = 2/3 + 4*math.log(3/2)
    for mass in (0.5, 1, 3, 17):
        radius = 8*mass/3
        assert 2*mass < radius < 3*mass
        assert math.isclose(delay(mass, radius)/mass, target, rel_tol=1e-13)
        assert delay(mass, 3*mass) == 0
        assert delay(mass, 2.5*mass) > delay(mass, radius)
        for invalid in (2*mass, 4*mass):
            try:
                delay(mass, invalid)
            except ValueError:
                continue
            raise AssertionError("Invalid radius accepted.")
    print(f"Assumed reflecting surface R/M=8/3, round-trip delay/M={target:.12g}")
    print("PASS_GRAVASTAR_GW_FALSIFIER")


if __name__ == "__main__":
    main()
