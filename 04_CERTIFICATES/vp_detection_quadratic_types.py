#!/usr/bin/env python3
"""D0-DETECTION-QUADRATIC-001 and the open D0-P-DEGREE2-EXHAUSTION-001.

Two labels describe the chosen detector. Test the algebra and its limitation
on the same values. Book 01 §§01.6 and 01.14 separate an operational test of
the weights from counting the comparison kinds. See D0.Tower.DetectionQuadratic
and D0.Tower.NoExtensionBoundary for the corresponding Lean statements.
"""

from fractions import Fraction as F

from golden_arithmetic import add, mul, positive, powphi, scale


def main() -> int:
    one, p = powphi(0), powphi(-1)
    square, cube = mul(p, p), powphi(-3)
    if p != (-1, 1) or add(p, square) != one or cube != add(scale(2, p), (-1, 0)):
        raise AssertionError("primitive quadratic or power reduction")
    print("PASS_DETECTION_CLOSURE  p+p²=1, p³=2p−1")
    print("INPUT  ComparisonKind has constructors membership and value")

    # At every step the algebra has the same two generators. Its elements
    # can still give arbitrarily many different values (strict decrease).
    previous = one
    for k in range(1, 129):
        current = powphi(-k)
        if not positive(current) or not positive(add(previous, scale(-1, current))):
            raise AssertionError("powers must be positive and strictly decreasing")
        if previous != add(current, mul(p, current)):
            raise AssertionError("power recurrence")
        previous = current
    print("PASS_DISTINCT_POWERS  129 values including 1 in the same rank-two group")

    half = (F(1, 2), 0)
    if add(half, half) != one or p == half or add(p, cube) == one:
        raise AssertionError("different assignments of the two labels")
    print("CONTROL  two labels also permit 1/2+1/2, and p+p³ differs from 1 at p=1/φ")
    print("OPEN  deriving the physical set of comparisons")
    print("PASS_DETECTION_QUADRATIC_TYPES")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
