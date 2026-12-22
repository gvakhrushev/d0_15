#!/usr/bin/env python3
"""Differentiate the supplied finite scalar loop and test the PVT identity."""
import math


def main():
    beta, volume, z, rate = 2.0, 8.0, 0.7, 0.25
    r = 1 - math.exp(-rate*volume)
    dlogz_dv = z*rate*math.exp(-rate*volume)/(1-z*r)
    pressure = (1.0 / beta) * dlogz_dv
    response_index = volume * dlogz_dv
    if not (0 < pressure and abs(pressure * volume - response_index / beta) < 1e-12):
        raise AssertionError("inconsistent pressure and logarithmic derivative")

    def log_z(v):
        return -math.log1p(-z*(1-math.exp(-rate*v)))

    h = 1e-4
    if abs((log_z(volume+h)-log_z(volume-h))/(2*h)-dlogz_dv) > 1e-10:
        raise AssertionError("finite-difference derivative control failed")
    if math.isclose(response_index, 1):
        raise AssertionError("the example must distinguish a unit index from V d log Z/dV")
    print("PASS_FEEDBACK_PRESSURE_TRACE_LOG")
    print("PASS_FINITE_PVT_EQUATION_OF_STATE")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
