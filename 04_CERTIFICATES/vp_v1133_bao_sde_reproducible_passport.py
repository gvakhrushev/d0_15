#!/usr/bin/env python3
"""Legacy v11.33 file inventory. It does not compute a likelihood."""
import csv
import hashlib
from pathlib import Path

BUNDLE = Path(__file__).resolve().parents[1] / "08_DATA_BUNDLES" / "BAO_DESI_DR2"


def main():
    manifest = BUNDLE / "BAO_DESI_DR2_DATA_MANIFEST.csv"
    if not manifest.is_file():
        print("SKIP_V11_33_BAO_SDE_EXTERNAL_DATA_REQUIRED")
        return 0
    with manifest.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    mean, cov = (f"desi_gaussian_bao_ALL_GCcomb_{kind}.txt" for kind in ("mean", "cov"))
    names = {row["file"] for row in rows}
    if not {mean, cov}.issubset(names) or len(names) != len(rows):
        raise ValueError("Missing or duplicated BAO inputs")
    for row in rows:
        path = BUNDLE / row["file"]
        if hashlib.sha256(path.read_bytes()).hexdigest() != row["sha256"]:
            raise ValueError(f"BAO hash mismatch for {path.name}")
    def lines(name):
        return [s for s in (BUNDLE / name).read_text().splitlines()
                if s.strip() and not s.lstrip().startswith("#")]
    n = len(lines(mean))
    matrix = lines(cov)
    if not n or len(matrix) != n or any(len(row.split()) != n for row in matrix):
        raise ValueError("BAO covariance shape mismatch")
    print("PASS_V11_33_BAO_HASH_AND_SHAPE_ONLY")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
