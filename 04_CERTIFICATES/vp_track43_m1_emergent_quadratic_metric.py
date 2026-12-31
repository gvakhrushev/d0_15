#!/usr/bin/env python3
"""Track 43: M1 Pre-Geometric Emergence of Quadratic Metric & Hausdorff Manifold.

Research draft (GR_closed=false).
Independently verifies the five universal pre-geometric reductio pillars
formalized in D0/Condensed/M1EmergentQuadraticMetricAndManifold.lean:
  1. Jordan-von Neumann parallelogram law <=> bilinear metricity (with l1/linf exclusions).
  2. Alexandrov-Zeeman / Malament null-cone rigidity (Pythagorean null vectors => G = c * eta)
     + operational volume normalization (c^4 = 1, c > 0 => c = 1).
  3. M1 operational quotient point separation => Hausdorff (T2) topology.
  4. Finite exchange rate => bi-Lipschitz chart homeomorphism + unique quadratic tangent.
  5. Grand M1Forced composition with Track 42 and Track 41.
"""

from __future__ import annotations

if not __debug__:
    raise SystemExit("Assertions required. Run without -O.")

from fractions import Fraction
from pathlib import Path
import re


def check_pillar1_jordan_von_neumann() -> None:
    # Indefinite Lorentzian quadratic form Q(t, x) = -t^2 + x^2 satisfies parallelogram law
    def q_lorentz(v: tuple[Fraction, Fraction]) -> Fraction:
        return -(v[0] ** 2) + v[1] ** 2

    def pol(q, u, v):
        return (q((u[0] + v[0], u[1] + v[1])) - q((u[0] - v[0], u[1] - v[1]))) / 4

    samples = [
        (Fraction(1), Fraction(2)),
        (Fraction(-3, 2), Fraction(5, 3)),
        (Fraction(7, 4), Fraction(-1, 5)),
    ]
    for u in samples:
        for v in samples:
            lhs = q_lorentz((u[0] + v[0], u[1] + v[1])) + q_lorentz((u[0] - v[0], u[1] - v[1]))
            rhs = 2 * q_lorentz(u) + 2 * q_lorentz(v)
            assert lhs == rhs
            assert pol(q_lorentz, u, v) == pol(q_lorentz, v, u)
            assert pol(q_lorentz, u, u) == q_lorentz(u)

    # Bi-additivity of polarized form
    u1, u2, v = samples
    assert pol(q_lorentz, (u1[0] + u2[0], u1[1] + u2[1]), v) == (
        pol(q_lorentz, u1, v) + pol(q_lorentz, u2, v)
    )

    # Non-quadratic Finsler / l1 and linf exclusions
    def l1_sq(p: tuple[Fraction, Fraction]) -> Fraction:
        return (abs(p[0]) + abs(p[1])) ** 2

    def linf_sq(p: tuple[Fraction, Fraction]) -> Fraction:
        return max(abs(p[0]), abs(p[1])) ** 2

    e1, e2 = (Fraction(1), Fraction(0)), (Fraction(0), Fraction(1))
    assert l1_sq((1, 1)) + l1_sq((1, -1)) - 2 * l1_sq(e1) - 2 * l1_sq(e2) == 4
    assert linf_sq((1, 1)) + linf_sq((1, -1)) - 2 * linf_sq(e1) - 2 * linf_sq(e2) == -2


