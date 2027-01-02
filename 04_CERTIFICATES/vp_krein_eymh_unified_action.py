#!/usr/bin/env python3
"""Verification certificate for D0.Spectral.KreinEinsteinYangMillsHiggsUnified.

Checks:
1. All 4 Clifford-degree orthogonality traces vanish identically:
   Tr(γ_L^μ) = Tr(Σ_L^{αβ}) = Tr(γ_5) = Tr(γ_L^μ Σ_L^{αβ}) = Tr(γ_L^μ γ_5) = Tr(Σ_L^{αβ} γ_5) = 0.
2. Exact Krein self-adjointness of U_L(ρ, p, F, m) and Hermiticity of U_E(ρ, p, F, m).
3. Exact unified Lorentzian trace Tr_4(U_L^2) = 4 ρ^2 + 4(p_0^2 - |p|^2) - 4(|E|^2 - |B|^2) - 4 m^2
   and Euclidean positive-definite coercivity Tr_4(U_E^2) = 4(ρ^2 + p_0^2 + |p|^2 + |E|^2 + |B|^2 + m^2).
4. Exact 4D EYMH Lorentzian action density and nonnegativity of shifted Euclidean EYMH density.
"""

from __future__ import annotations

import math

Mat = list[list[complex]]


def mat_mul(A: Mat, B: Mat) -> Mat:
    n = len(A)
    return [[sum(A[i][k] * B[k][j] for k in range(n)) for j in range(n)] for i in range(n)]


def mat_add(A: Mat, B: Mat) -> Mat:
    return [[A[i][j] + B[i][j] for j in range(len(A))] for i in range(len(A))]


def mat_sub(A: Mat, B: Mat) -> Mat:
    return [[A[i][j] - B[i][j] for j in range(len(A))] for i in range(len(A))]


def mat_scale(c: complex, A: Mat) -> Mat:
    return [[c * x for x in row] for row in A]


def mat_dag(A: Mat) -> Mat:
    n = len(A)
    return [[A[j][i].conjugate() for j in range(n)] for i in range(n)]


def mat_tr(A: Mat) -> complex:
    return sum(A[i][i] for i in range(len(A)))


def mat_max_abs(A: Mat) -> float:
    return max(abs(x) for row in A for x in row)


I4: Mat = [[1.0 if i == j else 0.0 for j in range(4)] for i in range(4)]

GAMMA_E: list[Mat] = [
    [[0, 0, 1, 0], [0, 0, 0, 1], [1, 0, 0, 0], [0, 1, 0, 0]],
    [[0, 0, 0, -1j], [0, 0, -1j, 0], [0, 1j, 0, 0], [1j, 0, 0, 0]],
    [[0, 0, 0, -1], [0, 0, 1, 0], [0, 1, 0, 0], [-1, 0, 0, 0]],
    [[0, 0, -1j, 0], [0, 0, 0, 1j], [1j, 0, 0, 0], [0, -1j, 0, 0]],
]
GAMMA_L: list[Mat] = [
    GAMMA_E[0],
    mat_scale(1j, GAMMA_E[1]),
    mat_scale(1j, GAMMA_E[2]),
    mat_scale(1j, GAMMA_E[3]),
]
KREIN_K: Mat = GAMMA_E[0]
GAMMA_5: Mat = [
    [1, 0, 0, 0],
    [0, 1, 0, 0],
    [0, 0, -1, 0],
    [0, 0, 0, -1],
]


def krein_adj(A: Mat) -> Mat:
    return mat_mul(mat_mul(KREIN_K, mat_dag(A)), KREIN_K)


def sigma_L(mu: int, nu: int) -> Mat:
    return mat_scale(0.5, mat_sub(mat_mul(GAMMA_L[mu], GAMMA_L[nu]), mat_mul(GAMMA_L[nu], GAMMA_L[mu])))


def sigma_E(mu: int, nu: int) -> Mat:
    return mat_scale(0.5, mat_sub(mat_mul(GAMMA_E[mu], GAMMA_E[nu]), mat_mul(GAMMA_E[nu], GAMMA_E[mu])))


