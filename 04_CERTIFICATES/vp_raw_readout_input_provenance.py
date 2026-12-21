#!/usr/bin/env python3
"""Check what the finite readout record actually declares."""
import re
from vp_raw_hist_input_provenance import DATA, lean, resolve, rows


def valid(table, text):
    resolve(table, {"rawResponse"})
    body = re.search(r"def rawResponse\b[^⟨]+⟨([^⟩]+)⟩", text)
    return (body is not None and table[0]["optional_GammaJC"] == "Gamma/J/C absent in record"
            and table[0]["admissible"] == "yes"
            and body.group(1).split(", ") == ["33"] + ["true"]*4 + ["false"]*3 + ["true"])


if __name__ == "__main__":
    print("STRUCTURE_FIXED_BEFORE_NUMBER  Match flags in rawResponse to the readout table.")
    src = lean("D0.SelfReading.RawReadoutRepresentationCategory")
    table = rows(DATA / "readout_raw_object_map.csv")
    if not valid(table, src):
        raise ValueError("incorrect readout record")
    if valid(table, src.replace("false", "true", 1)) or valid([dict(table[0], optional_GammaJC="import")], src):
        raise AssertionError("accepted an imported structure")
    print("FAIL_ASSUMED_GAMMA_REJECTED")
    print("PASS_RAW_READOUT_INPUT_PROVENANCE")
