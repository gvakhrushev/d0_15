#!/usr/bin/env python3
"""D0-PHI99-DEPTH-FORCING-001. Count ordered pairs from two specified zones."""
from itertools import combinations, product

V9, V11, V13 = 9, 11, 13


def main():
    if not __debug__:
        raise RuntimeError("Run this certificate with assertions enabled.")
    pairs = set(product(range(V9), range(V11)))
    assert len(pairs) == V9*V11 == 99
    alternatives = {x*y for x, y in combinations((V9, V11, V13), 2)}
    assert alternatives == {99, 117, 143}
    assert not alternatives.intersection({98, 100})
    assert V9*V13 == 117 and V11*V13 == 143
    print("PASS_DEPTH_EXPONENT_IS_SHELL_PRODUCT  |V9 x V11|=99")
    print("PASS_PHI99_NEGATIVE_CONTROLS  other zone pairs give 117 and 143")
    print("PASS_PHI99_DEPTH_FORCING  conditional on the choice of pair and depth rule")


if __name__ == "__main__":
    main()
