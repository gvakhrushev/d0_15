#!/usr/bin/env python3
"""Check the frozen inputs, finite controls, Lean applications, examples and axioms."""
import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess as sp
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ORIGIN = "https://github.com/gvakhrushev/d0_15/pull/589#issuecomment-"


def check(condition, message):
    if not condition:
        raise SystemExit("FAIL " + str(message))


def digest(path):
    check(path.is_file() and not path.is_symlink(), path)
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(args, cwd, env=None):
    p = sp.run(args, cwd=cwd, env=env, text=True, stdout=sp.PIPE, stderr=sp.STDOUT)
    if p.returncode:
        print(p.stdout, flush=True)
        raise SystemExit(f"FAIL {args[0]} exited with {p.returncode}")
    return p.stdout


def inputs(repo, manifest):
    for name, expected in manifest["base_inputs"].items():
        check(not Path(name).is_absolute() and ".." not in Path(name).parts, name)
        check(digest(repo / name) == expected, f"{name} differs from {manifest['base']}")


def original(m, name):
    # Five published files ended with a blank line. Keep the checkout clean
    # and restore that line before hashing, compiling or running their bytes.
    data = (HERE / name).read_bytes()
    return data + b"\n" if name in m["original_extra_lf"] else data


def inventory():
    files = set()
    for line in (HERE / "SHA256SUMS").read_text().splitlines():
        expected, name = line.split("  ", 1)
        check(Path(name).name == name and name not in files, name)
        check(digest(HERE / name) == expected, name)
        files.add(name)
    actual = {p.name for p in HERE.iterdir() if p.suffix in {".lean", ".py", ".json", ".md"}}
    check(files == actual, sorted(files ^ actual))
    m = json.loads((HERE / "sources.json").read_text())
    for name, expected in m["source_files"].items():
        check(name in files and hashlib.sha256(original(m, name)).hexdigest() == expected, name)
    published = [name for p in m["sources"] for name in p["files"]]
    check(sorted(published) == sorted(m["source_files"]), "published file list")
    jobs = [s + ".lean" for s in m["modules"] + m["examples"] + ["Audit"]]
    jobs += m["tests"] + ["replay.py"]
    check(sorted(jobs) == sorted(f for f in files if f.endswith((".py", ".lean"))),
          "not every program is scheduled exactly once")
    print("SHA-256 OK", len(files), "files,", len(published), "published programs", flush=True)
    return m


def receipts(m, online):
    remote = {}
    if online:
        path = "repos/gvakhrushev/d0_15/issues/589/comments?per_page=100"
        pages = json.loads(run(["gh", "api", "--paginate", "--slurp", path], HERE))
        remote = {p["html_url"]: p["body"].replace("\r\n", "\n") for page in pages for p in page}
    for p in [m["proposal"]] + m["sources"]:
        link = p["link"]
        check(link.startswith(ORIGIN) and link[len(ORIGIN):].isdecimal(), link)
        body = (HERE / p["narrative"]).read_bytes()
        if p["files"]:
            frames = p["frames"]
            check(len(frames) == 1 + len(p["files"]), link)
            for frame, name in zip(frames, p["files"]):
                check(m["source_files"][name] in frame, name)
                body += frame.encode() + original(m, name)
            body += frames[-1].encode()
        check(hashlib.sha256(body).hexdigest() == p["body_sha256"], link)
        if online:
            check(remote.get(link) == body.decode(), link)
    print("Proposal and", len(m["sources"]), "comments match",
          "GitHub" if online else "the published hashes", flush=True)


def audit_plan(m):
    audit = (HERE / "Audit.lean").read_text().splitlines()
    imports = [line.split()[-1] for line in audit if line.startswith("import ")]
    check(imports == m["modules"], "audit imports")
    names = [line.split()[-1] for line in audit if line.startswith("#print axioms ")]
    declarations = []
    for name in m["modules"]:
        text = (HERE / (name + ".lean")).read_text()
        check(not re.search(r"\b(sorry|admit|axiom|native_decide|unsafe|implemented_by|extern)\b",
                            text), name)
        declarations += re.findall(r"^(?:@\[[^\n]*?\]\s+)?(?:theorem|lemma) (\w+)", text, re.M)
    check(declarations == [s.rsplit(".", 1)[-1] for s in names], "audit coverage")
    check(len(set(names)) == len(names) == m["theorems"], "theorem count")
    return names


