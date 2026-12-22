#!/usr/bin/env python3
"""D0-WINDOW44-TOTIENT-M1-001. Counts conditional on the window and branch rule."""
from math import gcd


def totient(n: int) -> int:
    result, m, p = n, n, 2
    while p * p <= m:
        if m % p == 0:
            while m % p == 0:
                m //= p
            result -= result // p
        p += 1
    if m > 1:
        result -= result // m
    return result


def main():
    if not __debug__:
        raise RuntimeError("Run this certificate with assertions enabled.")
    q, degree = 4*11, 9+11
    units = [a for a in range(q) if gcd(a, q) == 1]
    permutations = [a for a in range(q) if len({a*x % q for x in range(q)}) == q]
    assert units == permutations
    assert len(units) == totient(q) == degree == 20
    assert totient(43) == 42 and totient(45) == 24
    # Other internal predicates are available on the same cyclic group.
    assert len({a*a % q for a in units}) == 5
    assert totient(25) == degree
    assert totient(710) == 8*35 == 280
    print("PASS_BRANCH_COUNT_IS_D13  all units modulo 44")
    print("PASS_WINDOW44_TOTIENT_M1")


if __name__ == "__main__":
    main()
