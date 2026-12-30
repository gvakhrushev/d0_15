"""Small offline comparison using pinned programs in a clean scratch tree."""
import argparse
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

if __package__:
    from . import dependencies, inventory, outcomes as o, pointers
else:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import dependencies
    import inventory
    import outcomes as o
    import pointers

SCRIPTS = Path("04_CERTIFICATES")
DESI = Path("05_EXPERIMENTS/DESI")
FILES = {
    "phi_qso_sdss_dr16q_manifest.json":
        "aac77789b3cb2bbc496a0395cac4acecc40b85e31a3b7acffe3838fa863e1fcd",
    "phi_qso_desi_dr1_manifest.json":
        "998ff412549f02bb8c6b8ec49799e9c2ecca32d038b145cca3d1261c64422138",
    "phi_step_h_desi_dr2_manifest.json":
        "ee9a2bf97906f2e83970fc13e7a32323477073c5554d2f0d8c7d3cd806698382",
    "phi_step_h_desi_dr2_verdict.json":
        "4581540930144e76f2e222f7a86d17afe0b83b5bf3e5de990964bc6c913d3e26",
}


def copy(source, destination, expected):
    raw = source.read_bytes()
    if sha256(raw).hexdigest() != expected:
        raise ValueError(f"unexpected input {source}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(raw)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bao-cache", type=Path,
                        help="directory with the two original DR2 mean and covariance files")
    args = parser.parse_args()
    audit = inventory.inventory()
    refs = audit["registered"]
    links = pointers.audit(audit["bindings"])
    if audit["issues"] or links["issues"]:
        raise ValueError("resolve the reported input changes with check.py first")
    qnm, = [p for p in audit["bindings"] if p["cert"] == o.QNM]
    print("QNM", qnm["revision"], qnm["current_sha256"])
    with TemporaryDirectory() as tmp:
        base = Path(tmp)
        for name in (o.QNM, o.SDSS, o.DESI, o.STEP, o.E8, "qso_levels.py", "cert_runtime.py"):
            pin = (dependencies.BASE[name][0] if name in ("qso_levels.py", "cert_runtime.py")
                   else refs[name]["sha256"])
            if name == o.QNM:
                pin = qnm["current_sha256"]
            copy(inventory.ROOT / SCRIPTS / name, base / SCRIPTS / name, pin)
        for name, digest in FILES.items():
            copy(inventory.ROOT / DESI / name, base / DESI / name, digest)

        def observe(name, expected, *, strict=False):
            args = ["--check"] if strict else []
            proc = subprocess.run([sys.executable, "-E", "-s", "-B", str(base / SCRIPTS / name),
                                   *args], cwd=base, capture_output=True, timeout=40)
            log = (proc.stdout + b"\n" + proc.stderr).decode(errors="replace")[-4000:]
            ref = refs[name]
            status = "FAIL" if proc.returncode else (
                "SKIP" if proc.stdout.startswith(b"SKIP_") else "PASS")
            rec = o.interpret(ref, dict(ref, tail=log, status=status,
                                        returncode=str(proc.returncode)))
            want_rc = int(strict and expected == "skipped")
            if (proc.returncode != want_rc or rec["verdict"] != expected
                    or bool(rec["issues"]) != bool(want_rc)
                    or (expected != "skipped" and not rec["exact_log"])):
                raise ValueError(f"record needs review {name} {rec}\n{log}")
            print(name, *args, f"rc={proc.returncode}", rec["data"], expected)

        observe(o.E8, "identity")
        observe(o.QNM, "blocked")
        for name in (o.SDSS, o.DESI, o.STEP):
            observe(name, "skipped")
            observe(name, "skipped", strict=True)
        saved = json.loads((base / DESI / "phi_step_h_desi_dr2_verdict.json").read_text())
        p = Decimal(saved["p_value"])
        if not (0 < p < Decimal("0.001") and f"p={saved['p_value']} " in refs[o.STEP]["tail"]
                and saved["decision"] == "REJECT_DIRECT_PHYSICAL_STEP_H"
                and saved["dof"] == 5 and len(saved["measurements"]) == 6):
            raise ValueError("saved DESI decision and output disagree")
        print("Saved decision", saved["decision"], p)
        if args.bao_cache is None:
            print("No data replay for the rejection. Supply --bao-cache for this check.")
            return
        manifest = json.loads((base / DESI / "phi_step_h_desi_dr2_manifest.json").read_text())
        for key in ("mean", "covariance"):
            path = Path(manifest[key + "_local_path"])
            copy(args.bao_cache / path.name, base / path, manifest[key + "_sha256"])
        observe(o.STEP, "rejected", strict=True)


if __name__ == "__main__":
    main()
