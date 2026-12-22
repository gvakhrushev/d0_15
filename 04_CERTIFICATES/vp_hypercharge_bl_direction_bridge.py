#!/usr/bin/env python3
"""D0-HYPERCHARGE-BL-DIRECTION-BRIDGE-001. What localization can imply."""

from sympy import Matrix, eye, symbols, zeros

from vp_hypercharge_anomaly_variety import BL, Y, charges, check, free
from vp_kernel_zone_split import A, N, SUMS


def main():
    a, b, t = symbols("a b t")
    combo = a*Y + b*BL
    check(free(combo) and combo[5] == b, "wrong charge or anomaly")
    check([i for i in range(6) if Y[i] == 0 and BL[i] != 0] == [5], "sixth coordinate")
    # Neutrality alone does not select a branch outside span(Y,B-L).
    for other in (charges(0, 1, 0), charges(1, 3, 3)):
        check(free(other) and other[5] == 0 and Matrix.hstack(Y, BL, other).rank() == 3,
              "lost another neutral line")
    check(free(charges(0, t, 0)), "exceptional line")

    e = eye(N)
    v = e[:, 0] - e[:, 1]
    check(A*v == zeros(N, 1) and SUMS*v == zeros(3, 1), "kernel vector")
    check(v[0] == 1 and v.dot(v) == 2, "point readout and invariant squared norm see the kernel")
    check(1 + (SUMS*v)[0] != 0, "readout must vanish at zero")
    w = e[:, 9]
    check((SUMS*w)[0] == 0 and A*w != zeros(N, 1), "neutrality need not imply localization")
    print("PASS_HYPERCHARGE_BL_DIRECTION_BRIDGE on the chosen plane neutrality fixes b = 0")


if __name__ == "__main__":
    main()
