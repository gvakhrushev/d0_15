#!/usr/bin/env python3
"""PHI-P_DESI_01, DESI DR1. Filter and deduplicate the pinned FITS table."""
from __future__ import annotations

import json

import numpy as np

from cert_runtime import pinned_input
from qso_levels import PASSPORT, LEVELS, PRIMARY_DELTA, compare, counts_for_levels, report, run_cli

MANIFEST = PASSPORT / "phi_qso_desi_dr1_manifest.json"
SUMMARY = PASSPORT / "phi_qso_desi_dr1_verdict.json"


def main(*, fetch=False, check=False):
    manifest = json.loads(MANIFEST.read_text())
    if (manifest["sample_data"] is not False or manifest["status"] != "READY"
            or manifest["protocol_frozen_before_value_access"] is not True
            or manifest["no_refit"] is not True):
        raise ValueError("Expected the registered DESI QSO selection")
    path = pinned_input(manifest["local_path"], manifest["sha256"], manifest["data_url"], fetch=fetch)
    if path is None:
        print("SKIP_DESI_DR1_QSO_RAW_CACHE_REQUIRED")
        return int(check)
    if path.stat().st_size != manifest["size_bytes"]:
        raise ValueError("Unexpected DESI DR1 file size")
    try:
        from astropy.io import fits
    except ModuleNotFoundError as exc:
        if exc.name != "astropy":
            raise
        print("SKIP_ASTROPY_REQUIRED")
        return int(check)

    with fits.open(path, memmap=True) as hdul:
        table = hdul["QSO_CAT"].data
        names = set(table.names)
        required = {"TARGETID", "Z", "ZERR", "ZWARN", "SURVEY", "PROGRAM"}
        if not required <= names:
            raise ValueError(f"missing required columns: {sorted(required - names)}")
        targetid = np.asarray(table["TARGETID"])
        final_z = np.asarray(table["Z"], dtype=np.float64)
        zerr = np.asarray(table["ZERR"], dtype=np.float64)
        zwarn = np.asarray(table["ZWARN"])
        survey = np.asarray(table["SURVEY"]).astype(str)
        program = np.asarray(table["PROGRAM"]).astype(str)
        z_rr = np.asarray(table["Z_RR"], dtype=np.float64) if "Z_RR" in names else None
        z_qn = np.asarray(table["Z_QN"], dtype=np.float64) if "Z_QN" in names else None

        selection = (
            np.isfinite(final_z)
            & (final_z > 0.0)
            & (zwarn == 0)
            & (np.char.lower(survey) == "main")
            & (np.char.lower(program) == "dark")
        )
        selected_indices = np.flatnonzero(selection)
        if not len(selected_indices):
            raise ValueError("No QSO spectra selected")
        selected_zerr = zerr[selected_indices]
        selected_zerr = np.where(np.isfinite(selected_zerr), selected_zerr, np.inf)
        order = np.lexsort((selected_indices, selected_zerr, targetid[selected_indices]))
        ranked = selected_indices[order]
        ranked_ids = targetid[ranked]
        first = np.concatenate(([True], ranked_ids[1:] != ranked_ids[:-1]))
        keep = ranked[first]

        z = final_z[keep].copy()
        rr = z_rr[keep].copy() if z_rr is not None else None
        qn = z_qn[keep].copy() if z_qn is not None else None
        total_rows = len(table)

    primary, controls, formally_significant, same_sign = compare(z)
    leave_one_out = {
        str(int(omitted)): counts_for_levels(
            z, tuple(level for level in LEVELS if level != omitted), PRIMARY_DELTA
        )
        for omitted in LEVELS
    }
    estimator_controls = {}
    if rr is not None:
        estimator_controls["Z_RR"] = counts_for_levels(rr, LEVELS, PRIMARY_DELTA)
    if qn is not None:
        estimator_controls["Z_QN"] = counts_for_levels(qn, LEVELS, PRIMARY_DELTA)

    if formally_significant and same_sign:
        decision = "DESI_ONLY_SIGNAL_REQUIRES_INDEPENDENT_REPLICATION"
    elif formally_significant:
        decision = "DESI_SELECTION_STRUCTURE_NOT_COMMON_PHI_LEVEL_SIGNAL"
    else:
        decision = "NO_DESI_LEVEL_EXCESS_AT_FROZEN_PRIMARY_SCALE"

    result = {
        "protocol_id": "PHI-P_DESI_01",
        "leg": "A_DESI_DR1_QSO_LEVEL_EXCESS",
        "decision": decision,
        "scope": "DESI catalogue feature only; not an independent physical confirmation",
        "dataset": manifest["dataset_id"],
        "data_sha256": manifest["sha256"],
        "hash_verified": True,
        "sample_data": False,
        "selection": {
            "total_catalogue_rows": total_rows,
            "rows_after_quality_program_selection_before_deduplication": int(len(selected_indices)),
            "unique_targetids_after_deterministic_min_zerr_deduplication": int(len(z)),
            "cuts": ["finite Z", "Z > 0", "ZWARN == 0", "SURVEY == main", "PROGRAM == dark"],
            "deduplication": "minimum finite ZERR, then first file order",
        },
        "primary": primary,
        "controls": {
            **controls,
            "leave_one_level_out": leave_one_out,
            "redshift_estimators_same_spectra_not_independent": estimator_controls,
        },
        "decision_requirements": {
            "pooled_one_sided_alpha": 0.001,
            "all_three_levels_positive": True,
            "independent_replication_required_for_physical_signal": True,
        },
    }
    return report(__file__, SUMMARY, result, check=check)


if __name__ == "__main__":
    raise SystemExit(run_cli(main))
