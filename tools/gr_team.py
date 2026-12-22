#!/usr/bin/env python3
"""Coordinate bounded assistance to one existing GR owner. Never dispatch a new task."""
from __future__ import annotations

import argparse
import concurrent.futures
from datetime import date
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import threading

import gr_assembly as gr
import gr_consult
from d0_helper_routes import assign, _route_paths

ROOT = gr.ROOT
LEAN_SLOT = threading.Lock()
SOURCES = Path("02_REGISTRY/research/sources")
CAPSULE = SOURCES / "d0_gr_2026-11-18/followups"
INPUTS = (CAPSULE, SOURCES / "d0_native_execution_domain_2026-10-24")
FULL42 = SOURCES / "d0_exact_full42_h4_2026-10-22"
PILOT = SOURCES / "d0_two_agent_pilot_2026-11-13"
# check_blind_comparison imports check_single_sign_source, which in turn
# loads the chart and the round 49 owner at import time.
BLIND_INPUTS = (
    FULL42 / "mp_euler.py",
    FULL42 / "rational_root_center.json",
    PILOT / "open/round49/SC6_ACTIVE_PORT_OWNER_CHECK.json",
    PILOT / "direct/round12/compile_source_selectors.py",
    PILOT / "direct/round12/SELECTOR_COMPILATION.json",
    PILOT / "direct/round12/TEN_SIGN_REPORT_PALETTE.json",
)
EXTRA_INPUTS = {
    CAPSULE / "2026-12-17/check_blind_comparison.py": BLIND_INPUTS,
    CAPSULE / "2026-12-17/check_blind_balance.py": BLIND_INPUTS,
    CAPSULE / "2026-12-17/check_cyclic_minimum.py": BLIND_INPUTS,
    # Both reuse the exact arithmetic fixture from check_blind_balance.
    CAPSULE / "2026-12-17/check_golden_pairs.py": BLIND_INPUTS,
    CAPSULE / "2026-12-17/check_unlabelled_witness.py": BLIND_INPUTS,
    CAPSULE / "2026-12-17/check_one_bank.py": (
        *BLIND_INPUTS,
        PILOT / "direct/round11/source_operator_dag.py",
        PILOT / "direct/round11/SOURCE_TENSOR_DAG.json",
    ),
}
DEFAULT = ROOT / gr.DIRECTORY / "examples" / "source_replay.json"


def replay_inputs(checks):
    """Use the same tracked inputs for the clean-snapshot check and git archive."""
    paths = list(INPUTS)
    for check in checks:
        paths.extend(EXTRA_INPUTS.get(Path(check), ()))
    return tuple(dict.fromkeys(map(str, paths)))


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


def git(*args, root=ROOT, raw=False):
    env = dict(os.environ, GIT_OPTIONAL_LOCKS="0", GIT_NO_LAZY_FETCH="1",
               GIT_ALLOW_PROTOCOL="", GIT_NO_REPLACE_OBJECTS="1")
    data = subprocess.check_output(["git", "--literal-pathspecs", "-C", str(root), *args], env=env)
    return data if raw else data.decode().strip()


def replayable(row):
    path = Path(row["check"])
    day = path.parent.name
    try:
        if path.parent.parent != CAPSULE or date.fromisoformat(day).isoformat() != day:
            return False
    except ValueError:
        return False
    python = path.name.startswith("check_") and path.suffix == ".py"
    lean = re.fullmatch(r"D0[A-Za-z0-9_]+\.lean", path.name)
    return (row["role"] == "verification" and not row["paths"] and str(path) == row["check"]
            and ".." not in path.parts and bool(python or lean))


def lean_paths(revision):
    # Read already built libraries only. Never run Lake, load project oleans or install dependencies.
    base = Path("03_FORMALIZATION")
    manifest = json.loads(git("cat-file", "blob", f"{revision}:{base}/lake-manifest.json"))
    packages = base / ".lake/packages"
    cache = ROOT / packages
    if not (cache / "mathlib").is_dir():
        cache = Path(git("rev-parse", "--path-format=absolute", "--git-common-dir")).parent / packages
    paths = []
    for package in manifest["packages"]:
        name = package["name"]
        gr.require(re.fullmatch(r"[A-Za-z0-9_-]+", name), "invalid Lean package name")
        directory = cache / name
        gr.require((directory / ".git").exists() and git("rev-parse", "HEAD", root=directory) == package["rev"],
                   f"missing or wrong cached revision for {name}")
        paths.append(str(directory / ".lake/build/lib/lean"))
    return os.pathsep.join(paths)


def lean_queries(source):
    """Supported capsule grammar: simple names, one optional namespace, ordinary imports."""
    # This scanner accepts flat comments and declines nested blocks or strings.
    text = re.sub(r"--[^\n]*|/-(?:(?!/-|-/)[\s\S])*-/", " ", source.decode("utf8"))
    gr.require('/-' not in text and '"' not in text, "unsupported Lean syntax")
    ident = r"[A-Za-z_][A-Za-z0-9_']*"
    scopes = re.findall(rf"(?m)^[ \t]*namespace[ \t]+({ident})[ \t]*$", text)
    names = re.findall(rf"(?m)^[ \t]*(?:theorem|lemma)[ \t]+({ident})(?=[ \t\n:({{\[])", text)
    gr.require(text.lstrip().startswith("import ") and len(re.findall(r"\bnamespace\b", text)) == len(scopes) <= 1
               and names and len(re.findall(r"\b(?:theorem|lemma)\b", text)) == len(set(names)) == len(names),
               "expected simple Lean theorem or lemma declarations")
    if scopes:
        gr.require(not re.search(r"\b(theorem|lemma)\b", text.split("namespace", 1)[0])
                   and text.rstrip().endswith("end " + scopes[0]), "unsupported Lean namespace")
        names = [f"{scopes[0]}.{name}" for name in names]
    checks = "".join(f"\n#print axioms {name}" for name in names)
    return source + checks.encode() + b"\n", dict(enumerate(names, source.count(b"\n") + 2))


