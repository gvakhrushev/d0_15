"""Input contract of the five rows. Paths are relative to the repository root."""
from __future__ import annotations

import csv
from hashlib import sha256
import io
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PROJECT = ROOT / "03_FORMALIZATION"
ARCHIVE = "02_REGISTRY/audit_2026_12_29/inputs/formal-passports.csv"
REG = "02_REGISTRY/claims.csv"
MODULE = "D0.Bridge.ConstrainedHamiltonianEmbeddingPassport"
LEAN = "03_FORMALIZATION/" + MODULE.replace(".", "/") + ".lean"
H = "04_CERTIFICATES/vp_constrained_hamiltonian_embedding_passport.py"
Q = "04_CERTIFICATES/vp_vnext_quantum_metric_extension_passport.py"
METRIC = "D0-VNEXT-QUANTUM-METRIC-EXTENSION-PASSPORT-001"
BRIDGE = "D0-CONSTRAINED-HAMILTONIAN-EMBEDDING-PASSPORT-001"
STATUS = "PASSPORT-CLOSED"
SQUARE = "nonreciprocal_active_dynamics_has_formalism_bridge"
THEOREMS = {
    BRIDGE: "bridge_is_formalism_not_core_confirmation",
    "D0-NONRECIPROCAL-ACTIVE-DYNAMICS-FORMALISM-BRIDGE-001": SQUARE,
    "D0-FESHBACH-CONSTRAINT-SUBMANIFOLD-BRIDGE-001": "feshbach_constraint_submanifold_bridge",
    "D0-FLOQUET-NONRECIPROCAL-DYNAMICS-BRIDGE-001": SQUARE,
}
TOWER = {
    "04_CERTIFICATES/golden_arithmetic.py":
        "198895e9575f4523ec3c6fe38c63d672917981bcf5b556242718160b74da52d6",
    "04_CERTIFICATES/vp_inductive_spectral_triple_isometric_leg.py":
        "96a029db079c00f964667bc2d42bf867287fe2506fcd8875fbd1ff08c0aaece1",
    "04_CERTIFICATES/vp_inductive_spectral_triple_tower.py":
        "efde38b2871754db945e8def6a9bdc899653a82dcb964c46d8a0037055748cd0",
    "04_CERTIFICATES/vp_vnext_perron_gns_tower.py":
        "3c0bf604a30bdb2fb94b93a74689b22f000850d92a14a8c6be83be9e3530f098",
    "04_CERTIFICATES/vp_canonical_refinement_scale.py":
        "a074d2c39058ab5177bfa65301a2018da5ee1980e541c4e642889083c83229ce",
    "04_CERTIFICATES/vp_vnext_canonical_dirac_scale_selection.py":
        "834eb5cf283697d76e9fe3803000a0d4d89784293c0a61029662dcfc0fcb6183",
}
PINS = {
    **TOWER,
    LEAN: "5a255f31f8b8aabd009373e38094e5f53576db7d20d4f8fca028b7bdb9ab4354",
    H: "4e983c5aced94020aff3c273cf156fb2daffa906d85b8af622ef342b94c30aff",
    Q: "c2daf98d1117ca7ff849ef55b4045b2c8e251de405b74d3baa3cb43e5105da04",
    ARCHIVE: "4521a3b44145316c437df08576570c18632dfa62b58e5341faedb172a1b33bf7",
}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(raw):
    return sha256(raw).hexdigest()


def read(root, path):
    p = root / path
    require(p.is_file(), "missing input " + path)
    raw = p.read_bytes()
    if path in PINS:
        require(digest(raw) == PINS[path], "changed input " + path)
    return raw


def rows(raw):
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline=""), strict=True))


def links(raw):
    table = rows(raw)
    expected = {**THEOREMS, METRIC: ""}
    actual = [r for r in table if r["claim_id"] in expected or
              r["python_cert"] in (Path(H).name, Path(Q).name)]
    for cid, theorem in expected.items():
        matches = [r for r in actual if r["claim_id"] == cid]
        require(len(matches) == 1, f"expected one {cid}, found {len(matches)}")
        data = dict(python_cert=Path(H if theorem else Q).name, lean_theorem=theorem,
                    lean_module=MODULE if theorem else "", lean_status="PYTHON_CERTIFIED",
                    release_status=STATUS, uses_bridge_assumptions="False", assumption_ids="")
        for key, value in data.items():
            require(matches[0][key] == value, f"{cid}: {key} must equal {value!r}")
    require(len(actual) == len(expected), "unexpected row uses a shared program")
    return expected


def inventory(root=ROOT):
    """Compare the live PASSPORT-CLOSED set and actual program hashes to the audit."""
    current = read(root, REG)
    links(current)
    old = rows(read(root, ARCHIVE))
    active = [r for r in rows(current) if r["release_status"] == STATUS]
    names = sorted(r["claim_id"] for r in active)
    require(len(set(names)) == len(names) and names == sorted(r["claim_id"] for r in old),
            "passport inventory changed")
    records = {r["claim_id"]: r for r in old}
    programs = {}
    for r in active:
        cid, filename = r["claim_id"], r["python_cert"]
        path = "04_CERTIFICATES/" + filename
        require(records[cid]["source"].endswith("/" + path), "program link changed " + cid)
        fingerprint = digest(read(root, path))
        require(records[cid]["sha256"] == fingerprint, "program bytes changed " + path)
        programs.setdefault(path, []).append(cid)
    require((len(names), len(programs)) == (17, 11), "unexpected audit size")
    return programs
