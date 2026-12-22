#!/usr/bin/env python3
"""Run each registered Python entry once. Report execution separately from claim status."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
import csv
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
SKIP = re.compile(r"^[ \t]*SKIP(?:_[A-Z0-9_]+)?(?:\s|:|$)", re.MULTILINE)
OPEN = re.compile(r"^RESULT: HONEST-OPEN rc=2\b", re.MULTILINE)


def registered(root):
    index = defaultdict(list)
    for path in (root / "04_CERTIFICATES").rglob("*.py"):
        index[path.name].append(path)
    owners = defaultdict(dict)
    with (root / "02_REGISTRY/claims.csv").open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            for token in re.findall(r"[A-Za-z0-9_./-]+\.py", row["python_cert"]):
                owners[Path(token).name][row["claim_id"]] = row["release_status"]
    items = []
    for name, claims in sorted(owners.items()):
        paths = index[name]
        if len(paths) != 1:
            raise ValueError(f"MISSING_OR_AMBIGUOUS {name} ({len(paths)} matches)")
        items.append((paths[0], claims))
    return items


def inventory(root, entries, output):
    """One CSV row per direct link, or one empty link for an unlisted file."""
    links = dict(entries)
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(("path", "claim_id", "release_status"))
    for path in sorted((root / "04_CERTIFICATES").rglob("*.py")):
        owners = links.get(path, {"": ""})
        for key, status in sorted(owners.items()):
            writer.writerow((path.relative_to(root).as_posix(), key, status))


def classify(code, stdout, claims):
    # A traceback or partial run must not become a success just because
    # "SKIP" appears in an error message, comment, or earlier stage.
    if code == 2 and OPEN.search(stdout) and set(claims.values()) == {"PROOF-TARGET"}:
        return "OPEN"
    if code != 0 or OPEN.search(stdout):
        return "FAIL"
    if SKIP.search(stdout):
        return "SKIP"
    return "PASS"


def run(root, path, claims, timeout):
    env = dict(os.environ, PYTHONHASHSEED="0", PYTHONDONTWRITEBYTECODE="1")
    env.pop("PYTHONOPTIMIZE", None)  # Many proofs still use Python assertions.
    try:
        process = subprocess.run([sys.executable, str(path)], cwd=root, env=env,
                                 timeout=timeout, capture_output=True)
        code = process.returncode
        status = classify(code, process.stdout.decode(errors="replace"), claims)
    except subprocess.TimeoutExpired as exc:
        process, status, code = exc, "TIMEOUT", 124
    log = (process.stdout or b"") + b"\n" + (process.stderr or b"")
    return path.name, status, code, ";".join(sorted(claims)), log.decode(errors="replace")[-4000:]


def main(argv=None, root=ROOT):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--list", action="store_true",
                        help="print all Python files and direct claim links as CSV without running them")
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--timeout", type=int, default=30)
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--offset", type=int, default=0)
    parser.add_argument("--exclude", action="append", default=[], help="exclude a name or substring")
    args = parser.parse_args(argv)
    if min(args.workers, args.timeout) < 1 or min(args.limit, args.offset) < 0:
        parser.error("workers and timeout must be positive, limit and offset nonnegative")
    try:
        entries = registered(root)
    except ValueError as exc:
        parser.error(str(exc))
    if args.list:
        if args.offset or args.limit or args.exclude:
            parser.error("--list describes the full directory. Selection options apply to runs.")
        inventory(root, entries, sys.stdout)
        return 0
    selected = [(path, claims) for path, claims in entries
                if not any(pattern in path.name for pattern in args.exclude)]
    jobs = selected[args.offset:][:args.limit or None]
    if not jobs:
        parser.error("no registered certificates selected")
    results = []
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        tasks = [pool.submit(run, root, path, claims, args.timeout) for path, claims in jobs]
        for future in as_completed(tasks):
            row = future.result()
            results.append(row)
            name, status, code, ids, tail = row
            if status != "PASS":
                print(f"{status:7} {name} rc={code} claims={ids}")
                if status in {"FAIL", "TIMEOUT"}:
                    print(tail)
    counts = Counter(r[1] for r in results)
    print("SUMMARY", dict(sorted(counts.items())), "total", len(results), "registered", len(entries))
    outdir = root / ".build"
    outdir.mkdir(exist_ok=True)
    with (outdir / "cert_results.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["cert", "status", "returncode", "claims", "tail"])
        writer.writerows(sorted(results))
    return int(bool(counts["FAIL"] or counts["TIMEOUT"]))


if __name__ == "__main__":
    raise SystemExit(main())
