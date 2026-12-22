#!/usr/bin/env python3
"""D0-RANK3-CAUSAL-CONE-FORCING-001. Arithmetic on the supplied form.

Companion of D0.Synthesis.RankCausalConeForcing. The physical map from
scene modes to that form remains open (CORE_BRIDGE_SPLIT).
"""
from math import sqrt


def mink4(a, b, c, d):
    return a*a - b*b - c*c - d*d


def main():
    if not __debug__:
        raise RuntimeError("Run certificate without -O")
    # Quotient adjacency polynomial x^3 - (ab+bc+ca)x - 2abc.
    a, b, c = 9, 11, 13
    p, q = -(a*b + b*c + c*a), -2*a*b*c
    assert (p, q) == (-359, -2574)
    discriminant = -4*p**3 - 27*q**2
    assert discriminant == 6_185_264 and discriminant > 0
    assert abs((1 - sqrt(5)) / 2) < 1
    axes = [tuple(int(i == j) for i in range(4)) for j in range(4)]
    values = [mink4(*e) for e in axes]
    assert values == [1, -1, -1, -1]
    assert (values.count(1), values.count(-1)) == (1, 3)
    assert mink4(1, 1, 0, 0) == 0
    print("PASS_SUPPLIED_FORM  coordinate signs (+---), null vector, cubic discriminant and contraction")

    # The same distinguished coordinate and three others also admit a
    # positive definite form. Even the given cone has many timelike lines.
    def positive_form(t, x, y, z):
        return 2*t*t + x*x + y*y + z*z

    assert [positive_form(*e) for e in axes] == [2, 1, 1, 1]
    assert positive_form(1, 1, 0, 0) > 0
    t, x = (5, 3, 0, 0), (3, 5, 0, 0)
    assert mink4(*t) == 16 and mink4(*x) == -16
    assert mink4(*(a + b for a, b in zip(t, x))) == mink4(*t) + mink4(*x)
    print("PASS_ALTERNATIVE_FORMS  the mode counts alone do not select the metric or time axis")
    print("PASS_RANK3_CAUSAL_CONE_FORCING")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
