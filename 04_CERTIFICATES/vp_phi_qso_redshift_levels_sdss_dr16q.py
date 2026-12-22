#!/usr/bin/env python3
"""PHI-P_DESI_01 in SDSS DR16Q. No cross-survey object de-duplication."""
from __future__ import annotations

import hashlib
import json
import math

import numpy as np

from cert_runtime import file_sha256, pinned_input
from qso_levels import PASSPORT, compare, report, run_cli

MANIFEST = PASSPORT / "phi_qso_sdss_dr16q_manifest.json"
SUMMARY = PASSPORT / "phi_qso_sdss_dr16q_verdict.json"


def catalogue_rows(path):
    with path.open("rb") as stream:
        for line in stream:
            if line.rstrip() == b"------------------\t-----------":
                break
        else:
            raise ValueError("Missing VizieR table header")
        for line in stream:
            if line.strip() and not line.startswith(b"#"):
                name, z = line.split(b"\t")
                if not name.strip():
                    raise ValueError("Missing SDSS identifier")
                yield name.strip(), z.strip()


def rows_sha256(path):
    rows = sorted(name + b"\t" + z + b"\n" for name, z in catalogue_rows(path))
    return hashlib.sha256(b"".join(rows)).hexdigest()


def main(*, fetch=False, check=False):
    m = json.loads(MANIFEST.read_text())
    if (m["sample_data"] is not False or m["status"] != "READY"
            or m["same_frozen_levels_and_statistic_as_desi"] is not True
            or m["no_refit"] is not True):
        raise ValueError("Expected the registered SDSS replication")
    path = pinned_input(m["local_path"], m["sha256"], m["query_url"])
    mirror = path is None
    if mirror:
        source = m["mirror"]
        path = pinned_input(source["local_path"], source["rows_sha256"], source["url"],
                            fetch=fetch, digest=rows_sha256)
    if path is None:
        print("SKIP_SDSS_DR16Q_RAW_CACHE_REQUIRED")
        return int(check)

    identifiers = set()
    values = []
    for name, value in catalogue_rows(path):
        identifiers.add(name)
        values.append(float(value) if value else math.nan)
    if len(values) != m["expected_rows"] or len(identifiers) != len(values):
        raise ValueError("Incomplete DR16Q catalogue or duplicate identifiers")
    z = np.array(values)
    primary, controls, significant, same_sign = compare(z)
    decision = (
        "INDEPENDENT_SDSS_LEVEL_EXCESS_REPLICATION"
        if significant and same_sign
        else "NO_INDEPENDENT_SDSS_LEVEL_EXCESS_REPLICATION"
    )

    result = {
        "protocol_id": "PHI-P_DESI_01",
        "leg": "A2_SDSS_DR16Q_INDEPENDENT_SURVEY_REPLICATION",
        "decision": decision,
        "scope": "independent survey/instrument/pipeline replication; exact object overlap with DESI not removed",
        "dataset": m["dataset_id"],
        "data_sha256": file_sha256(path),
        "hash_verified": True,
        "sample_data": False,
        "rows": len(z),
        "primary": primary,
        "controls": controls,
        "decision_requirements": {
            "same_frozen_statistic_as_desi": True,
            "pooled_one_sided_alpha": 0.001,
            "all_three_levels_positive": True,
        },
    }
    return report(__file__, SUMMARY, result, check=check,
                  historical_sha=m["sha256"] if mirror else None)


if __name__ == "__main__":
    raise SystemExit(run_cli(main))
