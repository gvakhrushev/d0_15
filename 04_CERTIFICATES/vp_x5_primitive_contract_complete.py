#!/usr/bin/env python3
"""Match the X5 module, contract, example and named deletion in each slot."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
X5 = ROOT / "03_FORMALIZATION/D0/Extensions/X5"
SLOTS = {
    "Grading": ("GRADING-NEUTRAL-CURRENT-OPERATOR", "grading_involution"),
    "History": ("SCENE-HISTORY-REFINEMENT-RULE", "hist_deletion_models_differ"),
    "Lepton": ("LEPTON-BRANCH-FIXING-OPERATOR", "row_exponents_distinct"),
    "Phason": ("PHASON-PRESSURE-ENERGY-ROLE-ASSIGNMENT", "pe_model_window"),
    "Coordinate": ("PHASON-COORDINATE-FUNCTOR", "coord_model_z1"),
}


def check(name, src):
    primitive, example = SLOTS[name]
    src = re.sub(r"/-.*?-/|--[^\n]*", "", src, flags=re.S)
    contracts = re.findall(r'(\w+)Contract : PrimitiveContract :=\s*⟨"PRIM-([^"]+)", "D0-X5",'
                           r'\s*\[(.*?)\], (\d+)⟩', src, re.S)
    models = re.findall(r"(\w+)Model : ModelWitness := ⟨(\d+), (\d+), true⟩", src)
    deletions = re.findall(r'(\w+)_deletion : DeletionTest := ⟨"([^"]+)", (\d+)⟩', src)
    if (len(contracts), len(models), len(deletions)) != (1, 1, 1):
        raise ValueError(f"{name} incomplete or ambiguous contract")
    prefix, identifier, law_list, dim = contracts[0]
    model, size, count = models[0]
    deletion, omitted, survivors = deletions[0]
    laws = re.findall(r'"([^"]+)"', law_list)
    if not (identifier == primitive and prefix == model == deletion and dim == size and int(size) > 0
            and int(count) == len(laws) == len(set(laws)) and omitted in laws and int(survivors) >= 2
            and re.search(rf"\btheorem {example}\b", src) and ":= True" not in src):
        raise ValueError(f"{name} mismatched law, example or model record")


def verify():
    print("STRUCTURE_FIXED_BEFORE_NUMBER  Check each source record against its slot.")
    for name in SLOTS:
        src = (X5 / (name + ".lean")).read_text(encoding="utf-8")
        check(name, src)
        for bad in (src.replace("ModelWitness :=", "Missing :="), src.replace(", true⟩", ", false⟩"),
                    src.replace('DeletionTest := ⟨"', 'DeletionTest := ⟨"missing-'),
                    src.replace("theorem " + SLOTS[name][1], "theorem missing_example")):
            try:
                check(name, bad)
            except ValueError:
                continue
            raise AssertionError(f"{name} accepted a damaged record")
    print("FAIL_INCOMPLETE_CONTRACT_REJECTED  missing model, false flag, wrong deletion or missing example")
    print("PASS_CONTRACTS_COMPLETE  Five record shapes. Law satisfaction requires separate proofs.")


if __name__ == "__main__":
    verify()
    print("PASS_X5_PRIMITIVE_CONTRACT_COMPLETE")
