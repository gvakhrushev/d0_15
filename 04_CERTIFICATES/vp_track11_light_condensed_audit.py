#!/usr/bin/env python3
"""Track 11 certificate: LightCondensed, ColFinMat Z[phi], and p-Liquid Bridge Audit.

The source checks look for imports and declarations after removing comments.
Lean checks the types and proofs in the separate D0.All build.

Finite checks cover the following cases.
1. Exact algebraic checks for Z[phi] = Z[x]/(x^2 - x - 1):
   - phi^2 = phi + 1, phi * (phi - 1) = 1
   - Norm N(a + b*phi) = a^2 + a*b - b^2 is strictly multiplicative on [-4..4]^4
   - Column-finite golden shift operator T_phi = [[0,1],[1,1]] satisfies
     T_phi^2 = T_phi + I and Tr(T_phi^n) = L_n (Lucas numbers) for n = 0..12.
2. Concrete p-liquid analytic verification over R for golden decay g(n) = (phi^-1)^n:
   - Numerical Fibonacci decay recurrence g(n+2) + g(n+1) = g(n) (residual < 1e-15)
   - Uniform finite-stage p-liquid partial-sum bound sum_{n<N} |g(n)|^p <= 1 / (1 - (phi^-1)^p)
     at p = 0.5 and p = 1.0 for N = 1..200.
3. Contrast constant and decaying coframes, check a stationary vector and
   torus grid rounding, and compare integer samples of distinct smooth curves.
"""

from __future__ import annotations

