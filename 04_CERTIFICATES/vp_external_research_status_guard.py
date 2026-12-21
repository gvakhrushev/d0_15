#!/usr/bin/env python3
"""Check the current scope of the four historical corrections and related claims.

D0.Verification.ExternalResearchStatusInflationAudit counts four descriptions.
This check reads the registry. It cannot prove a statement from its name.
"""
import csv
from pathlib import Path

CLAIMS = Path(__file__).resolve().parents[1] / "02_REGISTRY/claims.csv"

WITHDRAWN = (
    "D0-SEDENIONS-THREE-GENERATIONS-001",
    "D0-SOLID-PHI-CYCLOTOMIC-TRACE-001",
    "D0-GROMOV-HAUSDORFF-DEQUARANTINE-001",
)
# The legacy projection name is an alias of dimension and charge alignment.
# The scalar counterexample and the missing subgroup construction stay visible.
EXPECTED = {
    "D0-ALBERT-JORDAN-BL-ELIMINATION-001":
        ("CORE-FORMALIZED", "majorana_charge_eq_two_b", "majorana_invariance_forces_b_zero"),
    "D0-MAJORANA-BL-SCALAR-COMPENSATION-NOGO-001":
        ("NO-GO", "majorana_with_scalar_does_not_force_b_zero", "compensator_exists"),
    "D0-ALBERT-SM-GAUGE-PROJECTION-001":
        ("CORE-FORMALIZED", "sm_gauge_dim_le_f4", "albert_hypercharge_matches_weyl_generation"),
    "D0-ALBERT-SM-GAUGE-DIMENSION-ALIGNMENT-001":
        ("CORE-FORMALIZED", "albert_sm_gauge_dimension_alignment_owner"),
    "D0-SEDENION-BRANCH-THREESET-SCAFFOLD-001":
        ("CORE-FORMALIZED", "branch_label_s3_scaffold"),
    "D0-ZPHI-ARITHMETIC-OWNER-001": ("CORE-FORMALIZED", "zphi_arithmetic_owner"),
    "D0-ARCHIVE-CAR-DIRAC-OWNER-001": ("CORE-FORMALIZED", "carDirac_self_adjoint"),
    "D0-ARCHIVE-TRUNCATED-01-HODGE-ZERO-MODE-POLLUTION-NOGO-001":
        ("NO-GO", "hodge_kernel_pollution_divergence"),
}
SUBGROUP = "D0-ALBERT-SM-SUBGROUP-REPRESENTATION-OWNER-001"


def errors(rows):
    for key in WITHDRAWN:
        row = rows.get(key, {})
        if (row.get("release_status"), row.get("lean_status")) != ("DEPRECATED", "DEPRECATED"):
            yield key
    row = rows.get(SUBGROUP, {})
    if (row.get("release_status"), row.get("lean_status"), row.get("lean_theorem")) != (
            "PROOF-TARGET", "UNPROVED", ""):
        yield SUBGROUP
    for key, (status, *names) in EXPECTED.items():
        row = rows.get(key, {})
        if (row.get("release_status") != status or row.get("lean_status") != "LEAN_PROVED"
                or not set(names) <= set(row.get("lean_theorem", "").split(";"))):
            yield key


def main():
    with CLAIMS.open(encoding="utf-8", newline="") as handle:
        claims = list(csv.DictReader(handle, strict=True))
    rows = {row["claim_id"]: row for row in claims}
    invalid = list(errors(rows))
    if len(rows) != len(claims) or invalid:
        print("FAIL_EXTERNAL_RESEARCH_STATUS_GUARD", invalid)
        return 1
    for key in (*WITHDRAWN, SUBGROUP, *EXPECTED):
        # Mutate the actual field read by the same guard.
        edits = {"lean_theorem": ""} if key in EXPECTED else {"release_status": "CORE-FORMALIZED"}
        altered = {**rows, key: {**rows[key], **edits}}
        if list(errors(altered)) != [key]:
            raise AssertionError(f"missed scope change for {key}")
    print("PASS_EXTERNAL_RESEARCH_STATUS_GUARD status and theorem references only")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
