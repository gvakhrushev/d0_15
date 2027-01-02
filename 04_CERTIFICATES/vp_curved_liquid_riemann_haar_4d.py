#!/usr/bin/env python3
"""Verification certificate for D0.Condensed.CurvedLiquidRiemannHaar4D.

Checks:
1. Curved 4D volume weight w(x) = 1 + 0.2*(x0 + x1 + x2 + x3) (modeling √|det g| >= 1 > 0)
   and observable F(x) = cos(x0)*sin(x1) + 0.5*x2*x3 on [0, 1]^4.
2. Exact unnormalized bound: |μ_N^w(F) - ∫ w F| <= 2*(M_w*L_F + M_F*L_w)/N.
3. Exact normalized Riemannian quotient bound:
   |μ_N^w(F)/μ_N^w(1) - (∫ w F)/(∫ w)| <= 2*(M_w*L_F + 2*M_F*L_w)/(w_min * N).
4. Monotone O(1/N) continuum convergence as N = 4, 8, 16.
"""

from __future__ import annotations

import math


def w_fn(x0: float, x1: float, x2: float, x3: float) -> float:
    return 1.0 + 0.2 * (x0 + x1 + x2 + x3)


def f_fn(x0: float, x1: float, x2: float, x3: float) -> float:
    return math.cos(x0) * math.sin(x1) + 0.5 * x2 * x3


def exact_integrals() -> tuple[float, float, float]:
    # Exact analytical integrals on [0, 1]^4:
    # ∫ w = 1 + 0.2 * (0.5 * 4) = 1.4
    int_w = 1.4
    # ∫_0^1 cos(x) dx = sin(1), ∫_0^1 x cos(x) dx = cos(1) + sin(1) - 1
    c0 = math.sin(1.0)
    xc0 = math.cos(1.0) + math.sin(1.0) - 1.0
    # ∫_0^1 sin(x) dx = 1 - cos(1), ∫_0^1 x sin(x) dx = sin(1) - cos(1)
    s1 = 1.0 - math.cos(1.0)
    xs1 = math.sin(1.0) - math.cos(1.0)
    # Term 1: cos(x0)*sin(x1) * (1 + 0.2*(x0 + x1 + x2 + x3))
    # = (1 + 0.2*0.5 + 0.2*0.5)*c0*s1 + 0.2*xc0*s1 + 0.2*c0*xs1
    t1 = 1.2 * c0 * s1 + 0.2 * xc0 * s1 + 0.2 * c0 * xs1
    # Term 2: 0.5*x2*x3 * (1 + 0.2*(x0 + x1 + x2 + x3))
    # ∫ x2*x3 = 1/4, ∫ x2^2*x3 = 1/6, ∫ x2*x3^2 = 1/6
    t2 = 0.5 * (1.2 * 0.25 + 0.2 * (1.0 / 6.0) + 0.2 * (1.0 / 6.0))
    int_wf = t1 + t2
    return int_wf, int_w, int_wf / int_w


def main() -> int:
    int_wf, int_w, norm_exact = exact_integrals()

    # Conservative global bounds on [0, 1]^4:
    w_min = 1.0
    M_w = 1.8
    L_w = 0.2
    M_f = 1.5
    L_f = 1.0

    max_unnorm_ratio = 0.0
    max_norm_ratio = 0.0
    prev_err = float("inf")

    for N in (4, 8, 16):
        pts = [k / N for k in range(N)]
        sum_w = 0.0
        sum_wf = 0.0
        for x0 in pts:
            for x1 in pts:
                for x2 in pts:
                    for x3 in pts:
                        wv = w_fn(x0, x1, x2, x3)
                        fv = f_fn(x0, x1, x2, x3)
                        sum_w += wv
                        sum_wf += wv * fv
        n4 = float(N ** 4)
        mu_w = sum_w / n4
        mu_wf = sum_wf / n4
        norm_N = mu_wf / mu_w

        assert mu_w >= w_min - 1e-12
        err_unnorm = abs(mu_wf - int_wf)
        bound_unnorm = 2.0 * (M_w * L_f + M_f * L_w) / N
        assert err_unnorm <= bound_unnorm + 1e-12, f"N={N}: {err_unnorm} > {bound_unnorm}"

        err_norm = abs(norm_N - norm_exact)
        bound_norm = 2.0 * (M_w * L_f + 2.0 * M_f * L_w) / (w_min * N)
        assert err_norm <= bound_norm + 1e-12, f"N={N}: {err_norm} > {bound_norm}"
        assert err_norm < prev_err, f"Non-monotone at N={N}: {err_norm} >= {prev_err}"
        prev_err = err_norm

        max_unnorm_ratio = max(max_unnorm_ratio, err_unnorm / bound_unnorm)
        max_norm_ratio = max(max_norm_ratio, err_norm / bound_norm)

    print(
        f"PASS CrvLiq4D: int_w={int_w:.4f}, norm_exact={norm_exact:.6f}, "
        f"unnorm_ratio={max_unnorm_ratio:.4f}, norm_ratio={max_norm_ratio:.4f}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
