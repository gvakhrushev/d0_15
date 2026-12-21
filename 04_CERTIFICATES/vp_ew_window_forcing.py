#!/usr/bin/env python3
"""D0-EW-WINDOW-FORCING-001. First denominator for a fixed ratio tolerance.

The proof for arbitrary natural numerators is in Geometry/PhaseReturnBranchCount.lean.
Here the rational search uses both endpoints of Mathlib's pi_gt_d20 and pi_lt_d20.
"""
from fractions import Fraction as Q

from vp_v1143_forced_return_windows_capacity import main as windows


def main():
    window = windows()["second_return"]
    q, m = window["qEW"], window["mEW"]
    tolerance = Q(1, 10**6)
    lo = 2*Q("3.14159265358979323846")
    hi = 2*Q("3.14159265358979323847")
    hits, earlier = [], []
    for d in range(1, m+1):
        n = round(d*lo)
        if n != round(d*hi):
            raise AssertionError("The enclosure does not resolve the nearest integer")
        candidate = Q(n, d)
        low_error = max(lo-candidate, candidate-hi, 0)
        high_error = max(abs(candidate-lo), abs(candidate-hi))
        if low_error < tolerance <= high_error:
            raise AssertionError("Unresolved tolerance")
        if high_error < tolerance:
            hits.append((n, d))
        if d < m:
            earlier.append((low_error, high_error, n, d))
    best, runner_up, *_ = sorted(earlier)
    if best[2:] != (377, 60) or best[1] >= runner_up[0] or best[0] <= Q(1, 10**4):
        raise AssertionError("The best earlier ratio was not isolated")
    if hits != [(710, 113)] or hits != [(q, m)] or q-m*hi <= tolerance:
        raise AssertionError("Check the distinction between ratio and displacement")
    print("PASS_EW_WINDOW_FORCING", hits, "best earlier", best[2:])


if __name__ == "__main__":
    main()
