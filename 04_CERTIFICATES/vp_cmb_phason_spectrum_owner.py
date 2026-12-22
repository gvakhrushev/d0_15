#!/usr/bin/env python3
"""Book 08 §08.49. Check the finite precursor and report the missing physical map."""
from vp_cmb_ns_laplacian_ids import main as verify_input


def main():
    if verify_input() != 0:
        raise AssertionError("Invalid spectral input")
    print("SKIP_CMB_SPECTRAL_TRANSFER_REQUIRED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
