#!/usr/bin/env python3
"""Book 08 §08.51. Exact finite-window ratios and their real interpolation."""
from fractions import Fraction as F
import math

from golden_arithmetic import mul, positive, powphi, value
from vp_phason_thawing import archive


def sub(x, y):
    return x[0]-y[0], x[1]-y[1]


def conjugate(x):
    return x[0]+x[1], -x[1]


def ratio(n):
    if not isinstance(n, int) or n < 1:
        raise ValueError("A positive integer window is required")
    x = archive(n)
    y = sub(archive(n+1), x)
    norm, b = mul(x, conjugate(x))
    if not positive(x) or y != powphi(n-1) or b or not norm:
        raise AssertionError("Wrong energy, increment or norm")
    return tuple(v/norm for v in mul(y, conjugate(x)))


def envelope(s):
    if s <= 0:
        raise ValueError("A positive time is required")
    phi = value(powphi(1))
    return -1/(phi*math.expm1(-s*math.log(phi)))


def main():
    if archive(0) != (0, 0) or ratio(1) != powphi(1) or ratio(2) != (F(1), F(0)):
        raise AssertionError("Pole or initial ratios changed")
    try:
        ratio(0)
    except ValueError:
        pass
    else:
        raise AssertionError("Zero-energy input accepted")
    for n in range(1, 33):
        w = ratio(n)
        if not (positive(archive(n)) and positive(sub(w, ratio(n+1))) and positive(sub(w, powphi(-1)))
                and mul(w, archive(n)) == powphi(n-1)
                and abs(value(w)-envelope(n)) < 1e-12
                and envelope(n) > envelope(n+.5) > envelope(n+1)):
            raise AssertionError(f"Wrong quotient or interpolation at n={n}")
    if (abs(envelope(60)-value(powphi(-1))) > 1e-9
            or ratio(2) in (archive(2), powphi(1))):
        raise AssertionError("Asymptotic or role control failed")
    print("PASS_FINITE_ARCHIVE_RATIO_AND_INTERPOLATION", ratio(1), ratio(2), ratio(3))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
