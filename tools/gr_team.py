#!/usr/bin/env python3
"""Coordinate bounded assistance to one existing GR owner. Never dispatch a new task."""
from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

import gr_assembly as gr
import gr_consult
from d0_helper_routes import assign, _route_paths

ROOT = gr.ROOT
CAPSULE = Path("02_REGISTRY/research/sources/d0_gr_2026-11-18/followups")
INPUTS = (CAPSULE, CAPSULE.parents[1] / "d0_native_execution_domain_2026-10-24")
DEFAULT = ROOT / gr.DIRECTORY / "examples" / "source_replay.json"


def frontier(model, target, closed):
    """Walk backwards, retaining alternative proof methods. Rank only open leaves."""
    pending, seen, via = [target], set(), {}
    while pending:
        node = pending.pop()
        if node in closed or node in seen:
            continue
        seen.add(node)
        for method in model["obligations"][node]["methods"]:
            for dep in set(method["requires"]) - closed:
                via.setdefault(dep, set()).add(node)
                pending.append(dep)
    ready = gr.readiness(model, closed)
    return sorted((dict(id=k, consumers=sorted(via.get(k, set())),
                        downstream=len(gr.downstream(model, k) & seen))
                   for k in seen & ready), key=lambda row: (-row["downstream"], row["id"]))


def prepare(model, plan):
    require = gr.require
    binding = model["contract"]["task_bindings"][plan["task"]]
    closed = gr.evaluate(model)["closed"]
    target = binding["consumer"]
    roots = frontier(model, target, closed)
    owner = plan["owner"]
    require(owner in binding["obligations"] and owner in {r["id"] for r in roots},
            "owner must be on the open frontier of this task's consumer")
    rows = gr.records(plan["helpers"], "helpers")
    require(1 <= len(rows) <= 20, "one batch supports 1 to 20 helper briefs")
    for name, row in rows.items():
        require(row.get("role") in ("proof", "map", "verification", "falsification", "integration"),
                f"{name}: invalid role")
        gr.text_field(row["question"], name)
        gr.text_field(row["key"], name)
        for field in ("priority", "cost"):
            require(type(row[field]) is int and row[field] >= int(field == "cost"), f"{name}: invalid {field}")
        for field in ("needs", "depends", "paths"):
            gr.string_list(row[field], name)
        _route_paths(row)
        require(set(row["needs"]) <= model["obligations"].keys(), f"{name}: unknown input")
        require(set(row["depends"]) <= rows.keys(), f"{name}: unknown helper")
        gr.text_field(row["argument"], name)
        gr.text_field(row["check"], name)
        require(row["argument"].endswith(".md") and row["check"].endswith((".py", ".lean")),
                f"{name}: pair a written argument with Lean or an executable certificate")
        for field in ("argument", "check"):
            require(str(Path(row[field])) == row[field], "noncanonical evidence path")
            path = gr.path_in(model["root"], row[field])
            require(path.is_file() and path == model["root"] / row[field], f"{name}: missing or linked artifact")
        require(Path(row["check"]).name in (model["root"] / row["argument"]).read_text(encoding="utf8"),
                f"{name}: the argument must reference its companion")
    require(len({row["key"] for row in rows.values()}) == len(rows), "duplicate scientific work key")
    require(len({row["check"] for row in rows.values() if row["role"] == "verification"}) ==
            sum(row["role"] == "verification" for row in rows.values()), "duplicate certificate replay")
    gr.acyclic({k: set(r["depends"]) for k, r in rows.items()}, "helper dependencies")
    return dict(task=plan["task"], owner=owner, carrier=binding["carrier"], target=target,
                assumes=binding["assumes"], frontier=roots, assembly_inputs=sorted(closed),
                helpers=[dict(r, owner=owner) for r in rows.values()])


def route(team, workers, passed=(), busy=()):
    rows = team["helpers"]
    available = set(team["assembly_inputs"])
    blocked, eligible = {}, []
    for row in rows:
        name = row["id"]
        if name in passed or any(r["id"] == name for r in busy):
            continue
        missing = sorted(set(row["needs"]) - available)
        deps = sorted(set(row["depends"]) - set(passed))
        if missing or deps:
            blocked[name] = dict(assembly=missing, helpers=deps)
        else:
            eligible.append(row)
    picks = assign(eligible, workers, busy)
    return dict(assigned=picks, blocked=blocked,
                deferred=sorted({r["id"] for r in eligible} - {r["id"] for r in picks}))


def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args], text=True).strip()


def replayable(row):
    path = Path(row["check"])
    # The runner executes only checked-in Python certificates from this research capsule.
    return (row["role"] == "verification" and not row["paths"] and
            path.parent.parent == CAPSULE and path.name.startswith("check_")
            and path.suffix == ".py" and ".." not in path.parts)


