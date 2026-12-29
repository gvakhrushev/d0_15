#!/usr/bin/env python3
"""Track 20. Finite examples for FLRW and a prescribed heat series.

Research draft. Evaluate the time component in a fixed coordinate ansatz.
The round-sphere spectral data and geometric normalizations are inputs.
A source check locates declarations. Run Lean separately to verify proofs.
"""

from __future__ import annotations

if not __debug__:
    raise SystemExit("Run the draft checks with assertions enabled.")

import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BIANCHI_LEAN = ROOT / "03_FORMALIZATION" / "D0" / "GRClosure" / "CurvedLorentzianBianchi.lean"
SEELEY_LEAN = ROOT / "03_FORMALIZATION" / "D0" / "GRClosure" / "SeeleyDeWittCurvature.lean"


sys.path.insert(0, str(ROOT / "03_FORMALIZATION" / "tools"))
from check_no_sorry_in_core import strip_comments


def check_lean_file(path: Path, required_theorems: list[str]) -> None:
    assert path.is_file(), f"Missing Lean file: {path}"
    nc = strip_comments(path.read_text(encoding="utf-8"))
    assert not re.search(r"\b(?:sorry|admit)\b", nc), f"sorry found in {path}"
    assert not re.search(r"\baxiom\b", nc, flags=re.M), f"custom axiom found in {path}"
    for name in required_theorems:
        assert re.search(rf"\b(?:theorem|lemma|def)\s+{re.escape(name)}\b", nc), (
            f"Missing declaration `{name}` in {path}"
        )


def flrw_tensors(a: float, ap: float, app: float, appp: float) -> dict[str, float]:
    """Evaluate the FLRW formulas at a positive scale factor and three derivatives."""
    assert a > 0.0 and all(map(math.isfinite, (a, ap, app, appp)))
    R00 = -3.0 * app / a
    Rii = a * app + 2.0 * ap * ap
    R = 6.0 * (app / a + (ap / a) ** 2)
    # Analytical time derivative of R(t)
    Rp = 6.0 * (appp / a + (ap * app) / (a * a) - 2.0 * (ap ** 3) / (a ** 3))
    G00 = 3.0 * (ap / a) ** 2
    Gii = -(2.0 * a * app + ap * ap)
    # Time derivative of G00
    G00p = 6.0 * (ap / a) * (app / a - (ap / a) ** 2)
    # Contracted covariant divergence (∇^μ G_{μ0}):
    #   g^{00} (∂_0 G_{00}) + ∑_{i=1}^3 g^{ii} (-Γ^0_{ii} G_{00} - Γ^i_{i0} G_{ii})
    #   Note: g^{00} = -1, g^{ii} = 1/a^2, Γ^0_{ii} = a a', Γ^i_{i0} = a'/a,
    #   so (∇^μ G_{μ0}) = -∂_0 G_{00} - 3 (a'/a) G_{00} - 3 (a'/a^3) G_{ii}
    divG0 = -G00p - 3.0 * (ap / a) * G00 - 3.0 * (ap / (a ** 3)) * Gii
    values = {
        "det_g": -(a ** 6),
        "R00": R00,
        "Rii": Rii,
        "R": R,
        "Rp": Rp,
        "G00": G00,
        "Gii": Gii,
        "divG0": divG0,
    }
    assert all(map(math.isfinite, values.values()))
    return values


def flrw_perturbed_div0(a: float, ap: float, app: float, appp: float, c: float) -> float:
    """Compute (∇^μ (R_{μν} + c R g_{μν}))_0 directly from covariant derivative formula."""
    assert math.isfinite(c)
    t = flrw_tensors(a, ap, app, appp)
    T00 = t["R00"] + c * t["R"] * (-1.0)
    Tii = t["Rii"] + c * t["R"] * (a * a)
    R00p = -3.0 * (appp / a - (ap * app) / (a * a))
    T00p = R00p - c * t["Rp"]
    return -T00p - 3.0 * (ap / a) * T00 - 3.0 * (ap / (a ** 3)) * Tii


