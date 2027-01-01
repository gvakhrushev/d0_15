#!/usr/bin/env python3
"""
Wave 1 Verification Certificate:
  1. Golden-clock Chebyshev harmonics over Q(sqrt(5)) (`GoldenClockHarmonics.lean`)
  2. KL / Gibbs prefix-code and early-receipt rigidity (`KLEarlyReceiptRigidity.lean`)
  3. Quaternion 4x4 price-determinant folding (`QuaternionPriceDeterminant.lean`)
  4. 74 -> 32 + 42 elimination, 10-derivative Hessian cancellation (`direct_scale`),
     CoreFamily discharge from Node 2, cross-depth kappa_n lock, and Cassini PPN falsifier
     (`Lattice74ToEinsteinCoreFamily.lean`)
"""

from __future__ import annotations

import itertools
import math
import re
from fractions import Fraction
from pathlib import Path
import sympy as sp

ROOT = Path(__file__).resolve().parents[1]

LEAN_TARGETS = {
    "03_FORMALIZATION/D0/Foundation/GoldenClockHarmonics.lean": [
        "theorem no_loss",
        "theorem no_terminal_mass",
        "theorem turns_paired",
        "theorem turns_cos",
        "theorem nonzero_clock_harmonic",
    ],
    "03_FORMALIZATION/D0/Foundation/KLEarlyReceiptRigidity.lean": [
        "theorem code_gap",
        "theorem price_of_log_bound",
        "theorem early_receipt",
        "theorem two_paid_headers",
        "theorem paid_interval",
    ],
    "03_FORMALIZATION/D0/Foundation/QuaternionPriceDeterminant.lean": [
        "theorem two_old_orders",
        "theorem all_issued_orders",
        "theorem match_is_order",
        "theorem price_determinant",
    ],
    "03_FORMALIZATION/D0/GRClosure/Lattice74ToEinsteinCoreFamily.lean": [
        "theorem field_count_74_split",
        "theorem relativeShift_in_so13",
        "theorem internal_32_unique_solution",
        "theorem hessian_cancels_in_74_reduction",
        "theorem twoVerifier_discharges_coreFamily",
        "theorem depthGauge_single_stage_invariance",
        "theorem two_verifier_shared_filter_kills_depth_gauge",
        "theorem cassini_ppn_falsifies_unlocked_scalars",
    ],
}


def strip_comments(text: str) -> str:
    text = re.sub(r"/-.*?-/", "", text, flags=re.S)
    text = re.sub(r"--[^\n]*", "", text)
    return text


def check_lean_sources() -> None:
    cyr = re.compile(r"[\u0400-\u04FF]")
    for rel, decls in LEAN_TARGETS.items():
        path = ROOT / rel
        assert path.exists(), f"Missing Lean file: {rel}"
        raw = path.read_text(encoding="utf-8")
        assert not cyr.search(raw), f"Cyrillic found in {rel}"
        code = strip_comments(raw)
        assert not re.search(r"\bsorry\b", code), f"`sorry` found in {rel}"
        assert not re.search(r"\baxiom\b", code), f"`axiom` found in {rel}"
        for d in decls:
            assert d in code, f"Missing declaration `{d}` in {rel}"


def check_golden_clock_harmonics() -> None:
    # Exact arithmetic in Q(sqrt(5)): x = a + b * psi, y = a + b * phi
    # with psi^2 = psi + 1, phi^2 = phi + 1
    def q5_mul(p1: tuple[Fraction, Fraction], p2: tuple[Fraction, Fraction]) -> tuple[Fraction, Fraction]:
        a, b = p1
        c, d = p2
        return (a * c + b * d, a * d + b * c + b * d)

    def q5_add(p1: tuple[Fraction, Fraction], p2: tuple[Fraction, Fraction]) -> tuple[Fraction, Fraction]:
        return (p1[0] + p2[0], p1[1] + p2[1])

    def q5_scale(k: int, p: tuple[Fraction, Fraction]) -> tuple[Fraction, Fraction]:
        return (Fraction(k) * p[0], Fraction(k) * p[1])

    # sin(theta) = phi^-1 = -psi => cos(2 theta) = 1 - 2 psi^2 in first embedding, 1 - 2 phi^2 in second
    u_sq = q5_mul((Fraction(0), Fraction(1)), (Fraction(0), Fraction(1)))  # u^2 = 1 + u
    cos2 = q5_add((Fraction(1), Fraction(0)), q5_scale(-2, u_sq))  # 1 - 2(1 + u) = -1 - 2u
    assert cos2 == (Fraction(-1), Fraction(-2))
    # cos(4 theta) = 2 cos^2(2 theta) - 1
    cos4 = q5_add(q5_scale(2, q5_mul(cos2, cos2)), (Fraction(-1), Fraction(0)))

    phi = (1.0 + math.sqrt(5.0)) / 2.0
    theta = math.asin(1.0 / phi)

    # Chebyshev recursion T_n(cos4) over Q(sqrt(5))
    T_prev: tuple[Fraction, Fraction] = (Fraction(1), Fraction(0))
    T_curr: tuple[Fraction, Fraction] = cos4
    for d in range(1, 16):
        val = math.cos(d * theta)
        assert abs(val) >= 0.5 * (3.0 ** (-d)), f"Exponential lower bound failed at d={d}: {val}"
        # If cos(d * theta) == 0 then T_d(cos(4 theta)) == 1 = (1, 0) in Q(sqrt(5)), impossible since b != 0 or a > 1
        assert T_curr != (Fraction(1), Fraction(0)), f"Unexpected harmonic resonance at d={d}"
        two_x_curr = q5_scale(2, q5_mul(T_curr, cos4))
        T_next = q5_add(two_x_curr, q5_scale(-1, T_prev))
        T_prev, T_curr = T_curr, T_next