def main() -> int:
    # 1. All Clifford degree trace orthogonalities
    max_orth_err = 0.0
    max_orth_err = max(max_orth_err, abs(mat_tr(GAMMA_5)))
    for mu in range(4):
        max_orth_err = max(max_orth_err, abs(mat_tr(GAMMA_E[mu])), abs(mat_tr(GAMMA_L[mu])))
        max_orth_err = max(max_orth_err, abs(mat_tr(mat_mul(GAMMA_E[mu], GAMMA_5))))
        max_orth_err = max(max_orth_err, abs(mat_tr(mat_mul(GAMMA_L[mu], GAMMA_5))))
        for a in range(4):
            for b in range(4):
                max_orth_err = max(max_orth_err, abs(mat_tr(mat_mul(GAMMA_E[mu], sigma_E(a, b)))))
                max_orth_err = max(max_orth_err, abs(mat_tr(mat_mul(GAMMA_L[mu], sigma_L(a, b)))))
    for a in range(4):
        for b in range(4):
            max_orth_err = max(max_orth_err, abs(mat_tr(mat_mul(sigma_E(a, b), GAMMA_5))))
            max_orth_err = max(max_orth_err, abs(mat_tr(mat_mul(sigma_L(a, b), GAMMA_5))))
    assert max_orth_err < 1e-15, f"orth_err={max_orth_err}"

    # 2. Unified operators U_L and U_E on a generic 12-parameter test point
    rho = 0.73
    p = [1.41, -0.52, 0.88, -0.31]
    E = [1.15, -0.64, 0.42]
    B = [-0.27, 0.91, -0.58]
    m = 0.47

    pairs = [(0, 1, E[0]), (0, 2, E[1]), (0, 3, E[2]), (1, 2, B[0]), (1, 3, B[1]), (2, 3, B[2])]
    omL = [[0j] * 4 for _ in range(4)]
    omE = [[0j] * 4 for _ in range(4)]
    for a, b, val in pairs:
        omL = mat_add(omL, mat_scale(val, sigma_L(a, b)))
        omE = mat_add(omE, mat_scale(val, sigma_E(a, b)))

    slashL = [[0j] * 4 for _ in range(4)]
    slashE = [[0j] * 4 for _ in range(4)]
    for mu in range(4):
        slashL = mat_add(slashL, mat_scale(p[mu], GAMMA_L[mu]))
        slashE = mat_add(slashE, mat_scale(p[mu], GAMMA_E[mu]))

    U_L = mat_add(
        mat_add(mat_scale(rho, I4), slashL),
        mat_add(mat_scale(1j, omL), mat_scale(1j * m, GAMMA_5)),
    )
    U_E = mat_add(
        mat_add(mat_scale(rho, I4), slashE),
        mat_add(mat_scale(1j, omE), mat_scale(m, GAMMA_5)),
    )

    krein_sa_err = mat_max_abs(mat_sub(krein_adj(U_L), U_L))
    herm_err = mat_max_abs(mat_sub(mat_dag(U_E), U_E))
    assert krein_sa_err < 1e-14, f"krein_sa_err={krein_sa_err}"
    assert herm_err < 1e-14, f"herm_err={herm_err}"

    # 3. Unified Lorentzian & Euclidean spectral trace identities
    tr_UL2 = mat_tr(mat_mul(U_L, U_L))
    tr_UE2 = mat_tr(mat_mul(U_E, U_E))
    expected_L = (
        4.0 * rho * rho
        + 4.0 * (p[0] ** 2 - p[1] ** 2 - p[2] ** 2 - p[3] ** 2)
        - 4.0 * (sum(x * x for x in E) - sum(x * x for x in B))
        - 4.0 * m * m
    )
    expected_E = (
        4.0 * rho * rho
        + 4.0 * sum(x * x for x in p)
        + 4.0 * (sum(x * x for x in E) + sum(x * x for x in B))
        + 4.0 * m * m
    )
    tr_L_err = abs(tr_UL2 - expected_L)
    tr_E_err = abs(tr_UE2 - expected_E)
    assert tr_L_err < 1e-13, f"tr_L_err={tr_L_err}"
    assert tr_E_err < 1e-13, f"tr_E_err={tr_E_err}"
    assert tr_UE2.real > 0.0

    # 4. Unified EYMH Lorentzian & shifted Euclidean densities
    kappa_G, R_curv, Lambda = 1.0 / (16.0 * math.pi), 2.5, 0.3
    lam, mu_h, phi = 0.13, 88.4, 210.0
    v = [0.9, -0.3, 0.4, 0.2]
    v_slashL = [[0j] * 4 for _ in range(4)]
    v_slashE = [[0j] * 4 for _ in range(4)]
    for i in range(4):
        v_slashL = mat_add(v_slashL, mat_scale(v[i], GAMMA_L[i]))
        v_slashE = mat_add(v_slashE, mat_scale(v[i], GAMMA_E[i]))
    hgL = mat_mul(GAMMA_5, v_slashL)
    hgE = mat_mul(GAMMA_5, v_slashE)

    L_eymh = (
        kappa_G * (R_curv - 2.0 * Lambda)
        + 0.25 * mat_tr(mat_mul(omL, omL)).real
        - 0.25 * mat_tr(mat_mul(hgL, hgL)).real
        - (lam * phi ** 4 - mu_h ** 2 * phi ** 2)
    )
    L_eymh_ref = (
        kappa_G * (R_curv - 2.0 * Lambda)
        + (sum(x * x for x in E) - sum(x * x for x in B))
        + (v[0] ** 2 - v[1] ** 2 - v[2] ** 2 - v[3] ** 2)
        - (lam * phi ** 4 - mu_h ** 2 * phi ** 2)
    )
    eymh_err = abs(L_eymh - L_eymh_ref)
    assert eymh_err < 1e-10, f"eymh_err={eymh_err}"

    E_eymh_shifted = (
        kappa_G * (R_curv - 2.0 * Lambda)
        + 0.25 * mat_tr(mat_mul(mat_dag(omE), omE)).real
        + 0.25 * mat_tr(mat_mul(mat_dag(hgE), hgE)).real
        + (lam * phi ** 4 - mu_h ** 2 * phi ** 2 + mu_h ** 4 / (4.0 * lam))
    )
    assert E_eymh_shifted >= 0.0

    print(
        f"PASS KrnEYMH: orth_err={max_orth_err:.2e}, krein_sa={krein_sa_err:.2e}, "
        f"tr_L_err={tr_L_err:.2e}, tr_E_err={tr_E_err:.2e}, eymh_err={eymh_err:.2e}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
