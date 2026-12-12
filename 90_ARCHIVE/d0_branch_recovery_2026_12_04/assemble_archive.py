#!/usr/bin/env python3
"""Verify and assemble an archived D0 recovery bundle from its parts."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def read_archive(label: str) -> bytes:
    manifest = json.loads((ROOT / "chunk_manifest.json").read_text(encoding="utf-8"))
    if label not in manifest["archives"]:
        raise ValueError("unknown archive: " + label)
    entry = manifest["archives"][label]
    chunks = []
    for item in entry["parts"]:
        name = item["name"]
        if Path(name).name != name or not name.startswith(label + ".part"):
            raise ValueError("unsafe chunk name: " + name)
        data = (ROOT / "chunks" / name).read_bytes()
        if len(data) != item["bytes"] or hashlib.sha256(data).hexdigest() != item["sha256"]:
            raise ValueError("chunk verification failed: " + name)
        chunks.append(data)
    data = b"".join(chunks)
    if len(data) != entry["bytes"] or hashlib.sha256(data).hexdigest() != entry["sha256"]:
        raise ValueError("complete archive verification failed")
    return data

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True, choices=("local_recovery", "local_branches", "loose_d0"))
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    data = read_archive(args.archive)
    with args.output.open("xb") as f:
        f.write(data)
    print(f"Verified and wrote {len(data)} bytes to {args.output}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
