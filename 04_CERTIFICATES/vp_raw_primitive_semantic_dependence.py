#!/usr/bin/env python3
"""Check the raw_self_reading_primitive_dependence table at its declared scope."""
from vp_postcore_extension_semantic_dependence import verify


def main():
    print("STRUCTURE_FIXED_BEFORE_NUMBER  Test the entire recorded relation including the diagonal.")
    verify("raw_self_reading_primitive_dependence", token="derivation")
    print("PASS_RAW_PRIMITIVE_SEMANTIC_DEPENDENCE")


if __name__ == "__main__":
    main()
