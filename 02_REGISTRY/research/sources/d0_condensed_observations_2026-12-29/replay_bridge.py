#!/usr/bin/env python3
"""Build a temporary overlay of the exact two scientific inputs, never D0.All."""
import argparse
import hashlib
import os
from pathlib import Path
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PROJECT = ROOT / "03_FORMALIZATION"
RECORDS = "97412a13a122de58f79cd64270ea1c0710e4f1c9"
OPERATORS = "e646f5b84f354a58465f78f04fbf0882209d7722"
INTEGRATED = "d7f38e97aa115d0f7e19e69cc6a93979b6392e21"
INPUT_DIGEST = "65a5f9078ab350b8ba2b51f8f2ab659554f8983b367f994538fbe0120fc2e3a8"
INPUTS = [
    (RECORDS, ("RecordProfile", "RecordArchive", "RecordCut", "RecordCode",
               "RecordCoordinate", "RecordIntervals", "RecordTower", "RecordPrograms",
               "RecordAction", "RecordStage", "RecordNoise", "RecordLabelBudget",
               "RecordTransfer")),
    (OPERATORS, ("SectionProbe", "SectionCriterion", "SectionChannels")),
]


def integrated_inputs():
    """Use the merged sources even in a shallow checkout, with exact provenance."""
    sources = {}
    digest = hashlib.sha256()
    for _, names in INPUTS:
        for name in names:
            data = (PROJECT / "D0/Condensed" / (name + ".lean")).read_bytes()
            digest.update(name.encode() + b"\0" + len(data).to_bytes(8, "big") + data)
            sources[name] = data
    if digest.hexdigest() != INPUT_DIGEST:
        raise SystemExit(f"Integrated Lean sources differ from {INTEGRATED}. Check their changes.")
    return sources


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--integrated", action="store_true",
                        help="Read both merged inputs from the checkout instead of historical Git objects.")
    args = parser.parse_args()
    current = integrated_inputs() if args.integrated else None
    paths = [Path(x).resolve() for x in os.environ.get("LEAN_PATH", "").split(os.pathsep) if x]
    base = next((x / "D0" for x in paths if (x / "D0/Condensed/LightLiquidFunctor.olean").is_file()), None)
    if base is None:
        raise SystemExit("Run under lake env in 03_FORMALIZATION after building the base dependencies.")
    with tempfile.TemporaryDirectory(prefix="d0-balance-") as cache:
        root = Path(cache)
        cond = root / "D0" / "Condensed"
        cond.mkdir(parents=True)
        exclude = {name for _, names in INPUTS for name in names}
        # Lean selects the first search directory with a D0 root. Share only
        # compiled, unchanged dependencies. No compilation in other worktrees.
        for path in base.iterdir():
            if path.name != "Condensed":
                (root / "D0" / path.name).symlink_to(path)
        for path in (base / "Condensed").iterdir():
            if path.name.split(".")[0] not in exclude:
                (cond / path.name).symlink_to(path)
        env = dict(os.environ, LEAN_PATH=os.pathsep.join(map(str, [root]+paths)))

        def build(file):
            print("checking", file.name, flush=True)
            subprocess.run(["lean", "-R", str(root), "-o", str(file.with_suffix(".olean")),
                            str(file)], check=True, cwd=PROJECT, env=env)

        for sha, names in INPUTS:
            for name in names:
                file = cond / (name+".lean")
                spec = sha + ":03_FORMALIZATION/D0/Condensed/" + file.name
                file.write_bytes(current[name] if current is not None else
                                 subprocess.check_output(["git", "show", spec], cwd=ROOT))
                build(file)
        for name in ("LocalBalance.lean", "BalanceBridge.lean", "ContinuationArchive.lean",
                     "SensorBridge.lean", "Readiness.lean", "Continuation.lean",
                     "ProspectiveReadiness.lean", "ArchiveReadiness.lean",
                     "ComparisonMemory.lean", "ComparisonOrigin.lean", "ComparisonLaw.lean",
                     "ComparisonStorage.lean"):
            file = root / name
            file.write_bytes((HERE / name).read_bytes())
            build(file)
    if current is not None:
        print("OK integrated", INTEGRATED, INPUT_DIGEST)
    else:
        print("OK records", RECORDS, "operators", OPERATORS)


if __name__ == "__main__":
    main()
