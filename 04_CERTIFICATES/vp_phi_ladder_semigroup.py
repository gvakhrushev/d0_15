#!/usr/bin/env python3
"""Book 06. Exact ladder in Q(phi) and a nonintegral composition check."""
from fractions import Fraction
from math import exp, isclose, log

from golden_arithmetic import add, mul, powphi, scale, value


def main():
    unit, p, p2 = powphi(0), powphi(-1), powphi(-2)
    if add(p, p2) != unit or mul(p, p) != p2:
        raise ArithmeticError("wrong split")
    r = (Fraction(3, 2), 0)
    if add(r, mul(r, r)) == unit:
        raise ArithmeticError("3/2 passed the split")
    active, archive = unit, (0, 0)
    for n in range(17):
        if active != powphi(-n) or add(active, archive) != unit:
            raise ArithmeticError(f"ladder or conservation failed at {n}")
        if mul(active, add(powphi(n), scale(-1, unit))) != archive:
            raise ArithmeticError(f"ratio failed at {n}")
        active, archive = mul(active, p), add(archive, mul(active, p2))
    phi = value(powphi(1))

    def envelope(t):
        return 3 * exp(-t * log(phi))

    for n in range(8):
        if not isclose(envelope(n), 3 * value(powphi(-n)), rel_tol=1e-13):
            raise ArithmeticError(f"integer restriction failed at {n}")
    for s, t in ((1.3, 2.1), (0., 4.7), (-1.2, 3.4)):
        if not isclose(envelope(s+t), envelope(s) * envelope(t) / 3, rel_tol=1e-13):
            raise ArithmeticError("composition failed")
    if isclose(envelope(1), 3 * exp(-1)) or isclose(envelope(2), 2 * envelope(1) - 3):
        raise ArithmeticError("a different base or affine continuation survived")
    print("PASS_PHI_LADDER_SEMIGROUP  exact recurrence and ratio through 16 ticks")


if __name__ == "__main__":
    main()
