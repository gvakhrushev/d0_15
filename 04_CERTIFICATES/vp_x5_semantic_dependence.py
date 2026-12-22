#!/usr/bin/env python3
"""Check the x5_semantic_dependence table at its declared scope."""
from vp_postcore_extension_semantic_dependence import COORDINATE, INPUTS, verify


def main():
    print("STRUCTURE_FIXED_BEFORE_NUMBER  Test the entire recorded relation including the diagonal.")
    verify("x5_semantic_dependence", INPUTS, COORDINATE)
    print("PASS_X5_SEMANTIC_DEPENDENCE")


if __name__ == "__main__":
    main()
