#!/usr/bin/env python3
"""D0-H0-EVOLVING-W-001. The convexity test has no redshift observable."""
from vp_phason_thawing import main as check_convexity


def main():
    if check_convexity() != 0:
        raise AssertionError("Archive convexity check failed")
    print("SKIP_H0_EVOLVING_W_EXTERNAL_DATA_REQUIRED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
