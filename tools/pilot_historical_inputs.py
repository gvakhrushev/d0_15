"""Bind explicitly reviewed replays to exact historical pilot inputs.

Only the isolated research runner applies this overlay. It does not change the
maintained worktree, the certificates, or any mathematical/physical status.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re

from historical_book_inputs import Overlay

DIRECTORY = "02_REGISTRY/research/sources/d0_pilot_historical_inputs_2026-11-29"
MANIFEST = DIRECTORY + "/MANIFEST.json"
MODULE = "tools/pilot_historical_inputs.py"
MANIFEST_SHA256 = "4bf38130437a679976018495b2eddacbd613f318adc54cd142410258f442955c"


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read(root: Path, relative: str) -> bytes:
    path = root / relative
    if path.is_symlink() or not path.resolve().is_relative_to(root.resolve()):
        raise ValueError("Historical pilot input escapes isolated tree: " + relative)
    return path.read_bytes()


def declared_manifest_hash(module_source: bytes) -> str:
    matches = re.findall(rb'^MANIFEST_SHA256 = "([0-9a-f]{64})"$', module_source, re.MULTILINE)
    if len(matches) != 1:
        raise ValueError("Historical pilot manifest binding is missing or ambiguous")
    return matches[0].decode("ascii")


def apply(root: Path, entrypoint: str) -> Overlay | None:
    if not (root / MANIFEST).exists():
        return None
    raw = read(root, MANIFEST)
    if digest(raw) != declared_manifest_hash(read(root, MODULE)):
        raise ValueError("Historical pilot manifest hash mismatch")
    data = json.loads(raw)
    if data.get("schema") != "d0-pilot-historical-inputs/1" or data.get("scope") != "HISTORICAL_REPLAY_NOT_CURRENT_SOURCE_PROOF":
        raise ValueError("Unexpected historical pilot input manifest")
    binding = data["entrypoints"].get(entrypoint)
    if binding is None:
        return None
    if digest(read(root, entrypoint)) != binding["checker_sha256"]:
        raise ValueError("Historical pilot checker hash mismatch: " + entrypoint)
    entries = []
    provenance = []
    targets = set()
    for item in binding["inputs"]:
        target = item["target"]
        if target in targets or target == entrypoint:
            raise ValueError("Duplicate or self-overwriting historical pilot input")
        targets.add(target)
        historical = read(root, item["snapshot"])
        blob = hashlib.sha1(b"blob " + str(len(historical)).encode() + b"\0" + historical).hexdigest()
        if digest(historical) != item["sha256"] or blob != item["git_blob"]:
            raise ValueError("Historical pilot snapshot hash mismatch: " + target)
        maintained = read(root, target)
        entries.append((root / target, maintained, historical))
        provenance.append({"path": target, "sha256": item["sha256"],
                           "git_blob": item["git_blob"], "source_commit": item["source_commit"],
                           "extraction": item.get("extraction", "full source blob"),
                           "maintained_sha256": digest(maintained)})
    metadata = {"mode": data["scope"], "entrypoint": entrypoint,
                "checker_sha256": binding["checker_sha256"], "inputs": provenance}
    overlay = Overlay(entries, metadata)
    written = []
    try:
        for entry in entries:
            entry[0].write_bytes(entry[2])
            written.append(entry)
    except Exception:
        Overlay(written, metadata).restore()
        raise
    return overlay
