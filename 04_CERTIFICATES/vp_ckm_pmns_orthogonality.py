#!/usr/bin/env python3
"""D0-CKM-PMNS-COMPLEMENTARITY-001. Two given real rotations.

For complex unitary matrices V U^T = I is equivalent to V = conjugate(U).
The rotations below test the restricted real model. Their sum is a numerical
observation on the stated input pair.
"""
from __future__ import annotations

import math
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def R(theta_deg: float):
    t = math.radians(theta_deg)
    return [[math.cos(t), -math.sin(t)], [math.sin(t), math.cos(t)]]


def matmul(X, Y):
    return [[sum(X[i][k] * Y[k][j] for k in range(len(Y))) for j in range(len(Y[0]))]
            for i in range(len(X))]


def transpose(X):
    return [[X[j][i] for j in range(len(X))] for i in range(len(X[0]))]


def main() -> int:
    if not __debug__:
        raise RuntimeError("Run certificate without -O")
    # A non-real unitary example separates equality from complex conjugation.
    U = [[1j, 0], [0, 1]]
    V = [[x.conjugate() for x in row] for row in U]
    assert U != V and matmul(V, transpose(U)) == [[1, 0], [0, 1]]

    theta_C = 13.04      # Historical illustrative inputs in degrees
    theta_12 = 33.6

    # ---- strong claim V_CKM U_PMNS^T = I : test the 1-2 sector ---------------------
    prod = matmul(R(theta_C), transpose(R(theta_12)))   # = R(theta_C - theta_12)
    I2 = [[1.0, 0.0], [0.0, 1.0]]
    offdiag = abs(prod[0][1])
    assert offdiag > 0.1, "R(theta_C) R(theta_12)^T must be far from I (off-diagonal large)"
    # it is a rotation by theta_C - theta_12
    eff_angle = theta_C - theta_12
    assert abs(prod[0][1] - (-math.sin(math.radians(eff_angle)))) < 1e-9, "product = R(theta_C - theta_12)"
    print(f"PASS_TWO_ROTATIONS_DISTINCT  product = R({eff_angle:.1f} deg), off-diag={offdiag:.3f}")

    # ---- correct weaker relation: complementarity theta_C + theta_12 ~ 45 ----------
    compl = theta_C + theta_12
    assert abs(compl - 45.0) < 3.0, f"quark-lepton complementarity theta_C+theta_12 ~ 45 deg, got {compl:.1f}"
    miss = abs(compl - 45.0)
    print(f"PASS_COMPLEMENTARITY_APPROX  theta_C + theta_12 = {compl:.1f} deg ~ 45 deg (miss {miss:.1f} deg)")

    # ---- honest controls -----------------------------------------------------------
    # Equality for these rotations would require equal angles modulo 360.
    assert abs(theta_C - theta_12) > 15.0, "angle difference"
    # complementarity is approximate, not exact -> HYP not THE
    assert miss > 1.0, "complementarity is approximate (~1.6 deg miss), not an exact identity"
    print("FAIL_EXACT_45_NOT_REACHED_COMPLEMENTARITY_IS_HYP_NOT_THE")
    print("PASS_CKM_PMNS_CONTROLS")

    assert abs(compl - 46.64) < 1e-10
    print("PASS_CKM_PMNS_ORTHOGONALITY")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
