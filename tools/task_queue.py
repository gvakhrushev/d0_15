#!/usr/bin/env python3
"""Live view and create-only pickup for the opt-in WORKER tracks in 00_WORK."""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import pathlib
import re
import subprocess
import sys
import uuid

from task_dispatch import REPO, existing_execution, field, metadata, open_prs

ROOT = pathlib.Path(__file__).resolve().parents[1]
MANIFEST = "00_WORK/manifest.json"
VIEWS = [MANIFEST, "00_WORK/STATUS.md", "README.md"]
PARENT = "CTRL-D0-PARALLEL-PROGRAM"


def run(root, *argv, timeout=45):
    try:
        return subprocess.run(argv, cwd=root, text=True, capture_output=True, check=True,
                              timeout=timeout).stdout.strip()
    except subprocess.CalledProcessError as exc:
        raise ValueError(exc.stderr.strip() or f"{argv[0]} failed") from exc
    except subprocess.TimeoutExpired as exc:
        raise ValueError(f"{argv[0]} timed out, check remote state before retrying") from exc


def remote(root):
    for flags in ([], ["--push"]):
        url = run(root, "git", "remote", "get-url", "--all", *flags, "origin")
        if url.removesuffix(".git") not in {f"https://github.com/{REPO}", f"git@github.com:{REPO}",
                                           f"ssh://git@github.com/{REPO}"}:
            raise ValueError(f"expected one canonical origin for {REPO}")
    lines = run(root, "git", "ls-remote", "--heads", "origin", "refs/heads/main",
                "refs/heads/wrk/*").splitlines()
    refs = {}
    for line in lines:
        sha, ref = line.split()
        refs[ref.removeprefix("refs/heads/")] = sha
    if not re.fullmatch("[0-9a-f]{40}", refs.get("main", "")):
        raise ValueError("cannot resolve origin/main")
    return refs


def info(pr):
    def value(key):
        values = metadata(pr.get("body") or "", key)
        return values[0] if len(values) == 1 else ""
    return dict(number=pr["number"], url=pr["html_url"], draft=pr["draft"],
                task=value("Task"), role=value("Class"), lifecycle=value("Lifecycle") or "?",
                agent=value("Agent") or (pr.get("user") or {}).get("login", "?"),
                step=value("Step"), blocker=value("Blocker"), next=value("Next"),
                title=pr.get("title", ""), branch=pr["head"]["ref"], sha=pr["head"]["sha"])


def blob_oid(raw):
    return hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()


def github_text(root, blob):
    """One EXPENSIVE brief exceeds GitHub's GraphQL text limit."""
    oid = blob["oid"]
    if not re.fullmatch("[0-9a-f]{40}", oid):
        raise ValueError("invalid queue blob ID")
    if blob["isTruncated"] is True:
        full = json.loads(run(root, "gh", "api", "--hostname", "github.com",
                              f"repos/{REPO}/git/blobs/{oid}"))
        if full["sha"] != oid or full["encoding"] != "base64":
            raise ValueError(f"invalid GitHub blob {oid}")
        raw = base64.b64decode("".join(full["content"].split()), validate=True)
    elif blob["isTruncated"] is False and isinstance(blob["text"], str):
        raw = blob["text"].encode("utf-8")
    else:
        raise ValueError(f"missing GitHub text for {oid}")
    if blob_oid(raw) != oid:
        raise ValueError(f"incomplete or changed GitHub blob {oid}")
    return raw.decode("utf-8")


def published_texts(root, sha, paths):
    """Use local Git objects when present. A new main may not be fetched yet."""
    try:
        return {p: run(root, "git", "--no-replace-objects", "cat-file", "blob", f"{sha}:{p}")
                for p in paths}
    except ValueError:
        pass
    owner, repo = REPO.split("/")
    result = {}
    for start in range(0, len(paths), 100):
        batch = paths[start:start + 100]
        fields = " ".join(
            f"p{i}: object(expression:{json.dumps(sha + ':' + p)}) "
            "{ ... on Blob { oid text isTruncated } }" for i, p in enumerate(batch))
        query = (f'query {{ repository(owner:{json.dumps(owner)}, name:{json.dumps(repo)}) '
                 f'{{ {fields} }} }}')
        response = json.loads(run(root, "gh", "api", "--hostname", "github.com",
                                  "graphql", "-f", f"query={query}"))
        try:
            if response.get("errors"):
                raise ValueError(f"GitHub could not read the queue at {sha}")
            objects = response["data"]["repository"]
            for i, path in enumerate(batch):
                result[path] = github_text(root, objects[f"p{i}"])
        except (AttributeError, TypeError, KeyError) as exc:
            raise ValueError(f"missing or invalid queue files at {sha}") from exc
    return result