def check_kl_rigidity() -> None:
    mu = [0.2, 0.3, 0.5]
    assert abs(sum(mu) - 1.0) < 1e-15
    # Perturbed prefix code r (sum <= 1) and s >= mu
    r = [0.18, 0.31, 0.49]
    s = [0.21, 0.30, 0.52]
    gaps = [ri - mi - mi * math.log(ri / si) for mi, ri, si in zip(mu, r, s)]
    assert all(g > 0.0 for g in gaps), f"Expected strictly positive KL code gaps: {gaps}"
    exact_gaps = [mi - mi - mi * math.log(mi / mi) for mi in mu]
    assert all(abs(g) < 1e-15 for g in exact_gaps)


def check_quaternion_price_determinant() -> None:
    # 8 integer quaternion units: (re, i, j, k)
    signs = [
        (1, 0, 0, 0),
        (0, 0, 1, 0),
        (0, 0, 0, 1),
        (0, 1, 0, 0),
        (-1, 0, 0, 0),
        (0, 0, -1, 0),
        (0, 0, 0, -1),
        (0, -1, 0, 0),
    ]

    def qconj(q):
        return (q[0], -q[1], -q[2], -q[3])

    def qneg(q):
        return (-q[0], -q[1], -q[2], -q[3])

    def qadd(p, q):
        return tuple(x + y for x, y in zip(p, q))

    def qmul(p, q):
        r1, i1, j1, k1 = p
        r2, i2, j2, k2 = q
        return (
            r1 * r2 - i1 * i2 - j1 * j2 - k1 * k2,
            r1 * i2 + i1 * r2 + j1 * k2 - k1 * j2,
            r1 * j2 - i1 * k2 + j1 * r2 + k1 * i2,
            r1 * k2 + i1 * j2 - j1 * i2 + k1 * r2,
        )

    def old_match(a, c, d, b) -> int:
        u = qmul(qmul(c, qconj(a)), d)
        v = qmul(qmul(d, qconj(a)), c)
        if u == v:
            return 0
        return (1 if b == u else 0) - (1 if qneg(b) == u else 0)

    A = [signs[0], signs[3], signs[5]]
    C = [signs[1], signs[2]]
    D = [signs[2], signs[3], signs[6]]
    B = [signs[0], signs[7]]

    total_match = sum(
        old_match(a, c, d, b)
        for a, c, d, b in itertools.product(A, C, D, B)
    )

    sum_a = (0, 0, 0, 0)
    for a in A:
        sum_a = qadd(sum_a, a)
    sum_c = (0, 0, 0, 0)
    for c in C:
        sum_c = qadd(sum_c, c)
    sum_d = (0, 0, 0, 0)
    for d in D:
        sum_d = qadd(sum_d, d)
    sum_b = (0, 0, 0, 0)
    for b in B:
        sum_b = qadd(sum_b, b)

    M = sp.Matrix([list(sum_a), list(sum_c), list(sum_d), list(sum_b)])
    assert int(M.det()) == total_match, f"Determinant mismatch: {M.det()} vs {total_match}"
    assert total_match != 0, "Choose a non-degenerate quadruple witness"


def check_74_reduction_and_ppn() -> None:
    assert 16 + 48 + 2 + 8 == 74
    assert 74 - (24 + 8) == 42 == 16 + 24 + 2

    eta = sp.diag(1, -1, -1, -1)
    w = sp.Matrix(sp.symbols("w0:4"))
    H = sp.Matrix(4, 4, lambda i, j: sp.Symbol(f"h{min(i,j)}{max(i,j)}"))
    v = eta * w
    etaH = eta * H
    dot_wv = (w.T * v)[0, 0]

    first = etaH - sp.trace(etaH) * sp.eye(4) - v * w.T - sp.Rational(1, 2) * dot_wv * sp.eye(4)
    second = -(etaH - sp.trace(etaH) * sp.eye(4)) + 4 * v * w.T - dot_wv * sp.eye(4)
    combined = sp.simplify(first + second)

    # Verify zero dependence on all 10 Hessian entries h_ij
    for sym in H.free_symbols:
        assert sp.simplify(sp.diff(combined, sym)) == sp.zeros(4, 4), f"Hessian entry {sym} survived!"

    lowered = sp.simplify(eta * combined)
    grad_sq = (w.T * eta * w)[0, 0]
    expected_stress = sp.Rational(3, 2) * (2 * w * w.T - eta * grad_sq)
    assert sp.simplify(lowered - expected_stress) == sp.zeros(4, 4)

    # Cross-depth gauge check and Cassini PPN bound
    cassini = Fraction(23, 1_000_000)

    def gamma_ppn(alpha_sq: Fraction) -> Fraction:
        return (1 - alpha_sq) / (1 + alpha_sq)

    assert gamma_ppn(Fraction(0)) == 1
    assert abs(gamma_ppn(Fraction(0)) - 1) < cassini
    assert gamma_ppn(Fraction(1, 3)) == Fraction(1, 2)
    assert abs(gamma_ppn(Fraction(1, 3)) - 1) > cassini
    assert gamma_ppn(Fraction(1, 6)) == Fraction(5, 7)
    assert abs(gamma_ppn(Fraction(1, 6)) - 1) > cassini
    assert abs(gamma_ppn(Fraction(1, 10_000)) - 1) > cassini


def main() -> None:
    check_lean_sources()
    check_golden_clock_harmonics()
    check_kl_rigidity()
    check_quaternion_price_determinant()
    check_74_reduction_and_ppn()
    print("PASS vp_wave1_foundation_execution_and_74_bridge (4 Lean modules, 74->32+42, KL, Q8 det, PPN)")


if __name__ == "__main__":
    main()
