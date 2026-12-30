#!/usr/bin/env python3
"""Track 21 draft. Check source declarations, finite examples and an encoding.

The arithmetic uses assigned operators, scales, series and a norm predicate.
The seven records have separate witnesses. Lean checks their proofs separately.
The tests do not identify physical observations or establish a continuum limit.
"""
from __future__ import annotations

if not __debug__:
    raise SystemExit("Run the draft checks with assertions enabled.")

import hashlib
import math
import re
import sys
from fractions import Fraction
from itertools import permutations, product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FORMAL = ROOT / "03_FORMALIZATION"
MODULES = FORMAL / "D0" / "GRClosure"
sys.path.insert(0, str(FORMAL / "tools"))
from check_no_sorry_in_core import strip_comments
from vp_track19_connes_latremoliere import check_track19a_connes_spectral_triple, polynomial_check


def check_declarations(path: Path, names: set[str]) -> None:
    code = strip_comments(path.read_text(encoding="utf-8"))
    assert not re.search(r"\b(?:sorry|admit|axiom)\b", code), path
    found = set(re.findall(
        r"(?m)^\s*(?:noncomputable\s+)?(?:structure|theorem|lemma|def)\s+([\w.]+)", code
    ))
    assert names <= found, (path, sorted(names - found))


def check_lean_modules() -> None:
    typed = {
        "TypedConnesSpectralTriple", "TypedLatremolierePropinquity",
        "TypedCovarianceTower", "TypedCurvedHeatTrace", "TypedLorentzSpinCover",
        "TypedGoldenRGFlow", "TypedDixmierBoundary",
    }
    witnesses = {
        "torus4D_typedConnes", "curvedCAR_typedPropinquity", "coframe4D_typedCovariance",
        "curved4D_typedHeatTrace", "sl2c_typedLorentzCover", "golden_typedRGFlow",
        "r5_typedDixmierBoundary", "all_seven_classA_typed_interfaces_closed",
        "former_polymorphic_scale_uninhabited", "TypedGoldenRGFlow.affineExample",
        "typedGoldenRGFlow_affine_readout",
    }
    examples = {"connes", "rieffel", "covariance", "heattrace", "lorentz", "dixmier"}
    check_declarations(MODULES / "TypedBridgeInterfaces.lean", typed | witnesses |
                       {f"{name}.toLegacy" for name in typed - {"TypedGoldenRGFlow"}} |
                       {f"legacy_{name}_stub_trivial" for name in examples})
    check_declarations(MODULES / "GRFinishWiring.lean", {
        "FiniteReading", "FiniteReading.bound", "FiniteReading.possible",
        "finiteReading_possible_iff_bound", "stageNormReading", "stageNormReading_bound_iff",
        "wiredCompactCurved4DFamily", "wiredCompactCurved4D_admission",
        "wiredCompactCurved4D_work", "wiredCompactCurved4D_limits",
        "wiredCompactCurved4D_realization", "offShell_tape_violates_finiteReading",
        "stage_questions_identical", "finite_spike_separates_issuance",
    })


def determinant(matrix):
    """Leibniz formula for the small integer examples."""
    n = len(matrix)
    return sum(
        (-1) ** sum(p[i] > p[j] for i in range(n) for j in range(i + 1, n))
        * math.prod(matrix[i][p[i]] for i in range(n))
        for p in permutations(range(n))
    )