def published_queue(root, sha):
    """Read the manifest and briefs at the same revision without changing refs."""
    manifest = json.loads(published_texts(root, sha, [MANIFEST])[MANIFEST])
    paths = [t["brief"] for t in manifest["tasks"] if t["class"] != "CONTROL"]
    if any(not isinstance(p, str) or not re.fullmatch(r"00_WORK/tasks/[^/]+\.md", p) for p in paths):
        raise ValueError("expected task briefs directly under 00_WORK/tasks")
    return manifest, published_texts(root, sha, paths)


def queue_rows(root, manifest, prs, refs, hold="", *, briefs=None):
    """One first-in-line candidate per track. PRs stay visible through retirement."""
    rows, seen, busy, owners = [], set(), set(), {}
    for pr in prs:
        p = info(pr)
        if p["role"] == "WORKER" or p["branch"].startswith("wrk/"):
            busy.add(p["task"] if p["task"].startswith("WRK-") else f"#{p['number']}")
    for t in manifest["tasks"]:
        tid, track = t["id"], t.get("track")
        if t["class"] == "CONTROL":
            continue
        path = t["brief"]
        text = briefs[path] if briefs is not None else (root / path).read_text(encoding="utf-8")
        branch = field(text, "Branch")
        # A reservation without a PR is keyed by this name. Match validate_work.
        if briefs is not None and track and branch != "wrk/" + tid[4:].lower():
            raise ValueError(f"{tid}: expected canonical branch")
        row = dict(task=tid, track=track, role=t["class"], state=t["state"], branch=branch,
                   brief=t["brief"], goal=t["exit_condition"], pr=None, reason="", available=False)
        rows.append(row)
        try:
            pr, _ = existing_execution(prs, tid, branch)
        except ValueError as exc:
            row["reason"] = str(exc)
            hold = "resolve conflicting PR metadata"
            continue
        if pr:
            row["pr"] = info(pr)
            seen.add(pr["number"])
            row["reason"] = f"PR #{pr['number']}"
            busy.discard(f"#{pr['number']}")
        elif branch in refs:
            row["reason"] = f"origin/{branch} @ {refs[branch][:10]} without open PR"
        elif t["state"] != "PLANNED":
            row["reason"] = f"{t['state']} without open PR"
        if row["reason"]:
            if t["class"] == "WORKER":
                busy.add(tid)
            if track:
                owners[track] = tid
    slots = max(0, manifest["limits"]["WORKER"] - len(busy))
    prev = {}
    for row in rows:
        track = row["track"]
        earlier = prev.get(track)
        prev[track] = row["task"]
        if row["reason"]:
            continue
        if not track:
            row["reason"] = "use task_dispatch.py separately"
        elif track in owners:
            row["reason"] = "occupied by " + owners[track]
        elif earlier:
            row["reason"] = "after " + earlier
        elif hold:
            row["reason"] = hold
        elif not slots:
            row["reason"] = "WORKER capacity reserved"
        else:
            row["available"] = True
            slots -= 1
    return dict(rows=rows, worker_wip=len(busy), limit=manifest["limits"]["WORKER"],
                main=refs.get("main"), hold=hold,
                other_prs=[info(p) for p in prs if p["number"] not in seen])


def matches_views(root, revision, oids):
    files = run(root, "git", "--no-replace-objects", "ls-tree", "-r", revision, "--", *VIEWS)
    expected = {f"100644 blob {oid}\t{name}" for name, oid in zip(VIEWS, oids)}
    return len(oids) == len(VIEWS) and set(files.splitlines()) == expected


