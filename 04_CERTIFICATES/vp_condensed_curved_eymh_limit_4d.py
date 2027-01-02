#!/usr/bin/env python3
"""Verification certificate for D0.Condensed.CondensedCurvedEYMHActionLimit4D.

Checks the full 4D curved shifted Euclidean EYMH spectral action integral
S_EYMH = ∫_{[0,1]^4} L_EYMH^E,sh(x) * w(x) dx on a concrete nontrivial field configuration
(R, F, v, phi) with curved volume density w(x) = 1 + 0.1*(x0 + x1 + x2 + x3),
verifying nonnegativity, exact explicit O(1/N) error bound, and monotone convergence.
"""

from __future__ import annotations

import math


def w_fn(x0: float, x1: float, x2: float, x3: float) -> float:
    return 1.0 + 0.1 * (x0 + x1 + x2 + x3)


def main() -> int:
    kappa_G = 0.05
    Lambda = 0.2
    lam = 0.15
    mu = 0.5

    # Explicit field bounds on [0, 1]^4:
    # R(x) = 1.0 + 0.2*x0 >= 0.4 = 2*Lambda
    # F01(x) = 0.3*x1, other F = 0
    # v0(x) = 0.2*x2, other v = 0
    # phi(x) = 0.8 + 0.1*x3
    M_R, L_R = 1.2, 0.2
    M_F, L_F = 0.3, 0.3
    M_v, L_v = 0.2, 0.2
    M_phi, L_phi = 0.9, 0.1
    M_w, L_w = 1.4, 0.1

    def L_eymh(x0: float, x1: float, x2: float, x3: float) -> float:
        R = 1.0 + 0.2 * x0
        F01 = 0.3 * x1
        v0 = 0.2 * x2
        phi = 0.8 + 0.1 * x3
        return (
            kappa_G * (R - 2.0 * Lambda)
            + F01 * F01
            + v0 * v0
            + (lam * phi ** 4 - mu ** 2 * phi ** 2 + mu ** 4 / (4.0 * lam))
        )

    # Exact closed-form integral on [0, 1]^4:
    # w(x) = 1 + 0.1*(x0+x1+x2+x3); each term depends on only one variable xi!
    # ∫ w(x) f(xi) dx = (1.3 * ∫_0^1 f(t) dt + 0.1 * ∫_0^1 t f(t) dt)
    def int_with_w_1d(f_int: float, tf_int: float) -> float:
        return 1.3 * f_int + 0.1 * tf_int

    # Term G: kappa_G*(0.6 + 0.2*x0)
    g0 = kappa_G * (0.6 + 0.1)
    g1 = kappa_G * (0.3 + 0.2 / 3.0)
    # Term F: 0.09 * x1^2
    f0 = 0.09 / 3.0
    f1 = 0.09 / 4.0
    # Term v: 0.04 * x2^2
    v0_i = 0.04 / 3.0
    v1_i = 0.04 / 4.0
    # Term V(phi) for phi(t) = 0.8 + 0.1*t: exact polynomial moments via antiderivative
    c_vac = mu ** 4 / (4.0 * lam)

    def poly_moment(power: int, weighted: bool) -> float:
        # ∫_0^1 (0.8 + 0.1*t)^power * (t if weighted else 1) dt
        # exact via substitution u = 0.8 + 0.1*t -> t = 10*(u - 0.8), dt = 10 du
        a, b = 0.8, 0.9
        if not weighted:
            return 10.0 * (b ** (power + 1) - a ** (power + 1)) / (power + 1)
        return 100.0 * (
            (b ** (power + 2) - a ** (power + 2)) / (power + 2)
            - 0.8 * (b ** (power + 1) - a ** (power + 1)) / (power + 1)
        )

    p0 = lam * poly_moment(4, False) - mu ** 2 * poly_moment(2, False) + c_vac
    p1 = lam * poly_moment(4, True) - mu ** 2 * poly_moment(2, True) + 0.5 * c_vac

    S_exact = (
        int_with_w_1d(g0, g1)
        + int_with_w_1d(f0, f1)
        + int_with_w_1d(v0_i, v1_i)
        + int_with_w_1d(p0, p1)
    )
    assert S_exact > 0.0

    # Formal Lean bounds eymhBoundM & eymhLipL:
    M_act = (
        abs(kappa_G) * (M_R + abs(2.0 * Lambda))
        + 6.0 * M_F ** 2
        + 4.0 * M_v ** 2
        + abs(lam) * (M_phi ** 2) ** 2
        + mu ** 2 * M_phi ** 2
        + abs(c_vac)
    )
    L_act = (
        abs(kappa_G) * L_R
        + 12.0 * M_F * L_F
        + 8.0 * M_v * L_v
        + 4.0 * abs(lam) * M_phi ** 3 * L_phi
        + 2.0 * mu ** 2 * M_phi * L_phi
    )

    prev_err = float("inf")
    max_ratio = 0.0
    for N in (4, 8, 16):
        pts = [k / N for k in range(N)]
        acc = 0.0
        for x0 in pts:
            for x1 in pts:
                for x2 in pts:
                    for x3 in pts:
                        val = w_fn(x0, x1, x2, x3) * L_eymh(x0, x1, x2, x3)
                        assert val >= 0.0
                        acc += val
        S_N = acc / (N ** 4)
        err = abs(S_N - S_exact)
        bound = 2.0 * (M_w * L_act + M_act * L_w) / N
        assert err <= bound + 1e-12, f"N={N}: {err} > {bound}"
        assert err < prev_err
        prev_err = err
        max_ratio = max(max_ratio, err / bound)

    print(f"PASS CndEYMH4D: S_exact={S_exact:.6f}, max_ratio={max_ratio:.5f}, last_err={prev_err:.2e}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
