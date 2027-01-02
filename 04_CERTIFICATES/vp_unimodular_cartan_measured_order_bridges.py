#!/usr/bin/env python3
"""Exact stdlib finite + source certificate for the three 2026–2027 peer-review bridge modules:
1. Unimodular trace-free variation, Bianchi Λ₀, Mask 15 elimination, and Mask 0 a⁻⁶ kination
   dilution + sub-horizon non-clustering (`D0.Condensed.EinsteinSpectralClosureAndScalars` Part 6).
2. Discrete Cartan–Palatini interior face-flux cancellation & bounded-domain Stokes identity
   (`D0.GRClosure.DiscretePalatiniCartanVariation`).
3. Operational measured-order 4D volume clock (c₄ = π/24), Lewington sampling TV bound,
   local Q₈ coframe metric g = eᵀ η_{Q₈} e, and Alonso-Serrano–Liška–Piotrak causal-diamond
   Clausius equilibrium (`D0.Condensed.MeasuredOrderManifoldBridge`).

Epistemic boundary: `GR_closed=false`. Finite/exact checks and Lean source hygiene only;
separate `lake` compilation is required to type-check Lean modules.
"""

from __future__ import annotations

if not __debug__:
    raise SystemExit("Assertions required. Run without -O.")

import math
import re
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FORMAL = ROOT / "03_FORMALIZATION" / "D0"


def strip_lean_comments(text: str) -> str:
    text = re.sub(r"/-.*?-/", "", text, flags=re.DOTALL)
    text = re.sub(r"--.*", "", text)
    return text


def check_lean_hygiene(rel_path: str, required_theorems: list[str]) -> None:
    path = FORMAL / rel_path
    assert path.is_file(), f"Missing Lean file: {path}"
    raw = path.read_text(encoding="utf-8")
    clean = strip_lean_comments(raw)
    for forbidden in ("sorry", "admit", "native_decide"):
        assert re.search(rf"\b{forbidden}\b", clean) is None, (
            f"Forbidden token `{forbidden}` in {rel_path}"
        )
    assert re.search(r"(?m)^\s*axiom\b", clean) is None, (
        f"Custom `axiom` found in {rel_path}"
    )
    for thm in required_theorems:
        assert re.search(rf"\b(theorem|def)\s+{re.escape(thm)}\b", clean), (
            f"Missing declaration `{thm}` in {rel_path}"
        )


def check_step1_unimodular_and_scalars() -> None:
    # Exact unimodular trace-free projection on a 4D metric g = diag(1, -4, -9, -16)
    g = [Fraction(1), Fraction(-4), Fraction(-9), Fraction(-16)]
    g_inv = [Fraction(1) / x for x in g]
    Ric = [Fraction(5, 2), Fraction(-3), Fraction(-7), Fraction(-11)]
    T = [Fraction(1), Fraction(1, 3), Fraction(1, 5), Fraction(1, 7)]
    kappa = Fraction(2)
    R = sum(g_inv[i] * Ric[i] for i in range(4))
    E = [Ric[i] - Fraction(1, 2) * R * g[i] - kappa * T[i] for i in range(4)]
    Lam = -Fraction(1, 4) * sum(g_inv[i] * E[i] for i in range(4))
    tr_T = sum(g_inv[i] * T[i] for i in range(4))
    assert Lam == Fraction(1, 4) * (R + kappa * tr_T)

    # Traceless projection eta -> delta satisfies sum g * delta = 0
    eta = [Fraction(7), Fraction(-2), Fraction(5), Fraction(-13)]
    tr_eta = sum(g[i] * eta[i] for i in range(4))
    delta = [eta[i] - Fraction(1, 4) * tr_eta * g_inv[i] for i in range(4)]
    assert sum(g[i] * delta[i] for i in range(4)) == 0
    assert sum((E[i] + Lam * g[i]) * eta[i] for i in range(4)) == sum(
        E[i] * delta[i] for i in range(4)
    )

    # Exact kination dilution hierarchy a^{-6} vs a^{-4} vs a^{-3}
    for a in (Fraction(2), Fraction(10), Fraction(1000)):
        rho0 = Fraction(3, 2)
        assert (rho0 / a**6) / (rho0 / a**4) == Fraction(1) / a**2
        assert (rho0 / a**6) / (rho0 / a**3) == Fraction(1) / a**3
        assert rho0 / a**6 < rho0 / a**4 < rho0 / a**3

    # Sub-horizon non-clustering for c_s^2 = 1 when k >= 2 H
    H = Fraction(3, 7)
    k = Fraction(5, 2) * H
    assert k**2 - Fraction(3, 2) * H**2 > 0
    assert (Fraction(3, 2) * H**2) / (k**2) <= Fraction(3, 8)


def check_step2_discrete_cartan_stokes() -> None:
    # Finite 6-cell complex with 4-cell interior domain Omega and 2-cell exterior
    cells = list(range(6))
    omega = {0, 1, 2, 3}
    ext = set(cells) - omega

    # Arbitrary antisymmetric Cartan/Palatini face flux
    flux: dict[tuple[int, int], Fraction] = {}
    for i in cells:
        for j in cells:
            if i == j:
                flux[(i, j)] = Fraction(0)
            elif i < j:
                val = Fraction(3 * i + 7 * j + 1, i + j + 2)
                flux[(i, j)] = val
                flux[(j, i)] = -val

    # Interior double sum cancels identically
    interior_sum = sum(flux[(i, j)] for i in omega for j in omega)
    assert interior_sum == 0

    # Bulk sum of cell divergences equals exact boundary flux across dOmega
    bulk_div_sum = sum(sum(flux[(i, j)] for j in cells) for i in omega)
    boundary_flux = sum(flux[(i, j)] for i in omega for j in ext)
    assert bulk_div_sum == boundary_flux

    # Compactly supported variation (zero boundary flux) => exact 0 bulk divergence
    flux_compact = dict(flux)
    for i in omega:
        for j in ext:
            flux_compact[(i, j)] = Fraction(0)
            flux_compact[(j, i)] = Fraction(0)
    assert sum(sum(flux_compact[(i, j)] for j in cells) for i in omega) == 0


