#!/usr/bin/env python3
"""Negative controls for replay.py. Mutate only temporary copies."""
import argparse
from graphlib import CycleError
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import replay


def refuse(name, run, reason, error=ValueError):
    try:
        run()
    except error as exc:
        if reason not in str(exc):
            raise
        print("Rejected:", name)
    else:
        raise AssertionError("incorrectly accepted " + name)


def local(root):
    for name in ("lean/EdgeBill.lean", "tests/check_controls.py", "tests/cuts.csv", "inputs.json"):
        path = root / name
        original = path.read_bytes()
        path.write_bytes(original + b"\n")
        refuse(name, replay.check_files, "changed input " + name)
        path.write_bytes(original)
    path = root / "lean/Reserve.lean"
    outside = root.parent / "outside.lean"
    path.rename(outside)
    refuse("missing file", replay.check_files, "local file set differs")
    path.symlink_to(outside)
    refuse("redirect outside the application", replay.check_files, "changed input")
    path.unlink()
    outside.rename(path)
    extra = root / "tests/check_extra.py"
    extra.touch()
    refuse("unlisted program", replay.check_files, "local file set differs")
    extra.unlink()


def sources(root, repo):
    path = root / "inputs.json"
    original = path.read_bytes()

    def attempt():
        replay.extract(repo, root.parent / "invalid")

    for key, name, reason in [
        ("revision", None, "unrecognised"),
        ("blob", "Preparation.lean", "unrecognised"),
        ("blob", "D0/Core/Phi.lean", "blob mismatch"),
        ("sha256", "D0/Core/Phi.lean", "source mismatch"),
    ]:
        data = json.loads(original)
        entry = data["files"][name] if name else data
        entry[key] = "0" * len(entry[key])
        path.write_text(json.dumps(data), encoding="utf-8")
        refuse(f"{key} of {name or 'snapshot'}", attempt, reason)
    data = json.loads(original)
    data["files"] = {"../escaped": data["files"]["Preparation.lean"], **data["files"]}
    path.write_text(json.dumps(data), encoding="utf-8")
    refuse("write outside pins", attempt, "unexpected pin path")
    path.write_bytes(original)
    empty = root.parent / "empty"
    subprocess.run(["git", "init", "--quiet", empty], check=True)
    fail = subprocess.run([sys.executable, "-B", root / "replay.py", "--git", empty],
                          cwd=empty, capture_output=True)
    if not fail.returncode or replay.REV.encode() not in fail.stderr or b"Compiling" in fail.stdout:
        raise AssertionError("expected rejection of missing history before compilation")
    print("Rejected: missing history")


def imports(pins):
    expected = replay.modules(pins)
    for name, body, reason, exc in [
        ("Extra", "import Missing.Input", "missing", ValueError),
        ("Extra", "import Extra", "cycle", CycleError),
        ("LocalMoves", "", "collision", ValueError),
    ]:
        path = pins / (name + ".lean")
        path.write_text(body + "\n", encoding="utf-8")
        refuse(reason, lambda: replay.modules(pins), reason, exc)
        path.unlink()
    if replay.modules(pins) != expected:
        raise AssertionError("changed module order")


def lean(root, pins, cache):
    for name, body, reason in [
        ("ExtraOne", "axiom extra : False\n#print axioms extra", "dependencies extra"),
        ("ExtraTwo", "theorem extra : False := by sorry\n#print axioms extra", "sorry"),
        ("ExtraThree", "theorem extra : True := trivial", "unexpected #print axioms count"),
    ]:
        path = root / "lean" / (name + ".lean")
        path.write_text(body + "\n", encoding="utf-8")
        refuse(name, lambda: replay.build(cache, pins, root.parent / "lib", [(name, path)], 1),
               reason)
        path.unlink()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--git", type=Path, default=Path("."))
    parser.add_argument("--packages", type=Path, help="also test the Lean guard on invalid modules")
    args = parser.parse_args()
    original = replay.check_files()
    with TemporaryDirectory(prefix="test-order-") as tmp:
        base = Path(tmp).resolve()
        root = base / "copy"
        pins = base / "pins"
        for name in ["SHA256SUMS", *(row.split("  ", 1)[1] for row in original.splitlines())]:
            (root / name).parent.mkdir(exist_ok=True, parents=True)
            shutil.copyfile(replay.ROOT / name, root / name)
        with patch.object(replay, "ROOT", root):
            replay.check_files()
            local(root)
            sources(root, args.git.resolve())
            replay.extract(args.git.resolve(), pins)
            imports(pins)
            if args.packages:
                lean(root, pins, args.packages.resolve())
            replay.require(replay.check_files() == original, "copy did not recover")
    replay.require(replay.check_files() == original, "original changed")
    print("Negative tests passed. Lean guards:", "checked" if args.packages else "not run")


if __name__ == "__main__":
    main()
