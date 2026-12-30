#!/usr/bin/env python3
"""Read pinned Git blobs, run exact controls and optionally rebuild the Lean experiment."""
from __future__ import annotations

import argparse
from graphlib import TopologicalSorter
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
REV = "1865f927f10e8a38718fc982930bb8fd6b65a4b7"
PREP = "90d791abdfba2a2127630f0e4f69d48f097fc458"
ALLOWED = {"propext", "Classical.choice", "Quot.sound"}
REPORT = re.compile(r"^'([^']+)' (?:depends on axioms: \[([^\]]*)\]|does not depend on any axioms)$",
                    re.MULTILINE)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def run(cmd, cwd, env=None):
    p = subprocess.run(cmd, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                       text=True, encoding="utf-8")
    if p.returncode:
        raise RuntimeError(f"{cmd[0]} ({p.returncode}):\n{p.stdout}")
    return p.stdout


def check_files():
    manifest = (ROOT / "SHA256SUMS").read_text(encoding="utf-8")
    expected = [line.split("  ", 1) for line in manifest.splitlines()]
    actual = sorted(p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*") if p.is_file()
                    and p.suffix in {".lean", ".py", ".json", ".csv"})
    require([name for _, name in expected] == actual, "local file set differs")
    for digest, name in expected:
        path = ROOT / name
        require(path.resolve().is_relative_to(ROOT) and
                hashlib.sha256(path.read_bytes()).hexdigest() == digest, "changed input " + name)
    return manifest


def git(repo, *args):
    env = dict(os.environ, GIT_NO_LAZY_FETCH="1", GIT_TERMINAL_PROMPT="0")
    return subprocess.check_output(["git", "--no-replace-objects", "-C", repo, *args], env=env)


def extract(repo, pins):
    data = json.loads((ROOT / "inputs.json").read_bytes())
    require(data["revision"] == REV and data["files"]["Preparation.lean"]["blob"] == PREP,
            "unrecognised input revision")
    require(git(repo, "rev-parse", REV + "^{commit}").decode().strip() == REV, "missing commit")
    for name, meta in data["files"].items():
        dest = (pins / name).resolve()
        require(dest.is_relative_to(pins), "unexpected pin path")
        ref = REV + ":" + meta["path"]
        require(git(repo, "rev-parse", ref).decode().strip() == meta["blob"], "blob mismatch " + ref)
        raw = git(repo, "cat-file", "blob", ref)
        require(hashlib.sha256(raw).hexdigest() == meta["sha256"], "source mismatch " + ref)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(raw)
    print(len(data["files"]), "verified Git inputs at", REV, flush=True)


def modules(pins):
    local = ROOT / "lean"
    items = {p.stem: p for p in local.glob("*.lean")}
    for p in pins.rglob("*.lean"):
        name = ".".join(p.relative_to(pins).with_suffix("").parts)
        require(name not in items, "module collision " + name)
        items[name] = p
    graph = TopologicalSorter()
    for name, p in sorted(items.items()):
        imports = re.findall(r"^(?:public )?import\s+(\S+)", p.read_text(encoding="utf-8"), re.M)
        own = [x for x in imports if not x.startswith("Mathlib.")]
        require(set(own) <= items.keys(), f"{name}: missing {set(own) - items.keys()}")
        graph.add(name, *own)
    return [(name, items[name]) for name in graph.static_order()]


def controls():
    tests = sorted((ROOT / "tests").glob("check_*.py"))
    for f in tests:
        print("\n==", f.name, "==", flush=True)
        print(run([sys.executable, "-B", "-W", "error", f.name], f.parent), end="", flush=True)
    print(len(tests), "finite checks finished", flush=True)


def build(cache, pins, lib, order, jobs):
    pin = (pins / "lean-toolchain").read_text().strip()
    env = dict(os.environ, ELAN_TOOLCHAIN=pin)
    env.pop("LEAN_SRC_PATH", None)
    paths = [str(lib)]
    packs = json.loads((pins / "lake-manifest.json").read_bytes())["packages"]
    for pkg in packs:
        path = cache / pkg["name"]
        require(git(path, "rev-parse", "HEAD").decode().strip() == pkg["rev"],
                "dependency revision differs: " + pkg["name"])
        sub = path / ".lake/build/lib/lean"
        if sub.is_dir():
            require(not (sub / "D0").exists(), "unexpected D0 path at " + str(sub))
            paths.append(str(sub))
    env["LEAN_PATH"] = os.pathsep.join(paths)
    lean = run(["elan", "which", "lean"], pins, env).strip() if shutil.which("elan") else "lean"
    version = run([lean, "--version"], pins, env).strip()
    require("version " + pin.rsplit(":v", 1)[1] + "," in version, version)
    print(version, len(packs), "package revisions checked", flush=True)
    audited = set()
    count = 0
    for name, src in order:
        dst = lib / (name.replace(".", "/") + ".olean")
        dst.parent.mkdir(parents=True, exist_ok=True)
        root = pins if src.is_relative_to(pins) else ROOT / "lean"
        print("Compiling", name, flush=True)
        result = run([lean, "-Dpp.fullNames=true", "-j" + str(jobs), "-R", root, "-o", dst, src],
                     pins, env)
        require(dst.is_file(), name + " missing olean")
        require("sorry" not in result and "error:" not in result, result)
        seen = REPORT.findall(result)
        if root != pins or name == "Preparation":
            expect = len(re.findall(r"^#print axioms ", src.read_text(encoding="utf-8"), re.M))
            require(len(seen) == expect > 0, f"{name}: unexpected #print axioms count\n{result}")
        for decl, names in seen:
            require(set(filter(None, names.split(", "))) <= ALLOWED, decl + " dependencies " + names)
            audited.add(decl)
        count += len(seen)
        if result:
            print(result.rstrip(), flush=True)
    print(len(order), "modules rebuilt,", count, "reports,", len(audited), "distinct declarations")
    print("Allowed dependencies:", ", ".join(sorted(ALLOWED)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--git", type=Path, default=Path("."), help="D0 repo with the pinned Git objects")
    parser.add_argument("--packages", type=Path, help="also compile with an existing .lake/packages cache")
    parser.add_argument("--jobs", type=int, default=1, choices=range(1, 9), help="Lean threads per module")
    args = parser.parse_args()
    original = check_files()
    with TemporaryDirectory(prefix="d0-order-") as tmp:
        pins = Path(tmp).resolve() / "pins"
        extract(args.git.resolve(), pins)
        order = modules(pins)
        print(len(order), "modules in import order")
        controls()
        if args.packages:
            build(args.packages.resolve(), pins, pins.parent / "lib", order, args.jobs)
        else:
            print("Source and finite mode. Lean was not run.")
        require(check_files() == original, "manifest changed during replay")
    print("Replay complete. No physical premise or scientific acceptance is inferred.")


if __name__ == "__main__":
    main()
