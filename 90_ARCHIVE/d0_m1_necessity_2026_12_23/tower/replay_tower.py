"""Replay the tower and verify its use of the pinned D0 and GR modules."""

import argparse
from hashlib import sha256
from importlib import import_module
import os
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent))
base = import_module("replay")
ensure = base.ensure
PR474 = "e2d2f3ed6a44541d5c70debd2e624999b973cd02"


def verify_lean(files, project, tmp):
    base.check_lean(ROOT, project, files, tmp)
    deps = base.check_mathlib(project, ROOT)
    env = dict(os.environ, LEAN_PATH=os.pathsep.join([str(tmp / "lean")] + deps))
    # Use the independently authored criterion on the exact input cut.
    issued = HERE.parent / "issuance" / "D0IssuedComparison.lean"
    ensure(base.digest(issued) ==
           "be1c8aca9f251fccd50eaf1214cd4e2048046bb9fcb61abdde93a4e146df333d",
           "changed criterion from the indexed #485 snapshot")
    evidence = base.run(
        ["lean", "--root=" + str(issued.parent), "-DwarningAsError=true",
         "-o", tmp / "lean" / "D0IssuedComparison.olean", issued],
        cwd=project, env=env,
    )
    ensure(sha256(evidence.encode()).hexdigest() ==
           "8da4a65c679ed4f5c00fa71ac53d5885b15d8ee0bca961e23857ac41d51f17d7",
           "changed dependencies for the imported comparison")
    source = HERE / "Tower.lean"
    code = source.read_text(encoding="utf-8")
    ensure(
        not re.search(r"\b(sorry|admit|native_decide|axiom|unsafe)\b", code),
        "unexpected proof mechanism",
    )
    report = base.run(
        ["lean", "--root=" + str(HERE), "-DwarningAsError=true", source], cwd=project, env=env
    )
    names = ["D0.Tower." + s for s in re.findall(r"^theorem (\w+)", code, re.M)]
    requested = re.findall(r"^#print axioms (\S+)$", code, re.M)
    printed = re.findall(
        r"^'([^']+)' (?:depends on axioms|does not depend on any axioms)", report, re.M
    )
    ensure(names and names == requested == printed, "missing theorem dependencies")
    hits = re.findall(r"depends on axioms:\s*\[([^\]]*)\]", report)
    used = {name.strip() for group in hits for name in group.split(",") if name.strip()}
    ensure(
        len(hits) == report.count("depends on axioms:") and used <= base.ALLOWED,
        "unparsed or unexpected axioms",
    )
    ensure(report == (HERE / "axioms.txt").read_text(encoding="utf-8"), "changed Lean report")
    print(f"Tower.lean passed for all {len(printed)} declarations with", sorted(used), flush=True)


def check_python(kernel=None):
    cmd = [sys.executable, "-B", "-W", "error", HERE / "check_tower.py"]
    if kernel:
        cmd += ["--kernel474", kernel]
    # check_tower writes provenance separately on stderr. The result is
    # compared byte for byte, including the digests of all integer counts.
    import subprocess

    actual = subprocess.check_output(cmd, cwd=ROOT)
    ensure(actual == (HERE / "tower.json").read_bytes(), "changed tower calculation")
    print("Verified complete calculation on", PR474 if kernel else base.PIN, flush=True)
    internal = subprocess.check_output(cmd + ["--only", "internal"], cwd=ROOT)
    ensure(internal == (HERE / "internal.json").read_bytes(), "changed internal comparison")
    print("Verified both sockets, closed paths and recovery bound on",
          PR474 if kernel else base.PIN, flush=True)
    readers = subprocess.check_output(cmd + ["--only", "observers"], cwd=ROOT)
    ensure(readers == (HERE / "observers.json").read_bytes(), "changed observer comparison")
    print("Verified both independent readers, joint price and signed probes on",
          PR474 if kernel else base.PIN, flush=True)

    early = subprocess.check_output(cmd + ["--only", "early"], cwd=ROOT)
    ensure(early == (HERE / "early.json").read_bytes(), "changed early issue comparison")
    print("Verified early evidence, two lawful growth histories and all signed probes on",
          PR474 if kernel else base.PIN, flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    modes = ap.add_mutually_exclusive_group()
    modes.add_argument("--python-only", action="store_true")
    modes.add_argument("--lean-only", action="store_true")
    ap.add_argument("--lake", type=Path, default=ROOT / "03_FORMALIZATION")
    ap.add_argument("--also-474", action="store_true", help="repeat the same queries on PR 474")
    config = ap.parse_args()
    if config.lean_only and config.also_474:
        ap.error("--also-474 requires the Python calculation")
    files = base.inputs(ROOT)
    with TemporaryDirectory(prefix="d0-growing-receipts-") as out:
        tmp = Path(out).resolve()
        if not config.python_only:
            verify_lean(files, config.lake.resolve(), tmp)
        if not config.lean_only:
            check_python()
            if config.also_474:
                name = next(x for x in files if x.endswith("/check_gr_execution.py"))
                other = ROOT / "pr474" / name
                if not other.is_file():
                    import subprocess

                    other = tmp / name
                    other.parent.mkdir(parents=True)
                    other.write_bytes(
                        subprocess.check_output(["git", "show", PR474 + ":" + name], cwd=ROOT)
                    )
                    for item in files:
                        if item.endswith(".py") and "/2026-12-17/" in item:
                            ensure(
                                (ROOT / item).read_bytes()
                                == subprocess.check_output(
                                    ["git", "show", PR474 + ":" + item], cwd=ROOT
                                ),
                                "changed support " + item,
                            )
                check_python(other)
    print("One-family acceptance and public GR status unchanged.")


if __name__ == "__main__":
    main()
