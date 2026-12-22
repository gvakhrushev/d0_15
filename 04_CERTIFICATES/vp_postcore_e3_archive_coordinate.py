#!/usr/bin/env python3
"""Book 08 §08.51. Distinct coordinate values and role assignments."""
from golden_arithmetic import powphi
from vp_phason_thawing import archive
from vp_phason_wz_transfer_owner import main as check_roles


def main():
    if check_roles() or archive(1) != powphi(-1) or archive(1) == powphi(0):
        raise AssertionError("Missing role or coordinate separation")
    print("PASS_POSTCORE_E3_ARCHIVE_COORDINATE")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