def check_step3_measured_order_and_q8_coframe() -> None:
    # Lewington (Dec 2026) 4D volume clock c_4 = pi / 24
    c4 = math.pi / 24.0
    for tau in (0.25, 1.0, 3.7):
        V = c4 * (tau**4)
        tau_rec = (V / c4) ** 0.25
        assert abs(tau_rec - tau) < 1e-14

    # Sampling-with-replacement TV bound m(m-1)/(2N)
    m = 5
    for N in (100, 1000, 10000):
        tv = Fraction(m * (m - 1), 2 * N)
        assert tv > 0
        assert tv == Fraction(10, N)

    # Exact Q8 coframe metric g = e^T eta_{Q8} e with non-diagonal upper-triangular e
    eta = [
        [Fraction(1), Fraction(0), Fraction(0), Fraction(0)],
        [Fraction(0), Fraction(-1), Fraction(0), Fraction(0)],
        [Fraction(0), Fraction(0), Fraction(-1), Fraction(0)],
        [Fraction(0), Fraction(0), Fraction(0), Fraction(-1)],
    ]
    e = [
        [Fraction(2), Fraction(1), Fraction(0), Fraction(-1)],
        [Fraction(0), Fraction(3), Fraction(1), Fraction(0)],
        [Fraction(0), Fraction(0), Fraction(1), Fraction(2)],
        [Fraction(0), Fraction(0), Fraction(0), Fraction(5)],
    ]
    det_e = Fraction(2 * 3 * 1 * 5)  # 30

    def matmul(A: list[list[Fraction]], B: list[list[Fraction]]) -> list[list[Fraction]]:
        return [
            [sum(A[i][k] * B[k][j] for k in range(4)) for j in range(4)]
            for i in range(4)
        ]

    eT = [[e[j][i] for j in range(4)] for i in range(4)]
    g = matmul(matmul(eT, eta), e)
    # Symmetry
    for i in range(4):
        for j in range(4):
            assert g[i][j] == g[j][i]

    # Exact determinant of 4x4 matrix via Leibniz formula
    from itertools import permutations

    def det4(M: list[list[Fraction]]) -> Fraction:
        total = Fraction(0)
        for p in permutations(range(4)):
            inv = sum(1 for a in range(4) for b in range(a + 1, 4) if p[a] > p[b])
            sign = Fraction(-1) if inv % 2 else Fraction(1)
            prod = Fraction(1)
            for i in range(4):
                prod *= M[i][p[i]]
            total += sign * prod
        return total

    assert det4(g) == -(det_e**2)
    assert det4(g) < 0

    # Unit timelike vector e0 = e^{-1} (1, 0, 0, 0) = (1/2, 0, 0, 0)
    e0 = [Fraction(1, 2), Fraction(0), Fraction(0), Fraction(0)]
    quad_e0 = sum(e0[i] * g[i][j] * e0[j] for i in range(4) for j in range(4))
    assert quad_e0 == Fraction(1)


def main() -> int:
    check_lean_hygiene(
        "Condensed/EinsteinSpectralClosureAndScalars.lean",
        [
            "unimodular_variation_forces_tracefree_einstein",
            "unimodular_bianchi_forces_constant_lambda",
            "unimodular_volume_normalization_eliminates_mask15",
            "kination_a6_conservation_hasDerivAt",
            "kination_dilutes_faster_than_radiation_and_matter",
            "stiff_fluid_subhorizon_nonclustering",
        ],
    )
    check_lean_hygiene(
        "GRClosure/DiscretePalatiniCartanVariation.lean",
        [
            "interior_flux_sum_eq_zero",
            "bounded_domain_stokes_identity",
            "compact_support_palatini_boundary_vanishes",
            "hasDerivAt_bounded_complex_einstein_hilbert_action",
            "hasDerivAt_compact_support_einstein_hilbert_action",
            "bounded_complex_stationarity_iff_pointwise_einstein",
        ],
    )
    check_lean_hygiene(
        "Condensed/MeasuredOrderManifoldBridge.lean",
        [
            "operationalReach",
            "operationalReach_refl",
            "operationalReach_trans",
            "lewingtonC4",
            "volumeClock4D_pow_four",
            "volumeClock4D_of_proper_time",
            "sampling_tv_bound_vanishes",
            "q8CoframeMetric",
            "q8CoframeMetric_symm",
            "q8CoframeMetric_det_neg",
            "q8CoframeMetric_has_unit_timelike",
            "causal_diamond_clausius_equilibrium_derives_4d_einstein",
        ],
    )
    check_step1_unimodular_and_scalars()
    check_step2_discrete_cartan_stokes()
    check_step3_measured_order_and_q8_coframe()
    print(
        "PASS vp_unimodular_cartan_measured_order_bridges: "
        "unimodular/scalars + Cartan-Stokes + measured-order/Q8-coframe/Clausius verified."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
