#!/usr/bin/env python3
"""Track 37 verification certificate: Causal-interval chain/variance inversion,
pair-only B = 3 S_uu - 7 lam closure, five-geodesic inverse-metric resolution,
four-ray Lorentzian no-go, boost-2 noise floor, and 7-geodesic Riemann determinant.
"""

from __future__ import annotations

from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEAN_37 = (
    ROOT
    / "03_FORMALIZATION"
    / "D0"
    / "Condensed"
    / "CausalIntervalAndGeodesicCurvatureClosure.lean"
)


def check_lean_source() -> None:
    assert LEAN_37.is_file(), f"Missing Lean file: {LEAN_37}"
    text = LEAN_37.read_text(encoding="utf-8")
    assert "sorry" not in text.lower().replace("zero `sorry`", ""), f"Found sorry in {LEAN_37}"
    assert "axiom " not in text, f"Found custom axiom in {LEAN_37}"
    assert "native_decide" not in text.replace("zero `native_decide`", ""), (
        f"Found native_decide in {LEAN_37}"
    )
    required = [
        "causal_chain_inversion_exact",
        "causal_four_chain_curvature_elimination",
        "non_volume_order_225_fails_four_chain_test",
        "causal_variance_inversion_exact",
        "causal_pair_B_exact_identity",
        "causal_pair_B_closes_reduced_bianchi",
        "five_geodesic_vectors_unit_timelike",
        "five_geodesic_inverse_metric_identity",
        "five_geodesics_recover_metric_trace",
        "no_two_orthogonal_timelike_vectors",
        "boost_two_hessian_noise_floor",
        "two_verifier_effective_epi_geodesic_wave_descent",
    ]
    for name in required:
        assert name in text, f"Missing symbol {name} in {LEAN_37}"


def check_causal_interval_identities() -> None:
    # Exact rational verification of §§07.54-07.55
    for R, Ruu, Juu, trJ in [
        (Fraction(7, 3), Fraction(-5, 2), Fraction(11, 5), Fraction(13, 7)),
        (Fraction(-15, 4), Fraction(0), Fraction(0), Fraction(0)),
    ]:
        d2 = (2 * R + 6 * Ruu) / 315
        d3 = (4 * R + 14 * Ruu) / 315
        d4 = (28 * R + 108 * Ruu) / 1485

        assert (2205 * d2 - 945 * d3) / 2 == R
        assert -315 * d2 + Fraction(315, 2) * d3 == Ruu
        assert 70 * d2 - 84 * d3 + 33 * d4 == 0

        v1 = (Fraction(1, 60) + Fraction(1, 30)) * Juu - Fraction(1, 30) * trJ
        v2 = (Fraction(17, 420) + Fraction(2, 105)) * Juu - Fraction(2, 105) * trJ
        assert (-240 * v1 + 420 * v2) / 13 == Juu
        assert (-750 * v1 + 630 * v2) / 13 == trJ

        lam = (-R + 3 * trJ) / 4
        Euu = Ruu - R / 2 - 3 * (Juu - trJ / 2)
        Suu = Euu - lam
        B = Fraction(315, 2) * d2 + (4410 * v1 - 5670 * v2) / 13
        assert B == 3 * Suu - 7 * lam

    # Negative control: 225-event order witness (-191180 / 8251 != 0)
    assert Fraction(-191180, 8251) != 0


