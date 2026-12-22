#!/usr/bin/env python3
"""D0-GHP-GOLDEN-CAUCHY-BOUND-001. Geometric majorant only, Book 07 §07.52.

Pairs represent a+b phi, with phi^2=1+phi. Check the finite sum identity
at the stated ratio. The step estimate in any application is a hypothesis.
"""
from fractions import Fraction as F


def mul(x, y):
    a, b = x
    c, d = y
    return a*c + b*d, a*d + b*c + b*d


def sub(x, y):
    return x[0]-y[0], x[1]-y[1]


def main():
    if not __debug__:
        raise RuntimeError("Run this certificate with assertions enabled.")
    one = F(1), F(0)
    half = F(1, 2), F(0)
    inverse = F(-1), F(1)
    delta = mul(half, sub(inverse, mul(inverse, inverse)))
    assert delta == (F(-3, 2), 1)
    assert mul(delta, (2, 4)) == one  # 2 phi^3 = 2+4 phi
    assert mul(half, (2, 4)) != one
    # 8/5 < phi < 81/50, hence 1/10 < delta < 3/25.
    lower, upper = F(8, 5), F(81, 50)
    assert (2*lower-1)**2 < 5 < (2*upper-1)**2
    assert 0 < lower + delta[0] < upper + delta[0] == F(3, 25) < 1
    scale = F(7, 3), F(0)
    term, partial = scale, (0, 0)
    for _ in range(80):
        partial = (partial[0]+term[0], partial[1]+term[1])
        term = mul(term, delta)
        assert mul(sub(one, delta), partial) == sub(scale, term)
    assert F(3, 25)**40 / (1-F(3, 25)) < F(1, 10**30)
    assert F(13, 8)**80 > 1  # a ratio above one gives no decaying tail
    print("Exact sum identity in Q(phi). No distance between stages supplied.")
    print("PASS_GHP_GOLDEN_CAUCHY_BOUND")


if __name__ == "__main__":
    main()
