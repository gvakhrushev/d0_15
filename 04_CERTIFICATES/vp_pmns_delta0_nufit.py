#!/usr/bin/env python3
"""D0-PMNS-DELTA0-NUFIT-001. Compare the same three formulas to pinned intervals.

The published 1σ and 3σ intervals are separate. In particular, the atmospheric
likelihood need not be parabolic. The check below makes no joint fit.
Source links and the meaning of each selection are in 05_EXPERIMENTS/passport_pmns.md.
"""
from math import sqrt

PHI = (1 + sqrt(5)) / 2
DELTA0 = (sqrt(5) - 2) / 2
VALUES = (1/3 - 2*DELTA0**2, PHI**-5/4, 1/2 + DELTA0/2)
# Order: sin² theta12, sin² theta13, sin² theta23. The historical tolerances
# were symmetric widths specified in the project, not published uncertainties.
LEGACY = ((0.307, 0.013), (0.02195, 0.0007), (0.561, 0.020))
JUNO = ((0.3092, 0.0087), (0.3036, 0.0064))  # arXiv:2511.14593, arXiv:2609.37895v2

# Normal ordering. Each row gives best fit, minus/plus errors and both 3σ limits.
# https://www.nu-fit.org/sites/default/files/v60.tbl-parameters.pdf
# https://www.nu-fit.org/sites/default/files/v61.tbl-parameters.pdf
NUFIT = {
    "6.0 IC19 without SK": (
        (0.307, 0.011, 0.012, 0.275, 0.345),
        (0.02195, 0.00058, 0.00054, 0.02023, 0.02376),
        (0.561, 0.015, 0.012, 0.430, 0.596)),
    "6.0 IC24 with SK": (
        (0.308, 0.011, 0.012, 0.275, 0.345),
        (0.02215, 0.00058, 0.00056, 0.02030, 0.02388),
        (0.470, 0.013, 0.017, 0.435, 0.585)),
    "6.1 IC23 without SK": (
        (0.3088, 0.0066, 0.0067, 0.2893, 0.3295),
        (0.02249, 0.00057, 0.00057, 0.02070, 0.02420),
        (0.470, 0.014, 0.017, 0.432, 0.587)),
    "6.1 IC24 with SK": (
        (0.3088, 0.0066, 0.0067, 0.2893, 0.3295),
        (0.02248, 0.00059, 0.00055, 0.02064, 0.02418),
        (0.470, 0.014, 0.017, 0.435, 0.584)),
}


def compare(values, table):
    if len(values) != 3 or len(table) != 3:
        raise ValueError("three angles required")
    inside = []
    for x, (center, minus, plus, lo, hi) in zip(values, table):
        if not lo <= center-minus < center < center+plus <= hi:
            raise ValueError("inconsistent quoted intervals")
        if not lo <= x <= hi:
            raise AssertionError(f"{x} outside the published 3σ range [{lo}, {hi}]")
        inside.append(center-minus <= x <= center+plus)
    return tuple(inside)


def main():
    if not __debug__:
        raise RuntimeError("Run this certificate with assertions enabled")
    assert abs(DELTA0 - 1/(2*PHI**3)) < 1e-12
    assert all(abs(x-c) <= 3*w for x, (c, w) in zip(VALUES, LEGACY))
    print("Fixed formulas (12,13,23)", VALUES)
    for source, table in NUFIT.items():
        print(source, "inside individual 1σ intervals", compare(VALUES, table))
    print("PASS published individual 3σ ranges for these four tables")
    # Preserve the original comparison against the three fixed solar benchmarks.
    s12, _, _ = VALUES
    nf12 = LEGACY[0][0]
    for other in (0.276, 1/3, 0.345):
        assert abs(s12-nf12) < abs(other-nf12)
    assert abs(s12-1/3) > 1e-3 and abs(s12-0.276) > 1e-2
    assert all(0.300 < x < 0.311 for x in (s12, JUNO[0][0], JUNO[1][0]))
    print("JUNO solar residuals in reported error units", [abs(s12-c)/w for c, w in JUNO])
    print("PASS_PMNS_DELTA0_NUFIT")


if __name__ == "__main__":
    main()
