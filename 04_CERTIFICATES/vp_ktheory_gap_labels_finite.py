#!/usr/bin/env python3
"""D0-KTHEORY-GAP-MODULE-001. Exact labels for two quadratic slopes."""

from math import isqrt
from golden_arithmetic import powphi

# (a + b sqrt(d))/2. Both radicals are irrational.
GOLD = (-1, 1, 5)   # 1/phi
SILVER = (2, -1, 2)  # frequency of b under a -> aab, b -> a


def floor_multiple(m, slope):
    """Floor of m times the slope, including negative m."""
    a, b, d = slope
    root = isqrt(d * (m*b)**2)
    # For r > 0 irrational, floor(-r) = -floor(r)-1.
    return (m*a + (root if m*b >= 0 else -root-1)) // 2


def label(m, slope=GOLD):
    """Unique pair (n, m) with n + m*slope in [0, 1)."""
    return -floor_multiple(m, slope), m


def close_to_count(k, size, pair, slope):
    """|k - size*(n + m*slope)| < 2, with no rounding."""
    n, m = pair
    return all(sign*(size*n-k) + floor_multiple(sign*size*m, slope) < 2
               for sign in (-1, 1))


def main():
    # n + m/phi = (n-m) + m*phi. Compare the two letters in that basis.
    pairs = [label(m) for m in (1, -1)]
    if [(n-m, m) for n, m in pairs] != [powphi(-1), powphi(-2)]:
        raise AssertionError("Wrong letter frequencies")
    if tuple(map(sum, zip(*pairs))) != (1, 0):
        raise AssertionError("Letter frequencies must sum to one")
    for slope in (GOLD, SILVER):
        for m in range(1, 35):
            n, _ = label(m, slope)
            if label(-m, slope) != (1-n, -m):
                raise AssertionError("Opposite labels must sum to one")
        if not close_to_count(1, 10, (0, 0), slope) or close_to_count(2, 10, (0, 0), slope):
            raise AssertionError("Strict two-state tolerance changed")
        if close_to_count(3, 5, (-3, 3), slope):
            raise AssertionError("Wrong integer part accepted")
    print("PASS_KTHEORY_GAP_LABELS_FINITE")


if __name__ == "__main__":
    main()
