"""Check the preserved GW proposals. No strain, detections or empirical decisions."""
import csv
from decimal import Decimal
import hashlib
import json
import math

from cert_runtime import ROOT
from vp_gravastar_gw_falsifier import delay

PROTOCOLS = ROOT / "05_EXPERIMENTS/GWOSC_LIGO/protocols"
REQUIRED = {
    "ECHO": {"ordinary_ringdown": "null", "near_horizon_echo": "distinct-regime",
             "short_delay_false_positive": "null", "injection_recovery": "calibration",
             "null_waveform": "null", "noise_line": "veto"},
    "HORIZON_HUM": {"detector_frame_phi_artifact": "null", "external_waveform_subtraction": "calibration",
                    "instrument_response_correction": "calibration", "population_systematics": "systematic",
                    "injection_recovery": "calibration", "null_distribution": "null"},
}

# Preserve the decision rules, assumptions, control roles and expected outcomes
# in 05_EXPERIMENTS/GWOSC_LIGO/protocols at c88df442794f943391dff96628f4a7453348ea69.
# Numerical targets and the ordered JSON/CSV correspondence are checked separately.
PLAN_SHA256 = {
    "ECHO": "a3d97c0a7130f49fb3b61542d90fc329d5b43cfbab9236fedd328754e8060ed0",
    "HORIZON_HUM": "1e233b6ea0d8d1ec069880d3d191cedb5d0a7be3be0b22c8d13fa5d48b20549e",
}


def unique_fields(pairs):
    doc = {}
    for name, value in pairs:
        if name in doc:
            raise ValueError(f"Repeated protocol field: {name}")
        doc[name] = value
    return doc


def load_plan(key, directory):
    """Reject ambiguous fields before conversion to dictionaries loses evidence."""
    with (directory / f"{key}_NEGATIVE_CONTROL_MATRIX.csv").open(
            encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f, strict=True)
        fields = {"control_id", "type", "role"}
        if key == "ECHO":
            fields.add("expectation_at_2.2885")
        header = reader.fieldnames or []
        if len(header) != len(fields) or set(header) != fields:
            raise ValueError("Incorrect or repeated control column")
        controls = list(reader)
        if any(None in row or None in row.values() for row in controls):
            raise ValueError("Incorrect control row width")
    document = json.loads(
        (directory / f"{key}_PRE_REGISTRATION.json").read_text(encoding="utf-8"),
        object_pairs_hook=unique_fields, parse_float=Decimal,
    )
    if not isinstance(document, dict):
        raise ValueError("Expected a protocol object")
    return document, controls


def matches_target(value, target):
    # Preserve the exact decimal in the file even if a different number rounds
    # to the same binary float. In-memory callers also supply float controls.
    return type(value) in (Decimal, float) and Decimal(str(value)) == Decimal(str(target))


def plan_digest(key, document, controls):
    separate = {"decimal", "controls"}
    if key == "ECHO":
        separate.add("search_window_center")
    policy = {k: v for k, v in document.items() if k not in separate}
    if any(type(value) not in (str, bool) for value in policy.values()):
        raise ValueError("Expected protocol text and boolean flags")
    rows = sorted(controls, key=lambda row: row["control_id"])
    canonical = json.dumps([policy, rows], sort_keys=True, separators=(",", ":"),
                           ensure_ascii=False, allow_nan=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def verify(key, document, controls):
    required = REQUIRED[key]
    if (document.get("controls") != [r["control_id"] for r in controls]
            or {r["control_id"]: r["type"] for r in controls} != required
            or len(controls) != len(required) or not all(r["role"].strip() for r in controls)):
        raise ValueError("Incomplete or inconsistent negative control plan")
    if key == "ECHO":
        target = round(delay(1, 8/3), 6)
        if (document.get("target") != "tau_echo/M = 2/3 + 4*log(3/2)"
                or document.get("Cmax_from_event") is not False
                or document.get("delay_tuned_post_hoc") is not False
                or not matches_target(document.get("search_window_center"), target)
                or any(not r["expectation_at_2.2885"].strip() for r in controls)):
            raise ValueError("Echo location or search constraints changed")
    else:
        target = round(math.log((1 + math.sqrt(5))/2), 6)
        if (document.get("target") != "I_f = log(phi)" or document.get("event_selects_target") is not False
                or document.get("raw_frequency_ratio") is not False or document.get("transfer_corrected") is not True):
            raise ValueError("Hum target or readout changed")
    if not matches_target(document.get("decimal"), target):
        raise ValueError("Target inconsistent with its formula")
    if plan_digest(key, document, controls) != PLAN_SHA256[key]:
        raise ValueError("Archived protocol wording or control plan changed")


def check(key):
    document, controls = load_plan(key, PROTOCOLS)
    verify(key, document, controls)
    print("PASS_PROTOCOL_FIELDS_ONLY", key, document["decimal"], "controls", len(controls))
    return 0
