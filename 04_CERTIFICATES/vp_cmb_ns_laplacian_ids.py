#!/usr/bin/env python3
"""Book 08 §08.49. Exact rational proxies and their dependence on scale and weights."""
from fractions import Fraction as F
from itertools import accumulate

from vp_reheating_heat_trace_jump import scene_spectrum


def tilt(k, weights):
    if k <= 0 or not weights or min(weights.values()) <= 0:
        raise ValueError("Positive evaluation point and weights required")
    power = sum(F(w, k*k+lam) for lam, w in weights.items())
    slope = sum(F(-2*k*w, (k*k+lam)**2) for lam, w in weights.items())
    return power, k*slope/power


def main():
    full = scene_spectrum()
    ids = [F(n, sum(full.values())) for n in accumulate(full.values())]
    if ids != [F(i, 33) for i in (1, 13, 23, 31, 33)]:
        raise AssertionError("Incorrect cumulative spectral weights")
    if (tilt(1, full) != (F(163196, 68425), F(-29795504237, 33500058900))
            or tilt(2, full) != (F(19857, 13468), F(-119488232, 200575557))):
        raise AssertionError("Wrong full-spectrum proxy")
    positive = {lam: m for lam, m in full.items() if lam}
    if min(positive) != 20 or positive[20] != 12 or min(scene_spectrum((9, 10, 13)).keys()-{0}) == 20:
        # The smallest degree is the sum of the two smallest parts.
        raise AssertionError("Wrong Fiedler value or size control")
    weights = (positive, dict(zip(positive, (12, 5, 2, 1))), dict(zip(positive, (2, 4, 8, 12))))
    at_one = [tilt(1, w)[1] for w in weights]
    if len(set(at_one)) != 3 or tilt(2, positive)[1] == at_one[0] or tilt(1, full)[1] == at_one[0]:
        raise AssertionError("Scale, weight or zero-mode control failed")
    if tilt(1, {k: 2*m for k, m in positive.items()})[1] != at_one[0]:
        raise AssertionError("Common weight changed the logarithmic slope")
    if scene_spectrum((1, 1, 1)) != {0: 1, 3: 2}:
        raise AssertionError("Three-site control failed")
    print("PASS_CMB_NS_LAPLACIAN_IDS", *at_one)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
