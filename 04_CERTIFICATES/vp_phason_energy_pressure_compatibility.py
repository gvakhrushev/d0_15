#!/usr/bin/env python3
"""Book 08 §08.51. Identify what changes under a constant pressure offset."""
import csv
from pathlib import Path

from golden_arithmetic import mul, positive
from vp_archive_pressure_coupling_from_relative_acceleration import pressure
from vp_phason_thawing import archive
from vp_phason_wz_explicit_function import ratio, sub


def main():
    with (Path(__file__).resolve().parents[1] / "02_REGISTRY/claims.csv").open(
            encoding="utf-8", newline="") as source:
        rows = {row["claim_id"]: row for row in csv.DictReader(source)}
    for key, theorem in (("D0-IM-COSMO-001", "archive_growth_strictly_convex"),
                         ("D0-IM-COSMO-002", "relative_pressure_bridge_law")):
        row = rows[key]
        if row["release_status"] != "CORE-FORMALIZED" or theorem not in row["lean_theorem"].split(";"):
            raise ValueError(f"review the pressure law against {key}")
    if archive(0) != (0, 0):
        raise AssertionError("expected a pole")
    for n in range(1, 33):
        rho, p = archive(n), pressure(n)
        if not positive(rho) or mul(ratio(n), rho) != p:
            raise AssertionError(f"wrong normalized ratio at {n}")
        shifted = pressure(n, offset=1)
        delta = sub(pressure(n+1), p)
        if (not positive(delta) or sub(pressure(n+1, offset=1), shifted) != delta
                or mul(ratio(n), rho) == shifted):
            raise AssertionError(f"missed additive ambiguity at {n}")
    print("PASS_PHASON_ENERGY_PRESSURE_COMPATIBILITY for the specified normalization")
    print("Equal pressure increments allow different ratios at the same nonzero energy.")


if __name__ == "__main__":
    main()
