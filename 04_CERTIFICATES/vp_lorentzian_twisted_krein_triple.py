#!/usr/bin/env python3
"""
Verification certificate: 4D Lorentzian twisted spectral triple & K-morphism
signature change on Krein space (grounded in Nieuviarts arXiv:2502.18105v3
and indefinite real even spectral triples arXiv:2010.04960v3).

Paired Lean 4.30 formalization:
  03_FORMALIZATION/D0/Spectral/LorentzianTwistedKreinTriple.lean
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


def eye4() -> list[list[complex]]:
    return [[1.0 + 0j if i == j else 0j for j in range(4)] for i in range(4)]


def random_m4c(rng: random.Random) -> list[list[complex]]:
    return [
        [complex(rng.uniform(-2, 2), rng.uniform(-2, 2)) for _ in range(4)]
        for _ in range(4)
    ]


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
    eta = [1.0, -1.0, -1.0, -1.0]
    I4 = eye4()

    # 1. Verify Euclidean Clifford algebra & Hermiticity
    max_e_err = 0.0
    for mu in range(4):
        max_e_err = max(max_e_err, mat_max_diff(mat_dag(gamma_e[mu]), gamma_e[mu]))
        for nu in range(4):
            ac = mat_add(mat_mul(gamma_e[mu], gamma_e[nu]), mat_mul(gamma_e[nu], gamma_e[mu]))
            rhs = mat_scale(2.0 if mu == nu else 0.0, I4)
            max_e_err = max(max_e_err, mat_max_diff(ac, rhs))
    assert max_e_err < 1e-14

    # 2. Krein fundamental symmetry K = gamma_E^0 & Krein adjoint T^x = K T^dag K
    K = gamma_e[0]
    assert mat_max_diff(mat_mul(K, K), I4) < 1e-14
    assert mat_max_diff(mat_dag(K), K) < 1e-14

    def krein_adj(T: list[list[complex]]) -> list[list[complex]]:
        return mat_mul(K, mat_mul(mat_dag(T), K))

    # 3. Lorentzian K-morphism signature-changed Dirac matrices
    gamma_l = [gamma_e[0]] + [mat_scale(1j, gamma_e[j]) for j in (1, 2, 3)]

    max_l_cliff_err = 0.0
    max_krein_sa_err = 0.0
    max_dual_tr_err = 0.0
    for mu in range(4):
        max_krein_sa_err = max(max_krein_sa_err, mat_max_diff(krein_adj(gamma_l[mu]), gamma_l[mu]))
        for nu in range(4):
            ac = mat_add(mat_mul(gamma_l[mu], gamma_l[nu]), mat_mul(gamma_l[nu], gamma_l[mu]))
            rhs = mat_scale(2.0 * eta[mu] if mu == nu else 0.0, I4)
            max_l_cliff_err = max(max_l_cliff_err, mat_max_diff(ac, rhs))
            tr_lor = mat_trace(mat_mul(gamma_l[mu], gamma_l[nu]))
            tr_euc = mat_trace(mat_mul(mat_dag(gamma_l[mu]), gamma_l[nu]))
            exp_lor = 4.0 * eta[mu] if mu == nu else 0.0
            exp_euc = 4.0 if mu == nu else 0.0
            max_dual_tr_err = max(max_dual_tr_err, abs(tr_lor - exp_lor), abs(tr_euc - exp_euc))

    assert max_l_cliff_err < 1e-14
    assert max_krein_sa_err < 1e-14
    assert max_dual_tr_err < 1e-14

    # 4. Twisted Leibniz rule & inner K-twist commutator equivalence on random 4x4 matrices
    rng = random.Random(20250218)
    max_twist_err = 0.0
    for _ in range(25):
        D = random_m4c(rng)
        a = random_m4c(rng)
        b = random_m4c(rng)
        # Krein adjoint involutivity & anti-multiplicativity
        max_twist_err = max(max_twist_err, mat_max_diff(krein_adj(krein_adj(a)), a))
        max_twist_err = max(
            max_twist_err,
            mat_max_diff(krein_adj(mat_mul(a, b)), mat_mul(krein_adj(b), krein_adj(a))),
        )
        # Inner twist rho_K(x) = K x K
        def rho(x: list[list[complex]]) -> list[list[complex]]:
            return mat_mul(K, mat_mul(x, K))

        def tcomm(x: list[list[complex]]) -> list[list[complex]]:
            return mat_sub(mat_mul(D, x), mat_mul(rho(x), D))

        # Twisted Leibniz: [D, ab]_rho = [D, a]_rho b + rho(a) [D, b]_rho
        lhs_leib = tcomm(mat_mul(a, b))
        rhs_leib = mat_add(mat_mul(tcomm(a), b), mat_mul(rho(a), tcomm(b)))
        max_twist_err = max(max_twist_err, mat_max_diff(lhs_leib, rhs_leib))

        # Inner K-twist intertwining: K [D, a]_{rho_K} = [K D, a]
        KD = mat_mul(K, D)
        lhs_int = mat_mul(K, tcomm(a))
        rhs_int = mat_sub(mat_mul(KD, a), mat_mul(a, KD))
        max_twist_err = max(max_twist_err, mat_max_diff(lhs_int, rhs_int))

    assert max_twist_err < 1e-12, f"Twisted commutator residual too large: {max_twist_err}"

    # 5. Check paired Lean module hygiene
    lean_file = (
        Path(__file__).resolve().parent.parent
        / "03_FORMALIZATION"
        / "D0"
        / "Spectral"
        / "LorentzianTwistedKreinTriple.lean"
    )
    lean_text = lean_file.read_text(encoding="utf-8")
    for forbidden in ("sorry", "admit", "native_decide"):
        assert forbidden not in lean_text, f"Forbidden token {forbidden} in {lean_file}"
    for line in lean_text.splitlines():
        assert not line.lstrip().startswith("axiom "), f"Custom axiom in {lean_file}"

    print(
        f"PASS LorentzianTwistedKreinTriple | "
        f"cliff_euc={max_e_err:.2e} | cliff_mink={max_l_cliff_err:.2e} | "
        f"krein_sa={max_krein_sa_err:.2e} | dual_tr={max_dual_tr_err:.2e} | "
        f"twist_leibniz_intertwine={max_twist_err:.2e}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
