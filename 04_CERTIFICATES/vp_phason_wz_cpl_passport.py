#!/usr/bin/env python3
"""Check that the chosen internal ratio and a synthetic CPL curve are separate."""
from vp_phason_wz_explicit_function import ratio


def compare(n, *, z, w0, wa):
    return ratio(n), w0+wa*z/(1+z)


def main():
    first, a = compare(2, z=.5, w0=-1, wa=0)
    second, b = compare(2, z=.7, w0=-.95, wa=-.3)
    if a == b or first != second or first != (1, 0) or ratio(3) == first:
        raise AssertionError("CPL and window controls failed")
    for key in ("z", "w0", "wa"):
        try:
            ratio(2, **{key: 1})
        except TypeError:
            continue
        raise AssertionError(f"Unexpected survey argument {key}")
    print("PASS_SYNTHETIC_CPL_BOUNDARY")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
