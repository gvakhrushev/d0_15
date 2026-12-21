#!/usr/bin/env python3
"""D0-LEPTON-RAW-GRAPH-COEFFICIENT-OWNER-001.

Order and determinant data do not fix a labelled matrix. Test the whole
seven-point class and the two companion witnesses. The permutations are
conjugate, so this supplies no obstruction to a class-invariant observable.
"""

from itertools import permutations
from math import lcm

from vp_lepton_puiseux_uniqueness_obstruction import check_companions


def cycle_type(p):
    n = len(p)
    seen = [False] * n
    lengths = []
    for i in range(n):
        if not seen[i]:
            length = 0
            j = i
            while not seen[j]:
                seen[j] = True
                j = p[j]
                length += 1
            lengths.append(length)
    return tuple(sorted(lengths))


def main():
    order12 = [p for p in permutations(range(7)) if lcm(*cycle_type(p)) == 12]
    if len(order12) != 420 or {cycle_type(p) for p in order12} != {(3, 4)}:
        raise AssertionError("expected one cycle type with 7!/(4*3) labelled permutations")

    a = (1, 2, 3, 0, 5, 6, 4)
    b = (1, 2, 0, 4, 5, 6, 3)
    change = (3, 4, 5, 6, 0, 1, 2)
    if a == b or a not in order12 or b not in order12:
        raise AssertionError("expected two distinct labelled witnesses")
    if any(change[a[i]] != b[change[i]] for i in range(7)):
        raise AssertionError("witnesses must agree after relabelling")
    check_companions()
    print("420 permutations, one conjugacy class. The determinant fixes no labelling.")

    phi = (1 + 5**0.5) / 2
    powers = [phi**k for k in range(-2, 6)]
    gap = min(abs(3.8814328681047283 - v) for v in powers)
    if gap <= 1e-2 or min(abs(phi**2 - v) for v in powers) != 0:
        raise AssertionError("incorrect finite power comparison or positive control")
    print(f"Minimum gap from phi**k for -2 <= k <= 5 is {gap:.8f}.")
    print("A mass coefficient from other invariants is an open question.")
    print("PASS_LEPTON_RAW_GRAPH_COEFFICIENT_NOGO")


if __name__ == "__main__":
    main()
