#!/usr/bin/env python3
"""Book 08 §08.51.4. The sign of the change is distinct from the next rate."""


def regime(p_fb, p_cap):
    if p_fb > p_cap:
        return "acceleration"
    if p_fb == p_cap:
        return "unchanged"
    return "braking"


def main():
    for pressure, expected in ((3, "acceleration"), (2, "unchanged"), (1, "braking")):
        if regime(pressure, 2) != expected:
            raise AssertionError("wrong acceleration sign")

    def next_rate(rate, feedback, capacity, gain):
        return rate + gain * (feedback-capacity)

    values = [next_rate(2, 1, capacity, 1) for capacity in (1, 2, 3, 4)]
    if values != [2, 1, 0, -1]:
        raise AssertionError("balance, braking, halt and reversal must be distinct")
    print("PASS_PRESSURE_CAPACITY_BALANCE_REGIMES")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
