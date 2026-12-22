#!/usr/bin/env python3
"""Book 08 §08.39. Exercise separate trace and calibration inputs."""
import json
import math
from cert_runtime import output_path
from vp_cosmology_entropy_flow_likelihood import locked_core_params, run_optimization_checks
from vp_spectral_action_eh_coefficient import heat_trace_ladder_report


def calibrate(trace, coefficients):
    if set(coefficients) != {"c0", "c2"} or any(
            type(x) not in (int, float) or not math.isfinite(x) for x in coefficients.values()):
        raise ValueError("Two finite scale coefficients required")
    return {"a0_amplitude": coefficients["c0"]*trace["a0"],
            "a2_amplitude": coefficients["c2"]*trace["a2"]}


def main():
    locked = locked_core_params()
    run_optimization_checks()
    bridge_only_symbols = {"c0", "c2", "G_N", "H0"}
    if not bridge_only_symbols.isdisjoint(locked["locked_core_param_names"]):
        raise AssertionError("Calibration entered the three-site model")
    for key in locked["locked_core_param_names"]:
        try:
            calibrate({"a0": 1, "a2": 1}, {"c0": 1, "c2": 1, key: 0})
        except ValueError:
            continue
        raise AssertionError(f"Calibration accepted {key}")

    bridge_schema = {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "title": "D0 SI bridge calibration boundary",
        "type": "object",
        "additionalProperties": False,
        "required": [
            "status",
            "coefficients",
            "bridge_only_symbols",
            "allowed_to_mutate",
            "core_shape_mutation_allowed",
        ],
        "properties": {
            "status": {"const": "BRIDGE_CALIBRATION"},
            "coefficients": {
                "type": "object",
                "additionalProperties": False,
                "required": ["c0", "c2"],
                "properties": {
                    "c0": {"type": "number"},
                    "c2": {"type": "number"},
                },
            },
            "bridge_only_symbols": {
                "type": "array",
                "items": {"enum": sorted(bridge_only_symbols)},
            },
            "allowed_to_mutate": {
                "type": "array",
                "items": {"enum": ["unit_scale", "action_amplitude"]},
            },
            "core_shape_mutation_allowed": {"const": False},
        },
    }
    report = heat_trace_ladder_report()
    a0, a2 = float(report["weighted_trace_a0"]), float(report["a2_proxy"])
    core_trace_shape = {"a0": a0, "a2": a2}
    base_action = calibrate(core_trace_shape, {"c0": 1., "c2": 1.})
    changed_action = calibrate(core_trace_shape, {"c0": 2.5, "c2": .125})
    if not (a0 and a2 and base_action == {"a0_amplitude": a0, "a2_amplitude": a2}
            and changed_action == {"a0_amplitude": 2.5*a0, "a2_amplitude": a2/8}
            and core_trace_shape == {"a0": a0, "a2": a2}):
        raise AssertionError("Wrong trace or scaling")

    output_path(__file__, "bridge_schema.json").write_text(
        json.dumps(bridge_schema, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    output_path(__file__, "si_calibration_boundary_report.json").write_text(
        json.dumps(
            {
                "status": "BRIDGE_CALIBRATION",
                "locked_core_params_validated": True,
                "bridge_only_symbols": sorted(bridge_only_symbols),
                "core_trace_shape": core_trace_shape,
                "base_action": base_action,
                "changed_action": changed_action,
                "core_trace_shape_unchanged_by_c0_c2": True,
            },
            indent=2,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )

    print("PASS_SI_CALIBRATION_BOUNDARY")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
