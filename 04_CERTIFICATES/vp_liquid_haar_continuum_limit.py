#!/usr/bin/env python3
"""
Verification certificate: Condensed dyadic projective liquid-to-Haar continuum
limit on [0, 1], exact L/(2N) error bound, and liquid l^p scaling dichotomy.

Paired Lean 4.30 formalization:
  03_FORMALIZATION/D0/Condensed/LiquidHaarContinuumLimit.lean
"""

from __future__ import annotations

import math
from fractions import Fraction
from pathlib import Path


def main() -> int:
    # 1. Exact rational dyadic projective compatibility: (dyadicProj)_*(u_{2N}) = u_N
    for m in range(1, 7):
        N = 2**m
        u_fine = [Fraction(1, 2 * N) for _ in range(2 * N)]
        u_push = [u_fine[2 * k] + u_fine[2 * k + 1] for k in range(N)]
        u_coarse = [Fraction(1, N) for _ in range(N)]
        assert u_push == u_coarse

    # 2. Exact liquid l^p scaling law: ||u_N||_{l^p}^p = N^(1 - p)
    max_lp_err = 0.0
    for N in (4, 16, 64, 256):
        for p in (0.25, 0.5, 0.75, 1.0):
            weight = sum((1.0 / N) ** p for _ in range(N))
            expected = N ** (1.0 - p)
            max_lp_err = max(max_lp_err, abs(weight - expected) / expected)
            if p == 1.0:
                assert abs(weight - 1.0) < 1e-14
    assert max_lp_err < 1e-13

    # 3. Sharp L/(2N) Riemann-Haar error bound on Lipschitz observables
    # Test f1(x) = x (L = 1, exact integral = 1/2, achieves sharp bound 1/(2N)!)
    # Test f2(x) = sin(2*pi*x) + cos(pi*x) + x^2 (L <= 2*pi + pi + 2, exact integral = 1/3)
    max_ratio = 0.0
    for N in (8, 32, 128, 512, 2048):
        exp1 = sum((k / N) for k in range(N)) / N
        err1 = abs(exp1 - 0.5)
        bound1 = 1.0 / (2.0 * N)
        assert abs(err1 - bound1) < 1e-15  # sharpness witness!

        L2 = 3.0 * math.pi + 2.0
        exp2 = sum(
            math.sin(2.0 * math.pi * k / N) + math.cos(math.pi * k / N) + (k / N) ** 2
            for k in range(N)
        ) / N
        err2 = abs(exp2 - (1.0 / 3.0))
        bound2 = L2 / (2.0 * N)
        assert err2 <= bound2 + 1e-15
        max_ratio = max(max_ratio, err2 / bound2)

    # 4. Check Lean module hygiene
    lean_file = (
        Path(__file__).resolve().parent.parent
        / "03_FORMALIZATION"
        / "D0"
        / "Condensed"
        / "LiquidHaarContinuumLimit.lean"
    )
    lean_text = lean_file.read_text(encoding="utf-8")
    for forbidden in ("sorry", "admit", "native_decide"):
        assert forbidden not in lean_text, f"Forbidden token {forbidden} in {lean_file}"
    for line in lean_text.splitlines():
        assert not line.lstrip().startswith("axiom "), f"Custom axiom in {lean_file}"

    print(
        f"PASS LiquidHaarContinuumLimit | "
        f"dyadic_proj_exact=PASS | lp_scale_rel_err={max_lp_err:.2e} | "
        f"linear_sharp_err_eq_L_over_2N=PASS | trig_quad_err_ratio={max_ratio:.4f}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
