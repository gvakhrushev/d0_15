#!/usr/bin/env python3
"""D0-ALPHA-HOLONOMY-002. Compare the stated formula with two reference values.
The depth, channel and physical transfer remain separate selection questions.
"""
import math

PHI = (1 + math.sqrt(5)) / 2
# NIST inverse fine-structure constant. Same quoted standard uncertainty.
# https://physics.nist.gov/cuu/Constants/ArchiveASCII/allascii_2018.txt
# https://physics.nist.gov/cuu/Constants/Table/allascii.txt (2022 edition)
CODATA_2018 = 137.035999084
CODATA_2022 = 137.035999177
REFERENCE_U = 0.000000021


def alpha_top_inv() -> float:
    return 359 * PHI ** -2 - PHI ** -5


def holonomy_alpha_inv(channel=math.sin, depth_exp: int = -17, linear: bool = True) -> float:
    value = math.log(PHI) * channel(12 / 5)
    return alpha_top_inv() + PHI ** depth_exp * (1 + value if linear else math.exp(value))


def main() -> int:
    print("STRUCTURE_FIXED_BEFORE_NUMBER: compare the fixed linear sine formula at depth 17.")
    top, result = alpha_top_inv(), holonomy_alpha_inv()
    if abs(top - (726 - 364 * PHI)) > 2e-13:
        raise ValueError("inconsistent golden reduction")
    print(f"PASS_ALPHA_TOP_STRUCTURAL {top:.12f}")
    print(f"RESULT alpha^-1 = {result:.12f}")
    for year, value in [(2018, CODATA_2018), (2022, CODATA_2022)]:
        delta = result - value
        ratio = (result - top) / (value - top)
        if not (abs(delta) < 1e-7 and abs(ratio - 1) < 1e-3):
            raise ValueError(f"CODATA {year} comparison outside stated tolerances")
        print(f"PASS_HOLONOMY_MATCHES_CODATA {year} model-reference={delta:+.6g} "
              f"delta/u_ref={delta/REFERENCE_U:+.4f} correction ratio={ratio:.7f}")
    controls = {"cos": holonomy_alpha_inv(math.cos), "exp": holonomy_alpha_inv(linear=False),
                "depth16": holonomy_alpha_inv(depth_exp=-16), "depth18": holonomy_alpha_inv(depth_exp=-18)}
    for name, other in controls.items():
        gap = min(abs(other - ref) for ref in (CODATA_2018, CODATA_2022))
        if not gap > 1e-5:
            raise ValueError(f"control {name} within 1e-5 of an edition")
        print(f"FAIL_{name.upper()}_MISSES min gap={gap:.6g}")
    print("The controls compare these four alternatives. A physical selection rule is open.")
    print("PASS_SEAM_HOLONOMY_ALPHA")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
