#!/usr/bin/env python3
"""The three-shell spectrum and assigned powers leave the hierarchy open."""
from sympy import sqrt
from vp_charged_lepton_transfer_certificate import REFERENCE, RATIOS, TABLE, check_table
from vp_lepton_indirect_coefficient_owner import check_statuses
from vp_yukawa_shell_overlap_matrix import shell_overlap


def main():
    check_statuses()
    exponents = check_table(TABLE.read_text(encoding="utf-8"))
    spectrum = shell_overlap().eigenvals()
    if spectrum != {0: 1, sqrt(2): 1, -sqrt(2): 1}:
        raise AssertionError("incorrect spectrum")
    if REFERENCE in spectrum or REFERENCE in exponents or any(
            r <= 1 or r in exponents or r in spectrum for r in RATIOS[1:]):
        raise AssertionError("ratio, coefficient or spectral data confused")
    if len({abs(x) for x in spectrum}) != 2:
        raise AssertionError("magnitudes alone cannot distinguish all three shells")
    print("Physical assignment, mass coefficients and matching remain open.")
    print("PASS_LEPTON_YUKAWA_HIERARCHY_OWNER")


if __name__ == "__main__":
    main()
