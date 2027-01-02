#!/usr/bin/env python3
"""
Verification certificate: 4D torus condensed liquid-to-Haar continuum limit
on [0, 1]^4 with sharp 2*L/N bound and 4D liquid l^p scaling N^(4*(1-p)).

Paired Lean 4.30 formalization:
  03_FORMALIZATION/D0/Condensed/LiquidHaarContinuumLimit4D.lean
"""

from __future__ import annotations

import math
from pathlib import Path


def main() -> int:
    # 1. Verify 4D liquid l^p tensor scaling: ||u_N^{otimes 4}||_{l^p}^p = N^(4*(1 - p))
    max_lp_err = 0.0
    for N in (2, 4, 8):
        for p in (0.25, 0.5, 0.75, 1.0):
            weight = (N**4) * ((1.0 / (N**4)) ** p)
            expected = N ** (4.0 * (1.0 - p))
            max_lp_err = max(max_lp_err, abs(weight - expected) / expected)
            if p == 1.0:
                assert abs(weight - 1.0) < 1e-14
    assert max_lp_err < 1e-13

    # 2. Sharpness witness: F(x0,x1,x2,x3) = x0 + x1 + x2 + x3 (CoordLipschitz4D with L = 1)
    # Exact 4D Haar integral = 4 * (1/2) = 2.0
    # Discrete 4D uniform expectation = 4 * ((N-1)/(2N)) = 2 - 2/N -> exact error = 2*L/N!
    for N in (2, 4, 8, 12):
        total = 0.0
        for k0 in range(N):
            x0 = k0 / N
            for k1 in range(N):
                x1 = k1 / N
                for k2 in range(N):
                    x2 = k2 / N
                    for k3 in range(N):
                        total += x0 + x1 + x2 + (k3 / N)
        exp4 = total / (N**4)
        err = abs(exp4 - 2.0)
        bound = 2.0 / N
        assert abs(err - bound) < 1e-13, f"Sharpness failed at N={N}: err={err}, bound={bound}"

    # 3. Non-separable 4D observable: F(x) = cos(pi*(x0+x1)/2) * sin(pi*x2) + x3^2
    # Coordinatewise Lipschitz bound L <= max(pi/2, pi, 2) = pi
    L_ns = math.pi
    # Exact integral:
    # int_0^1 int_0^1 cos(pi(x0+x1)/2) dx0 dx1 = (2/pi)*int_0^1 (sin(pi(1+x1)/2)-sin(pi*x1/2)) dx1
    # = (2/pi) * (2/pi) * (1 - 0 - (1 - 0))? Wait: let's compute analytically:
    # Re( (int_0^1 e^{i pi x / 2} dx)^2 ) = Re( ((i - 1)/(i pi / 2))^2 ) = (4/pi^2) Re((1+i)^2) = 0!
    # Wait: (i-1)/i = 1+i, (1+i)^2 = 2i -> Re = 0! So int = 0 * (2/pi) + 1/3 = 1/3!
    exact_ns = 1.0 / 3.0
    max_ratio = 0.0
    for N in (4, 8, 12):
        total = 0.0
        for k0 in range(N):
            x0 = k0 / N
            for k1 in range(N):
                x1 = k1 / N
                c01 = math.cos(0.5 * math.pi * (x0 + x1))
                for k2 in range(N):
                    s2 = math.sin(math.pi * (k2 / N))
                    for k3 in range(N):
                        total += c01 * s2 + (k3 / N) ** 2
        exp4 = total / (N**4)
        err = abs(exp4 - exact_ns)
        bound = 2.0 * L_ns / N
        assert err <= bound + 1e-14
        max_ratio = max(max_ratio, err / bound)

    # 4. Check Lean module hygiene
    lean_file = (
        Path(__file__).resolve().parent.parent
        / "03_FORMALIZATION"
        / "D0"
        / "Condensed"
        / "LiquidHaarContinuumLimit4D.lean"
    )
    lean_text = lean_file.read_text(encoding="utf-8")
    for forbidden in ("sorry", "admit", "native_decide"):
        assert forbidden not in lean_text, f"Forbidden token {forbidden} in {lean_file}"
    for line in lean_text.splitlines():
        assert not line.lstrip().startswith("axiom "), f"Custom axiom in {lean_file}"

    print(
        f"PASS LiquidHaarContinuumLimit4D | "
        f"lp4d_scale_rel_err={max_lp_err:.2e} | "
        f"linear4d_sharp_err_eq_2L_over_N=PASS | nonsep4d_ratio={max_ratio:.4f}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