def checkout_hold(root, base, branch=None):
    """Local checks only. Repeat them after the live lookups and before start writes."""
    if run(root, "git", "rev-parse", "HEAD") != base:
        return "use fresh worktree at origin/main"
    if branch and run(root, "git", "branch", "--show-current") != branch:
        return f"use the assigned branch {branch}"
    if run(root, "git", "--no-replace-objects", "status", "--porcelain", "--untracked-files=normal"):
        return "use a clean worktree"
    # These files are rewritten and staged by start. Git status can hide changes
    # under assume-unchanged and skip-worktree, and git add can miss those paths.
    entries = run(root, "git", "ls-files", "-v", "--", *VIEWS).splitlines()
    if set(entries) != {"H " + path for path in VIEWS}:
        return "check index flags on the queue views"
    # Even a clean stat cache can hide a same-size edit with the same timestamp.
    # Let Git account for checkout line endings, without writing any objects.
    oids = run(root, "git", "--no-replace-objects", "hash-object", "--", *VIEWS).splitlines()
    if not matches_views(root, base, oids):
        return "local queue views differ from origin/main"
    return ""


def local_hold(root, published, briefs):
    try:
        local = json.loads((root / MANIFEST).read_text(encoding="utf-8"))
        if json.dumps(local) != json.dumps(published):
            return "local manifest differs from origin/main"
        for path, text in briefs.items():
            if (root / path).read_text(encoding="utf-8").strip() != text.strip():
                return f"local brief differs from origin/main: {path}"
    except (OSError, ValueError):
        return "local manifest or task brief unavailable"
    return ""


def snapshot(root, manifest=None, prs=None, offline=False):
    """Start and display share the published queue. Only offline uses local rows."""
    if offline:
        if manifest is None:
            manifest = json.loads((root / MANIFEST).read_text(encoding="utf-8"))
        return queue_rows(root, manifest, [], {}, "UNVERIFIED (--offline)")
    if prs is None:
        prs = open_prs(root)
    refs = remote(root)
    hold = checkout_hold(root, refs["main"])
    if manifest is not None and hold:
        raise ValueError(hold)
    published, briefs = published_queue(root, refs["main"])
    hold = hold or local_hold(root, published, briefs)
    # Python considers True, 1 and 1.0 equal. JSON types and key order affect the output.
    if manifest is not None and (hold or json.dumps(manifest) != json.dumps(published)):
        raise ValueError(hold or "start manifest differs from origin/main")
    return queue_rows(root, published, prs, refs, hold, briefs=briefs)


def require_start(root, manifest, tid, prs=None, *, check_branch=False):
    board = snapshot(root, manifest, prs)
    row = next((r for r in board["rows"] if r["task"] == tid and r["track"]), None)
    if not row or not row["available"]:
        raise ValueError(f"{tid}: " + (row["reason"] if row else "not a tracked WORKER"))
    if check_branch and run(root, "git", "branch", "--show-current") != row["branch"]:
        raise ValueError(f"use the assigned branch {row['branch']}")
    return row, board["main"]


def has_upstream_config(root, branch):
    keys = run(root, "git", "config", "--null", "--name-only", "--list").split("\0")
    return any(f"branch.{branch}.{key}" in keys for key in ("remote", "merge", "pushremote"))


def checked_start(root, base, branch, outputs):
    """Publish only a single start commit with the three expected queue files."""
    git = ("git", "--no-replace-objects")
    head = run(root, *git, "rev-parse", "HEAD")
    if (run(root, *git, "branch", "--show-current") != branch or
            run(root, *git, "show", "-s", "--format=%P", head) != base):
        raise ValueError("branch or commit changed during pickup; inspect before retrying")
    names = run(root, *git, "diff", "--no-renames", "--name-only", base, head).splitlines()
    oids = [blob_oid(outputs[root / name]) for name in VIEWS]
    if set(names) - set(VIEWS) or not matches_views(root, head, oids):
        raise ValueError("start commit differs from generated views; inspect the local commit")
    return head


