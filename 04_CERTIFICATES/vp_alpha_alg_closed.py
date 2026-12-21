#!/usr/bin/env python3
"""Evaluate the specified polynomial in Q(phi), independently of any measured coupling."""
from fractions import Fraction as F

from golden_arithmetic import add, mul, positive, powphi, scale, value

ALG = (F(159739, 5), F(-294902, 15))


def polynomial(u, quadratic=(F(12288, 5), 0), linear=F(1, 3)):
    return mul(u, add(mul(quadratic, u), (linear, 0)))


def main():
    u = powphi(-3)
    x = polynomial(u)
    if x != ALG:
        raise AssertionError(x)
    # Bound the difference from the displayed decimal using exact signs.
    delta = add(x, (-F("137.036043"), 0))
    if not all(positive(add((F("0.0000005"), 0), scale(sign, delta))) for sign in (-1, 1)):
        raise AssertionError("rounding to six decimal places")
    if polynomial(u, linear=F(1, 2)) == x or polynomial(u, quadratic=(2048, 0)) == x:
        raise AssertionError("accepted a changed coefficient")
    print(f"PASS_ALPHA_ALG_EXACT {x} ≈ {value(x):.6f}")
    print("PASS_ALPHA_ALG_CLOSED")


if __name__ == "__main__":
    main()