def lean_audit(output, expected):
    """Check every diagnostic, including pre-existing queries, before taking the output tail."""
    missing, reports = expected.copy(), {}
    first = min(expected)
    for line in output.decode("utf8").splitlines():
        row = json.loads(line)
        gr.require(isinstance(row, dict) and row.get("severity") == "information"
                   and isinstance(row.get("data"), str) and isinstance(row.get("pos"), dict)
                   and type(row["pos"].get("line")) is int, "invalid Lean diagnostic")
        match = re.fullmatch(r"'([\w.']+)' (?:does not depend on any axioms|depends on axioms:\s*\[([^\]]+)\])",
                             row["data"])
        gr.require(match, "invalid Lean axiom report")
        name, deps = match.groups()
        used = {x.strip() for x in deps.split(",")} if deps else set()
        gr.require(used <= {"propext", "Classical.choice", "Quot.sound"}, f"unexpected axiom in {name}")
        n = row["pos"]["line"]
        gr.require(n > 0, "invalid Lean position")
        if n >= first:
            gr.require(missing.pop(n, None) == name, "wrong or repeated Lean axiom report")
            reports[name] = sorted(used)
    gr.require(not missing, "incomplete Lean axiom reports")
    return reports


def run_lean(path, revision, tmp):
    # Trusted companions only. Accept the simple one-line imports of this capsule.
    source = git("cat-file", "blob", f"{revision}:{path}", raw=True)
    body = re.sub(rb"(?m)^[ \t]*import[ \t]+(?:Mathlib|Init|Std)(?:\.[A-Za-z0-9_]+)*[ \t]*$", b"", source)
    # Permit a bounded elaboration budget on a single theorem. The compiler
    # still receives the original blob, memory cap, deadline and warning policy.
    body = re.sub(rb"(?m)^set_option maxHeartbeats ([1-9][0-9]{0,6}) in\n(?=(?:theorem|lemma) )",
                  lambda m: b"" if int(m[1]) <= 1_500_000 else m[0], body)
    gr.require(not re.search(rb"\b(import|sorry|sorryAx|admit|axiom|set_option|run_tac|run_cmd|initialize|unsafe|elab|macro|syntax)\b"
                             rb"|#(?!print axioms )", body), "unsupported Lean companion")
    source, expected = lean_queries(source)
    toolchain = git("cat-file", "blob", f"{revision}:03_FORMALIZATION/lean-toolchain")
    gr.require(re.fullmatch(r"leanprover/lean4:v4\.\d+\.\d+", toolchain), "unsupported Lean pin")
    home = Path(os.environ.get("ELAN_HOME", Path.home() / ".elan"))
    lean = home / "toolchains" / toolchain.replace("/", "--").replace(":", "---") / "bin/lean"
    env = {"HOME": tmp, "LEAN_PATH": lean_paths(revision) if re.search(rb"import[ \t]+Mathlib", source) else ""}
    if sys.platform == "darwin":
        guard = ["/usr/bin/sandbox-exec", "-p",
                 "(version 1)(allow default)(deny network*)(deny file-write*)(deny process-fork)"]
    else:
        guard = ["/usr/bin/bwrap", "--unshare-all", "--die-with-parent", "--ro-bind", "/", "/", "--"]
    with LEAN_SLOT:
        run = subprocess.run([*guard, str(lean), "-j1", "-M4096", "-DwarningAsError=true", "--json", "--stdin"],
                             env=env, cwd=tmp, input=source, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                             timeout=120)
    return run, lean_audit(run.stdout, expected) if not run.returncode else {}


def replay(row, revision):
    with tempfile.TemporaryDirectory(prefix="d0-replay-") as tmp:
        try:
            gr.require(replayable(row) and gr.SHA.fullmatch(revision), "invalid replay input")
            audit = {}
            if row["check"].endswith(".lean"):
                run, reports = run_lean(row["check"], revision, tmp)
                audit["axioms"] = reports
            else:
                archive = git("archive", revision, "--", *replay_inputs([row["check"]]), raw=True)
                subprocess.run(["tar", "-xf", "-", "-C", tmp], input=archive, check=True)
                run = subprocess.run([sys.executable, "-E", "-B", "-W", "error", row["check"]],
                                     cwd=tmp, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=300)
        except subprocess.TimeoutExpired:
            return dict(ok=False, reason="timeout")
        except (ValueError, RecursionError) as exc:
            return dict(ok=False, reason=str(exc))
        return dict(ok=run.returncode == 0, code=run.returncode,
                    output_sha256=hashlib.sha256(run.stdout).hexdigest(),
                    tail=run.stdout[-700:].decode(errors="replace"), **audit)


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
    mode.add_argument("--replay", action="store_true", help="run trusted Python or standalone Lean companions on clean HEAD")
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
                       "only read-only Python or standalone Lean verification briefs support replay")
        # A clean tracked snapshot binds the DAG, the argument, all imports and the checker.
        inputs = replay_inputs(r["check"] for r in team["helpers"])
        paths = [gr.DIRECTORY, *inputs] + [r["argument"] for r in team["helpers"]]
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
