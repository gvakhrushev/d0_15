#!/usr/bin/env python3
"""Check the raw record references against the registered modules and declarations."""
import csv
import json
from pathlib import Path
import re

from vp_raw_self_reading_actual_aut_group import lean

DATA = Path(__file__).resolve().parent / "data"
HISTORY = {"lab", "Aadj", "degree", "pairClass", "baseScene"}


def rows(filename):
    with filename.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, strict=True))


def resolve(records, objects):
    modules = {r["claim_id"]: r["lean_module"] for r in rows(DATA.parents[1] / "02_REGISTRY/claims.csv")}
    if len(records) != len(objects) or {r["object_id"] for r in records} != objects:
        raise ValueError("missing or duplicated raw object")
    for r in records:
        name, module = r["object_id"], modules.get(r["existing_owner"])
        if not module or r["lean_constant"] != f"{module}.{name}":
            raise ValueError(f"incorrect module or constant for {name}")
        src = lean(module)
        if f"namespace {module}\n" not in src or not re.search(rf"^def {name}\b", src, re.M):
            raise ValueError(f"no definition for {name} in {module}")


def verify(meta, table):
    if meta["stipulation"] is not False or len(meta["raw_objects"]) < len(HISTORY):
        raise ValueError("unexpected raw inputs")
    resolve(table, HISTORY)


if __name__ == "__main__":
    print("STRUCTURE_FIXED_BEFORE_NUMBER  Match the five names to the corresponding definitions.")
    meta = json.loads((DATA / "raw_input_provenance.json").read_text(encoding="utf-8"))
    table = rows(DATA / "raw_object_map.csv")
    verify(meta, table)
    for m,t in ((dict(meta, stipulation=True), table),
                (meta, [dict(table[0], lean_constant=table[1]["lean_constant"])] + table[1:])):
        try:
            verify(m,t)
        except ValueError:
            continue
        raise AssertionError("accepted damaged provenance")
    print("FAIL_STIPULATED_HIST_REJECTED")
    print("PASS_RAW_HIST_INPUT_PROVENANCE")
