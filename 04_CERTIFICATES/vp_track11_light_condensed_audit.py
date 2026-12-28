#!/usr/bin/env python3
"""Track 11 certificate: LightCondensed & Column-Finite Solid Z[phi] Audit.

Verifies:
1. Both Lean 4 modules (D0/Condensed/LightVerificationSheaf.lean and
   D0/Condensed/ColumnFiniteSolidTower.lean) exist, import genuine
   Mathlib.Condensed.Light / Mathlib modules, and contain zero `sorry`,
   zero `admit`, and zero custom `axiom` declarations.
2. Exact algebraic checks for Z[phi] = Z[x]/(x^2 - x - 1):
   - phi^2 = phi + 1, phi * (phi - 1) = 1
   - Norm N(a + b*phi) = a^2 + a*b - b^2 is strictly multiplicative on [-4..4]^4
   - Column-finite golden shift operator T_phi = [[0,1],[1,1]] satisfies
     T_phi^2 = T_phi + I and Tr(T_phi^n) = L_n (Lucas numbers) for n = 0..12.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def zphi_mul(x: tuple[int, int], y: tuple[int, int]) -> tuple[int, int]:
    a1, b1 = x
    a2, b2 = y
    return (a1 * a2 + b1 * b2, a1 * b2 + b1 * a2 + b1 * b2)


def zphi_norm(x: tuple[int, int]) -> int:
    a, b = x
    return a * a + a * b - b * b


def mat2_mul(A: list[list[int]], B: list[list[int]]) -> list[list[int]]:
    return [
        [A[0][0] * B[0][0] + A[0][1] * B[1][0], A[0][0] * B[0][1] + A[0][1] * B[1][1]],
        [A[1][0] * B[0][0] + A[1][1] * B[1][0], A[1][0] * B[0][1] + A[1][1] * B[1][1]],
    ]


def check_lean_file(rel_path: str, required_substrings: list[str]) -> None:
    p = ROOT / rel_path
    assert p.exists(), f"Missing Lean module: {rel_path}"
    text = p.read_text(encoding="utf-8")
    # Strip block comments /- ... -/ and line comments -- ...
    stripped = re.sub(r"/-.*?-/", "", text, flags=re.DOTALL)
    stripped = re.sub(r"--[^\n]*", "", stripped)
    for forbidden in [r"\bsorry\b", r"\badmit\b", r"^\s*axiom\b"]:
        assert not re.search(forbidden, stripped, flags=re.MULTILINE), (
            f"Forbidden token matching {forbidden!r} found in {rel_path}"
        )
    for req in required_substrings:
        assert req in text, f"Required symbol/import {req!r} missing in {rel_path}"


def main() -> int:
    check_lean_file(
        "03_FORMALIZATION/D0/Condensed/LightVerificationSheaf.lean",
        [
            "import Mathlib.Condensed.Light.Basic",
            "import Mathlib.Condensed.Light.Explicit",
            "import Mathlib.Condensed.Light.TopComparison",
            "def d0ArchiveLightCondSet",
            "def binaryRecordLightProfinite",
            "theorem two_verifier_equalizer_descent",
            "theorem lightProfinite_effectiveEpi_two_verifier_descent",
            "theorem refineBy_eval",
        ],
    )
    check_lean_file(
        "03_FORMALIZATION/D0/Condensed/ColumnFiniteSolidTower.lean",
        [
            "instance : CommRing ZPhi",
            "theorem norm_mul",
            "structure ColFinMat",
            "instance [Ring R] : Ring (ColFinMat R)",
            "theorem goldenShiftSolidOp_charpoly",
            "theorem goldenShiftSolidOp_mul_inv",
            "theorem goldenBlockPow_trace",
            "structure SolidVsLiquidBoundary",
        ],
    )

    # 1. Z[phi] identities
    phi = (0, 1)
    one = (1, 0)
    phi_inv = (-1, 1)
    assert zphi_mul(phi, phi) == (1, 1), "phi^2 != phi + 1"
    assert zphi_mul(phi, phi_inv) == one, "phi * phiInv != 1"
    assert zphi_norm(phi) == -1, "N(phi) != -1"

    # Multiplicativity of norm on [-4..4]^4 (6561 pairs)
    checked = 0
    for a1 in range(-4, 5):
        for b1 in range(-4, 5):
            for a2 in range(-4, 5):
                for b2 in range(-4, 5):
                    x, y = (a1, b1), (a2, b2)
                    assert zphi_norm(zphi_mul(x, y)) == zphi_norm(x) * zphi_norm(y)
                    checked += 1

    # 2. T_phi = [[0, 1], [1, 1]] charpoly and Lucas traces
    T = [[0, 1], [1, 1]]
    I2 = [[1, 0], [0, 1]]
    T2 = mat2_mul(T, T)
    assert T2 == [[T[0][0] + I2[0][0], T[0][1] + I2[0][1]],
                  [T[1][0] + I2[1][0], T[1][1] + I2[1][1]]], "T_phi^2 != T_phi + I"

    lucas = [2, 1]
    for _ in range(11):
        lucas.append(lucas[-1] + lucas[-2])
    M = I2
    for n in range(13):
        tr = M[0][0] + M[1][1]
        assert tr == lucas[n], f"Tr(T^{n})={tr} != L_{n}={lucas[n]}"
        M = mat2_mul(M, T)

    print(
        f"PASS Track 11 LightCondensed & ColumnFiniteSolidTower audit "
        f"(norm_mul_pairs={checked}, lucas_traces_0_12=OK, sorry=0, axioms=0)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
