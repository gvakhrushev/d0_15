#!/usr/bin/env python3
"""Book 08 §08.51. Two profiles with the same assumed anchor and sign."""
from golden_arithmetic import positive, powphi
from vp_phason_wz_explicit_function import conjugate


def main():
    a, b = conjugate(powphi(-1))

    def profile(z, slope):
        return a-slope*z, b

    if profile(0, 1) != profile(0, 2) or profile(1, 1) == profile(1, 2):
        raise AssertionError("Wrong anchor or missing separation")
    for z in (0, .5, 1, 5):
        for slope in (1, 2):
            u, v = profile(z, slope)
            if not positive((-u, -v)):
                raise AssertionError("Profile changed sign")
    print("PASS_CONDITIONAL_NONUNIQUE_PROFILES")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
