"""Runtime-output helpers for D0 certificates.

Certificate code and immutable inputs live in ``04_CERTIFICATES``.  Anything
produced by executing a certificate belongs under ignored ``.build`` so a
certificate run cannot create a second source of truth in the release tree.
"""
from __future__ import annotations

import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def output_dir(script_file: str | Path) -> Path:
    d = ROOT / ".build" / "cert_outputs" / Path(script_file).stem
    d.mkdir(parents=True, exist_ok=True)
    return d


def output_path(script_file: str | Path, name: str) -> Path:
    return output_dir(script_file) / name


def assert_artifact_matches(path: str | Path, expected_text: str) -> None:
    """Require an immutable tracked artifact to match its deterministic output."""
    artifact = Path(path)
    if not artifact.is_file():
        raise AssertionError(f"missing tracked canonical artifact: {artifact}")

    actual_text = artifact.read_text(encoding="utf-8")
    if actual_text != expected_text:
        actual_hash = hashlib.sha256(actual_text.encode("utf-8")).hexdigest()
        expected_hash = hashlib.sha256(expected_text.encode("utf-8")).hexdigest()
        raise AssertionError(
            "tracked canonical artifact mismatch: "
            f"{artifact} (tracked sha256={actual_hash}, computed sha256={expected_hash})"
        )
