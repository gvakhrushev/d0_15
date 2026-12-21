#!/usr/bin/env python3
"""D0-STURMIAN-REFINEMENT-DISCHARGE-NOGO-001. Test three exact obstructions.

The archive roots are outside Q(phi). Their product and a companion matrix
are rational. The checks exclude direct eigenvalue matching, a power-law
identification and forward matrix conjugacy. More general maps are open.
"""
from fractions import Fraction as F
from math import isqrt

from golden_arithmetic import positive


def check(test, name):
    if not test:
        raise AssertionError(name)


def matmul(a, b):
    return tuple(tuple(sum(x * y for x, y in zip(row, col)) for col in zip(*b)) for row in a)


def det(a):
    return a[0][0] * a[1][1] - a[0][1] * a[1][0]


def trace(a):
    return a[0][0] + a[1][1]


def main():
    product = F(359, 160)
    check(product == F(359 * 2 * 33, 24 * 22 * 20), "Graph counts")
    disc = 480**2 - 4 * 160 * 359
    check(disc == 64 * 10, "Archive discriminant")
    # sqrt(10)=a+b*sqrt(5) implies ab=0. A rational square root of
    # an integer is integral in lowest terms. Check both cases exactly.
    check(all(isqrt(n)**2 != n for n in (5, 10, 2)), "Quadratic fields")
    check(F(3, 2)**2 - F(10, 40**2) == product, "Product of conjugate roots")
    companion = ((0, -product), (1, 3))
    check(det(companion) == product and trace(companion) == 3, "Rational realization")
    print("PASS_FIELD_DISJOINT  individual roots outside Q(phi), rational matrix and product")
    # phi < product < phi^2 = 1+phi. Strict monotonicity excludes all integer powers.
    check(positive((product, -1)) and positive((1 - product, 1)), "Golden power bracket")
    print("PASS_NO_GOLDEN_BACKFIT  phi < 359/160 < phi^2")

    S, T = ((1, 1), (1, 0)), ((0, 1), (1, -1))
    identity = ((1, 0), (0, 1))
    check((trace(S), trace(T)) == (1, -1), "Trace obstruction to similarity")
    check(det(S) == det(T) == -1, "Both reverse orientation")
    check(matmul(S, T) == matmul(T, S) == identity, "Inverse maps")
    swap = ((0, 1), (1, 0))
    check(matmul(matmul(swap, S), swap) == ((0, 1), (1, 1)), "Fibonacci relabelling")
    print("PASS_TRACE_SPLIT  opposite traces, equal determinants, S=T^-1")
    sn = tn = identity
    a, b = 2, 1
    for n in range(1, 25):
        sn, tn = matmul(sn, S), matmul(tn, T)
        # For a toral map A, |det(I-A)|=|1-tr(A)+det(A)|.
        fixes = [abs(1 - trace(x) + det(x)) for x in (sn, tn)]
        check(fixes[0] == fixes[1] == b - (0 if n % 2 else 2), f"Fixed counts at {n}")
        a, b = b, a + b
    print("PASS_PERIODIC_OFFSET  same toral fixed counts for n=1..24")
    print("PASS_STURMIAN_REFINEMENT_DISCHARGE_NOGO  three direct identifications excluded")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
