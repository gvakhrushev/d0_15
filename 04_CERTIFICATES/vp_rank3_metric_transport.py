#!/usr/bin/env python3
"""D0-RANK3-METRIC-TRANSPORT-001. Book 07 §07.51.3, weighted adjacency."""
import sympy as sp

from vp_rank3_cubic_symmetric_functions import quotient


def main():
    a, b, c = parts = sp.symbols("a b c", positive=True)
    raw = quotient(parts)
    gram = sp.diag(*parts)
    v = sp.Matrix([sp.sqrt(n) for n in parts])
    scale = sp.diag(*v)
    symmetric = v*v.T - gram
    if gram*raw != raw.T*gram or scale**2 != gram or scale*raw != symmetric*scale:
        raise AssertionError("Weighted symmetry or change of coordinates failed")

    scene = raw.subs({a: 9, b: 11, c: 13})
    if scene == scene.T or scene.charpoly() == quotient((9, 11, 12)).charpoly():
        raise AssertionError("Lost the distinction between quotients")
    # One root in each open interval. Three disjoint intervals exhaust the cubic.
    poly = scene.charpoly()
    radius = sp.Rational(1, 20000)
    for printed in ("-12.0791", "-9.7583", "21.8374"):
        centre = sp.Rational(printed)
        left, right = centre - radius, centre + radius
        if poly.eval(left) * poly.eval(right) >= 0:
            raise AssertionError(f"Root outside the rounding interval for {printed}")
        print(f"{left} < root < {right}")
    print("PASS_RANK3_METRIC_TRANSPORT")


if __name__ == "__main__":
    main()
