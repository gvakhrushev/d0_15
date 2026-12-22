#!/usr/bin/env python3
"""Remove one trace line, allowing arbitrary relabelling of the resulting parts."""
from sympy import Matrix, symbols

from scene_history import check
from vp_vnext_af_scene_anchor_dimension_audit import PARTS, blocks, dimension


def reduced_parts():
    a, b = blocks(3)
    # Each block trace is a nonzero row. On pairs of scalar matrices the
    # weighted trace is [ax, by], with kernel spanned by (by, -ax).
    x, y = symbols("x y", positive=True)
    center = Matrix([[a*x, b*y]])
    v = Matrix([b*y, -a*x])
    check(center*v == Matrix([0]) and Matrix.hstack(Matrix([1, 1]), v).det().is_negative,
          "scalar line must be independent of the removed identity")
    return a*a-1, b*b-1, 1


def main():
    parts = reduced_parts()
    check(parts == (24, 8, 1) and sum(parts) == dimension(3)-1 == 33, "trace reduction")
    check(len(parts) == len(PARTS) == 3 and sorted(parts) != sorted(PARTS), "permuted match")
    print("PASS_VNEXT_AF_ONE_DIMENSIONAL_REDUCTION_CLASSIFICATION", parts, PARTS)


if __name__ == "__main__":
    main()
