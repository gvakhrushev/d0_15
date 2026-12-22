#!/usr/bin/env python3
"""Book 08 §08.51. The internal coordinate and two different endpoint limits."""
from golden_arithmetic import mul, positive, powphi
from vp_phason_thawing import archive
from vp_phason_wz_explicit_function import envelope, ratio, sub


def main():
    for n in range(1, 17):
        z = archive(n)
        if not positive(sub(z, archive(n-1))):
            raise AssertionError("The chosen coordinate must increase")
        # phi z w = 1+z in the proposed coordinate.
        if mul(powphi(1), mul(z, ratio(n))) != powphi(n):
            raise AssertionError("Wrong change of variable")
    small = [envelope(x) for x in (.5, .2, .1, .05)]
    if not (all(a < b for a, b in zip(small, small[1:])) and small[-1] > 10
            and positive(sub(ratio(1), powphi(-1))) and archive(1) != powphi(0)):
        raise AssertionError("Wrong endpoint or coordinate control")
    print("PASS_ARCHIVE_COORDINATE_AND_ENDPOINTS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
