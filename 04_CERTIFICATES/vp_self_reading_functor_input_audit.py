#!/usr/bin/env python3
"""Check declared inputs and the recorded extension matrix."""
import json
from vp_postcore_extension_semantic_dependence import DATA, verify


def valid(data):
    return (data["manual_data"] is False and data["external_data"] is False
            and data["source_category"] == "Hist_D0" and data["target_category"] == "ReadoutRep_D0"
            and bool(data["frozen_objects"]) and bool(data["forbidden_inputs"])
            and not set(data["frozen_objects"]).intersection(data["forbidden_inputs"]))


def main():
    print("STRUCTURE_FIXED_BEFORE_NUMBER  Check the declared source, target and inputs.")
    inputs = json.loads((DATA / "self_reading_functor_inputs.json").read_text(encoding="utf-8"))
    if not valid(inputs):
        raise ValueError("inadmissible input declaration")
    print("PASS_INPUTS_FROZEN  No manual or external data declared.")
    verify("post_core_extension_dependence")
    print("PASS_CONJUNCTION  No edge is recorded between E1 to E4.")
    for change in [{"manual_data": True}, {"external_data": True},
                   {"frozen_objects": inputs["frozen_objects"] + inputs["forbidden_inputs"][:1]}]:
        if valid(dict(inputs, **change)):
            raise AssertionError("accepted an altered input declaration")
    print("FAIL_EXTERNAL_INPUT_REJECTED")
    print("PASS_SELF_READING_FUNCTOR_INPUT_AUDIT")


if __name__ == "__main__":
    main()