def verify_track20a() -> None:
    check_lean_file(
        BIANCHI_LEAN,
        [
            "gInv_mul_g",
            "metric_det_neg",
            "christoffel_closed",
            "ricci_closed",
            "ricciScalar_closed",
            "einstein_closed",
            "einstein_covDiv_zero",
            "perturbedTensor_covDiv_zero_comp",
            "perturbed_time_zero_iff",
            "deSitter_perturbed_time_zero",
            "deSitter_ricciScalar",
            "deSitter_einstein_eq_lambda",
            "bounce_uniquely_forces_einstein_coeff",
        ],
    )

    # 1. de Sitter: a(t) = exp(H t), H = 0.7, t = 0.4
    H = 0.7
    t0 = 0.4
    a = math.exp(H * t0)
    ds = flrw_tensors(a, H * a, (H ** 2) * a, (H ** 3) * a)
    assert ds["det_g"] < 0.0
    assert abs(ds["R"] - 12.0 * H * H) < 1e-13
    assert ds["R"] > 0.0
    assert abs(ds["G00"] - (-3.0 * H * H * (-1.0))) < 1e-13
    assert abs(ds["Gii"] - (-3.0 * H * H * (a * a))) < 1e-13
    assert abs(ds["divG0"]) < 1e-13
    # Constant positive scalar curvature cannot single out a coefficient.
    assert abs(ds["Rp"]) < 1e-13
    for c in (-1.0, -0.5, 0.0, 0.5):
        assert abs(flrw_perturbed_div0(a, H * a, H**2 * a, H**3 * a, c)) < 1e-13

    # 2. Power-law: a(t) = t^p for p in {1/2, 2/3, 3/2}
    for p in (0.5, 2.0 / 3.0, 1.5):
        t = 1.5
        a = t ** p
        ap = p * (t ** (p - 1.0))
        app = p * (p - 1.0) * (t ** (p - 2.0))
        appp = p * (p - 1.0) * (p - 2.0) * (t ** (p - 3.0))
        pw = flrw_tensors(a, ap, app, appp)
        assert abs(pw["divG0"]) < 1e-12
        for c in (-1.0, -0.5, 0.0, 0.25):
            div_c = flrw_perturbed_div0(a, ap, app, appp, c)
            expected = (c + 0.5) * pw["Rp"]
            assert abs(div_c - expected) < 1e-12

    # 3. Bounce negative control: a(t) = 1 + t^2 at t = 1
    #    a(1) = 2, a'(1) = 2, a''(1) = 2, a'''(1) = 0 -> R(1) = 12, R'(1) = -6 ≠ 0
    b = flrw_tensors(2.0, 2.0, 2.0, 0.0)
    assert abs(b["R"] - 12.0) < 1e-13
    assert abs(b["Rp"] - (-6.0)) < 1e-13
    assert abs(b["divG0"]) < 1e-13
    for c in (-1.0, -0.75, -0.5, -0.25, 0.0, 0.5):
        div_c = flrw_perturbed_div0(2.0, 2.0, 2.0, 0.0, c)
        assert abs(div_c - (-6.0 * (c + 0.5))) < 1e-13
        if abs(c + 0.5) > 1e-9:
            assert abs(div_c) > 1e-9, "Non-Einstein c should violate Bianchi!"


def sum_f3_f1(s: float) -> tuple[float, float]:
    """Evaluate finite truncations of the cubic and linear series at s > 0."""
    assert math.isfinite(s) and s > 0.0
    n_max = max(50, int(math.ceil(math.sqrt(50.0 / s))) + 10)
    s3 = 0.0
    s1 = 0.0
    for n in range(1, n_max + 1):
        e = math.exp(-s * n * n)
        if e == 0.0:
            break
        s3 += (n ** 3) * e
        s1 += n * e
    return s3, s1


def verify_track20b() -> None:
    check_lean_file(
        SEELEY_LEAN,
        [
            "integral_exp_half_le",
            "euler_maclaurin_step",
            "euler_maclaurin_finite_bound",
            "sum_cube_exp_bound",
            "sum_lin_exp_bound",
            "a2S4_ne_zero",
            "dirac_S4_seeley_dewitt_a2",
            "flat_limit_curvature_density_zero",
        ],
    )

    # 1. Quantitative Euler–Maclaurin bounds for S_3(s) and S_1(s)
    for s in (1e-1, 1e-2, 1e-3, 1e-4):
        s3, s1 = sum_f3_f1(s)
        err3 = abs(s3 - 1.0 / (2.0 * s * s))
        err1 = abs(s1 + 1.0 / 12.0 - 1.0 / (2.0 * s))
        assert err3 <= (441.0 / 8.0) / math.sqrt(s), f"S3 bound failed at s={s}"
        assert err1 <= (59.0 / 8.0) * math.sqrt(s), f"S1 bound failed at s={s}"

    # 2. Sample ((4π t)^2 Z_{S^4}(r, t) - a_0(r)) / t -> a_2(r) ≠ 0
    for r in (0.5, 1.0, 2.0, 5.0):
        vol = (8.0 * math.pi ** 2 / 3.0) * (r ** 4)
        R_s4 = 12.0 / (r * r)
        a0 = 4.0 * vol
        a2_exact = -(1.0 / 3.0) * R_s4 * vol
        assert abs(a2_exact - (-(32.0 * math.pi ** 2 / 3.0) * (r * r))) < 1e-10
        assert a2_exact != 0.0

        t = 1e-4 * (r * r)
        s = t / (r * r)
        s3, s1 = sum_f3_f1(s)
        Z = (4.0 / 3.0) * (s3 - s1)
        a2_approx = (((4.0 * math.pi * t) ** 2) * Z - a0) / t
        rel_err = abs(a2_approx - a2_exact) / abs(a2_exact)
        assert rel_err < 1e-3, f"Seeley-DeWitt a2 convergence failed for r={r}: rel_err={rel_err}"

        # Dropping the linear term preserves the leading order but loses a₂.
        cubic = (4.0 * math.pi * t) ** 2 * (4.0 / 3.0) * s3
        assert abs(cubic - a0) < 1e-6 * a0
        assert abs((cubic - a0) / t) < 1e-3 * abs(a2_exact)
        assert abs((cubic - a0) / t - a2_exact) > 0.9 * abs(a2_exact)

    # 3. Large-radius samples: a_2(S^4_r) / Vol(S^4_r) = -4 / r^2 -> 0
    for r in (1.0, 10.0, 100.0, 1000.0):
        vol = (8.0 * math.pi ** 2 / 3.0) * (r ** 4)
        a2 = -(32.0 * math.pi ** 2 / 3.0) * (r * r)
        density = a2 / vol
        assert abs(density - (-4.0 / (r * r))) < 1e-14
    assert abs(-4.0 / (1000.0 ** 2)) < 1e-5


def main() -> int:
    verify_track20a()
    verify_track20b()
    print("PASS Track 20 finite checks and source declarations. "
          "Tested the FLRW trace coefficient and the supplied heat series.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