def claim(root, manifest, tid, agent):
    import task_lifecycle
    if not agent or agent == "SESSION" or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{1,63}", agent):
        raise ValueError("supply --agent with a distinct session name (2-64 ASCII characters)")
    row, base = require_start(root, manifest, tid)
    branch = row["branch"]
    brief = run(root, "git", "--no-replace-objects", "cat-file", "blob", f"{base}:{row['brief']}")
    primary = field(brief, "Primary artifact")
    if run(root, "git", "branch", "--show-current") == branch:
        # A moved main can interrupt pickup after switch, before start. Only
        # retry in place on the clean live base checked above. Even a gone
        # upstream can leave tracking configuration that must be preserved.
        if has_upstream_config(root, branch):
            raise ValueError(f"{branch} already has upstream configuration")
        gitdir = root / run(root, "git", "rev-parse", "--git-dir")
        pending = ("MERGE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD", "rebase-merge",
                   "rebase-apply", "sequencer", "BISECT_START")
        if any((gitdir / name).exists() for name in pending):
            raise ValueError(f"{branch} has a Git operation in progress")
    else:
        run(root, "git", "switch", "-c", branch)
    # Lifecycle rechecks the live gate, including the exact branch, before writing.
    try:
        outputs = task_lifecycle.transition(tid, "start", pickup_base=base)
    except task_lifecycle.LifecycleError as exc:
        raise ValueError(str(exc)) from exc
    if (not outputs or any(p.read_bytes() != data for p, data in outputs.items()) or
            run(root, "git", "--no-replace-objects", "diff", "--cached", "--name-only")):
        raise ValueError("files changed during pickup; inspect the worktree and index")
    # The three paths are already tracked. Commit only them, without a separate add.
    run(root, "git", "commit", "-m", f"Start {tid} ({agent})", "-m", f"Claim: {uuid.uuid4()}", "--", *VIEWS)
    head = checked_start(root, base, branch, outputs)
    ref = "refs/heads/" + branch
    # Empty expected object allows only creation. A racing winner cannot be overwritten.
    print(f"Reserving {branch} for {agent}. On interruption check remote SHA before recovery.")
    run(root, "git", "push", "--no-follow-tags", f"--force-with-lease={ref}:", "origin", f"{head}:{ref}")
    print(f"Reserved {branch} @ {head}. If PR creation fails, retain this branch for the same owner.")
    refs = remote(root)
    if refs.get(branch) != head or refs["main"] != base:
        raise ValueError("remote moved during pickup; reconcile this reservation before opening the Draft")
    if run(root, "git", "rev-parse", "HEAD") != head or run(root, "git", "branch", "--show-current") != branch:
        raise ValueError("local branch moved during pickup; inspect the published reservation")
    # A push by object ID cannot set the local branch's upstream itself.
    tracking = "refs/remotes/origin/" + branch
    if (run(root, "git", "for-each-ref", "--format=%(objectname)", tracking) == head
            and not has_upstream_config(root, branch)):
        run(root, "git", "branch", f"--set-upstream-to={tracking}", branch)
    existing, _ = existing_execution(open_prs(root), tid, branch)
    if existing:
        raise ValueError(f"PR #{existing['number']} found after reservation; reconcile, do not duplicate")
    body = "\n".join(f"{key}: {val}" for key, val in [
        ("Repository", REPO), ("Task", tid), ("Class", "WORKER"), ("Lifecycle", "IN_PROGRESS"),
        ("Baseline", base), ("Primary-Artifact", primary), ("Agent", agent),
        ("Step", "Preparation"), ("Next", "Reconcile source revisions and run the first control"),
        ("Blocker", "—")]) + f"\n\n## Goal\n\n{row['goal']}\n\n[Brief](https://github.com/{REPO}/blob/{base}/{row['brief']})"
    print(run(root, "gh", "pr", "create", "--repo", REPO, "--draft", "--base", "main", "--head",
              branch, "--title", f"{tid} · {row['track']}", "--body", body, timeout=90))