def audit_results(text, expected):
    pattern = r"'([^']+)' (?:does not depend on any axioms|depends on axioms:\s*\[([^\]]*)\])"
    found = re.findall(pattern, text)
    check([name for name, _ in found] == expected, "missing or unexpected #print axioms results")
    axioms = {s.strip() for _, row in found for s in row.split(",") if s.strip()}
    check(axioms <= {"propext", "Classical.choice", "Quot.sound"}, sorted(axioms))
    print("Axioms audited", len(expected), "theorems", sorted(axioms), flush=True)


def lean(repo, m, env, expected):
    formal = repo / "03_FORMALIZATION"
    env["LEAN_NUM_THREADS"] = "2"
    env.pop("LEAN_PATH", None)
    sp.run([sys.executable, "-B", "tools/lean_task_build.py", "narrow",
            "D0.Condensed.TorusDecoder"], cwd=repo, env=env, check=True)
    examples = json.loads((HERE / "examples.json").read_text())
    check(list(examples) == m["examples"], "example list")
    with (formal / ".lake/d0-task-build.lock").open("a") as lock, \
            tempfile.TemporaryDirectory(prefix="d0-records-") as tmp:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        work = Path(tmp).resolve()
        print(run(["lean", "--version"], formal, env).strip(), flush=True)
        search = run(["lake", "env", "printenv", "LEAN_PATH"], formal, env)
        env["LEAN_PATH"] = str(work) + os.pathsep + search.strip().splitlines()[-1]
        for path in HERE.glob("*.lean"):
            (work / path.name).write_bytes(original(m, path.name))
        for name in m["modules"] + m["examples"] + ["Audit"]:
            print("Lean", name, flush=True)
            text = run(["lean", "-DwarningAsError=true", "--root=" + str(work),
                        "-o", str(work / (name + ".olean")), str(work / (name + ".lean"))],
                       formal, env)
            if name == "Audit":
                audit_results(text, expected)
            elif name in examples:
                check(text.split() == examples[name].split(), f"{name} differs from examples.json")
                print(text.strip(), flush=True)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--repo", type=Path, default=HERE.parents[3],
                     help="D0 checkout with the exact pinned inputs (default: this repository)")
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--inputs-only", action="store_true", help="verify inputs and stop before execution")
    mode.add_argument("--python-only", action="store_true", help="skip the Lean build")
    mode.add_argument("--lean-only", action="store_true", help="skip the finite Python controls")
    cli.add_argument("--github", action="store_true", help="also verify the live comments using gh")
    args = cli.parse_args()
    check(not sys.flags.optimize, "Python assertions must be enabled")
    repo = args.repo.resolve()
    m = inventory()
    inputs(repo, m)
    print("D0 inputs", len(m["base_inputs"]), "from", m["base"], flush=True)
    expected = audit_plan(m)
    receipts(m, args.github)
    if args.inputs_only:
        print("PASS inputs only")
        return
    env = dict(os.environ)
    env.pop("PYTHONOPTIMIZE", None)
    if not args.lean_only:
        print("Python", sys.version.split()[0], flush=True)
        with tempfile.TemporaryDirectory(prefix="d0-controls-") as tmp:
            work = Path(tmp).resolve()
            for name in m["tests"]:
                (work / name).write_bytes(original(m, name))
            for name in m["tests"]:
                print("Checking", name, flush=True)
                print(run([sys.executable, "-B", name], work, env).strip(), flush=True)
    if not args.python_only:
        lean(repo, m, env, expected)
    inputs(repo, m)
    check(inventory() == m, "input manifest changed during replay")
    print("PASS", "Python only" if args.python_only else
          "Lean only" if args.lean_only else "full replay", flush=True)


if __name__ == "__main__":
    main()
