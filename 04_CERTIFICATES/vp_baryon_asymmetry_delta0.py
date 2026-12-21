#!/usr/bin/env python3
"""D0-BARYON-ASYMMETRY-DELTA0-001. Test an additive coordinate on a chosen cycle."""
from fractions import Fraction as F

from golden_arithmetic import powphi, scale, value


def cycle(zones):
    return tuple(zip(zones, zones[1:] + zones[:1]))


def main():
    delta = scale(F(1, 2), powphi(-3))
    if delta != (F(-3, 2), 1) or abs(value(delta) - 0.1180339887) >= 1e-9:
        raise AssertionError("wrong seam unit")

    def coordinate(edges, weight=lambda origin: 1):
        return scale(sum(weight(i) for i, _ in edges), delta)

    zones = (9, 11, 13)
    edges = cycle(zones)
    if edges != ((9, 11), (11, 13), (13, 9)):
        raise AssertionError(edges)
    target = coordinate(edges)
    if target != (F(-9, 2), 3):
        raise AssertionError(target)
    for changed in (zones[:2], zones + (15,)):
        alternative = cycle(changed)
        if len(alternative) != len(changed) or coordinate(alternative) == target:
            raise AssertionError(alternative)

    # The total cannot distinguish a different orientation or unequal
    # weights proportional to zone sizes with the same mean.
    weights = {i: F(len(zones) * i, sum(zones)) for i in zones}
    if len(set(weights.values())) != 3 or coordinate(edges, weights.get) != target:
        raise AssertionError(weights)
    if cycle(zones[::-1]) == edges or coordinate(cycle(zones[::-1])) != target:
        raise AssertionError("reversal control")
    for values in ((1, 1, 2), (F(1, 2), 1, 1)):
        if coordinate(edges, dict(zip(zones, values)).get) == target:
            raise AssertionError(values)
    if abs(value(target) - 6.1e-10) <= 0.1:
        raise AssertionError("unexpected overlap with the legacy comparison")
    print(f"Internal coordinate {value(target):.10f}. Equal totals for unit and size weights.")
    print("PASS_BARYON_ASYMMETRY_DELTA0")


if __name__ == "__main__":
    main()