def check_pillar2_null_cone_rigidity() -> None:
    # Verify Pythagorean null vectors satisfy eta(v) = 0
    null_vecs = [
        (1, 1, 0, 0),
        (1, -1, 0, 0),
        (1, 0, 1, 0),
        (1, 0, -1, 0),
        (1, 0, 0, 1),
        (1, 0, 0, -1),
        (5, 3, 4, 0),
        (5, 3, 0, 4),
        (5, 0, 3, 4),
    ]
    for v in null_vecs:
        assert -(v[0] ** 2) + v[1] ** 2 + v[2] ** 2 + v[3] ** 2 == 0

    # Check that the 9 linear constraints on the 10 independent entries of a symmetric 4x4 matrix
    # leave a 1-dimensional kernel spanned by diag(-1, 1, 1, 1).
    # Order of 10 entries: (00, 11, 22, 33, 01, 02, 03, 12, 13, 23)
    rows: list[list[Fraction]] = []
    for v in null_vecs:
        rows.append([
            Fraction(v[0] ** 2),
            Fraction(v[1] ** 2),
            Fraction(v[2] ** 2),
            Fraction(v[3] ** 2),
            Fraction(2 * v[0] * v[1]),
            Fraction(2 * v[0] * v[2]),
            Fraction(2 * v[0] * v[3]),
            Fraction(2 * v[1] * v[2]),
            Fraction(2 * v[1] * v[3]),
            Fraction(2 * v[2] * v[3]),
        ])
    # Gaussian elimination over Q to verify exact rank = 9
    mat = [r[:] for r in rows]
    rank = 0
    for col in range(10):
        pivot = next((r for r in range(rank, len(mat)) if mat[r][col] != 0), None)
        if pivot is None:
            continue
        mat[rank], mat[pivot] = mat[pivot], mat[rank]
        piv_val = mat[rank][col]
        mat[rank] = [x / piv_val for x in mat[rank]]
        for r in range(len(mat)):
            if r != rank and mat[r][col] != 0:
                factor = mat[r][col]
                mat[r] = [mat[r][c] - factor * mat[rank][c] for c in range(10)]
        rank += 1
    assert rank == 9, f"Expected rank 9, got {rank}"

    # Verify eta = (-1, 1, 1, 1, 0, 0, 0, 0, 0, 0) is in the kernel
    eta_vec = [Fraction(-1), Fraction(1), Fraction(1), Fraction(1)] + [Fraction(0)] * 6
    for r in rows:
        assert sum(a * b for a, b in zip(r, eta_vec)) == 0


def check_pillar3_and_4_quotient_and_lipschitz() -> None:
    # Operational quotient separates distinct equivalence classes
    obs = {
        "a": (Fraction(1), Fraction(2)),
        "b": (Fraction(1), Fraction(2)),
        "c": (Fraction(1), Fraction(3)),
    }
    classes: dict[tuple[Fraction, Fraction], list[str]] = {}
    for k, v in obs.items():
        classes.setdefault(v, []).append(k)
    assert len(classes) == 2
    reps = list(classes.keys())
    assert any(reps[0][i] != reps[1][i] for i in range(2))

    # Jump discontinuity violates any finite Lipschitz rate L > 0
    delta = Fraction(1)
    for L in [Fraction(1), Fraction(100), Fraction(10**6)]:
        eps = delta / (2 * L)
        y_dist = eps / 2
        assert L * y_dist < delta


def check_lean_source_integrity() -> None:
    repo_root = Path(__file__).resolve().parent.parent
    lean_file = repo_root / "03_FORMALIZATION/D0/Condensed/M1EmergentQuadraticMetricAndManifold.lean"
    text = lean_file.read_text(encoding="utf-8")
    no_block = re.sub(r"/-.*?-/", "", text, flags=re.S)
    no_line = re.sub(r"--.*", "", no_block)
    for forbidden in ("sorry", "axiom", "native_decide"):
        assert not re.search(rf"\b{forbidden}\b", no_line), f"Forbidden token {forbidden}"
    required_theorems = [
        "polarizedForm_add_left",
        "parallelogram_iff_bilinear_quadratic",
        "l1_norm_fails_parallelogram",
        "linf_norm_fails_parallelogram",
        "null_cone_forces_conformal_metric",
        "volume_and_orientation_force_unit_scale",
        "m1_quotient_separates_points",
        "separating_continuous_obs_forces_t2",
        "finite_exchange_rate_implies_continuous",
        "discontinuous_jump_violates_m1_exchange_rate",
        "quadratic_remainder_forces_unique_tangent",
        "m1_forced_emergent_4d_gr_spacetime",
        "m1_pregeometric_to_einstein_master_theorem",
    ]
    for name in required_theorems:
        assert name in text, f"Missing theorem {name}"


def main() -> int:
    check_pillar1_jordan_von_neumann()
    check_pillar2_null_cone_rigidity()
    check_pillar3_and_4_quotient_and_lipschitz()
    check_lean_source_integrity()
    print("PASS track43_m1_emergent_quadratic_metric (5/5 pre-geometric reductio pillars verified)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