def replay(row, revision):
    with tempfile.TemporaryDirectory(prefix="d0-replay-") as tmp:
        archive = subprocess.check_output(["git", "-C", str(ROOT), "archive", revision, "--", *map(str, INPUTS)])
        subprocess.run(["tar", "-xf", "-", "-C", tmp], input=archive, check=True)
        try:
            run = subprocess.run([sys.executable, "-E", "-B", "-W", "error", row["check"]],
                                 cwd=tmp, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=300)
        except subprocess.TimeoutExpired:
            return dict(ok=False, reason="timeout")
        return dict(ok=run.returncode == 0, code=run.returncode,
                    output_sha256=hashlib.sha256(run.stdout).hexdigest(),
                    tail=run.stdout[-700:].decode(errors="replace"))


def execute(team, size, run, report, publish, consult=None):
    workers = [f"helper-{i:02}" for i in range(1, size + 1)]
    passed, results, pending = set(), {}, {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=size) as pool:
        while True:
            remaining = dict(team, helpers=[r for r in team["helpers"] if r["id"] not in results])
            batch = route(remaining, workers, passed, list(pending.values()))
            if not run:
                return dict(report, **batch)
            for row in batch["assigned"]:
                future = (pool.submit(consult, row) if consult is not None else
                          pool.submit(replay, row, report["head"]))
                pending[future] = row
            snapshot = dict(report, **dict(batch, assigned=list(pending.values())), results=results.copy())
            publish(snapshot)
            if not pending:
                return snapshot
            done, _ = concurrent.futures.wait(pending, return_when=concurrent.futures.FIRST_COMPLETED)
            for future in done:
                row = pending.pop(future)
                try:
                    result = future.result()
                except (OSError, subprocess.SubprocessError) as exc:
                    result = dict(ok=False, reason=str(exc))
                results[row["id"]] = dict(worker=row["worker"], **result)
                if consult is None and result["ok"]:
                    passed.add(row["id"])


def dump(data):
    return json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path, nargs="?", default=DEFAULT)
    parser.add_argument("--jobs", type=int, default=5, choices=range(1, 21))
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--consult", action="store_true", help="send only the explicit questions to the supplied URL")
    parser.add_argument("--endpoint", default="")
    parser.add_argument("--reviewed-digest", help="plan_digest from the reviewed plan output")
    parser.add_argument("--model", default="")
    parser.add_argument("--max-calls", type=int, default=0)
    parser.add_argument("--tokens", type=int, default=2048)
    mode.add_argument("--replay", action="store_true", help="run trusted Python companions on clean HEAD")
    parser.add_argument("--state", type=Path, help="new JSON file outside this checkout for a single lead")
    args = parser.parse_args(argv)
    try:
        head = git("rev-parse", "HEAD")
        plan = json.loads(args.plan.read_text(encoding="utf8"))
        team = prepare(gr.load(ROOT), plan)
        if args.consult:
            gr.require(args.state and 1 <= args.tokens <= 16384,
                       "consultation requires a new external --state file and 1 to 16384 tokens")
            gr_consult.validate(team, args.endpoint, args.model, args.max_calls)
            service = gr_consult.provenance(args.endpoint, args.reviewed_digest, gr.digest(plan))
        if args.replay:
            gr.require(all(replayable(row) for row in team["helpers"]),
                       "only read-only Python verification briefs support replay")
        # A clean tracked snapshot binds the DAG, the argument, all imports and the checker.
        paths = [gr.DIRECTORY, *map(str, INPUTS)] + [r["argument"] for r in team["helpers"]]
        paths.extend(r["check"] for r in team["helpers"])
        gr.require(not git("status", "--porcelain", "--untracked-files=all", "--", *paths),
                   "commit assembly and evidence before routing")
        for path in {r[k] for r in team["helpers"] for k in ("argument", "check")}:
            gr.require(git("ls-tree", head, "--", path).startswith("100"), f"untracked artifact: {path}")
        gr.require(head == git("rev-parse", "HEAD"), "HEAD moved during routing")
        report = dict(team, head=head, plan_digest=gr.digest(plan), mode="replay" if args.replay else "plan",
                      scope="Local assistance only. No launch, acceptance or change to GR status.")
        if args.state:
            gr.require(not args.state.resolve().is_relative_to(ROOT), "write scratch state outside the repository")
            args.state.touch(exist_ok=False)

        def publish(data):
            if args.state:
                with tempfile.NamedTemporaryFile("w", dir=args.state.parent, encoding="utf8", delete=False) as f:
                    f.write(dump(data))
                os.replace(f.name, args.state)

        consult = None
        if args.consult:
            report.update(mode="unverified consultation", requested_model=args.model, tokens=args.tokens,
                          service=service, max_calls=args.max_calls)
            key = gr_consult.read_key(args.endpoint)

            def consult(row):
                return gr_consult.ask(row, args.endpoint, args.model, key, args.tokens)

        run = args.replay or args.consult
        result = execute(team, args.jobs, run, report, publish, consult)
        if not run:
            publish(result)
        if args.consult:
            # Do not print arbitrary model-generated text to the terminal, even on failure.
            print(dump({k: {field: val for field, val in v.items() if field in {"ok", "model_match", "finished", "reason", "worker"}}
                        for k, v in result["results"].items()}), end="")
        else:
            sys.stdout.write(dump(result))
        return int(run and (len(result["results"]) != len(team["helpers"])
                                   or not all(r["ok"] for r in result["results"].values())))
    except (ValueError, KeyError, TypeError, OSError, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    sys.exit(main())