def enqueue(root, manifest, args):
    """Register an authored WORKER brief on a CONTROL branch; no push or launch."""
    from render_work_status import generate_views
    from validate_agent_protocol import ProtocolError, validate_brief
    from validate_work import WorkValidationError, validate_work
    tid = args.enqueue
    if not re.fullmatch(r"WRK-D0-[A-Z0-9-]+", tid) or "A4D" in tid:
        raise ValueError("expected a non-gravity WRK-D0-... ID")
    if not args.track or not args.affected or not args.goal:
        raise ValueError("supply --track, --affected CLAIM (repeatable) and --goal")
    if not run(root, "git", "branch", "--show-current").startswith("control/"):
        raise ValueError("registration requires a separate control/ branch")
    if any(t["id"] == tid for t in manifest["tasks"]):
        raise ValueError(f"{tid} already registered")
    path = f"00_WORK/tasks/{tid}.md"
    text = (root / path).read_text(encoding="utf-8")
    task = {"id": tid, "class": "WORKER", "parent": PARENT, "state": "PLANNED",
            "affected_claims": args.affected, "exit_condition": args.goal, "brief": path, "track": args.track}
    try:
        validate_brief(task, text)
    except ProtocolError as exc:
        raise ValueError(str(exc)) from exc
    branch = field(text, "Branch")
    refs = remote(root)
    if run(root, "git", "merge-base", "HEAD", refs["main"]) != refs["main"]:
        raise ValueError("update CONTROL branch from current main")
    if branch in refs or existing_execution(open_prs(root), tid, branch)[0]:
        raise ValueError(f"{tid} or its branch already in use")
    previous = {root / name: (root / name).read_bytes() for name in VIEWS}
    try:
        manifest["tasks"].append(task)
        (root / MANIFEST).write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        status, readme, sp, rp = generate_views(root)
        sp.write_text(status, encoding="utf-8")
        rp.write_text(readme, encoding="utf-8")
        validate_work(root)
    except (Exception, KeyboardInterrupt) as exc:
        for file, content in previous.items():
            file.write_bytes(content)
        if isinstance(exc, WorkValidationError):
            raise ValueError(str(exc)) from exc
        raise
    print(f"PLANNED {tid} in {args.track} locally. Review and merge the CONTROL PR before dispatch.")


def display(board, all_prs):
    print(f"main {board['main'] or '?'}  WORKER {board['worker_wip']}/{board['limit']}  {board['hold']}")
    for row in board["rows"]:
        name = f"{row['track'] or '-':10} {row['task']}"
        if row["pr"]:
            p = row["pr"]
            print(f"{name}  {p['lifecycle']}  {p['agent']}  {p['url']}  {p['sha'][:10]}")
            print(f"  Step {p['step']} | Next {p['next']} | Blocker {p['blocker']}")
        else:
            print(f"{name}  {row['state']}  {row['reason'] or '→ --claim'}")
    others = board["other_prs"]
    if others and not all_prs:
        print(f"{len(others)} other open PRs (use --all-prs for detail)")
    for p in others:
        if all_prs or p["role"] in {"WORKER", "EXPENSIVE"}:
            print(f"{p['task']} {p['lifecycle']} {p['agent']} {p['url']} {p['title']}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    action = ap.add_mutually_exclusive_group()
    action.add_argument("--offline", action="store_true",
                        help="show the unverified local plan instead of the published main queue")
    action.add_argument("--claim", metavar="TASK")
    action.add_argument("--enqueue", metavar="TASK")
    ap.add_argument("--track")
    ap.add_argument("--agent")
    ap.add_argument("--affected", action="append", metavar="CLAIM")
    ap.add_argument("--goal")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--all-prs", action="store_true")
    args = ap.parse_args(argv)
    try:
        if args.claim or args.enqueue:
            manifest = json.loads((ROOT / MANIFEST).read_text(encoding="utf-8"))
            if args.json or args.all_prs or (args.claim and args.track):
                ap.error("choose either a view or a single explicit mutation")
            if args.claim:
                claim(ROOT, manifest, args.claim, args.agent)
            else:
                enqueue(ROOT, manifest, args)
        else:
            board = snapshot(ROOT, offline=args.offline)
            if args.track:
                board["rows"] = [r for r in board["rows"] if r["track"] == args.track]
                if not board["rows"]:
                    raise ValueError("no remaining tasks in this track")
            if args.json:
                print(json.dumps(board, indent=2, ensure_ascii=False))
            else:
                display(board, args.all_prs)
        return 0
    except (OSError, KeyError, ValueError, RuntimeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
