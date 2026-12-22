#!/usr/bin/env python3
"""D0-COSMO-002. Conditional normalization and monotonicity of six supplied values."""
import json
from math import prod, sqrt

from vp_boundary_dark_survey_driver_kernel import run_vp_boundary_dark_survey_driver_kernel


def main():
    driver = run_vp_boundary_dark_survey_driver_kernel()
    delta = driver["delta0"]
    parts = 9, 11, 13
    a, b, c = parts
    vertices, edges, faces = sum(parts), a*b + b*c + c*a, prod(parts)
    rank = edges-vertices+1  # uses H_1=0 for the join
    beta2 = faces-rank
    gap = sqrt(10)/20
    seed = gap**2 * delta**3/24
    raw = (1+delta/4)*seed
    normalization = 2*vertices*c
    amplitude = raw/normalization
    samples = [1.0, 0.9951189525792196, 0.9617443045143838,
               0.8137522878569818, 0.7459336390007336, 0.745920745920746]
    if rank != 327 or beta2 != 960 or beta2 != prod(n-1 for n in parts):
        raise AssertionError("Inconsistent simplex counts")
    if normalization != 858 or not (1e-9 < amplitude < 3e-9 and raw > 1e-7):
        raise AssertionError("Unexpected normalization or amplitude scale")
    if not all(x >= y > 0 for x, y in zip(samples, samples[1:])):
        raise AssertionError("Inconsistent form-factor sample")
    print(json.dumps({"I_B": seed, "unscaled": raw, "normalization": normalization,
                      "A_s": amplitude, "n_s_assumed": 29/30, "w0_assumed": -1,
                      "wa_assumed": -delta**8, "chi_B": driver["chi_B"],
                      "lambda_B_terminal": driver["lambda_B_terminal"],
                      "C0": vertices, "C1": edges, "C2": faces,
                      "rank_boundary_2": rank, "beta2": beta2, "samples": samples,
                      "ell0_squared_barn": (6.38502693521136e-14)**2/1e-28}, indent=2))
    print("PASS_FINITE_SURVEY_NORMALIZATION_AND_SAMPLE_ORDER")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
