#!/usr/bin/env python3
"""D0-COMPACTNESS-LIMIT-001. Conditional elimination of the two angle inputs."""
from fractions import Fraction as F


def main():
    if not __debug__:
        raise RuntimeError("Run this certificate with assertions enabled.")
    # 2C = 1 - (4C-1)^2 gives C(16C-6)=0.
    slope = 4
    root = F(2*slope - 2, slope**2)
    assert root == F(3, 8)
    for c in (F(0), root):
        assert 2*c == 1 - (slope*c-1)**2
    assert slope*root-1 == F(1, 2)
    assert F(1, 3) < root < F(4, 9) < F(1, 2)
    assert 2*root != 1 - (slope*root)**2
    assert root != F(2*3-2, 3**2)
    print("The positive root is 3/8 for the specified angle equations.")
    print("PASS_GRAVASTAR_COMPACTNESS")


if __name__ == "__main__":
    main()