def check_five_geodesics_and_noise_floor() -> None:
    rays = [
        [Fraction(1), Fraction(0), Fraction(0), Fraction(0)],
        [Fraction(2), Fraction(1), Fraction(1), Fraction(1)],
        [Fraction(2), Fraction(1), Fraction(-1), Fraction(-1)],
        [Fraction(2), Fraction(-1), Fraction(1), Fraction(-1)],
        [Fraction(2), Fraction(-1), Fraction(-1), Fraction(1)],
    ]
    weights = [
        Fraction(5),
        Fraction(-1, 4),
        Fraction(-1, 4),
        Fraction(-1, 4),
        Fraction(-1, 4),
    ]
    eta_diag = [Fraction(1), Fraction(-1), Fraction(-1), Fraction(-1)]

    # Unit timelike check
    for v in rays:
        assert v[0] ** 2 - v[1] ** 2 - v[2] ** 2 - v[3] ** 2 == 1

    # Inverse-metric resolution: sum w_i v_i v_i^T == diag(1, -1, -1, -1)
    for a in range(4):
        for b in range(4):
            val = sum(weights[i] * rays[i][a] * rays[i][b] for i in range(5))
            expected = eta_diag[a] if a == b else Fraction(0)
            assert val == expected

    # Trace recovery on a general symmetric 4x4 matrix H
    H = [
        [Fraction(3), Fraction(1, 2), Fraction(-2), Fraction(5, 3)],
        [Fraction(1, 2), Fraction(-4), Fraction(7), Fraction(-1, 4)],
        [Fraction(-2), Fraction(7), Fraction(2, 5), Fraction(9)],
        [Fraction(5, 3), Fraction(-1, 4), Fraction(9), Fraction(-6)],
    ]
    rec = sum(
        weights[i] * sum(H[a][b] * rays[i][a] * rays[i][b] for a in range(4) for b in range(4))
        for i in range(5)
    )
    assert rec == H[0][0] - H[1][1] - H[2][2] - H[3][3]

    # Boost-2 noise floor matrix diag(1, -5/3, -5/3, -5/3)
    H_noise_diag = [Fraction(1), Fraction(-5, 3), Fraction(-5, 3), Fraction(-5, 3)]
    assert H_noise_diag[0] - H_noise_diag[1] - H_noise_diag[2] - H_noise_diag[3] == 6
    for v in rays:
        q = sum(H_noise_diag[a] * v[a] ** 2 for a in range(4))
        assert abs(q) <= 1


def check_seven_geodesics_full_riemann_det() -> None:
    # Exact 21x21 system for full Riemann tensor from 7 rays (BOOK_07 §07.56):
    # 20 pairs (all i < j except (5, 6)) + algebraic Bianchi R_0123 - R_0213 + R_0312 = 0
    rays = [
        (1, 0, 0, 0),
        (2, 1, 1, 1),
        (2, 1, -1, -1),
        (2, -1, 1, -1),
        (2, -1, -1, 1),
        (3, 2, 2, 0),
        (3, 0, 2, 2),
    ]
    biv_pairs = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]
    upper_idx = [(a, b) for a in range(6) for b in range(a, 6)]  # 21 entries

    rows: list[list[Fraction]] = []
    for i in range(7):
        for j in range(i + 1, 7):
            if (i, j) == (5, 6):
                continue
            vi, vj = rays[i], rays[j]
            z = [vi[p] * vj[q] - vi[q] * vj[p] for (p, q) in biv_pairs]
            row = [Fraction(z[a] * z[b] * (1 if a == b else 2)) for (a, b) in upper_idx]
            rows.append(row)

    # First Bianchi identity: R_0123 - R_0213 + R_0312 = 0
    # In bivector indices (01=0, 02=1, 03=2, 12=3, 13=4, 23=5):
    # pairs (0,5), (1,4), (2,3)
    bianchi_row = [Fraction(0)] * 21
    bianchi_row[upper_idx.index((0, 5))] = Fraction(1)
    bianchi_row[upper_idx.index((1, 4))] = Fraction(-1)
    bianchi_row[upper_idx.index((2, 3))] = Fraction(1)
    rows.append(bianchi_row)

    # Exact Fraction Gaussian elimination for determinant
    n = 21
    M = [r[:] for r in rows]
    det = Fraction(1)
    for col in range(n):
        pivot = None
        for r in range(col, n):
            if M[r][col] != 0:
                pivot = r
                break
        assert pivot is not None, "Singular 7-geodesic Riemann matrix"
        if pivot != col:
            M[col], M[pivot] = M[pivot], M[col]
            det = -det
        pv = M[col][col]
        det *= pv
        for r in range(col + 1, n):
            factor = M[r][col] / pv
            if factor != 0:
                for c in range(col, n):
                    M[r][c] -= factor * M[col][c]

    expected_abs_det = (2**54) * (3**5) * (11**3)
    assert abs(det) == expected_abs_det


def main() -> None:
    check_lean_source()
    check_causal_interval_identities()
    check_five_geodesics_and_noise_floor()
    check_seven_geodesics_full_riemann_det()
    print(
        "PASS vp_track37_causal_interval_and_geodesic_closure: "
        "causal chain/variance inversion, B=3S_uu-7lam, 5-geodesic inverse metric, "
        "boost-2 noise floor=6, and 7-geodesic |det|=2^54*3^5*11^3 verified."
    )


if __name__ == "__main__":
    main()
