#!/usr/bin/env python3
"""Take the prescribed weights phi^(-3n) and fixed multiplicity 2^11."""
from fractions import Fraction as F
from math import comb

from golden_arithmetic import add, mul, positive, powphi, scale, value

MULT = 2**11
RATIO = powphi(-3)
LIMIT = scale(MULT // 2, powphi(2))  # 1 - phi^-3 = 2 phi^-2
ONE = (1, 0)


def partial(m):
    """Geometric sum through grade m with a strictly positive exact remainder."""
    tail = mul(LIMIT, powphi(-3*(m+1)))
    total = add(LIMIT, scale(-1, tail))
    if not positive(tail) or not positive(total):
        raise AssertionError(("geometric bounds", m))
    return total


def main():
    if MULT != 2048 or sum(comb(11, k) for k in range(12)) != MULT:
        raise AssertionError("multiplicity")
    if not positive(RATIO) or not positive(add(ONE, scale(-1, RATIO))):
        raise AssertionError("weight outside (0,1)")
    if abs(value(RATIO)-0.2360679) >= 1e-6:
        raise AssertionError("weight estimate")
    for r in (RATIO, (F(1, 2), 0)):
        compatible = mul(LIMIT, add(ONE, scale(-1, r))) == (MULT, 0)
        if compatible != (r == RATIO):
            raise AssertionError("geometric normalization")
    total, term = (0, 0), (MULT, 0)
    for n in range(5001):
        total = add(total, term)
        term = mul(term, RATIO)
        if n in (0, 5, 50, 500, 5000) and total != partial(n):
            raise AssertionError(("direct sum", n))
    print(f"PASS exact partial sums below {MULT}/(1−phi⁻³) ≈ {value(LIMIT):.8f}")


if __name__ == "__main__":
    main()
