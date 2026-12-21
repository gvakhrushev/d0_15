#!/usr/bin/env python3
"""D0-PHASON-FORCING-001. Exact finite words in the chosen golden projection."""
from fractions import Fraction as F
from math import isqrt


def height(k, rho):
    """floor(k*(3-sqrt(5))/2 + rho), for k >= 0 and rational rho."""
    p, q = rho.numerator, rho.denominator
    # For k>0 the subtracted radical is irrational. Round it upward
    # before integer division to preserve the floor of the difference.
    radical = isqrt(5*(k*q)**2) + int(k > 0)
    return (3*k*q + 2*p - radical)//(2*q)


def cut_word(rho, n):
    positions = [height(k, rho) for k in range(n+1)]
    return tuple(b-a for a, b in zip(positions, positions[1:]))


def factors(word, k):
    return {word[i:i+k] for i in range(len(word)-k+1)}


def main():
    n = 400
    shifts = [F(0), F(31, 100), F(67, 100), F(1, 2)]
    words = [cut_word(rho, n) for rho in shifts]
    if len(set(words)) != len(shifts) or any(set(w) != {0, 1} for w in words):
        raise AssertionError("Expected distinct binary words")
    for k in range(1, 9):
        language = factors(words[0], k)
        if len(language) != k+1 or any(factors(w, k) != language for w in words[1:]):
            raise AssertionError(f"Length-{k} factor sets differ or are incomplete")
    periodic = tuple(2*(k+1)//5 - 2*k//5 for k in range(n))
    if len(factors(periodic, 5)) != 5 or factors(periodic, 5) == factors(words[0], 5):
        raise AssertionError("Rational-slope control failed")
    counts = [sum(w) for w in words]
    if max(counts)-min(counts) > 1 or any(w[:n-p] == w[p:] for w in words for p in range(1, 120)):
        raise AssertionError("Count discrepancy or short period")
    # Equal factor sets can have unequal costs for a tagged cell.
    if {w[0] for w in words} != {0, 1}:
        raise AssertionError("Missing tagged-cell counterexample")
    print("PASS_FINITE_FACTOR_SETS_AND_COUNTS", counts)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
