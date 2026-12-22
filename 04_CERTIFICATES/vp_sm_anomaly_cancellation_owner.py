#!/usr/bin/env python3
"""D0-SM-ANOMALY-CANCELLATION-OWNER-001. Test a fixed row on six fields."""
from sympy import Matrix, Rational, zeros

from vp_kernel_zone_split import A, SIZES
from vp_hypercharge_anomaly_variety import BL, LINEAR, Y, check, cubic, free


def main():
    check(LINEAR*Y == zeros(3, 1) and cubic(Y) == 0, "four anomaly sums")
    # Omitting a field is equivalent here to zeroing its charge.
    damaged = Y.copy()
    damaged[4] = 0
    check(cubic(damaged) == (LINEAR*damaged)[0] == -1, "missing positron")
    stray = Y.copy()
    stray[5] = Rational(1, 5)
    check((LINEAR*stray)[0] == stray[5] and cubic(stray) == stray[5]**3, "extra singlet")
    check(A.rows == A.cols == sum(SIZES) == 33, "separate vertex count")
    check(free(BL) and Matrix.hstack(Y, BL).rank() == 2, "cancellation cannot select a row")

    # Enumerate central phases as integer exponents of a primitive sixth
    # root. The positron equation forces the abelian phase to be such a root.
    weights = 6*Y
    kernel = set()
    for c in (0, 2, 4):
        for w in (0, 3):
            for t in range(6):
                phase = Matrix([c+w, -c, -c, w, 0, 0]) + t*weights
                if all(x % 6 == 0 for x in phase):
                    kernel.add((c, w, t))
    check(kernel == {(2*t % 6, 3*t % 6, t) for t in range(6)}, "Weyl phase kernel")
    print("PASS_VP_SM_ANOMALY_CANCELLATION_OWNER four sums, six central phases")


if __name__ == "__main__":
    main()
