#!/usr/bin/env python3
"""Test the assumed square-root suppression and a separate archive representation."""

import math


def bounds(eta, modes, noise, average=True):
    if not (0 <= eta and modes > 1 and average and noise > 0):
        return None
    result = tuple(eta * raw / math.sqrt(modes) for raw in (1., 0.4, 0.2))
    return result if max(result) <= noise else None


def factors(records, values):
    """One output per retained record on the supplied finite set."""
    if len(records) != len(values) or not records:
        return False
    seen = {}
    return all(seen.setdefault(key, value) == value for key, value in zip(records, values))


def main():
    example = bounds(1e-8, 1_000_000, 1e-9)
    if example is None or not math.isclose(max(example), 1e-11):
        raise ValueError("averaged signature")
    for args in [(1e-2, 1_000_000, 1e-9), (1e-8, 1_000_000, 1e-9, False),
                 (1e-8, 1_000_000, 0.), (1e-8, 1, 1e-9), (-1e-8, 100, 1e-9)]:
        if bounds(*args) is not None:
            raise ValueError(f"invalid control accepted {args}")
    # Same detector threshold, same archive input. The bound alone does
    # not require equal outputs on the two preparations.
    outputs = [bounds(eta, 4, 1.)[0] for eta in (0., 1.)]
    if factors([0, 0], outputs) or not factors([0, 1, 0], outputs + [outputs[0]]):
        raise ValueError("archive fibre test")
    print("Example peak 1e-11 <= 1e-9. Below-noise outputs can differ on one record.")
    print("PASS_DM_CLASSICALITY_GUARDRAIL")


if __name__ == "__main__":
    main()
