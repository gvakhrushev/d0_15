#!/usr/bin/env python3
"""Compile the #322 capsules and optional receipt proofs against maintained sources, without overlays."""
from __future__ import annotations

import argparse
import fcntl
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

import native_checkpoint_inputs as historical

ROOT = Path(__file__).resolve().parents[1]
STANDARD_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}


def receipt_proofs() -> list[str]:
    """Old readers name four Python-only results. Include two direct users
    of the changed definitions and the local import needed by radial balance.
    A missing Lean file for any other reader is a failure.
    """
    import receipt_inputs

    scripts = {Path(p).name.removesuffix("_check.py") for p in receipt_inputs.ENTRYPOINTS}
    scripts -= {"a4d_native_activation_jones_tail", "a4d_finite_probe_golden_detector",
                "a4d_native_golden_hodge_state_separation",
                "a4d_native_scene_af_metric_refinement"}
    scripts.update({"a4d_native_engine_correlated_current_extension",
                    "a4d_native_cost_info_boundary", "a4d_native_weighted_dirac_boundary"})
    paths = [historical.CERT + key + ".lean" for key in sorted(scripts)]
    for path in paths:
        receipt_inputs.checked(ROOT, path)
    return paths


def dependencies(output: str) -> set[str]:
    return {name.strip() for group in re.findall(r"depends on axioms:\s*\[([^\]]*)\]", output, re.S)
            for name in group.split(",") if name.strip()}


def native_dependencies(path: str) -> set[str]:
    """Only the two archived CAR proofs used a compiled decision procedure."""
    if Path(path).stem not in {"a4d_native_af_hodge_expansion_boundary",
                              "a4d_native_positive_heat_radial_balance"}:
        return set()
    import receipt_inputs

    original = receipt_inputs.checked(ROOT, path.removesuffix(".lean") + "_output.txt")
    return {x for x in dependencies(original.decode())
            if x.startswith("D0.Geometry.car") and "._native.native_decide." in x}


def input_hashes(capsules: list[str]) -> dict[str, str]:
    sources = {p.relative_to(ROOT).as_posix() for p in (ROOT / "03_FORMALIZATION/D0").rglob("*.lean")}
    return {path: historical.sha(historical.read(ROOT, path)) for path in sources.union(capsules)}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    scope = parser.add_mutually_exclusive_group()
    scope.add_argument("--interface-only", action="store_true",
                       help="check preserved declarations only, without compiling Lean")
    scope.add_argument("--include-receipts", action="store_true",
                       help="also compile the earlier receipt proofs against maintained definitions")
    args = parser.parse_args()
    manifest, _, preserved = historical.validate(ROOT)
    maintained_sha = historical.sha(historical.read(ROOT, historical.TARGET))
    if args.interface_only:
        print(json.dumps({"scope": "TEXT_INTERFACE_ONLY_NOT_LEAN_COMPILATION",
                          "maintained_sha256": maintained_sha,
                          "preserved_declarations": preserved}, indent=2))
        return 0

    formal = ROOT / "03_FORMALIZATION"
    lake_dir = formal / ".lake"
    lake_dir.mkdir(exist_ok=True)
    capsules = sorted(manifest["compatibility_capsules"])
    prerequisites = []
    if args.include_receipts:
        prerequisites = [historical.CERT + "a4d_native_" + key + ".lean"
                         for key in ("composed_feedback_dynamics", "weighted_dirac_boundary")]
        capsules = prerequisites + sorted(set(capsules + receipt_proofs()) - set(prerequisites))
    imports = sorted({name for path in capsules
                      for name in re.findall(r"(?m)^import\s+(D0\.[\w.]+)",
                                             historical.read(ROOT, path).decode())})
    with (lake_dir / "d0-task-build.lock").open("w") as lock, TemporaryDirectory() as build:
        try:
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise SystemExit("Another Lean build owns this .lake cache")
        before = input_hashes(capsules)
        subprocess.run(["lake", "build", *imports], cwd=formal, check=True)
        records = []
        env = os.environ.copy()
        env["LEAN_PATH"] = build + os.pathsep + subprocess.check_output(
            ["lake", "env", "printenv", "LEAN_PATH"], cwd=formal, text=True).strip()
        lean = subprocess.check_output(["lake", "env", "which", "lean"], cwd=formal, text=True).strip()
        for path in capsules:
            args_lean = [lean, str(ROOT / path)]
            if path in prerequisites:
                args_lean.extend(["-R", str(ROOT / historical.CERT),
                                  "-o", str(Path(build) / Path(path).with_suffix(".olean").name)])
            result = subprocess.run(args_lean, env=env, cwd=formal, capture_output=True, text=True)
            output = result.stdout + result.stderr
            print("CURRENT_SOURCE_CAPSULE " + path, flush=True)
            print(output, end="" if output.endswith("\n") else "\n", flush=True)
            if result.returncode or "sorryAx" in output or "Lean.trustCompiler" in output:
                raise SystemExit("Current-source capsule compilation failed: " + path)
            checks = output.count("depends on axioms:") + output.count("does not depend on any axioms")
            expected = historical.read(ROOT, path).count(b"#print axioms")
            if not expected or checks < expected:
                raise SystemExit("Missing axiom output: " + path)
            axioms = dependencies(output)
            allowed = native_dependencies(path) if path not in manifest["compatibility_capsules"] else set()
            if not axioms <= STANDARD_AXIOMS | allowed:
                raise SystemExit("Unexpected current-source axiom dependency: " + path)
            records.append({"capsule": path, "sha256": before[path], "compiler_exit_code": 0,
                            "axioms": sorted(axioms), "axiom_checks": checks})
        # Neither source evolution during execution nor a capsule edit may reuse this result.
        historical.validate(ROOT)
        if input_hashes(capsules) != before or before[historical.TARGET] != maintained_sha:
            raise SystemExit("Maintained source changed during compatibility compilation")
    print(json.dumps({"scope": "CURRENT_SOURCE_LEAN_COMPATIBILITY_NO_PHYSICAL_PROMOTION",
                      "maintained_sha256": maintained_sha, "historical_overlay_used": False,
                      "preserved_declarations": preserved, "compiled_capsules": records}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
