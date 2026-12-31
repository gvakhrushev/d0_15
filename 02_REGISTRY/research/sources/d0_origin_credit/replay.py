"""Run the old-order control experiment. See README.md for the two modes."""
import argparse
from graphlib import TopologicalSorter
from hashlib import sha256
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import subprocess as sp
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
BASE = "331544d8a8f5e6605c0e57560f1f23395698a9fa"
TRIALS = "02_REGISTRY/research/sources/d0_order_trials"
TREE = "0320dd48ae0b9798ad0d922f065bfac9de39b7c8"


def need(ok, why):
    if not ok:
        raise ValueError(why)


def manifest():
    listed = (ROOT / "SHA256SUMS").read_text(encoding="ascii")
    files = sorted(p for p in ROOT.rglob("*") if p.is_file() and p.suffix in {".lean", ".py", ".json"})
    actual = []
    for path in files:
        need(path.resolve().is_relative_to(ROOT) and not path.is_symlink(), "input link " + str(path))
        actual.append(sha256(path.read_bytes()).hexdigest() + "  " + path.relative_to(ROOT).as_posix())
    need(listed == "\n".join(actual) + "\n", "input files or digests differ")
    return listed


def finite():
    out = sp.check_output([sys.executable, "-B", "-W", "error", ROOT / "checks/check_account.py"])
    need(out == (ROOT / "evidence/expected.json").read_bytes(), "finite evidence differs")
    d = json.loads(out)
    print("Finite check:", d["masks"], d["coprime"], flush=True)
    new = sp.check_output([sys.executable, "-B", "-W", "error", ROOT / "checks/check_continuation.py"])
    need(new == (ROOT / "evidence/continuation.json").read_bytes(), "continuation evidence differs")
    nxt = json.loads(new)
    print("Continuation:", nxt["purchase"], nxt["account"], flush=True)
    dates = sp.check_output([sys.executable, "-B", "-W", "error", ROOT / "checks/check_calendar.py"])
    need(dates == (ROOT / "evidence/calendar.json").read_bytes(), "calendar evidence differs")
    print("Calendar:", json.loads(dates)["calendar"], flush=True)
    shared = sp.check_output([sys.executable, "-B", "-W", "error", ROOT / "checks/check_shared.py"])
    need(shared == (ROOT / "evidence/shared.json").read_bytes(), "shared evidence differs")
    print("Single bill:", json.loads(shared)["counter"], flush=True)
    serial = sp.check_output([sys.executable, "-B", "-W", "error", ROOT / "checks/check_serial.py"])
    need(serial == (ROOT / "evidence/serial.json").read_bytes(), "serial evidence differs")
    print("Serial inputs:", json.loads(serial)["independent"], flush=True)
    path = sp.check_output([sys.executable, "-B", "-W", "error", ROOT / "checks/check_path.py"])
    need(path == (ROOT / "evidence/path.json").read_bytes(), "path evidence differs")
    print("Frozen pair:", json.loads(path)["frozen"]["one"], flush=True)
    debit = sp.check_output([sys.executable, "-B", "-W", "error", ROOT / "checks/check_debit.py"])
    need(debit == (ROOT / "evidence/debit.json").read_bytes(), "debit evidence differs")
    print("Required part:", json.loads(debit)["later"], flush=True)
    tail = sp.check_output([sys.executable, "-B", "-W", "error", ROOT / "checks/check_tail.py"])
    need(tail == (ROOT / "evidence/tail.json").read_bytes(), "tail evidence differs")
    print("Later comparisons:", json.loads(tail)["delayed"], flush=True)
    rounding = sp.check_output([sys.executable, "-B", "-W", "error", ROOT / "checks/check_rounding.py"])
    need(rounding == (ROOT / "evidence/rounding.json").read_bytes(), "rounding evidence differs")
    print("Rational brackets:", json.loads(rounding)["small_cases"], flush=True)
    prices = sp.check_output([sys.executable, "-B", "-W", "error", ROOT / "checks/check_prices.py"])
    need(prices == (ROOT / "evidence/prices.json").read_bytes(), "price evidence differs")
    print("Three prices:", json.loads(prices)["cuts"], flush=True)


