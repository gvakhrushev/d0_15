#!/usr/bin/env python3
"""Export a pinned D0 reading packet; this does not launch or accept research."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
from datetime import datetime, timezone


class PreparationError(Exception):
    pass


def command(args: list[str], cwd: Path | None = None) -> bytes:
    env = dict(os.environ, GIT_NO_REPLACE_OBJECTS="1")
    try:
        result = subprocess.run(args, cwd=cwd, env=env, capture_output=True,
                                check=False, timeout=120)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise PreparationError(f"Cannot run {args[0]}: {exc}") from exc
    if result.returncode:
        error = result.stderr.decode("utf-8", errors="replace").strip()
        raise PreparationError(f"{args[0]} failed: {error[:1200]}")
    return result.stdout


def git(repo: Path, *args: str) -> bytes:
    return command(["git", "-C", str(repo), *args])


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def require(condition: bool, message: str) -> None:
    if not condition:
        raise PreparationError(message)


def prepare(repo: Path, output: Path, baseline: Path,
            verify_remote: bool = False) -> dict:
    repo = repo.expanduser().resolve(strict=True)
    actual = Path(git(repo, "rev-parse", "--show-toplevel").decode().strip()).resolve()
    require(actual == repo, f"Worktree root mismatch: requested {repo}, Git reports {actual}")
    output = output.expanduser().absolute()
    require(not os.path.lexists(output), f"Output already exists or is a symlink: {output}")
    require(output.parent.is_dir(), "Output parent must already exist")
    output = output.parent.resolve(strict=True) / output.name
    require(not os.path.lexists(output), f"Output already exists: {output}")
    git_directory = Path(git(repo, "rev-parse", "--absolute-git-dir").decode().strip()).resolve()
    require(not output.is_relative_to(git_directory), "Output must stay outside Git metadata")
    require(not baseline.is_symlink(), "Baseline must not be a symlink")
    baseline_bytes = baseline.read_bytes()
    config = json.loads(baseline_bytes)
    require(isinstance(config, dict), "Baseline must be a JSON object")
    refs = config.get("refs")
    sources = config.get("sources")
    require(isinstance(refs, dict) and bool(refs), "Baseline needs nonempty refs")
    require(isinstance(sources, list) and bool(sources), "Baseline needs nonempty sources")
    repository_url = config.get("repository_url")
    require(isinstance(repository_url, str) and bool(repository_url)
            and not repository_url.startswith("-"), "Invalid repository_url")

    for name, entry in refs.items():
        require(isinstance(entry, dict), f"Invalid ref {name}")
        pin = entry.get("sha", "")
        remote_ref = entry.get("remote_ref", "")
        require(isinstance(pin, str) and bool(re.fullmatch(r"[0-9a-f]{40}", pin)),
                f"Ref {name} needs a full lowercase 40-character commit SHA")
        require(isinstance(remote_ref, str) and remote_ref.startswith("refs/"),
                f"Ref {name} needs an exact remote_ref")
        require(git(repo, "cat-file", "-t", pin).strip() == b"commit",
                f"Ref {name} does not name a commit")

    remote_values: dict[str, str] = {}
    if verify_remote:
        requested = sorted({entry["remote_ref"] for entry in refs.values()})
        lines = command(["git", "ls-remote", repository_url, *requested]).decode().splitlines()
        remote_values = dict((ref, pin) for pin, ref in (line.split() for line in lines))
        for name, entry in refs.items():
            require(remote_values.get(entry["remote_ref"]) == entry["sha"],
                    f"Remote pin mismatch or missing ref: {name} ({entry['remote_ref']})")

    files: dict[str, bytes] = {"baseline.json": baseline_bytes}
    source_receipts = []
    seen = set()
    for source in sources:
        require(isinstance(source, dict), "Each source must be an object")
        identity = source.get("id", "")
        require(isinstance(identity, str) and bool(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,95}", identity)),
                "Invalid source id")
        require(identity not in seen, f"Duplicate source id: {identity}")
        seen.add(identity)
        reference, path = source.get("ref"), source.get("path")
        require(isinstance(reference, str) and reference in refs, f"Unknown ref for {identity}")
        require(isinstance(path, str) and bool(path) and "\\" not in path,
                f"Invalid source path for {identity}")
        parsed = PurePosixPath(path)
        require(not parsed.is_absolute() and ".." not in parsed.parts,
                f"Source path must stay inside the repository: {identity}")
        pin = refs[reference]["sha"]
        object_spec = f"{pin}:{path}"
        blob = git(repo, "rev-parse", "--verify", object_spec).decode().strip()
        require(git(repo, "cat-file", "-t", blob).strip() == b"blob",
                f"Source is not a Git blob: {identity}")
        full = git(repo, "cat-file", "blob", blob)
        lines = full.splitlines(keepends=True)
        bounded = "start_line" in source or "end_line" in source
        start = source.get("start_line", 1)
        end = source.get("end_line", len(lines))
        if bounded:
            require(type(start) is int and type(end) is int
                    and 1 <= start <= end <= len(lines), f"Invalid line range for {identity}")
            exported = b"".join(lines[start - 1:end])
        else:
            exported = full
        target = f"sources/{identity}.txt"
        files[target] = exported
        source_receipts.append({"id": identity, "ref": reference, "commit": pin,
                                "path": path, "blob": blob,
                                "full_blob_sha256": sha256(full),
                                "full_blob_bytes": len(full),
                                "start_line": start if bounded else None,
                                "end_line": end if bounded else None,
                                "output": target, "export_sha256": sha256(exported),
                                "export_bytes": len(exported)})

    package = baseline.parent
    for directory, paths in (("docs", package.glob("*.md")),
                             ("prompts", (package / "prompts").glob("*.md"))):
        for path in sorted(paths):
            require(path.is_file() and not path.is_symlink(), f"Unsafe package input: {path}")
            files[f"{directory}/{path.name}"] = path.read_bytes()
    receipt = {
        "format_version": 1,
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "repository_url": repository_url,
        "source_repository": str(repo),
        "workspace_head": git(repo, "rev-parse", "HEAD").decode().strip(),
        "refs": refs,
        "remote_verification": "matched" if verify_remote else "not_checked",
        "remote_refs": remote_values,
        "baseline_sha256": sha256(baseline_bytes),
        "sources": source_receipts,
        "files": {name: {"sha256": sha256(data), "bytes": len(data)}
                  for name, data in sorted(files.items())},
        "scope": "Pinned reading packet only; no agent launch, proof replay or scientific acceptance.",
    }
    output.mkdir()  # Exclusive creation: never reuse an existing run directory.
    for name, data in files.items():
        target = output / name
        target.parent.mkdir(exist_ok=True)
        with target.open("xb") as stream:
            stream.write(data)
    with (output / "receipt.json").open("x", encoding="utf-8") as stream:
        json.dump(receipt, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    return receipt


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True, help="Exact Git worktree root")
    parser.add_argument("--output", type=Path, required=True, help="New directory under an existing parent")
    parser.add_argument("--baseline", type=Path,
                        default=Path(__file__).with_name("baseline.json"))
    parser.add_argument("--verify-remote", action="store_true", help="Compare all pins with live remote refs")
    args = parser.parse_args()
    try:
        result = prepare(args.repo, args.output, args.baseline, args.verify_remote)
    except (PreparationError, OSError, ValueError, TypeError) as exc:
        print(f"Preparation failed: {exc}", file=sys.stderr)
        return 1
    print(f"Prepared {len(result['sources'])} pinned sources in {args.output}")
    print(f"Remote pins: {result['remote_verification']}; scientific validation: not performed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