def check_typed_bridge_mathematics() -> None:
    # Reuse the matrix checks and actual first and second derivatives of polynomials.
    check_track19a_connes_spectral_triple()
    polynomial_check()

    # The length here is the maximum of the assigned height and reach.
    c_max = 1.75
    for size, other in ((10, 20), (50, 100), (200, 400)):
        length = max(0, c_max * math.pi / size + c_max * math.pi / other)
        assert length > 0
        assert math.isclose(length, c_max * math.pi * (1 / size + 1 / other))
        # Varying the allowed upper bound can prevent decay of this estimate.
        assert math.isclose(size * math.pi / size, math.pi)
    assert c_max * math.pi / 10000 < 1e-3

    for final in (0, 1, -3):
        frame = [(1, 1, 0, 0), (0, 2, 1, 0), (0, 0, 1, 1), (0, 0, 0, final)]
        metric = [[sum(sign * row[i] * row[j] for sign, row in zip((-1, 1, 1, 1), frame))
                   for j in range(4)] for i in range(4)]
        assert determinant(metric) == -determinant(frame) ** 2
        assert (determinant(metric) < 0) == (final != 0)

    # Cancel the common factor pi^2 before comparing prescribed coefficients.
    for r in (Fraction(1, 2), 1, 2, 10, 100, 1000):
        volume = Fraction(8, 3) * r ** 4
        curvature = Fraction(12, 1) / r ** 2
        a2 = -curvature * volume / 3
        assert a2 == -Fraction(32, 3) * r ** 2 < 0
        assert a2 / volume == Fraction(-4, 1) / r ** 2
        if r == 1000:
            assert abs(a2 / volume) < Fraction(1, 100000)

    # One diagonal determinant-one action, then a scaling outside that class.
    t, x, y, z = 3.5, 1.2, -0.8, 2.1
    q = t * t - x * x - y * y - z * z
    for a, b, preserves in ((math.exp(0.35), math.exp(-0.35), True), (2.0, 1.0, False)):
        assert (abs(a * b - 1) < 1e-15) == preserves
        transformed = ((a * a * (t + z), a * b * complex(x, -y)),
                       (a * b * complex(x, y), b * b * (t - z)))
        det = determinant(transformed)
        assert abs(det - (a * b) ** 2 * q) < 1e-12
        assert (abs(det - q) < 1e-12) == preserves
        if preserves:
            assert a * a + b * b >= 2

    phi = (1 + math.sqrt(5)) / 2
    g0, slope = 2.3, -0.45
    for s, t_step in ((0.0, 1.0), (1.5, -0.5), (2.25, 3.75)):
        gs, gt = g0 * phi ** (-s), g0 * phi ** (-t_step)
        assert abs(g0 * phi ** (-(s + t_step)) - gs * gt / g0) < 1e-12
    for k in range(-3, 5):
        assert abs(g0 * phi ** (-(k + 1)) - g0 * phi ** (-k) / phi) < 1e-12
        change = (g0 + slope * (k + 1)) - (g0 + slope * k)
        assert abs(change - slope) < 1e-14
        beta = change / (-math.log(phi))
        assert abs(beta + slope / math.log(phi)) < 1e-14
        # Adding sin(2 pi s) preserves the integer readings but changes the derivative.
        assert not math.isclose(beta, -(slope + 2 * math.pi) / math.log(phi))

    assert abs(2 ** 11 / (1 - phi ** (-3)) - 1024 * phi ** 2) < 1e-9
    target = Fraction(6, 5) * 2 ** 11
    assert target == Fraction(12288, 5)
    for m in range(8):
        dimension = 2 ** 4 * 2 ** (7 + m)
        assert 6 * Fraction(1, 5) / 2 ** m * dimension == target
        assert (6 * Fraction(1, 5) * dimension == target) == (m == 0)


def balanced(left: int, right: int, last: int) -> bool:
    return left <= right + last and right <= left + last


def stage_reading(vector, n):
    # The real comparison is an input to the finite encoding.
    norm = max(map(abs, vector))
    return {0}, set(), {0} if norm <= Fraction(1, n + 1) else set()


def check_finite_reading_combinatorics() -> None:
    for left, right, last in product(range(7), repeat=3):
        possible = any(
            dl + dr <= last and left + dr == right + dl
            for dl, dr in product(range(last + 1), repeat=2)
        )
        assert balanced(left, right, last) == possible, (left, right, last)

    for n in range(16):
        edge = Fraction(1, n + 1)
        for vector, expected in (
            ([edge] * 42, True), ([1] * 42, n == 0),
            ([0] * 41 + [-2 * edge], False),
        ):
            reading = stage_reading(vector, n)
            assert balanced(*map(len, reading)) == expected
        # This test cannot distinguish which coordinate or sign was excited.
        assert stage_reading([edge] + [0] * 41, n) == stage_reading([0] * 41 + [-edge], n)


def check_guards() -> None:
    # Check the reviewed consumer against its actual bytes at 0d80f240a.
    consumer = ROOT / "02_REGISTRY" / "gr_assembly" / "GRFinish.lean"
    assert hashlib.sha256(consumer.read_bytes()).hexdigest() == (
        "7fe7f2508e9c2c0c0939aff16fa150b9d2a62ba5ff3e820241765f00c4469c65"
    ), "GRFinish.lean differs from the Track 21 comparison source"
    board = ROOT / "02_REGISTRY" / "STATUS_BOARD.md"
    assert re.match(r"^# GR_closed=false(?:\s|$)", board.read_text(encoding="utf-8"))


def main() -> int:
    check_lean_modules()
    check_typed_bridge_mathematics()
    check_finite_reading_combinatorics()
    check_guards()
    print("PASS Track 21 declarations, sample identities, 343 count triples and 16 stage tests. "
          "The seven physical applications remain separate.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
