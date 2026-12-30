#!/usr/bin/env python3
"""D0-GRAV-QNM-001. Check declared input shapes before a ringdown comparison.

The model fixes delta0, generation_count and ladder_spacing. Listing any
of these as free contradicts its frozen status. Only allowed_fit_parameters
can grant permission to fit mass, spin, phase or amplitude. Syntax alone
cannot establish priority in time, variable use in a formula, or provenance.

Check each supplied file even when the other one is absent. Malformed files
cause a nonzero exit. Missing observations and the unimplemented production
comparison each have an explicit NO_GO reason. No branch measures a mode or
tests a physical prediction. Keep the two schemas in schemas/ in sync with
this standard-library reader using tools/test_qnm_preregistration.py.
"""

from __future__ import annotations

import csv
from decimal import Decimal
import json
import math
import re
import sys
from pathlib import Path
from cert_runtime import output_path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "04_CERTIFICATES" / "data"
MODEL_FILE = DATA_DIR / "qnm_delta0_model.json"
MODES_FILE = DATA_DIR / "qnm_extracted_modes.csv"
NO_GO = output_path(__file__, "NO_GO_QNM_DELTA0_OVERTONE_LADDER.md")

NO_GO_TOKEN = "NO_GO_QNM_DELTA0_OVERTONE_LADDER"
ALLOWED_FIT = ["mass", "spin", "phase", "amplitude"]
MUST_FORBID = ("delta0", "ladder_spacing", "generation_count")
NUMERIC = ("omega_real", "omega_imag", "sigma_real", "sigma_imag")
COLUMNS = ("event_id", "mode_label", *NUMERIC, "source", "extraction_method")
NUMBER = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?")


def delta0() -> float:
    phi = (1.0 + math.sqrt(5.0)) / 2.0
    p = 1.0 / phi
    return (p - p * p) / 2.0


def no_go(reasons: list[str]) -> int:
    NO_GO.write_text(
        "# NO-GO: QNM delta0 overtone ladder passport not executable\n\n"
        + "\n".join(f"- {reason}" for reason in reasons)
        + "\n\nRequired preregistered inputs:\n"
        + f"- `{MODEL_FILE.relative_to(ROOT)}`\n"
        + f"- `{MODES_FILE.relative_to(ROOT)}`\n",
        encoding="utf-8",
    )
    print(NO_GO_TOKEN)
    for reason in reasons:
        print(f"reason: {reason}")
    return 0


def validate_model_schema(model: dict) -> list[str]:
    if not isinstance(model, dict):
        return ["Model must be an object"]
    reasons = []
    for key in ("model_version", "mode_formula"):
        if not isinstance(model.get(key), str):
            reasons.append(f"Expected a string for {key}")
    if model.get("delta0_source") != "D0.NumberTheory":
        reasons.append("delta0_source must be D0.NumberTheory")
    if model.get("pre_registered_before_data") is not True:
        reasons.append("pre_registered_before_data must be true")

    for key in ("free_parameters", "allowed_fit_parameters", "forbidden_fit_parameters"):
        values = model.get(key)
        if not isinstance(values, list) or not all(isinstance(p, str) for p in values):
            reasons.append(f"Expected an array of strings for {key}")
        elif key == "free_parameters" and set(values).intersection(MUST_FORBID):
            reasons.append("A frozen parameter cannot be free")
        elif key == "allowed_fit_parameters" and set(values).difference(ALLOWED_FIT):
            reasons.append("Unknown or forbidden fit parameter")
        elif key == "forbidden_fit_parameters" and set(values) != set(MUST_FORBID):
            reasons.append("Expected all three frozen parameter names")
    return reasons


def validate_modes_schema(rows: list[dict[str, str]]) -> list[str]:
    """Validate the rows. The file reader checks header and width separately."""
    reasons = []
    for idx, row in enumerate(rows, start=1):
        for key in COLUMNS:
            value = row.get(key)
            if not isinstance(value, str):
                reasons.append(f"Row {idx} missing column: {key}")
            elif key in NUMERIC and not NUMBER.fullmatch(value.strip()):
                reasons.append(f"Row {idx} invalid number: {key}")
    return reasons


