#!/usr/bin/env python3
"""Book 08 §08.49. Full and conditional heat averages on one computed spectrum."""
from fractions import Fraction as F
import math

from vp_reheating_heat_trace_jump import heat, scene_spectrum


def moments(u, spectrum):
    """Shift the exponent to avoid underflow after the zero mode is removed."""
    offset = min(spectrum)
    weights = {k: m*math.exp(-u*(k-offset)) for k, m in spectrum.items()}
    total = math.fsum(weights.values())
    mean = math.fsum(k*w for k, w in weights.items())/total
    variance = math.fsum((k-mean)**2*w for k, w in weights.items())/total
    return mean, variance, weights[offset]/total


def initial(spectrum):
    return F(sum(k*m for k, m in spectrum.items()), sum(spectrum.values()))


def main():
    spectrum = scene_spectrum()
    positive = {k: m for k, m in spectrum.items() if k}
    if (initial(spectrum), initial(positive), initial({0: 33})) != (F(718, 33), F(718, 32), 0):
        raise AssertionError("Incorrect initial energy or zero mode")
    if initial({19: positive[20], 22: 10, 24: 8, 33: 2}) == initial(positive):
        raise AssertionError("Perturbed spectrum should change the initial mean")
    for u in (1e-9, .001, .01, .05, .1, .5, 1, 3, 5, 8, 10):
        energy, variance, zero_share = moments(u, spectrum)
        conditional, _, share = moments(u, positive)
        if not (0 < energy < 33 and 20 <= conditional <= 33 and variance > 0
                and abs(energy-(1-zero_share)*conditional) < 1e-12):
            raise AssertionError("Wrong energy, variance or conditioning")
        bound = math.exp(-2*u)
        if not (0 <= 1-share <= 5*bound/3 + 1e-14
                and 0 <= conditional-20 <= 13*bound/2 + 1e-14):
            raise AssertionError("Fiedler bounds violated")
        slack = 33 + 156*math.exp(-20*u) + 110*math.exp(-22*u) + 72*math.exp(-24*u)
        if abs(heat(u, spectrum)*(33-energy) - slack) > 1e-11:
            raise AssertionError("Wrong upper-bound slack")
    u, h = .1, 1e-6
    energy, variance, _ = moments(u, spectrum)
    derivative = (math.log(heat(u-h, spectrum))-math.log(heat(u+h, spectrum)))/(2*h)
    minus_slope = (moments(u-h, spectrum)[0]-moments(u+h, spectrum)[0])/(2*h)
    if not (abs(energy-derivative) < 1e-8 and abs(variance-minus_slope) < 1e-7
            and abs(moments(1e-9, spectrum)[0]-718/33) < .001
            and moments(60, spectrum)[0] < 1e-6 and moments(60, positive)[0] == 20):
        raise AssertionError("Heat derivative or limiting controls failed")
    print("PASS_REHEATING_ENERGY_BUDGET_OWNER", initial(spectrum), initial(positive))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
