#!/usr/bin/env python3
"""An affine change of four band values cannot produce five distinct values."""
from scene_history import check
from vp_vnext_af_d0_spectral_invariant_comparison import profiles


def main():
    af, scene = profiles()
    check(sum(af) == sum(scene) == 33 and len(af) < len(scene), "band count")
    # Nonzero scaling is injective, and zero scaling merges all bands.
    for scale in (-1, 0, 3):
        labels = {scale*i+7 for i in range(len(af))}
        check(len(labels) == (len(af) if scale else 1), "affine control")
    print("PASS_VNEXT_JOINT_DIRAC_SCALE_SELECTION  this comparison selects no scale")


if __name__ == "__main__":
    main()
