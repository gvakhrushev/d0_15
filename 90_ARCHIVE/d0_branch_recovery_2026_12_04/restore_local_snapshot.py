#!/usr/bin/env python3
"""Restore indexed unique local-head blobs into an empty directory."""
from __future__ import annotations
import argparse
import gzip
import io
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import tarfile
import unicodedata
from assemble_archive import read_archive

ROOT = Path(__file__).resolve().parent

def git_blob(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()

def safe_path(value: str) -> PurePosixPath:
    path = PurePosixPath(value)
    if path.is_absolute() or not path.parts or any(x in ("", ".", "..", ".git") for x in path.parts):
        raise ValueError("unsafe archive path: " + value)
    return path

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--head", required=True)
    parser.add_argument("--destination", type=Path, required=True)
    args = parser.parse_args()
    if not 7 <= len(args.head) <= 40 or any(c not in "0123456789abcdef" for c in args.head.lower()):
        parser.error("head must be a hexadecimal commit prefix of at least seven characters")
    with gzip.open(ROOT / "local_branch_heads.json.gz", "rt", encoding="utf-8") as f:
        heads = json.load(f)
    matches = [h for h in heads if h["sha"].startswith(args.head.lower())]
    if len({h["sha"] for h in matches}) != 1:
        parser.error(f"head matches {len({h['sha'] for h in matches})} commits; use a longer SHA")
    destination = args.destination
    if destination.exists() and (not destination.is_dir() or any(destination.iterdir())):
        parser.error("destination must be a new or empty directory")
    destination.mkdir(parents=True, exist_ok=True)
    index = json.loads((ROOT / "local_branch_blob_index.json").read_text(encoding="utf-8"))
    seen = set()
    with tarfile.open(fileobj=io.BytesIO(read_archive("local_branches")), mode="r:gz") as archive:
        for item in matches[0].get("unique", []):
            path = safe_path(item["path"])
            if item["mode"] == "120000":
                path = PurePosixPath(str(path) + ".symlink-target.txt")
            key = unicodedata.normalize("NFD", str(path)).casefold()
            if key in seen:
                raise ValueError("case-insensitive path collision: " + str(path))
            seen.add(key)
            sha = item["sha"]
            source = index[sha]
            if "archive_member" in source:
                member = archive.getmember(source["archive_member"])
                if not member.isfile():
                    raise ValueError("blob archive member is not a file")
                stream = archive.extractfile(member)
                if stream is None:
                    raise ValueError("blob archive member cannot be read")
                data = stream.read()
                if hashlib.sha256(data).hexdigest() != source["sha256"]:
                    raise ValueError("SHA-256 mismatch: " + sha)
            else:
                archive_path = safe_path(source["branch_archive_path"])
                repo_root = ROOT.parents[1]
                data = (repo_root / archive_path).read_bytes()
            if git_blob(data) != sha:
                raise ValueError("Git blob hash mismatch: " + sha)
            target = destination.joinpath(*path.parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("xb") as f:
                f.write(data)
            if item["mode"] == "100755":
                target.chmod(0o755)
    print(f"Restored {len(seen)} unique files for {matches[0]['sha']} into {destination}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
