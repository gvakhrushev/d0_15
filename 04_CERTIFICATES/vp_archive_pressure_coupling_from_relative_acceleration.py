#!/usr/bin/env python3
"""D0-IM-COSMO-002. Test the pressure-increment law at fixed scale and offset."""
from fractions import Fraction as F

from golden_arithmetic import positive
from vp_phason_thawing import archive, second_difference
from vp_phason_wz_explicit_function import sub
from vp_relative_archive_acceleration_cosmology_bridge import check_recurrence


def pressure(n, scale=1, offset=0):
    a, b = sub(archive(n+1), archive(n))
    return scale*a + offset, scale*b


def main():
    check_recurrence(-1)
    for n in range(19):
        delta = second_difference(archive, n)
        for scale in (-1, 0, F(1, 3), 1, 2):
            for offset in (0, 1):
                inc = sub(pressure(n+1, scale, offset), pressure(n, scale, offset))
                if inc != tuple(scale*x for x in delta) or positive(inc) != (scale > 0):
                    raise AssertionError((n, scale, offset))
        if not positive(pressure(n)) or not positive(delta):
            raise AssertionError("nonpositive archive increment or acceleration")
    print("PASS_RELATIVE_PRESSURE_INCREMENT_POSITIVE for positive fixed coupling")
    print("Zero and negative couplings fail strict positivity. The offset cancels.")


if __name__ == "__main__":
    main()
