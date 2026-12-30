"""Compile the §06.25 application and inspect its axioms through a fresh import."""
from hashlib import sha256
import os
from pathlib import Path
import re
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PROJECT = ROOT / "03_FORMALIZATION"
WITNESS = ROOT / "02_REGISTRY/audit_2026_12_29/inputs/SmoothWitness.lean"
# 87917175fbd61dd132f8c3897316be63ed5391a0
PINS = {
    PROJECT / "D0/Bridge/PhiDiscreteRG.lean":
        "4e8b18dc5aef1fe66e9b498b0fb597f932e603225e94bb81f469c995a37a38cd",
    PROJECT / "D0/Bridge/Assumptions/SmoothInterpolation.lean":
        "80dc7db1915da754c331ea59c17127142b3c44f82a64358787e196c91e70e957",
    PROJECT / "D0/GRClosure/TypedBridgeInterfaces.lean":
        "7d83e6b5775bb7289fd25d3ef16dc0da1f86991101f420f34b78f41f9cefafb1",
    PROJECT / "D0/Condensed/GoldenRGFlow.lean":
        "b58a4fcd19be7ae2c4dff6fea3c2990948657f69fdec652b6f58e1b4e1995276",
    PROJECT / "D0/Core/Phi.lean":
        "661871661e23ea971e5d50de5c63772db22ecbb5e461640b1f597bb3b6c5e38a",
    WITNESS:
        "7bf7404bc09d2b07798fc1d79a5009a4f075bea329508b21d04c5b3835a777e4",
    PROJECT / "lake-manifest.json":
        "4ed211000f753c64c6b1fc155970f6b28c9500763f1ad520d8762ae165ac24fa",
    PROJECT / "lean-toolchain":
        "54727eec5cba149c18842e6deb5c41b369d66455c93ce135d7d5347c782b2325",
}

# The SI readout uses two files from one revision. Never allow cross-pairs.
BRIDGE_FILES = (PROJECT / "D0/Bridge/SICalibrationClosure.lean",
                PROJECT / "D0/Bridge/InterpretationSpine.lean")
ORIGINAL = (
    "5d85ec19221a8bca281702e0a320384a98b8943a30b3225e329d031cae943147",
    "4cd7d89568be754e6fbc968487da5cc8a1fbea230d7f14ae11aeb4dda818abbb",
)
SI_READOUT = (
    "5578e604f904a157013ac9f731115e2018dc827e8d5bfcbaa940bb29f8fbf0f9",
    "eedf2d9c9296c6493d02084c787483bb73425379a22f91efab2f869a6338542a",
)

APPLICATION = """
    anchor Fits Step Composes phi_eq scale_zero scale_smooth reject_substitution
    samples_iff_zero scale_sample standard_fits attach retained readout geometricInput
    bundle coherent extract scale_pos step_iff_periodic_ratio scale_composes
    positive_of_composition unique_of_two_readings composition_iff modulated
    modulated_fits modulated_step modulated_pos quarter_distinguishes
    modulated_not_composing no_quarter_decoder prescribed_coupling smooth_beta_injective
    Readback.archived_curve Readback.visible Readback.wrong_input
    Readback.negative_stage Readback.distinct_beta
"""
NAMES = ["D0Audit.Scale." + name for name in APPLICATION.split()] + [
    "D0Audit.Repair.geometric_from_corrected_bridge",
    "D0Audit.Repair.arbitrary_interpolation",
    "D0.Bridge.interpretation_package_from_existing_anchors_coherent",
    "D0.GRClosure.typedGoldenRGFlow_affine_readout",
    "D0.Condensed.goldenRG_semigroup_unique",
    "D0.Condensed.goldenRG_prescribed_derivative",
]
ALLOWED = {"propext", "Classical.choice", "Quot.sound"}


def check_axioms(output):
    for name in NAMES:
        if f"'{name}' does not depend on any axioms" in output:
            continue
        match = re.search(re.escape(f"'{name}' depends on axioms:") +
                          r"\s*\[([^\]]+)\]", output)
        if not match or not {a.strip() for a in match[1].split(",")} <= ALLOWED:
            raise ValueError(f"Unverified axiom list for {name}\n{output}")


def check_inputs():
    for src, digest in PINS.items():
        if sha256(src.read_bytes()).hexdigest() != digest:
            raise ValueError(f"SHA-256 mismatch for {src.relative_to(ROOT)}")

    pair = tuple(sha256(src.read_bytes()).hexdigest() for src in BRIDGE_FILES)
    if pair not in (ORIGINAL, SI_READOUT):
        raise ValueError("Unverified pair of SICalibrationClosure and InterpretationSpine")
    return pair


def main():
    pair = check_inputs()
    env = os.environ.copy()
    env.pop("LEAN_PATH", None)
    libs = subprocess.check_output(["lake", "env", "printenv", "LEAN_PATH"],
                                   cwd=PROJECT, text=True, env=env).strip()
    with tempfile.TemporaryDirectory() as folder:
        tmp = Path(folder).resolve()
        env["LEAN_PATH"] = os.pathsep.join([str(tmp), libs])
        inspect = tmp / "Inspect.lean"
        # The .olean files are separate build products. Reject a leftover
        # build from the other revision even if the source hashes match.
        expected = "true" if pair == SI_READOUT else "false"
        controls = f"""import Readback
run_cmd do
  let env ← Lean.getEnv
  unless (env.contains `D0.Bridge.no_SI_predictor) == {expected} &&
      (env.contains `D0.Bridge.anchored_SI_collision) == {expected} do
    throwError "Stale SI bridge modules. Rebuild D0.Bridge.InterpretationSpine."
"""
        inspect.write_text(controls +
                           "".join(f"#print axioms {name}\n" for name in NAMES),
                           encoding="utf-8")
        for src in (WITNESS, HERE / "Application.lean", HERE / "Readback.lean", inspect):
            cmd = ["lean", "-DwarningAsError=true", "-R", str(src.parent),
                   "-o", str(tmp / (src.stem + ".olean")), str(src)]
            proc = subprocess.run(cmd, cwd=PROJECT, env=env, text=True,
                                  stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            if proc.returncode:
                raise SystemExit(proc.stdout or f"Lean failed on {src.name}")
            print("Compiled", src.name, flush=True)
        check_axioms(proc.stdout)
        print("Checked", len(NAMES), "declarations. Allowed axioms:", ", ".join(sorted(ALLOWED)))


if __name__ == "__main__":
    main()
