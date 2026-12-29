#!/usr/bin/env python3
"""Verify and assemble an archived D0 recovery bundle from its parts."""
from __future__ import annotations
import argparse
import gzip
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import tarfile
import subprocess

ROOT = Path(__file__).resolve().parent

SNAPSHOT = "a66b2e73421a3cf476c90e0e74a32f2bb21a8a1f"


def historical_bytes(path: Path) -> bytes:
    try:
        return path.read_bytes()
    except FileNotFoundError:
        relative = path.relative_to(ROOT).as_posix()
        if not relative.startswith(("chunks/", "snapshots/")):
            raise
        name = path.relative_to(ROOT.parents[1]).as_posix()
        result = subprocess.run(["git", "cat-file", "blob", f"{SNAPSHOT}:{name}"],
                                cwd=ROOT, stdout=subprocess.PIPE)
        if result.returncode:
            raise FileNotFoundError(f"Cannot read {name}. Run git fetch origin tag d0-recovery-20261224")
        return result.stdout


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
        data = historical_bytes(ROOT / "chunks" / name)
        if len(data) != item["bytes"] or hashlib.sha256(data).hexdigest() != item["sha256"]:
            raise ValueError("chunk verification failed: " + name)
        chunks.append(data)
    data = b"".join(chunks)
    if len(data) != entry["bytes"] or hashlib.sha256(data).hexdigest() != entry["sha256"]:
        raise ValueError("complete archive verification failed")
    return data


def open_archive(label: str) -> tarfile.TarFile:
    # The indexes visit members out of order. Inflate the verified chunks once.
    return tarfile.open(fileobj=io.BytesIO(gzip.decompress(read_archive(label))), mode="r:")


def safe_path(value: str) -> PurePosixPath:
    path = PurePosixPath(value)
    if path.is_absolute() or not path.parts or any(x in ("", ".", "..", ".git") for x in path.parts):
        raise ValueError("unsafe archive path: " + value)
    return path


def git_blob(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def read_snapshot(path: Path, expected: str) -> bytes:
    data = historical_bytes(path)
    if git_blob(data) == expected:
        return data
    # A checkout can expand LF to CRLF (notably *.ps1). Only the original
    # manifest blob is admissible, including when CRLF was native to the file.
    original = data.replace(b"\r\n", b"\n")
    if git_blob(original) != expected:
        raise ValueError("Git blob mismatch: " + expected)
    return original


def indexed_blob(archive: tarfile.TarFile, info: dict, sha: str) -> bytes:
    if "archive_member" not in info:
        return read_snapshot(ROOT.parents[1] / safe_path(info["branch_archive_path"]), sha)
    member = archive.getmember(info["archive_member"])
    if not member.isfile():
        raise ValueError("blob archive member is not a file")
    stream = archive.extractfile(member)
    if stream is None:
        raise ValueError("unreadable blob: " + sha)
    with stream:
        data = stream.read()
    if hashlib.sha256(data).hexdigest() != info["sha256"] or git_blob(data) != sha:
        raise ValueError("archived blob mismatch: " + sha)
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
