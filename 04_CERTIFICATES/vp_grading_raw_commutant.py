#!/usr/bin/env python3
"""Match the block dimensions to the action on ordered pairs."""
from scene_history import check
from vp_raw_self_reading_actual_aut_group import lean
from vp_root_r1_representation_reconstruction import decomposition


def main():
    print("STRUCTURE_FIXED_BEFORE_NUMBER  Check how the dimension splits into blocks.")
    mult, _ = decomposition()
    dims = [m*m for m in mult]
    check(dims == [9,1,1,1] and sum(dims) == 12, "block dimensions")
    src = lean("D0.Extensions.RawCommutantWedderburn")
    check("blockDims.head! = diagonalClasses ^ 2" in src and "pair_class_image" in src and "isotypes.map Prod.fst" in src, "Lean block link")
    alternative = [4,4,4]
    check(sum(alternative) == sum(dims) and alternative != dims, "dimension control")
    print("FAIL_DIMENSION_ALONE_REJECTED  M2 + M2 + M2 has the same total dimension")
    print("PASS_GRADING_RAW_COMMUTANT")


if __name__ == "__main__":
    main()
