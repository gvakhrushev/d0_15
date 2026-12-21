#!/usr/bin/env python3
"""Limited source scan for the named external inputs in extension definitions."""
import re
from pathlib import Path
from vp_five_primitive_no_manual_redshift import verify

ROOT = Path(__file__).resolve().parents[1]
TERMS = ("codata", "planck", "desi", "ligo", "246 gev", "pdg mass")


def hits(src):
    # Preserve strings. Remove comments from the simple declarations checked here.
    code = re.sub(r"/-.*?-/|--[^\n]*", " ", src, flags=re.S).lower()
    return [term for term in TERMS if term in code]


if __name__ == "__main__":
    print("STRUCTURE_FIXED_BEFORE_NUMBER  Check an explicit spelling list and the related redshift rule.")
    modules = list((ROOT / "03_FORMALIZATION/D0/Extensions").rglob("*.lean"))
    if len(modules) < 6:
        raise ValueError("missing extension modules")
    for path in modules:
        found = hits(path.read_text(encoding="utf-8"))
        if found:
            raise ValueError(f"{path.name} {found}")
    for word in TERMS:
        if word not in hits(f'-- test\ndef example := "{word}"'):
            raise AssertionError(f"missed {word}")
    verify()
    print("PASS_NO_MANUAL_DATA", len(modules), "files checked for", TERMS)
    print("FAIL_MANUAL_DATA_REJECTED")
    print("PASS_POSTCORE_NO_MANUAL_EXTENSION_DATA")