def _unique(items):
    result = dict(items)
    if len(result) != len(items):
        raise ValueError("duplicate model key")
    return result


def _invalid(value):
    raise ValueError(f"invalid JSON constant {value}")


def _read_model(path: Path) -> dict:
    raw = path.read_text(encoding="utf-8-sig")
    return json.loads(raw, object_pairs_hook=_unique, parse_constant=_invalid, parse_float=Decimal)


def _read_modes(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        header = next(reader, [])
        if len(header) != len(set(header)) or not set(COLUMNS).issubset(header):
            raise ValueError("missing or ambiguous QNM columns")
        rows = []
        for values in reader:
            if not values:
                continue
            if len(values) != len(header):
                raise ValueError(f"wrong QNM row width at line {reader.line_num}")
            rows.append(dict(zip(header, values)))
        return rows


def _clean_model() -> dict:
    return {
        "model_version": "1.0",
        "delta0_source": "D0.NumberTheory",
        "pre_registered_before_data": True,
        "mode_formula": "omega_n = omega_0 - n * delta0 * spacing",
        "free_parameters": [],
        "allowed_fit_parameters": ["mass", "spin"],
        "forbidden_fit_parameters": list(MUST_FORBID),
    }


def selftest() -> None:
    """Check the frozen value and the rejection paths even under -O."""
    phi = (1.0 + math.sqrt(5.0)) / 2.0
    p = 1.0 / phi
    if (abs(delta0() - (p - p * p) / 2.0) >= 1e-15
            or not abs(delta0() - 0.11803398874989485) < 1e-12
            or delta0() in (0.0, p)):
        raise AssertionError("delta0 drifted from the frozen value")
    clean = _clean_model()
    if validate_model_schema(clean):
        raise AssertionError("clean model rejected")
    missing = dict(clean)
    del missing["mode_formula"]
    for model in (missing, dict(clean, delta0_source="fit_to_data"),
                  dict(clean, pre_registered_before_data=False),
                  dict(clean, allowed_fit_parameters=["delta0"]),
                  dict(clean, free_parameters=["delta0"]),
                  dict(clean, forbidden_fit_parameters=["ladder_spacing"])):
        if not validate_model_schema(model):
            raise AssertionError("accepted an invalid model")
    good = dict.fromkeys(COLUMNS, "0")
    if validate_modes_schema([good]) or not validate_modes_schema([{"event_id": "GW150914"}]):
        raise AssertionError("QNM column checks regressed")


def main() -> int:
    """A zero exit here always accompanies an explicit reason for abstaining."""
    print("=== D0-GRAV-QNM-001  QNM delta0 overtone-ladder passport gate (NO-GO proved) ===")
    selftest()
    # The status of the other input cannot rescue malformed data.
    reasons, errors = [], []
    try:
        model = _read_model(MODEL_FILE)
    except FileNotFoundError:
        reasons.append("missing preregistered D0 finite-depth ladder model")
    else:
        errors.extend(validate_model_schema(model))
    try:
        rows = _read_modes(MODES_FILE)
    except FileNotFoundError:
        reasons.append("missing extracted QNM mode table")
    else:
        errors.extend(validate_modes_schema(rows))
        if not rows:
            reasons.append("extracted QNM mode table contains no data rows")
    if errors:
        raise ValueError("QNM inputs violate the frozen schema: " + "; ".join(errors))
    if reasons:
        return no_go(reasons)

    # A pair of readable files still supplies no baseline comparison.
    return no_go([
        "preregistered inputs present and schema-valid, but the production delta0 overtone-ladder "
        "comparison + negative controls (perturbed delta0, random ladder, fitted ladder, Kerr-only "
        "baseline) are not implemented in this gate"
    ])


if __name__ == "__main__":
    raise SystemExit(main())
