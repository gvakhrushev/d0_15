#!/usr/bin/env python3
"""Reproduce the shell-contact witness or compare ordering to the Nature data.

Default mode is offline. Use --mode nature2026_source_data --fetch to read
the public release in memory, verifying both files against the manifest.
No mode modifies a checked-in report. Explicit export writes into a new folder.
"""
from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
from hashlib import sha256
from io import BytesIO
import json
import math
from pathlib import Path
from urllib.request import urlopen


ROOT = Path(__file__).resolve().parents[1]
PASSPORT_DIR = ROOT / "05_EXPERIMENTS" / "NuclearSRC"
DEFAULT_MANIFEST = PASSPORT_DIR / "nature2026_src_manifest.json"
LABELS = ("source_data_fig2", "source_data_fig3")
ARTICLE = "https://www.nature.com/articles/s41586-026-10616-2"


@dataclass(frozen=True)
class Orbital:
    name: str
    j2: int

    @property
    def degeneracy(self) -> int:
        return self.j2 + 1


F7_2 = Orbital("f7/2", 7)
DELTA0 = ((1.0 + 5.0 ** 0.5) / 2.0) - 1.5


@dataclass(frozen=True)
class Occupancy:
    label: str
    A: int
    Z: int
    N: int
    p_f72: int
    n_f72: int

    @property
    def neutron_excess(self) -> int:
        return self.N - self.Z


CA40 = Occupancy("Ca-40", 40, 20, 20, 0, 0)
CA48 = Occupancy("Ca-48", 48, 20, 28, 0, 8)
FE54 = Occupancy("Fe-54", 54, 26, 28, 6, 8)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def same_shell_contact(o: Occupancy, shell: Orbital = F7_2) -> float:
    return (o.p_f72 * o.n_f72) / shell.degeneracy


def comparisons():
    for name, left, right in (("Ca48/Ca40", CA40, CA48), ("Fe54/Ca48", CA48, FE54)):
        yield {
            "comparison": name,
            "d0_shell_contact_increment": same_shell_contact(right) - same_shell_contact(left),
            "a_only_delta": right.A - left.A,
            "neutron_excess_delta": right.neutron_excess - left.neutron_excess,
        }


def synthetic():
    ca, fe = comparisons()
    require(F7_2.degeneracy == 8, "wrong f7/2 degeneracy")
    require(ca["d0_shell_contact_increment"] == 0 and fe["d0_shell_contact_increment"] == 6,
            "incorrect shell contacts")
    for key in ("a_only_delta", "neutron_excess_delta"):
        require(ca[key] > fe[key], f"expected reversed ordering for {key}")
    require(abs(DELTA0) * CA48.n_f72 / F7_2.degeneracy < 6, "leakage witness")
    print("Shell contact increments 0, 6. Mass increments 8, 6. Neutron excess increments 8, -6.")
    print("PASS_NUCLEAR_SHELL_CONTACT_SRC_SYNTHETIC")
    return 0


def pinned_files(manifest):
    data = json.loads(manifest.read_text(encoding="utf-8"))
    require(data["dataset_id"] == "nature2026_src" and data["source_url"] == ARTICLE,
            "unexpected source")
    require(data["status"] == "READY" and set(data["data_fields_required"]) <= set(data["data_fields_found"]),
            "incomplete manifest")
    files = {item["label"]: item for item in data["files"]}
    require(len(data["files"]) == 2 and set(files) == set(LABELS), "expected two distinct tables")
    for label, item in files.items():
        digest = item["sha256"]
        require(len(digest) == 64 and all(c in "0123456789abcdef" for c in digest), "invalid digest")
        require(f"{label}={digest}" in data["sha256"].split(";"), "digest fields disagree")
        require(item["url"].startswith("https://static-content.springer.com/esm/"), "unexpected URL")
    return files


def source_table(item, fetch):
    path = ROOT / item["local_path"]
    if path.is_file():
        raw = path.read_bytes()
    elif fetch:
        with urlopen(item["url"], timeout=30) as response:
            raw = response.read()
    else:
        return None
    require(sha256(raw).hexdigest() == item["sha256"], f"hash mismatch for {item['label']}")
    return BytesIO(raw)


