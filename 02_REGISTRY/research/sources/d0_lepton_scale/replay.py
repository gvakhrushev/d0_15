"""Import the preserved proof, its application, and a new Lean consumer in order."""
from hashlib import sha256
import os
from pathlib import Path
import re
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PROJECT = ROOT / "03_FORMALIZATION"
LEMMA = ROOT / "02_REGISTRY/audit_2026_12_29/inputs/LeptonScale.lean"
PINS = {
    LEMMA: "5b6cb6675da99fb24c04dd73f4a5ff5649e916413e4ac82bfb3b0e8c2cbc3c95",
    PROJECT / "D0/Matter/ChargedLeptonMassTransfer.lean":
        "184f9d77f6df044a8a8fd4cb7e00a71a76dd6d1f5d636173da41a7e0e8621df2",
    PROJECT / "D0/Matter/ChargedLeptonTransferCertificate.lean":
        "c4af5fdd22c8f5dbb7aa6cc1a71ea4934b280f2333f6cc5996a0def7fa51e873",
}
NAMES = ["D0Audit.Lepton." + k for k in ("no_common_scale", "incompatible_with_box")] + [
    "D0Audit.Lepton.Application." + k for k in (
        "coefficients", "row", "no_direct_reading", "same_electron", "external_box", "powers",
        "recover", "split_scales", "exact_criterion", "disjoint_bounds")
]


def pinned():
    for src, digest in PINS.items():
        if sha256(src.read_bytes()).hexdigest() != digest:
            raise ValueError(f"SHA-256 mismatch: {src.name}")


def main():
    pinned()
    env = os.environ.copy()
    env.pop("LEAN_PATH", None)
    libs = subprocess.check_output(["lake", "env", "printenv", "LEAN_PATH"], cwd=PROJECT,
                                   text=True, env=env).strip()
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder).resolve()
        env["LEAN_PATH"] = os.pathsep.join([str(root), libs])
        target = root / "ReadApplication.lean"
        target.write_text("import Application\n" + "".join(f"#print axioms {k}\n" for k in NAMES))
        for src in (LEMMA, HERE / "Application.lean", target):
            cmd = ["lean", "-DwarningAsError=true", "-R", str(src.parent),
                   "-o", str(root / (src.stem+".olean")), str(src)]
            proc = subprocess.run(cmd, env=env, text=True, cwd=PROJECT, stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT)
            if proc.returncode:
                raise SystemExit(proc.stdout or f"Lean failed on {src.name}")
            print("Compiled", src.name, flush=True)
        for name in NAMES:
            match = re.search(re.escape("'" + name + "' depends on axioms: ") +
                              r"\[([^\]]*)\]", proc.stdout)
            if f"'{name}' does not depend on any axioms" in proc.stdout:
                continue
            if not match or not set(match[1].split(", ")) <= {"propext", "Classical.choice", "Quot.sound"}:
                raise ValueError(f"Unverified axiom list for {name}\n{proc.stdout}")
        print("Verified", len(NAMES), "declarations from a fresh import")


if __name__ == "__main__":
    main()
