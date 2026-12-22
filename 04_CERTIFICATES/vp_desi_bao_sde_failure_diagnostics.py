#!/usr/bin/env python3
"""D0-PASSPORT-DESI-BAO-001. Validate the finite polynomial and optional shape replay."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from cert_runtime import output_path
import vp_desi_bao_sde_real_data as bao

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = bao.MANIFEST
POLY_A, POLY_B, POLY_C = 160, -480, 359


def main() -> int:
    if (POLY_A, POLY_B, POLY_C) != (160, -480, 359):
        raise AssertionError("frozen S_DE polynomial coefficients must not be refit")
    if POLY_C != 9*11+9*13+11*13:
        raise AssertionError("scene edge count mismatch")
    if POLY_B**2 - 4*POLY_A*POLY_C != 640 or POLY_B**2 != 4*POLY_A*(POLY_C+1):
        raise AssertionError("bad discriminant or degenerate-root control")
    if any(abs(POLY_A*x*x+POLY_B*x+POLY_C) > 1e-12 for x in bao.ROOTS):
        raise AssertionError("window roots differ from the finite spectrum")
    print("PASS_SDE_FORM_FROZEN")
    data = json.loads(MANIFEST.read_text()) if MANIFEST.is_file() else {}
    if data.get("dataset_id") == bao.DATASET:
        missing = bao.run(data, check=True)
        status = ("SKIP_BAO_SDE_EXTERNAL_DATA_REQUIRED" if missing
                  else "REPLAYED_DR2_CONDITIONAL_SHAPE_ONLY")
    else:
        # An old CSV cannot replace the 13-point Gaussian vector and covariance.
        path = ROOT / data.get("local_path", "")
        verified = (path.is_file() and data.get("sample_data") is False
                    and hashlib.sha256(path.read_bytes()).hexdigest() == data.get("sha256"))
        status = ("SKIP_BAO_SDE_VALIDATED_VALUE_PIPELINE_REQUIRED" if verified
                  else "SKIP_BAO_SDE_EXTERNAL_DATA_REQUIRED")
    result = {"form_status": "PASS_SDE_FORM_FROZEN", "value_status": status,
              "physical_transfer_proved": False}
    output_path(__file__, Path(__file__).stem+".results.json").write_text(json.dumps(result, indent=2)+"\n")
    print(status)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
