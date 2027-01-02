#!/usr/bin/env python3
"""
Verification certificate: 4D Krein-twisted non-Abelian Yang-Mills curvature,
spin bivector trace theorems (Tr(Omega_L^2) = 4(|E|^2 - |B|^2),
Tr(Omega_E^dag Omega_E) = 4(|E|^2 + |B|^2)), Krein self-adjointness of i*Sigma_L,
non-Abelian Bianchi identity, and gauge covariance.

Paired Lean 4.30 formalization:
  03_FORMALIZATION/D0/Spectral/KreinYangMillsCurvatureAction.lean
"""

from __future__ import annotations

import random
from pathlib import Path


def mat_mul(A: list[list[complex]], B: list[list[complex]]) -> list[list[complex]]:
    n = len(A)
    return [
        [sum(A[i][k] * B[k][j] for k in range(n)) for j in range(n)]
        for i in range(n)
    ]


def mat_add(A: list[list[complex]], B: list[list[complex]]) -> list[list[complex]]:
    n = len(A)
    return [[A[i][j] + B[i][j] for j in range(n)] for i in range(n)]


def mat_sub(A: list[list[complex]], B: list[list[complex]]) -> list[list[complex]]:
    n = len(A)
    return [[A[i][j] - B[i][j] for j in range(n)] for i in range(n)]


def mat_scale(c: complex, A: list[list[complex]]) -> list[list[complex]]:
    n = len(A)
    return [[c * A[i][j] for j in range(n)] for i in range(n)]


def mat_dag(A: list[list[complex]]) -> list[list[complex]]:
    n = len(A)
    return [[A[j][i].conjugate() for j in range(n)] for i in range(n)]


def mat_trace(A: list[list[complex]]) -> complex:
    return sum(A[i][i] for i in range(len(A)))


def mat_max_diff(A: list[list[complex]], B: list[list[complex]]) -> float:
    n = len(A)
    return max(abs(A[i][j] - B[i][j]) for i in range(n) for j in range(n))


def comm(A: list[list[complex]], B: list[list[complex]]) -> list[list[complex]]:
    return mat_sub(mat_mul(A, B), mat_mul(B, A))


