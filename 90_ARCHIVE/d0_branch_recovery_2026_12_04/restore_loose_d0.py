#!/usr/bin/env python3
"""Restore captured loose D0 files for one source into an empty directory."""
from __future__ import annotations
import argparse
import gzip
import json
from pathlib import Path, PurePosixPath
import subprocess
import unicodedata
from assemble_archive import git_blob, indexed_blob, open_archive, safe_path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, help="source name from loose_d0_manifest.json.gz")
    parser.add_argument("--destination", required=True, type=Path)
    args = parser.parse_args()
    with gzip.open(ROOT / "loose_d0_manifest.json.gz", "rt", encoding="utf-8") as f:
        manifest = json.load(f)
    sources = [x for x in manifest["sources"] if x["source"] == args.source]
    if len(sources) != 1:
        parser.error("source must match exactly one manifest entry")
    if args.destination.exists() and (not args.destination.is_dir() or any(args.destination.iterdir())):
        parser.error("destination must be new or empty")
    args.destination.mkdir(parents=True, exist_ok=True)
    branch_index = json.loads((ROOT / "local_branch_blob_index.json").read_text(encoding="utf-8"))
    seen = set()
    with open_archive("loose_d0") as loose, open_archive("local_branches") as local:
        def read_sha(sha: str) -> bytes:
            if sha in manifest["blobs"]:
                return indexed_blob(loose, manifest["blobs"][sha], sha)
            if sha in branch_index:
                return indexed_blob(local, branch_index[sha], sha)
            data = subprocess.check_output(["git", "-C", str(REPO), "cat-file", "blob", sha])
            if git_blob(data) != sha:
                raise ValueError("Git blob mismatch: " + sha)
            return data

        def write(path: PurePosixPath, sha: str) -> None:
            key = unicodedata.normalize("NFD", str(path)).casefold()
            if key in seen:
                raise ValueError("path collision: " + str(path))
            seen.add(key)
            target = args.destination.joinpath(*path.parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("xb") as f:
                f.write(read_sha(sha))
        for item in sources[0]["files"]:
            if "expanded_zip" in item:
                z = item["expanded_zip"]
                prefix = safe_path(z["path"] + ".expanded")
                for member in z["members"]:
                    write(prefix / safe_path(member["path"]), member["git_blob"])
            else:
                write(safe_path(item["path"]), item["git_blob"])
    print(f"Restored {len(seen)} captured files into {args.destination}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