import math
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
    stripped = re.sub(r"/-.*?-/", "", text, flags=re.DOTALL)
    stripped = re.sub(r"--[^\n]*", "", stripped)
    for forbidden in [r"\bsorry\b", r"\badmit\b", r"^\s*axiom\b"]:
        assert not re.search(forbidden, stripped, flags=re.MULTILINE), (
            f"Forbidden token matching {forbidden!r} found in {rel_path}"
        )
    for req in required_substrings:
        assert req in stripped, f"Required symbol/import {req!r} missing in {rel_path}"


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
    check_lean_file(
        "03_FORMALIZATION/D0/Condensed/LightSolidLiquidBridge.lean",
        [
            "import Mathlib.Condensed.Light.Module",
            "import Mathlib.Condensed.Light.Sequence",
            "def d0ArchiveFreeZPhiMod",
            "theorem d0FreeZPhi_natUnionInfty_internallyProjective",
            "instance [Ring R] : Module (ColFinMat R) (ℕ →₀ R)",
            "theorem goldenShiftSolidOp_smul_even",
            "theorem goldenShiftSolidOp_smul_odd",
            "theorem scalarMat_comm",
            "structure PLiquidSeq",
            "theorem const_one_not_pLiquid",
            "def geom",
            "theorem goldenDecay_recurrence",
        ],
    )
    check_lean_file(
        "03_FORMALIZATION/D0/Condensed/SolidPhi.lean",
        [
            "structure ZPhi",
            "theorem zphi_arithmetic_owner",
        ],
    )
    check_lean_file(
        "03_FORMALIZATION/D0/Condensed/MittagLefflerCovariance.lean",
        [
            "structure ProjectiveGroupTower",
            "theorem mem_ker_milnorShift_iff",
            "theorem mittagLeffler_lim1_vanishes",
            "theorem projectiveTower_lift_from_stage",
            "theorem covTruncTower_lim1_vanishes",
            "def pLiquid_of_compatible_bounded_tower",
        ],
    )
    check_lean_file(
        "03_FORMALIZATION/D0/Condensed/GoldenMarkovPartition.lean",
        [
            "theorem catMap_eig_expand",
            "theorem catMap_eig_contract",
            "theorem eigenvectors_orthogonal",
            "def GoldenSFT",
            "theorem goldenWordCount_eq_fib",
            "def toPLiquid1",
            "theorem codePartial_shift",
        ],
    )

    check_lean_file(
        "03_FORMALIZATION/D0/Condensed/LightLiquidFunctor.lean",
        [
            "def lightLiquidPresheaf",
            "theorem lightLiquidSection_effectiveEpi_descent",
            "theorem contCovTruncTower_lim1_vanishes",
            "theorem lightLiquid_functorial_gluing_natural",
        ],
    )
    check_lean_file(
        "03_FORMALIZATION/D0/Condensed/GoldenTorusCoding.lean",
        [
            "theorem catMap_codePoint_sub_shift",
            "theorem torusCatMap_torusCode",
            "theorem torusCode_interior_eq_iff",
        ],
    )

    check_lean_file(
        "03_FORMALIZATION/D0/Condensed/GoldenTorusSurjectivity.lean",
        [
            "import D0.Condensed.GoldenTorusCoding",
            "theorem exists_word_of_rect0",
            "theorem exists_word_of_rect1",
            "theorem exists_torus_rep_in_markov_rects",
            "theorem torusCode_surjective",
        ],
    )
    check_lean_file(
        "03_FORMALIZATION/D0/Condensed/CoframeCovarianceTower.lean",
        [
            "import D0.Condensed.LightLiquidFunctor",
            "theorem coframeMetric_det_neg",
            "theorem coframeMetric_singular_det_zero",
            "theorem sym4OfVec_vecOfSym4",
            "theorem coframeCovTower_lim1_vanishes",
            "theorem coframeCov_gluing_matrix_isSymm",
            "theorem coframeCov_gluing_natural",
            "theorem coframeCov_stage_det",
            "theorem coframeCov_constant_example",
            "theorem coframeCov_gluing_lorentzian_nondegenerate",
            "theorem lorentzian_limit_det_le_neg_sq",
            "theorem LightLiquidSection.tendsto_zero",
            "theorem coframeCov_no_uniform_floor",
        ],
    )
    check_lean_file(
        "03_FORMALIZATION/D0/Condensed/TorusMeasureUniqueness.lean",
        [
            "theorem volume_translated_lines_eq_zero",
            "theorem volume_unitSquareBoundary_eq_zero",
            "theorem torusCode_openUnitSquare_eq_iff",
            "theorem parryArea_stationary_markov",
            "theorem parryArea_stationary_unique",
        ],
    )
    check_lean_file(
        "03_FORMALIZATION/D0/Condensed/TorusSpectralPropinquity.lean",
        [
            "theorem lip_zero_iff_const",
            "theorem lip_leibniz",
            "theorem torus4_grid_lip_approx",
            "theorem torus4_grid_hausdorff_le",
            "theorem torus4_two_grids_hausdorff_le",
            "theorem torus4_grid_hausdorff_tendsto_zero",
        ],
    )
    check_lean_file(
        "03_FORMALIZATION/D0/Condensed/GoldenRGFlow.lean",
        [
            "theorem goldenRG_affine_beta_exact",
            "theorem goldenRG_periodic_aliasing_nogo",
            "theorem goldenRG_prescribed_derivative",
            "theorem goldenRG_semigroup_unique",
        ],
    )

    # 1. Z[phi] identities
    phi = (0, 1)
    one = (1, 0)
    phi_inv = (-1, 1)
    assert zphi_mul(phi, phi) == (1, 1), "phi^2 != phi + 1"
    assert zphi_mul(phi, phi_inv) == one, "phi * phiInv != 1"
    assert zphi_norm(phi) == -1, "N(phi) != -1"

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

    # 3. p-Liquid geometric decay bound for goldenInvReal = (sqrt(5) - 1) / 2
    r = (math.sqrt(5.0) - 1.0) / 2.0
    assert abs(r * r + r - 1.0) < 1e-15
    for n in range(50):
        assert abs(r ** (n + 2) + r ** (n + 1) - r ** n) < 1e-15

    for p in (0.5, 1.0):
        bound = 1.0 / (1.0 - r ** p)
        s = 0.0
        for n in range(200):
            s += (r ** n) ** p
            assert s <= bound + 1e-12, f"p-liquid bound violated at p={p}, N={n+1}"
        assert abs(s - bound) < 1e-10, f"p-liquid partial sum did not converge at p={p}"

    # 4. GoldenSFT admissible word counts = F_{n+2} and shift semi-conjugacy
    fib = [0, 1]
    for _ in range(16):
        fib.append(fib[-1] + fib[-2])
    a, b = 1, 0
    for n in range(14):
        assert a + b == fib[n + 2], f"Golden word count mismatch at n={n}"
        a, b = a + b, a
    # Alternating admissible word 1,0,1,0,... check for S_{N+1}(w) = bit(0) + r * S_N(shift w)
    w = [1 if i % 2 == 0 else 0 for i in range(40)]
    for N in (5, 15, 30):
        s_next = sum(w[n] * (r ** n) for n in range(N + 1))
        s_shift = sum(w[n + 1] * (r ** n) for n in range(N))
        assert abs(s_next - (w[0] + r * s_shift)) < 1e-14

    # 5. e_n = a_n I gives |det e_n| = a_n^4, |g_ii| = a_n^2.
    # Compare the two hypotheses at p=1 using exact dyadic fractions.
    from fractions import Fraction
    for length in (2, 8, 32):
        fixed = [Fraction(1)] * length
        decay = [Fraction(1, 2**n) for n in range(length)]
        assert min(a**4 for a in fixed) == 1 and sum(a**2 for a in fixed) == length
        assert sum(a**2 for a in decay) <= Fraction(4, 3)
        assert min(a**4 for a in decay) == Fraction(1, 16 ** (length - 1))

    # 6. Check both stationarity equations and a normalized nonstationary control.
    x, y = 1 / (1 + r * r), r * r / (1 + r * r)
    assert abs(x + y - 1) < 1e-15 and abs(x * r + y - x) < 1e-15
    assert abs(x * r * r - y) < 1e-15 and 0.5 * r * r < 0.5

    # 7. Negative coordinates, the seam, ties and the one-point grid.
    for size in (1, 2, 3, 7, 16):
        for j in range(-4 * size, 4 * size + 1):
            a = j / (2 * size)
            k = round(size * a) % size
            chord = 2 * abs(math.sin(math.pi * (a - k / size)))
            assert chord <= math.pi / size + 1e-14

    # 8. Sampling hides the sine term. Derivatives still differ at every sample.
    for k in range(-4, 5):
        a = math.tau * k
        assert abs(math.sin(a)) < 1e-14
        assert math.tau * math.cos(a) > 6

    print(
        f"PASS Track 11 LightCondensed + MittagLeffler + GoldenMarkovPartition audit "
        f"(norm_mul_pairs={checked}, lucas_traces_0_12=OK, p_liquid_golden_decay=OK, "
        f"golden_sft_fib=OK, source_checks=OK)"
    )
    return 0


if __name__ == "__main__":
    if not __debug__:
        sys.exit("This audit requires assertions. Run without -O.")
    sys.exit(main())
