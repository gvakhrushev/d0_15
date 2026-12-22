"""Check the preserved GW proposals. No strain, detections or empirical decisions."""
import csv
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


def verify(key, document, controls):
    required = REQUIRED[key]
    if (document["controls"] != [r["control_id"] for r in controls]
            or {r["control_id"]: r["type"] for r in controls} != required
            or len(controls) != len(required) or not all(r["role"].strip() for r in controls)):
        raise ValueError("Incomplete or inconsistent negative control plan")
    if key == "ECHO":
        target = round(delay(1, 8/3), 6)
        if (document["target"] != "tau_echo/M = 2/3 + 4*log(3/2)"
                or document["Cmax_from_event"] is not False
                or document["delay_tuned_post_hoc"] is not False
                or document["search_window_center"] != target
                or any(not r["expectation_at_2.2885"].strip() for r in controls)):
            raise ValueError("Echo location or search constraints changed")
    else:
        target = round(math.log((1 + math.sqrt(5))/2), 6)
        if (document["target"] != "I_f = log(phi)" or document["event_selects_target"] is not False
                or document["raw_frequency_ratio"] is not False or document["transfer_corrected"] is not True):
            raise ValueError("Hum target or readout changed")
    if document["decimal"] != target:
        raise ValueError("Target inconsistent with its formula")


def check(key):
    with (PROTOCOLS / f"{key}_NEGATIVE_CONTROL_MATRIX.csv").open(newline="") as f:
        controls = list(csv.DictReader(f))
    document = json.loads((PROTOCOLS / f"{key}_PRE_REGISTRATION.json").read_text())
    verify(key, document, controls)
    print("PASS_PROTOCOL_FIELDS_ONLY", key, document["decimal"], "controls", len(controls))
    return 0
