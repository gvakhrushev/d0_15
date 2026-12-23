#!/usr/bin/env python3
"""Remove exact merged heads included in main, with a lease for each Git ref.

The workflow checks out a shallow clone, so use GitHub to check ancestry.
A prior audit of a branch name says nothing about a new branch under that name.
Dry runs only use the read API. A live run uses the checkout's Git credentials.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import urllib.error
import urllib.request

API = "https://api.github.com"
REPO = os.environ.get("GITHUB_REPOSITORY", "gvakhrushev/d0_15")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
REMOTE = f"https://github.com/{REPO}.git"

PROTECTED = {
    "main",
    "archive-d0v15-main",
    # read_pin() in check_quantile_clock_execution.py resolves this exact remote ref.
    "exp/a4d-joint-response-continuation-2026-10-16",
}


def request(path: str):
    if not TOKEN:
        raise RuntimeError("GITHUB_TOKEN is required")
    req = urllib.request.Request(
        API + path,
        headers={
            "Authorization": f"Bearer {TOKEN}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "d0-branch-hygiene",
        },
    )
    try:
        with urllib.request.urlopen(req) as resp:
            data = resp.read()
            return json.loads(data) if data else None
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"GitHub API GET {path} failed: {exc.code} {body}") from exc


def paged(path: str) -> list[dict]:
    out: list[dict] = []
    page = 1
    sep = "&" if "?" in path else "?"
    while True:
        batch = request(f"{path}{sep}per_page=100&page={page}")
        assert isinstance(batch, list)
        out.extend(batch)
        if len(batch) < 100:
            return out
        page += 1


def local_ref(side: dict | None) -> str | None:
    if side and (side.get("repo") or {}).get("full_name") == REPO:
        return side.get("ref")
    return None


def candidates(branches, closed, open_prs) -> dict[str, str]:
    # An open stacked PR can depend on a branch as its base.
    blocked = PROTECTED | {b["name"] for b in branches if b.get("protected")}
    blocked.update(local_ref(pr.get(side)) for pr in open_prs for side in ("base", "head"))
    heads = {b["name"]: b["commit"]["sha"] for b in branches}
    merged = {(local_ref(p.get("head")), (p.get("head") or {}).get("sha"))
              for p in closed if p.get("merged_at")}
    main = heads["main"]
    result = {}
    for name, sha in sorted(heads.items()):
        if name in blocked or (name, sha) not in merged:
            continue
        # A merge into another branch need not have reached main.
        comparison = request(f"/repos/{REPO}/compare/{sha}...{main}?per_page=1")
        if comparison["merge_base_commit"]["sha"] == sha:
            result[name] = sha
    return result


def delete_exact(plan: dict[str, str]) -> None:
    if not plan:
        return
    # Every refspec is a deletion. A late commit aborts the entire batch.
    refs = {f"refs/heads/{name}": oid for name, oid in plan.items()}
    leases = [f"--force-with-lease={ref}:{oid}" for ref, oid in refs.items()]
    subprocess.run(["git", "push", "--atomic", "--no-follow-tags", *leases, REMOTE,
                    *(":" + ref for ref in refs)], check=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    branches = paged(f"/repos/{REPO}/branches")
    closed = paged(f"/repos/{REPO}/pulls?state=closed")
    opened = paged(f"/repos/{REPO}/pulls?state=open")
    plan = candidates(branches, closed, opened)
    print(json.dumps({"branch_count_before": len(branches), "dry_run": args.dry_run,
                      "deleted_or_would_delete": sorted(plan), "commits": plan}, indent=2), flush=True)
    if not args.dry_run:
        delete_exact(plan)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
