#!/usr/bin/env python3
"""Book 08 §08.45. Reproduce the finite attenuation curve without a detector model."""
from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path

from cert_runtime import output_path, pinned_input

ROOT = Path(__file__).resolve().parents[1]
PASSPORT_DIR = ROOT / "05_EXPERIMENTS" / "IceCube"
MANIFEST_PATH = PASSPORT_DIR / "icecube_manifest.json"
SKIP_TOKEN = "SKIP_NEUTRINO_PHASON_DECOHERENCE_EXTERNAL_DATA_REQUIRED"
BASELINE_SKIP_TOKEN = "SKIP_NEUTRINO_PHASON_DECOHERENCE_BASELINE_REQUIRED"
PHI = (1 + math.sqrt(5)) / 2
DELTA = 1/(2*PHI**3)


def hurwitz_gap_density(x):
    phase = x * (1/(PHI*PHI))
    return 1/(1 + 100*abs(phase-round(phase)))


def attenuation(x, z):
    if not (math.isfinite(x) and math.isfinite(z) and x > 0 and z >= 0):
        raise ValueError("Invalid energy proxy or depth proxy")
    gamma = DELTA**2 * math.log1p(z) * hurwitz_gap_density(x)
    damping = math.exp(-gamma)
    if not (0 < damping <= 1):
        raise AssertionError("Invalid attenuation")
    return gamma, damping


def event_curve(*, fetch=False):
    manifest = json.loads(MANIFEST_PATH.read_text())
    entries = manifest["files"]
    if sorted(item["label"] for item in entries) != ["hese12_events", "hese12_license"]:
        raise ValueError("Expected both HESE inputs")
    paths = {item["label"]: pinned_input(item["local_path"], item["sha256"], item["url"], fetch=fetch)
             for item in entries}
    if None in paths.values():
        return []
    rows = []
    with paths["hese12_events"].open(newline="", encoding="utf-8") as stream:
        for row in csv.DictReader(stream, delimiter="\t"):
            energy, ra, dec = (float(row[key]) for key in ("energy", "ra", "dec"))
            if not (math.isfinite(ra) and math.isfinite(dec) and row["reconstruction"] in ("Track", "Shower")):
                raise ValueError("Unexpected HESE direction or event type")
            # The historical curve uses the numerical table field directly.
            gamma, damping = attenuation(energy, energy/1.0e6)
            rows.append(dict(id=int(row["id"]), energy=energy, ra=ra, dec=dec,
                             reconstruction=row["reconstruction"], gamma_d0=gamma, damping_d0=damping))
    if len(rows) != manifest["event_count"] or len({row["id"] for row in rows}) != len(rows):
        raise ValueError("Missing or duplicate HESE event")
    return rows


def write_curve(name, rows):
    with output_path(__file__, name).open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", default="manifest_only", choices=[
        "manifest_only", "synthetic", "icecube_hese", "hese12", "icecube_tracks",
        "icetracks_dr2", "pointsource_10yr"])
    parser.add_argument("--fetch", action="store_true")
    args = parser.parse_args()
    if not (attenuation(1, 0) == (0, 1) and attenuation(1, 1)[1] < 1):
        raise AssertionError("Failed depth controls")
    if args.mode == "synthetic":
        rows = []
        for k in range(20):
            energy, z = 10**(1+2*k/19), 0.01+2*k/19
            gamma, damping = attenuation(energy, z)
            rows.append(dict(energy_TeV=energy, z_proxy=z, gamma=gamma, damping=damping))
        write_curve("synthetic.csv", rows)
        print("PASS_ICECUBE_PHASON_DECOHERENCE_SYNTHETIC")
        return 0
    if args.mode not in ("hese12", "icecube_hese", "manifest_only"):
        print(SKIP_TOKEN, args.mode)
        return 0
    rows = event_curve(fetch=args.fetch)
    if not rows:
        print(SKIP_TOKEN)
        return 0
    if args.mode != "manifest_only":
        write_curve("icecube_phason_decoherence_curve.csv", rows)
    print(BASELINE_SKIP_TOKEN, f"HESE events verified: {len(rows)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
