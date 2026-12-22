#!/usr/bin/env python3
"""Book 07 §07.51. Distinguish initial and horizon compactness on positive input."""
from fractions import Fraction as F


def compactness(radius, mass=F(1)):
    if mass <= 0 or radius <= 0:
        raise ValueError("Positive mass and radius required.")
    return F(mass) / radius


def main():
    if not __debug__:
        raise RuntimeError("Run this certificate with assertions enabled.")
    for mass in (F(1), F(3), F(17, 2), F(100)):
        assert compactness(2*mass, mass) == F(1, 2)
        radii = [ratio*mass for ratio in (F(8, 3), F(3), F(5, 2), F(4))]
        values = [compactness(r, mass) for r in radii]
        assert values == [F(3, 8), F(1, 3), F(2, 5), F(1, 4)]
        assert all(0 < c < F(1, 2) for c in values)
        # The input can also be parameterized by R/M. Both coordinates
        # distinguish the same sample and express the same threshold.
        for radius, c in zip(radii, values):
            assert (c <= F(3, 8)) == (radius/mass >= F(8, 3))
    print("The horizon ratio is constant. The initial ratio varies. No final radius inferred.")
    print("PASS_COMPACTNESS_DEF_FORCING")


if __name__ == "__main__":
    main()