def main() -> int:
    gamma_e = [
        [
            [0j, 0j, 1 + 0j, 0j],
            [0j, 0j, 0j, 1 + 0j],
            [1 + 0j, 0j, 0j, 0j],
            [0j, 1 + 0j, 0j, 0j],
        ],
        [
            [0j, 0j, 0j, -1j],
            [0j, 0j, -1j, 0j],
            [0j, 1j, 0j, 0j],
            [1j, 0j, 0j, 0j],
        ],
        [
            [0j, 0j, 0j, -1 + 0j],
            [0j, 0j, 1 + 0j, 0j],
            [0j, 1 + 0j, 0j, 0j],
            [-1 + 0j, 0j, 0j, 0j],
        ],
        [
            [0j, 0j, -1j, 0j],
            [0j, 0j, 0j, 1j],
            [1j, 0j, 0j, 0j],
            [0j, -1j, 0j, 0j],
        ],
    ]
    gamma_l = [gamma_e[0]] + [mat_scale(1j, gamma_e[j]) for j in (1, 2, 3)]
    K = gamma_e[0]

    def krein_adj(T: list[list[complex]]) -> list[list[complex]]:
        return mat_mul(K, mat_mul(mat_dag(T), K))

    def sigma_l(mu: int, nu: int) -> list[list[complex]]:
        return mat_scale(0.5, comm(gamma_l[mu], gamma_l[nu]))

    def sigma_e(mu: int, nu: int) -> list[list[complex]]:
        return mat_scale(0.5, comm(gamma_e[mu], gamma_e[nu]))

    # 1. Verify Krein self-adjointness of i*Sigma_L^{mu nu} and tracelessness
    max_sa_err = 0.0
    for mu in range(4):
        for nu in range(4):
            sL = sigma_l(mu, nu)
            assert abs(mat_trace(sL)) < 1e-14
            isL = mat_scale(1j, sL)
            max_sa_err = max(max_sa_err, mat_max_diff(krein_adj(isL), isL))
    assert max_sa_err < 1e-14

    # 2. Verify Lorentzian Tr(Omega_L^2) = 4(|E|^2 - |B|^2) and Euclidean 4(|E|^2 + |B|^2)
    rng = random.Random(20270102)
    pairs = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]
    max_ym_err = 0.0
    for _ in range(30):
        Fvals = [rng.uniform(-3.0, 3.0) for _ in range(6)]
        OmL = [[0j] * 4 for _ in range(4)]
        OmE = [[0j] * 4 for _ in range(4)]
        for val, (a, b) in zip(Fvals, pairs):
            OmL = mat_add(OmL, mat_scale(val, sigma_l(a, b)))
            OmE = mat_add(OmE, mat_scale(val, sigma_e(a, b)))
        tr_lor = mat_trace(mat_mul(OmL, OmL))
        exp_lor = 4.0 * (
            Fvals[0] ** 2 + Fvals[1] ** 2 + Fvals[2] ** 2
            - Fvals[3] ** 2 - Fvals[4] ** 2 - Fvals[5] ** 2
        )
        tr_euc = mat_trace(mat_mul(mat_dag(OmE), OmE))
        exp_euc = 4.0 * sum(x**2 for x in Fvals)
        max_ym_err = max(max_ym_err, abs(tr_lor - exp_lor), abs(tr_euc - exp_euc))
        assert tr_euc.real >= 0.0
    assert max_ym_err < 1e-12

    # 3. Verify non-Abelian Bianchi identity & SU(3) gauge covariance on random 3x3 matrices
    def rand3() -> list[list[complex]]:
        return [
            [complex(rng.uniform(-1, 1), rng.uniform(-1, 1)) for _ in range(3)]
            for _ in range(3)
        ]

    # Build unitary U = exp(i * H) via 20-term Taylor series for Hermitian H
    H = rand3()
    H = [[0.5 * (H[i][j] + H[j][i].conjugate()) for j in range(3)] for i in range(3)]
    U = [[1 + 0j if i == j else 0j for j in range(3)] for i in range(3)]
    term = [[1 + 0j if i == j else 0j for j in range(3)] for i in range(3)]
    for k in range(1, 25):
        term = mat_scale(1j / k, mat_mul(term, H))
        U = mat_add(U, term)
    Uinv = mat_dag(U)

    D = [rand3() for _ in range(4)]
    Dp = [mat_mul(U, mat_mul(D[mu], Uinv)) for mu in range(4)]

    max_bianchi_err = 0.0
    max_cov_err = 0.0
    for a in range(4):
        for b in range(4):
            Fab = comm(D[a], D[b])
            Fab_p = comm(Dp[a], Dp[b])
            max_cov_err = max(
                max_cov_err,
                mat_max_diff(Fab_p, mat_mul(U, mat_mul(Fab, Uinv))),
            )
            for c in range(4):
                bianchi = mat_add(
                    mat_add(comm(D[a], comm(D[b], D[c])), comm(D[b], comm(D[c], D[a]))),
                    comm(D[c], comm(D[a], D[b])),
                )
                zero3 = [[0j] * 3 for _ in range(3)]
                max_bianchi_err = max(max_bianchi_err, mat_max_diff(bianchi, zero3))
    assert max_bianchi_err < 1e-13
    assert max_cov_err < 1e-12

    # 4. Check Lean module hygiene
    lean_file = (
        Path(__file__).resolve().parent.parent
        / "03_FORMALIZATION"
        / "D0"
        / "Spectral"
        / "KreinYangMillsCurvatureAction.lean"
    )
    lean_text = lean_file.read_text(encoding="utf-8")
    for forbidden in ("sorry", "admit", "native_decide"):
        assert forbidden not in lean_text, f"Forbidden token {forbidden} in {lean_file}"
    for line in lean_text.splitlines():
        assert not line.lstrip().startswith("axiom "), f"Custom axiom in {lean_file}"

    print(
        f"PASS KreinYangMillsCurvatureAction | "
        f"isigma_krein_sa={max_sa_err:.2e} | ym_trace_err={max_ym_err:.2e} | "
        f"bianchi_err={max_bianchi_err:.2e} | gauge_cov_err={max_cov_err:.2e}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
