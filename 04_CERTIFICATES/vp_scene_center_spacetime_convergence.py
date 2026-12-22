#!/usr/bin/env python3
"""Compare the middle capacity and fifth return (legacy Book 01 label)."""
from itertools import product
from math import isqrt

from window_forcing_check import admissible_levels, check, lucas


def matpow2x2(matrix, n):
    (e, f), (g, h) = matrix
    a, b, c, d = 1, 0, 0, 1
    for _ in range(n):
        a, b, c, d = a*e + b*g, a*f + b*h, c*e + d*g, c*f + d*h
    return a, b, c, d


def golden_power(n):
    # (u + v phi) phi = v + (u + v) phi.
    u, v = 1, 0
    for _ in range(n):
        u, v = v, u + v
    return 2*u + v, v  # numerator coefficients in (a + b sqrt(5)) / 2


def main():
    dyad = (0, 1)
    roles = list(product(dyad, repeat=2))
    octet = list(product(roles, (-1, 1)))
    base = len(octet) + 1
    middle = base + len(dyad)
    last = base + len(roles)
    T = ((0, 1), (1, -1))
    a, b, c, d = matpow2x2(T, 1)
    check((a + d, a*d - b*c) == (-1, -1), "trace and determinant of T")
    for n in range(8):
        a, b, c, d = matpow2x2(T, n)
        check(a + d == (-1)**n * lucas(n), ("signed trace", n))
        check(a*d - b*c == (-1)**n, ("orientation", n))
    a, b, c, d = matpow2x2(T, 5)
    fixed_count = abs((a - 1)*(d - 1) - b*c)
    u, v = golden_power(5)
    # Exact floor of phi^5 + 1/2, followed by 0 < phi^5 - rounded < 1/2.
    rounded = (u + 1 + isqrt(5*v*v)) // 2
    gap = 2*rounded - u
    check(v > 0 and gap >= 0 and gap**2 < 5*v*v < (gap + 1)**2, "rounding")
    counts = (middle, lucas(5), rounded, abs(a + d), fixed_count)
    check(set(counts) == {11}, counts)
    check(list(admissible_levels(base, last)) == [5], "capacity window")
    check(next(n for n in range(1, 8, 2) if lucas(n) > len(octet)) == 5, "odd return")
    check((base, middle, last) == (middle - 2, 11, middle + 2), "half width")
    print(f"PASS_SCENE_CENTER_SPACETIME_CONVERGENCE {counts}. "
          "These are related counts. Independence and physical selection require evidence.")


if __name__ == "__main__":
    main()
