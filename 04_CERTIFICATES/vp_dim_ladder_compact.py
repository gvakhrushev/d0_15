#!/usr/bin/env python3
"""D0-DIM-LADDER-COMPACT-001. Exact samples for the integer-exponent theorem."""
from fractions import Fraction as F

from golden_arithmetic import mul, powphi, scale


def main():
    delta = (F(-3, 2), F(1))
    gap = scale(2, delta)
    if gap != powphi(-3) or gap != (-3, 2):
        raise AssertionError("binary gap")
    for d in range(-32, 33):
        quantum = mul(gap, powphi(d - 1))
        if quantum != powphi(d - 4) or (quantum == (1, 0)) != (d == 4):
            raise AssertionError((d, quantum))

    powers = [(1, 0)]
    for _ in range(34):
        powers.append(mul(powers[-1], delta))
    for n, (a, b, c) in enumerate(zip(powers, powers[1:], powers[2:])):
        if mul(a, c) != mul(b, b):
            raise AssertionError(n)
    print("Q(d) = phi^(d-4) for -32..32, binary gap and 33 cascade checks")
    print("PASS_DIM_LADDER_COMPACT")


if __name__ == "__main__":
    main()
