#!/usr/bin/env python3
"""Deletion and substitution checks on both saved proposals, no detector analysis."""
import csv
import json

from gw_protocols import PROTOCOLS, check, verify


def reject(key, proposal, controls):
    try:
        verify(key, proposal, controls)
    except ValueError:
        return
    raise AssertionError(f"{key} protocol mutation accepted")


def main():
    for key, flags in (("ECHO", ("Cmax_from_event", "delay_tuned_post_hoc")),
                       ("HORIZON_HUM", ("transfer_corrected", "raw_frequency_ratio", "event_selects_target"))):
        check(key)
        doc = json.loads((PROTOCOLS / f"{key}_PRE_REGISTRATION.json").read_text())
        with (PROTOCOLS / f"{key}_NEGATIVE_CONTROL_MATRIX.csv").open(newline="") as f:
            rows = list(csv.DictReader(f))
        for name in flags:
            reject(key, {**doc, name: not doc[name]}, rows)
        reject(key, {**doc, "decimal": doc["decimal"] + 0.01}, rows)
        for i in range(len(rows)):
            fewer = rows[:i]+rows[i+1:]
            reject(key, {**doc, "controls": [r["control_id"] for r in fewer]}, fewer)
    print("PASS_PROPOSAL_MUTATIONS_ONLY")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
