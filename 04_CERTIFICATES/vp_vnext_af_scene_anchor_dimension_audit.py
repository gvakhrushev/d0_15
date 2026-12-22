#!/usr/bin/env python3
"""Compare dimensions on two explicitly different carriers, Book 02 §02.15."""
from collections import Counter

from scene_history import check, zone

PARTS = tuple(Counter(zone).values())


def blocks(level):
    """Counts of binary words of length level+1 ending in 0 or 1 without 11."""
    a = b = 1
    for _ in range(level):
        a, b = a+b, a
    return a, b


def dimension(level):
    a, b = blocks(level)
    return a*a + b*b


def main():
    check(PARTS == (9, 11, 13) and blocks(3) == (5, 3), "sizes")
    check(dimension(3) == 34 and sum(PARTS) == 33, "carrier dimensions")
    check(dimension(3) - sum(PARTS) == 1 and len(blocks(3)) != len(PARTS), "excess")
    print("PASS_VNEXT_AF_SCENE_ANCHOR_DIMENSION_AUDIT  34 matrix coordinates, 33 vertices")


if __name__ == "__main__":
    main()