def pinned(repo, dest):
    def git(*args):
        return sp.check_output(["git", "--no-replace-objects", "-C", repo, *args],
                               env=dict(os.environ, GIT_NO_LAZY_FETCH="1", GIT_TERMINAL_PROMPT="0"))
    need(git("rev-parse", BASE + ":" + TRIALS).decode().strip() == TREE, "order tree")
    rows = git("ls-tree", "-r", "-z", TREE).rstrip(b"\0").split(b"\0")
    for row in rows:
        info, name = row.decode().split("\t", 1)
        if name != "SHA256SUMS" and not name.endswith((".lean", ".py", ".json", ".csv")):
            continue
        mode, kind, blob = info.split()
        path = (dest / name).resolve()
        need(kind == "blob" and mode in {"100644", "100755"} and path.is_relative_to(dest),
             "bad tree member " + name)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(git("cat-file", "blob", blob))
    spec = importlib.util.spec_from_file_location("old_order_replay", dest / "replay.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.check_files()
    print("Pinned order code:", BASE, TREE, flush=True)
    return module


def original(r, repo, cache, work, jobs):
    pins, lib = work / "pins", work / "lib"
    r.extract(repo, pins)
    order = r.modules(pins)
    closure = {"EdgeBill", "Fibres", "D0.Foundation.VerifiabilityNecessity",
               "Feasible", "LateCuts", "WarmExample"}
    for name, src in reversed(order):
        if name in closure:
            closure.update(x for x in re.findall(r"^(?:public )?import\s+(\S+)", src.read_text(), re.M)
                           if not x.startswith("Mathlib."))
    subset = [(name, src) for name, src in order if name in closure]
    need(closure == set(dict(subset)) and len(subset) == 105, "unexpected import closure")
    r.build(cache, pins, lib, subset, jobs)
    return pins, lib, closure


def proof(r, cache, pins, lib, deps, jobs):
    packages = json.loads((pins / "lake-manifest.json").read_bytes())["packages"]
    paths = [lib] + [cache / p["name"] / ".lake/build/lib/lean" for p in packages]
    env = dict(os.environ, LEAN_PATH=os.pathsep.join(str(p) for p in paths if p.is_dir()),
               ELAN_TOOLCHAIN=(pins / "lean-toolchain").read_text().strip())
    env.pop("LEAN_SRC_PATH", None)
    lean = r.run(["elan", "which", "lean"], pins, env).strip() if shutil.which("elan") else "lean"
    local = {p.stem: p for p in sorted((ROOT / "checks").glob("*.lean"))}
    need(len(local) == 320 and not (set(local) & deps), "unexpected module or name collision")
    graph = TopologicalSorter()
    names = set()
    for name, path in local.items():
        for label in re.findall(r"^#print axioms (\S+)$", path.read_text(), re.M):
            need(label not in names, "duplicate theorem report " + label)
            names.add(label)
        imports = set(re.findall(r"^import\s+(\S+)", path.read_text(), re.M))
        need(imports and imports <= (set(local) | deps), "unresolved imports " + name)
        graph.add(name, *sorted(imports & set(local)))
    confirmed = {}
    for name in graph.static_order():
        path, obj = local[name], lib / (name + ".olean")
        src = path.read_text(encoding="utf-8")
        need(not re.search(r"\b(?:sorry|admit|native_decide|axiom)\b", re.sub(
            r"/-.*?-\/|--[^\n]*", "", src, flags=re.S)), "unexpected proof shortcut " + name)
        claims = re.findall(r"^theorem\s+(\S+)", src, re.M)
        printed = re.findall(r"^#print axioms (\S+)$", src, re.M)
        need(claims and claims == [q.split(".")[-1] for q in printed], name + " missing reports")
        out = r.run([lean, "-Dpp.fullNames=true", "-DwarningAsError=true", "-j" + str(jobs),
                     "-R", path.parent, "-o", obj, path], pins, env)
        reports = r.REPORT.findall(out)
        need(obj.is_file() and [q for q, _ in reports] == printed, "incomplete output " + name)
        for claim, raw in reports:
            axs = set(filter(None, raw.split(", ")))
            need(axs <= r.ALLOWED and claim not in confirmed, "unexpected dependencies " + claim)
            confirmed[claim] = sorted(axs)
        print(name, len(reports), "checked", flush=True)
    need(len(confirmed) == 1526, "unexpected theorem count")
    joint = lib.parent / "OriginJoined.lean"
    joint.write_text("".join(f"import {name}\n" for name in sorted(local)), encoding="utf-8")
    r.run([lean, "-DwarningAsError=true", "-j" + str(jobs), "-R", joint.parent, joint], pins, env)
    print("Joint import:", len(local), "modules")
    print("New Lean results:", len(confirmed), "modules:", len(local))
    print("Dependencies:", sorted({dep for depset in confirmed.values() for dep in depset}))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--git", type=Path, default=Path.cwd())
    ap.add_argument("--packages", type=Path, help="also rebuild Lean using existing dependencies")
    ap.add_argument("--jobs", type=int, choices=range(1, 9), default=2)
    args = ap.parse_args()
    original_sums = manifest()
    finite()
    if args.packages:
        repo, cache = args.git.resolve(), args.packages.resolve()
        with TemporaryDirectory(prefix="d0-origin-") as tmp:
            work = Path(tmp).resolve()
            r = pinned(repo, work / "orders")
            pins, lib, deps = original(r, repo, cache, work, args.jobs)
            proof(r, cache, pins, lib, deps, args.jobs)
            r.check_files()
    need(original_sums == manifest(), "changed input during run")
    print("PASS", "finite and Lean" if args.packages else "finite only")


if __name__ == "__main__":
    main()
