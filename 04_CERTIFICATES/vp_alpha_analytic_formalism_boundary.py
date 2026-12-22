#!/usr/bin/env python3
"""Check the four layers and their sources independently of the numerical comparison."""
import csv
from vp_raw_alpha_no_bridge_as_core import ROOT, read
from vp_root_r5_alpha_log_cesaro import MU2, check, unit_coefficient


def valid(rows, claims, assumptions):
    expected = {
        "internal": ("D0-ALPHA-MU2-FULL-LEDGER-001", "finite calculation"),
        "profinite": ("D0-ALPHA-LOG-CESARO-MEASURABILITY-NOGO-001", "scoped exclusion"),
        "external-formalism": ("ASSUMP-DIXMIER-TRACE", "conditional"),
        "empirical": ("D0-ALPHA-MEASUREMENT-LIMIT-001", "comparison"),
    }
    return (len(rows) == len(expected)
            and {r["layer"]: (r["reference"], r["status"]) for r in rows} == expected
            and all(ref in (assumptions if ref.startswith("ASSUMP-") else claims)
                    for ref, _ in expected.values()))


def main():
    print("STRUCTURE_FIXED_BEFORE_NUMBER  Check the declared scope against the registry.")
    reg = ROOT / "02_REGISTRY"
    claims, assumptions = read(reg/"claims.csv", "claim_id"), read(reg/"assumptions.csv", "assumption_id")
    with (reg / "frontier/alpha_analytic_formalism_boundary.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f, strict=True))
    check(valid(rows, claims, assumptions), "missing layer or source")
    print("PASS_FOUR_LAYERS")
    check(abs(unit_coefficient() - float(MU2)) > 1, "unit coefficient mismatch")
    print("PASS_CLASS_SCOPED")
    for layer, status, tag in [
        ("profinite", "universal exclusion", "NO_FUTURE_REALIZATION"),
        ("external-formalism", "CORE-FORMALIZED", "EXTERNAL_AS_CORE"),
    ]:
        altered = [dict(r, status=status) if r["layer"] == layer else r for r in rows]
        check(not valid(altered, claims, assumptions), tag)
        print(f"FAIL_{tag}_REJECTED")
    print("PASS_ALPHA_ANALYTIC_FORMALISM_BOUNDARY")


if __name__ == "__main__":
    main()