def weighted_mean(values, errors):
    require(len(values) == len(errors) > 0, "missing observations")
    require(all(math.isfinite(v) for v in values), "non-finite measurement")
    require(all(math.isfinite(e) and e > 0 for e in errors), "invalid uncertainty")
    weights = [1 / (e * e) for e in errors]
    mean = sum(v * w for v, w in zip(values, weights)) / sum(weights)
    return mean, math.sqrt(1 / sum(weights))


def observed_rows(fig2, fig3):
    import pandas as pd

    bins = pd.read_excel(fig2)
    ratios = pd.read_excel(fig3, sheet_name="Values").set_index("Ratio", verify_integrity=True)
    require(len(bins) == 10, "unexpected bin count")
    for row in comparisons():
        key = row["comparison"]
        mean, error = weighted_mean(bins[key].tolist(), bins[key + " Uncer"].tolist())
        value = float(ratios.loc[key, "Data"])
        uncertainty = float(ratios.loc[key, "Data uncertainty"])
        require(math.isfinite(value) and math.isfinite(uncertainty) and uncertainty > 0,
                "invalid integral ratio")
        yield {**row, "observed_integral_ratio": value, "observed_integral_error": uncertainty,
               "observed_bin_weighted_mean": round(mean, 10),
               "observed_bin_weighted_error": round(error, 10)}


def report(rows):
    ca, fe = rows
    checks = {
        "observed_integral_fe_gt_ca": fe["observed_integral_ratio"] > ca["observed_integral_ratio"],
        "observed_bin_mean_fe_gt_ca": fe["observed_bin_weighted_mean"] > ca["observed_bin_weighted_mean"],
        "d0_order_fe_gt_ca": fe["d0_shell_contact_increment"] > ca["d0_shell_contact_increment"],
        "mass_increment_ca_gt_fe": ca["a_only_delta"] > fe["a_only_delta"],
        "neutron_excess_increment_ca_gt_fe": ca["neutron_excess_delta"] > fe["neutron_excess_delta"],
    }
    status = ("PASS" if all(checks.values()) else "FAIL") + "_NUCLEAR_SHELL_CONTACT_SRC_NATURE2026"
    return {"mode": "nature2026_source_data", "source_url": ARTICLE, "status": status, **checks}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=["synthetic", "manifest_only", "nature2026_source_data"],
                        default="synthetic")
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument("--fetch", action="store_true", help="allow public workbook downloads")
    output = parser.add_mutually_exclusive_group()
    output.add_argument("--output-dir", type=Path, help="export to a new directory")
    output.add_argument("--check", action="store_true", help="compare against the saved external report")
    args = parser.parse_args()
    if args.mode != "nature2026_source_data" and (args.fetch or args.check or args.output_dir):
        parser.error("--check, --fetch and --output-dir require --mode nature2026_source_data")
    if args.mode == "synthetic":
        return synthetic()
    files = pinned_files(args.manifest)
    if args.mode == "manifest_only":
        print("Manifest ready. No external comparison performed.")
        return 0
    tables = [source_table(files[label], args.fetch) for label in LABELS]
    if None in tables:
        print("SKIP_NATURE2026_SOURCE_DATA_REQUIRED")
        return 1 if args.check else 0
    rows = list(observed_rows(*tables))
    summary = report(rows)
    summary["source_sha256"] = {label: files[label]["sha256"] for label in LABELS}
    print(summary["status"])
    for row in rows:
        print(row)
    if args.output_dir:
        args.output_dir.mkdir(parents=True, exist_ok=False)
        with (args.output_dir / "nature2026_src_results.csv").open("x", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        (args.output_dir / "nature2026_src_summary.json").write_text(
            json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    if args.check:
        with (PASSPORT_DIR / "nature2026_src_results.csv").open(encoding="utf-8") as f:
            saved = list(csv.DictReader(f))
        require(saved == [{k: str(v) for k, v in r.items()} for r in rows], "source results differ")
        expected = json.loads((PASSPORT_DIR / "nature2026_src_summary.json").read_text(encoding="utf-8"))
        require(expected == summary, "source summary differs")
    return 0 if summary["status"].startswith("PASS_") else 1


if __name__ == "__main__":
    raise SystemExit(main())
