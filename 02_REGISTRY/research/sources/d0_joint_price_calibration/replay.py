"""Rebuild the pinned input and import the application in an empty output directory."""
from hashlib import sha256
import os
from pathlib import Path
import re
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PROJECT = ROOT / "03_FORMALIZATION"
INPUT = ROOT / "02_REGISTRY/audit_2026_12_29/inputs/AnyCalibration.lean"
PIN = "c7b0a0b5a184312c3423d9ac7a23c3ba5b64f5a2353afb87463d1fef4a5ffbaf"
MODULES = ["Application", "Threshold", "Stateful"]
CHECKS = [
    "verified", "recover", "calibrated", "same_words", "same_run", "same_bill",
    "optimum", "read_from_records", "all_and_two", "best_of_execution", "identifies", "not_forced",
    "five_bits", "boundary", "small_only", "threshold", "two_optima", "applies",
    "schedules_calibrated", "small_needed", "Stateful.dichotomy", "Stateful.variation",
    "Stateful.exact_value", "Stateful.strict_decision", "Stateful.actual",
    "Stateful.original_local", "Stateful.original_triangle", "Stateful.exact_gate",
    "Stateful.exclude_full",
]


def main():
    if sha256(INPUT.read_bytes()).hexdigest() != PIN:
        raise SystemExit("AnyCalibration.lean differs from the audited input")
    env = os.environ.copy()
    env.pop("LEAN_PATH", None)
    paths = subprocess.check_output(["lake", "env", "printenv", "LEAN_PATH"],
                                    cwd=PROJECT, text=True, env=env).strip()
    with tempfile.TemporaryDirectory() as folder:
        tmp = Path(folder).resolve()
        env["LEAN_PATH"] = os.pathsep.join([str(tmp), paths])
        probe = tmp / "ImportCheck.lean"
        probe.write_text("\n".join(
            [f"import {m}" for m in MODULES] +
            [f"#print axioms D0Audit.JointPrice.{name}" for name in CHECKS]) + "\n")
        for src in [INPUT, *(HERE / f"{m}.lean" for m in MODULES), probe]:
            args = ["lean", "-DwarningAsError=true", "-R", str(src.parent),
                    "-o", str(tmp / (src.stem + ".olean")), str(src)]
            run = subprocess.run(args, cwd=PROJECT, text=True, env=env,
                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            if run.returncode:
                raise SystemExit(run.stdout or f"Lean failed for {src}")
            print(src.name, "OK", flush=True)
        for name in CHECKS:
            theorem = "D0Audit.JointPrice." + name
            match = re.search(re.escape("'" + theorem + "' depends on axioms: ") +
                              r"\[([^\]]*)\]", run.stdout)
            if not match or not set(match[1].split(", ")) <= {"propext", "Classical.choice", "Quot.sound"}:
                raise SystemExit(f"Unexpected axioms for {theorem}\n{run.stdout}")
        print("Imported and checked", len(CHECKS), "declarations")


if __name__ == "__main__":
    main()
