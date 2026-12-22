#!/usr/bin/env python3
"""D0-PHASON-THAWING-001. Convexity in the index is the claim under test."""
from golden_arithmetic import positive, powphi


def second_difference(f, n):
    return tuple(a - 2*b + c for a, b, c in zip(f(n+2), f(n+1), f(n)))


def archive(n):
    a, b = powphi(n)
    return a-1, b


def saturated(n):
    a, b = archive(-n)
    return -a, -b


def main():
    for n in range(12):
        delta = second_difference(archive, n)
        # (phi-1)^2 = phi^-2.  The saturating response has the opposite sign.
        if delta != powphi(n-2) or not positive(delta):
            raise AssertionError(f"Wrong archive second difference at {n}")
        control = second_difference(saturated, n)
        if tuple(-x for x in control) != powphi(-n-4):
            raise AssertionError(f"Wrong saturation control at {n}")
    print("PASS_ARCHIVE_CONVEXITY_AND_SATURATION_CONTROL")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
