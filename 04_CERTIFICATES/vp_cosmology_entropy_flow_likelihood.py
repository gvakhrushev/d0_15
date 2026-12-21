#!/usr/bin/env python3
"""Book 08 §08.38. Synthetic calibration test of the three-site softmax example."""
import csv
import json
import math

import numpy as np

from cert_runtime import output_path

DELTA = (math.sqrt(5)-2)/2
FLOOR = DELTA**8 / 30
CYCLE = 3*np.eye(3)-np.ones((3, 3))
PINV = np.linalg.pinv(CYCLE)
FIELDS = ("eta", "rho_floor", "L", "L_pinv", "delta0", "core_shape")
PARAMETERS = ("z_pivot", "gamma", "A_amp")


def step(rho, eta=1.0):
    """ConcreteEntropyArchiveFlow.lean on the three-cycle with positive density."""
    if len(rho) != 3 or not np.all(rho > 0):
        raise ValueError("Three positive densities required")
    weights = rho * np.exp(eta * (PINV @ (rho-rho.mean())))
    return rho.sum() * weights / weights.sum()


def locked_core_params():
    shape = step(np.array([1.1, .9, 1.]))
    return {"status": "SYNTHETIC", "eta": 1.0, "rho_floor": FLOOR, "delta0": DELTA,
            "L": CYCLE.tolist(), "L_pinv": PINV.tolist(), "core_shape": shape.tolist(),
            "locked_core_param_names": list(FIELDS)}


def score(shape, params):
    if set(params) != set(PARAMETERS):
        raise ValueError("Only the three declared calibration parameters are allowed")
    prediction = (shape * params["z_pivot"] + params["gamma"]) * params["A_amp"]
    diff = prediction - [1.5, 1.2, 1.35]
    return -.5 * float(diff @ np.linalg.solve(.1*np.eye(3), diff))


def run_optimization_checks():
    before = locked_core_params()
    shape = np.array(before["core_shape"])
    scores = []
    for i in range(5):
        params = {"z_pivot": 1+.05*i, "gamma": .2-.02*i, "A_amp": 1.1+.01*i}
        scores.append(score(shape, params))
    for name in FIELDS:
        try:
            score(shape, {**params, name: 2})
        except ValueError:
            continue
        raise AssertionError(f"Accepted a change to {name}")
    if not (np.allclose(CYCLE/9, PINV) and np.allclose(step(np.ones(3)), np.ones(3))
            and np.min(shape) > FLOOR and abs(shape.sum()-3) < 1e-12
            and np.ptp(scores) > 0 and np.isfinite(scores).all()
            and np.array_equal(shape, before["core_shape"]) and before == locked_core_params()):
        raise AssertionError("Incorrect three-cycle flow or calibration changed internal data")
    return scores


def main():
    result = locked_core_params()
    result["synthetic_scores"] = run_optimization_checks()
    result["calibration_inputs"] = PARAMETERS
    with output_path(__file__, "D0_SDE_Core_Shape.csv").open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["index", "core_shape_value", "status"])
        for i, x in enumerate(result["core_shape"]):
            writer.writerow([i, x, result["status"]])
    output_path(__file__, "locked_core_params.json").write_text(json.dumps(result, indent=2)+"\n")
    print("PASS_SYNTHETIC_CALIBRATION_BOUNDARY")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
