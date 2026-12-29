"""Compile the archived lemma and consume it through the actual Book 04 types."""
from hashlib import sha256
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PROJECT = ROOT / "03_FORMALIZATION"
ARCHIVE = ROOT / "02_REGISTRY/audit_2026_12_29/inputs/ChargeLocalization.lean"
SOURCE = HERE / "Application.lean"
FLT = PROJECT / ".lake/packages/mathlib/Mathlib/NumberTheory/FLT"
PINS = {
    PROJECT / "lean-toolchain": "54727eec5cba149c18842e6deb5c41b369d66455c93ce135d7d5347c782b2325",
    PROJECT / "lake-manifest.json": "4ed211000f753c64c6b1fc155970f6b28c9500763f1ad520d8762ae165ac24fa",
    FLT / "Basic.lean": "4007b6455eea58863e8842355d4ae8c2a38b7cc3d6b2dcbc6ef68f697beeb42c",
    FLT / "Three.lean": "93096837382e572977abeb7e5338f6f449e78fd61b5b1c8bf94ffe55e531a689",
    ARCHIVE: "9c8f4732753c40e157baea4a403807bd110e678f32afcb2d58b1a0ea3f011b98",
    PROJECT / "D0/Spectral/DarkArchiveStructure.lean":
        "042180da9d6478b68392ade034a24e784aad7c140249384c15ed01c8416b8bde",
    PROJECT / "D0/Bridge/Assumptions/KernelChargeLocalization.lean":
        "0132f24541b90a07337d76aad91fad82612b655c123f84db5d6f9ce598e8ca35",
    PROJECT / "D0/Matter/HyperchargeBLDirectionBridge.lean":
        "ee4041c9ba8541dd6d9e3a96ef7b267a491cc87e574450fa23d1a88e5be073ee",
    PROJECT / "D0/Matter/HyperchargeAnomalyVariety.lean":
        "b30a4c882cf8ec61dead2e02a16564f8826943dedb14912a6b6fba6ffc4ff0a3",
    PROJECT / "D0/Matter/HyperchargeFlowLattice.lean":
        "e8bb4289906458a15326efc0404e85ff6828eecd8026c85e47a14827f8ad1158",
    PROJECT / "D0/Matter/MatterLocalizationNonuniquenessNoGo.lean":
        "d0c22cbaef44cac8ac1a07ddcbf96bf65e5a4a671f735bed2b12c18d59dbdddf",
    PROJECT / "D0/Foundation/M1Predicate.lean":
        "c9def19a8eff4db17acdfa0a89465b72809759698d81ef522f7aaa6ac2cd33c2",
    PROJECT / "D0/Foundation/ObservableCompletionCanonicity.lean":
        "e0e6cfc495135d052a1d40b6b1698b94d8b7df7eb9ab4b42d47231ef481ec634",
}

NAMES = [
    "fermatLastTheoremFor_iff_rat", "fermatLastTheoremThree",
    "D0Audit.Charge.independent_localization_iff_neutral", "D0Audit.Charge.on_chosen_plane",
    "D0.Matter.HyperchargeBLDirectionBridge.hypercharge_of_zone_localization",
    "D0.Matter.matter_localization_observable_canonicity_owner",
] + ["D0Audit.Charge.Application." + name for name in """
fits_iff same_data fixed_readout free_witness free_iff free_plane consume fifth_reading
coefficients fixed_plane selected free_b_forced free_a_not_forced no_single_preparation
single_sample single_sample_first two_neutral_candidates normalized_alternative outside_plane
one_reading uniform alt_charged drop_kernel drop_zero drop_sixth spill_profile first_is_weaker
sign_iff three_readings sign_test calibrated sign_without_neutrality
rational_cube neutral_anomalies candidates separates_iff calibrated_reduced
record_canonicity three_values_insufficient sign_record
""".split()]

HEADER = """import Application
import D0.Matter.MatterLocalizationNonuniquenessNoGo
open D0Audit.Charge D0Audit.Charge.Application D0.Matter.HyperchargeBLDirectionBridge
"""
READ = """
example {a b : ℚ} {s : States} {r : Probe} (h : Fits s r (combo a b)) : b = 0 :=
  (consume h).1
example : Free (combo 2 0) := two_neutral_candidates.2.2.1
example : ¬ Fits (tagged Yhc) first (combo 2 0) := two_neutral_candidates.2.2.2.2
example (X : Charges) (s : States) (r : Probe)
    (ha : D0.Matter.HyperchargeAnomalyVariety.AnomalyFree X)
    (hf : Fits s r X) (hn : X 0 = 1 / 6) :
    measured s r 0 * measured s r 1 < 0 ↔ X = Yhc := calibrated ha hf hn
example {s : States} {r : Probe} {X : Charges}
    (h2 : su2 X = 0) (h3 : su3 X = 0) (hc : cubic X = 0)
    (hf : Fits s r X) (hn : X 0 = 1/6) :
    measured s r 1 < 0 ↔ X = Yhc := calibrated_reduced h2 h3 hc hf hn
"""
BAD = "example : Fits (tagged Yhc) first (combo 2 0) := two_neutral_candidates.2.2.1\n"


def main():
    for path, pin in PINS.items():
        if sha256(path.read_bytes()).hexdigest() != pin:
            raise ValueError(f"Changed input {path.relative_to(ROOT)}, check its hypotheses first")
    env = os.environ.copy()
    env.pop("LEAN_PATH", None)
    libs = subprocess.check_output(["lake", "env", "printenv", "LEAN_PATH"], env=env,
                                   cwd=PROJECT, text=True).strip()
    with TemporaryDirectory() as folder:
        tmp = Path(folder).resolve()
        env["LEAN_PATH"] = os.pathsep.join((str(tmp), libs))

        def compile_file(path, reject=False):
            cmd = ["lean", "-DwarningAsError=true", "-R", str(path.parent),
                   "-o", str(tmp / (path.stem + ".olean")), str(path)]
            proc = subprocess.run(cmd, cwd=PROJECT, env=env, text=True, stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT)
            if reject:
                if proc.returncode != 1 or not all(
                    t in proc.stdout for t in ("Type mismatch", "Free", "Fits")
                ):
                    raise ValueError(f"Unexpected response to substituted witnesses\n{proc.stdout}")
                print("Rejected substituting a free witness for a fixed reading")
            elif proc.returncode:
                raise SystemExit(proc.stdout or f"Lean failed on {path.name}")
            else:
                print("Compiled", path.name, flush=True)
            return proc.stdout

        compile_file(ARCHIVE)
        compile_file(SOURCE)
        reader = tmp / "ReadCharge.lean"
        reader.write_text(HEADER + READ + "".join(f"#print axioms {n}\n" for n in NAMES),
                          encoding="utf-8")
        output = compile_file(reader)
        for name in NAMES:
            if f"'{name}' does not depend on any axioms" in output:
                continue
            match = re.search(re.escape(f"'{name}' depends on axioms: ") + r"\[([^\]]*)\]", output)
            if not match or not {x.strip() for x in match[1].split(",")} <= {
                "propext", "Classical.choice", "Quot.sound"
            }:
                raise ValueError(f"Unverified axiom list for {name}\n{output}")
        print("Checked", len(NAMES), "axiom lists")
        wrong = tmp / "WrongOrder.lean"
        wrong.write_text(HEADER + BAD, encoding="utf-8")
        compile_file(wrong, reject=True)


if __name__ == "__main__":
    main()
