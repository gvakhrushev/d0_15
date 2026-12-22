#!/usr/bin/env python3
"""Book 08 §08.49. Check the finite precursor and report the missing physical map."""
from vp_reheating_energy_budget_owner import main as verify_input


def main():
    if verify_input() != 0:
        raise AssertionError("Invalid spectral input")
    print("SKIP_PHYSICAL_REHEATING_RATE_REQUIRED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
