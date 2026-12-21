#!/usr/bin/env python3
"""Exercise the six finite feedback checks. Each check raises on failure."""
from vp_feedback_partition_function import main as partition
from vp_finite_feedback_equation_of_state import main as pressure
from vp_internal_feedback_resolvent import main as resolvent
from vp_pressure_capacity_balance import main as balance
from vp_sde_feedback_reduction import main as derivative
from vp_terminal_feedback_modes import main as terminal


def main():
    for test in (resolvent, partition, pressure, terminal, balance, derivative):
        if test() != 0:
            raise AssertionError(f"failed {test.__module__}")
    print("PASS_FINITE_FEEDBACK_EXAMPLES")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
