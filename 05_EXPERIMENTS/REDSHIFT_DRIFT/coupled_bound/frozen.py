"""Pinned inputs and numerical comparisons shared by the two passports."""

import hashlib
import json
import math
from pathlib import Path

if not __debug__:
    raise SystemExit("Replay requires Python without -O or -OO")

ROOT = Path(__file__).resolve().parents[3]
RD = "05_EXPERIMENTS/REDSHIFT_DRIFT/"
RC = "05_EXPERIMENTS/COUPLED_REDSHIFT_EXPANSION/"
LEAN = "02_REGISTRY/audit_2026_12_29/inputs/DriftBound.lean"
PINS = {
    RD + "D0_RD_01_PROTOCOL.md": "96c1b6a3580a77f7351eeae6d870d0153b537c4066b03c20bcb8666a5a013c8d",
    RD + "d0_rd_01_manifest.json": "bbfc8d8704aee22320897a005a7b423e1434e61d14b53c8ee95db3c2b106c142",
    RD + "d0_rd_01_verdict.json": "09d6a4f5cce9bcbf2cde0f790dc34cdffe4345a168a3b0851a28c542f88feaf1",
    RC + "D0_RDEC_01_PROTOCOL.md": "6bdc6b931cda53f99de29d8b4fed7df936afa6ce7c5c5f3040c5ca56ffe47bff",
    RC + "d0_rdec_01_manifest.json": "acde2b141c075ea35d1ae556f2ee3acedd196982132c336bf7eeca3fa7cc933d",
    RC + "d0_rdec_01_verdict.json": "f8af637952d783b01ead147b54443b31af7051de7eaf6a25ebb4f6a85669882e",
    LEAN: "eb67bfc2854222181d0afc3e66702bc0d89141dde7135055343165a52fd4e136",
}


def require(condition, name):
    if not condition:
        raise ValueError(name)


def checked(path, digest):
    try:
        data = (ROOT / path).read_bytes()
    except FileNotFoundError as error:
        if "_EXTERNAL_DATA_CACHE/desi_bao/" in path:
            raise ValueError("Missing DESI input. From the repository root run "
                             "python3 -B 04_CERTIFICATES/vp_phi_step_h_desi_dr2.py --fetch --check") from error
        raise
    require(hashlib.sha256(data).hexdigest() == digest, "SHA-256 " + path)
    return data


def unique(pairs):
    values = dict(pairs)
    require(len(values) == len(pairs), "duplicate JSON key")
    return values


def inputs(directory, prefix):
    protocol = directory + prefix.upper() + "_PROTOCOL.md"
    checked(protocol, PINS[protocol])
    files = [directory + prefix + suffix for suffix in ("_manifest.json", "_verdict.json")]
    manifest, reference = [json.loads(checked(p, PINS[p]), object_pairs_hook=unique) for p in files]
    require(manifest["protocol_id"] == reference["protocol_id"] == prefix.upper().replace("_", "-")
            and manifest["alpha"] == 0.001 and not manifest["prospective_preregistration"]
            and not manifest["sample_data"], "protocol scope")
    return manifest, reference


def close(result, reference, key):
    require(math.isclose(result, reference[key], rel_tol=2e-12, abs_tol=0),
            f"{key} {result!r} vs {reference[key]!r}")


def chi_tail(q, degrees):
    """Upper tail via S(k+2) = S(k) + exp(-t) t^(k/2)/Gamma(k/2+1), t=q/2."""
    require(q >= 0 and isinstance(degrees, int) and degrees >= 1, "chi-square domain")
    t = float(q) / 2
    first = 1 if degrees % 2 else 2
    tail = math.erfc(math.sqrt(t)) if first == 1 else math.exp(-t)
    for k in range(first, degrees, 2):
        tail += math.exp(-t) * t ** (k / 2) / math.gamma(k / 2 + 1)
    return tail
