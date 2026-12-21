#!/usr/bin/env python3
"""D0-BARE-GRAPH-DECIMAL-NOGO-001. Exclude exactly eight proposed values.

A finite decimal is rational. Neither a finite comparison nor proximity
to the fourth root of a measured ratio determines how it was obtained.
"""

from sympy import Rational, sqrt


def main():
    phi = (1 + sqrt(5)) / 2
    r_mu = Rational("3.8814328681047283")
    candidates = {
        "2 phi": 2 * phi, "phi^2": phi**2, "phi^3": phi**3, "phi^2+1": phi**2 + 1,
        "L4/phi": 7 / phi, "206/53": Rational(206, 53),
        "10/2.718": 10 / Rational("2.718"), "3/phi+3": 3 / phi + 3,
    }
    def nearest(x):
        return min((abs(x - v), k) for k, v in candidates.items())

    gap, name = nearest(r_mu)
    if gap <= Rational(1, 1000) or nearest(2 * phi)[0] != 0:
        raise AssertionError("failed finite separation or positive control")
    print(f"Nearest of eight expressions is {name}, gap {float(gap):.8g}.")
    datum = Rational("206.7682830")
    difference = abs(datum**Rational(1, 4) - r_mu)
    if not Rational(8, 100) < difference < Rational(1, 10):
        raise AssertionError("incorrect fourth-root comparison")
    print(f"External fourth-root difference {float(difference):.8g}. Origin remains open.")
    print("PASS_BARE_GRAPH_DECIMAL_NOGO")


if __name__ == "__main__":
    main()
