#!/usr/bin/env python3
"""Book 09 §09.03. The expanding eigenvalue and the proposed log-spacing."""
import math

from sympy import I, Matrix, Rational, exp, log, pi, simplify, sqrt


def main():
    t = Matrix([[0, 1], [1, -1]])
    phi = (1 + sqrt(5))/2
    roots = t.eigenvals()
    if t.det() != -1 or roots != {-phi: 1, phi-1: 1} or not (0 < phi-1 < 1 < phi):
        raise AssertionError("Expected one expanding and one contracting direction")
    # A logarithm with real trace cannot exponentiate to a negative determinant.
    trace_log = sum(log(z) for z in roots)
    if simplify(trace_log - I*pi) != 0 or simplify(exp(trace_log)) != t.det():
        raise AssertionError("Scalar logarithms on the principal branch")
    projected = {z: abs(z) for z in roots if abs(z) > 1}
    if projected != {-phi: phi}:
        raise AssertionError("The sign and magnitude of the expanding root are distinct")
    rate = math.log(float(phi))
    if not (0 < rate < 1 and abs(2*rate-math.log(float(phi+1))) < 1e-14):
        raise AssertionError("Incorrect dimensionless log ratio")
    print("PASS_TORAL_SPECTRUM_AND_GOLDEN_LOG", rate)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
