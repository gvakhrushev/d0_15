#!/usr/bin/env python3
"""Check the five source records and finite examples cited by the witness fields."""
from vp_x5_primitive_contract_complete import X5, verify


if __name__ == "__main__":
    verify()
    src = "\n".join(p.read_text(encoding="utf-8") for p in X5.glob("*.lean"))
    if "nonVacuous" not in src or "decide" not in src or ":= True" in src.replace("nonVacuous", ""):
        raise ValueError("missing witness flag, missing decision or vacuous field")
    print("PASS_MODEL_WITNESS  Model metadata and individual example references present.")
    print("PASS_X5_MODEL_WITNESS_REQUIRED")
