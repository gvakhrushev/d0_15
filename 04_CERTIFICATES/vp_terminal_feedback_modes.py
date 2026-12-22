#!/usr/bin/env python3
"""Check the declared three-part filter on a diagonal example."""
from fractions import Fraction as F


def criteria(v):
    # First and second coordinates have the same near-critical eigenvalue.
    # Only the first and third coordinates are retained by the terminal cut.
    if not any(v):
        raise ValueError("An eigenvector must be nonzero")
    values = {lam for lam, x in zip((F(99, 100), F(99, 100), F(1, 2)), v) if x}
    return {"eigenmode": len(values) == 1,
            "near_critical": all(abs(1-lam) <= F(1, 50) for lam in values),
            "terminal_projected": v[1] == 0}


def main():
    mode = {"eigenmode": True, "near_critical": True, "terminal_projected": True}
    if criteria((1, 0, 0)) != mode:
        raise AssertionError("retained near-critical mode rejected")
    for control in ((0, 1, 0), (0, 0, 1), (1, 0, 1)):
        if criteria(control) == mode:
            raise AssertionError("excluded mode was accepted")
    print("PASS_TERMINAL_FEEDBACK_MODE_CRITERION")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
