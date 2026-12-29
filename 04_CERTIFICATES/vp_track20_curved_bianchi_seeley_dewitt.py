#!/usr/bin/env python3
"""Track 20 Verification Certificate (`vp_track20_curved_bianchi_seeley_dewitt.py`).

Verifies:
1. Track 20A (`03_FORMALIZATION/D0/GRClosure/CurvedLorentzianBianchi.lean`):
   - Real 4D curved Lorentzian FLRW differential geometry (`g`, `gInv`, Christoffel `Γ`,
     Ricci tensor `R_{μν}`, scalar curvature `R`, Einstein tensor `G_{μν}`).
   - Exact differential contracted Bianchi identity `∇^μ G_{μν} = 0` on de Sitter,
     power-law, and bounce metrics.
   - Sharp negative control: on the bounce spacetime `a(t) = 1 + t^2` at `t = 1`,
     `R'(1) = -6 ≠ 0` and `(∇^μ T^{(c)})_0 = (c + 1/2) R'(1)`, uniquely forcing `c = -1/2`.
2. Track 20B (`03_FORMALIZATION/D0/GRClosure/SeeleyDeWittCurvature.lean`):
   - Exact Dirac heat trace on the curved round 4-sphere `S^4_r`:
     `Z_{S^4}(r, t) = (4/3) ∑_{n ≥ 0} (n^3 - n) exp(-(t/r^2) n^2)`.
   - Non-asymptotic 3rd-order Euler–Maclaurin bounds for `S_3(s)` and `S_1(s)`.
   - Exact non-zero Seeley–DeWitt Einstein–Hilbert curvature coefficient
     `a_2(S^4_r) = -(32 π^2 / 3) r^2 = -(1/3) R(S^4_r) Vol(S^4_r) ≠ 0`.
   - Sharp flat-limit negative control: `a_2(S^4_r) / Vol(S^4_r) = -4 / r^2 → 0` as `r → ∞`.
3. Static Lean 4 integrity checks on both Track 20 modules (0 `sorry`, 0 custom `axiom`,
   key theorems present).

Pure Python 3 stdlib; strict `python3 -B -W error` clean.
"""

from __future__ import annotations

import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BIANCHI_LEAN = ROOT / "03_FORMALIZATION" / "D0" / "GRClosure" / "CurvedLorentzianBianchi.lean"
SEELEY_LEAN = ROOT / "03_FORMALIZATION" / "D0" / "GRClosure" / "SeeleyDeWittCurvature.lean"


def strip_lean_comments(text: str) -> str:
    text = re.sub(r"/-.*?-/", "", text, flags=re.S)
    text = re.sub(r"--.*", "", text)
    return text


def check_lean_file(path: Path, required_theorems: list[str]) -> None:
    assert path.is_file(), f"Missing Lean file: {path}"
    nc = strip_lean_comments(path.read_text(encoding="utf-8"))
    assert not re.search(r"\bsorry\b", nc), f"sorry found in {path}"
    assert not re.search(r"^\s*axiom\b", nc, flags=re.M), f"custom axiom found in {path}"
    for name in required_theorems:
        assert re.search(rf"\b(?:theorem|lemma|def)\s+{re.escape(name)}\b", nc), (
            f"Missing declaration `{name}` in {path}"
        )


def flrw_tensors(a: float, ap: float, app: float, appp: float) -> dict[str, float]:
    """Compute exact 4D FLRW metric, Ricci, scalar curvature, Einstein, and Bianchi divergence."""
    assert a > 0.0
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
    return {
        "det_g": -(a ** 6),
        "R00": R00,
        "Rii": Rii,
        "R": R,
        "Rp": Rp,
        "G00": G00,
        "Gii": Gii,
        "divG0": divG0,
    }


def flrw_perturbed_div0(a: float, ap: float, app: float, appp: float, c: float) -> float:
    """Compute (∇^μ (R_{μν} + c R g_{μν}))_0 directly from covariant derivative formula."""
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
    """Compute S_3(s) = ∑ n^3 exp(-s n^2) and S_1(s) = ∑ n exp(-s n^2) to machine precision."""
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

    # 2. Convergence of ((4π t)^2 Z_{S^4}(r, t) - a_0(r)) / t -> a_2(r) ≠ 0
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

    # 3. Sharp flat-limit negative control: a_2(S^4_r) / Vol(S^4_r) = -4 / r^2 -> 0
    for r in (1.0, 10.0, 100.0, 1000.0):
        vol = (8.0 * math.pi ** 2 / 3.0) * (r ** 4)
        a2 = -(32.0 * math.pi ** 2 / 3.0) * (r * r)
        density = a2 / vol
        assert abs(density - (-4.0 / (r * r))) < 1e-14
    assert abs(-4.0 / (1000.0 ** 2)) < 1e-5


def main() -> int:
    verify_track20a()
    verify_track20b()
    print(
        "PASS vp_track20_curved_bianchi_seeley_dewitt: "
        "4D FLRW curved Lorentzian Bianchi (c=-1/2 forced on bounce R'(1)=-6) + "
        "S^4_r Dirac heat-trace Seeley-DeWitt a_2 = -(32π^2/3)r^2 ≠ 0 "
        "(flat-limit density -4/r^2 → 0); 0 sorry, 0 custom axioms."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
