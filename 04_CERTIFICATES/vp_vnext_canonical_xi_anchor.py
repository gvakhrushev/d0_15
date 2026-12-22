#!/usr/bin/env python3
"""Test two necessary conditions for the proposed part- and band-preserving map."""
from scene_history import check
from vp_vnext_af_d0_spectral_invariant_comparison import profiles
from vp_vnext_af_one_dimensional_reduction_classification import PARTS, reduced_parts


def matches(left, right):
    return sorted(left) == sorted(right)


def main():
    for x, y in ((reduced_parts(), PARTS), profiles()):
        check(sum(x) == sum(y) == 33 and not matches(x, y), "match by total only")
        check(matches(x, reversed(x)), "pure relabelling must pass")
    print("PASS_VNEXT_CANONICAL_XI_ANCHOR  both necessary conditions fail")


if __name__ == "__main__":
    main()
