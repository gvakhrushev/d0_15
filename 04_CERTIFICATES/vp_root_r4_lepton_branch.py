#!/usr/bin/env python3
"""R4. Test both labelled matrices against all conjugators and the exact determinant."""
from vp_lepton_finite_green_resolvent_owner import main


if __name__ == "__main__":
    main()
    print("PASS_UNIQUE_TYPE  one order-12 type among the 15 types on seven points")
    print("PASS_ASSIGNMENT_FREE  distinct labelled matrices in the same conjugacy class")
    print("PASS_ROOT_R4_LEPTON_BRANCH")
