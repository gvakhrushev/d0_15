#!/usr/bin/env python3
"""Step 3 Certificate: Quantitative Audit of the -28.46 sigma Newton's Constant G Anomaly.

Audits the exact tree-level depth formula in BOOK_07 §07.7 against CODATA 2022 without
post-hoc fitting:
- G_D0 = 6.67003130982696e-11 vs G_CODATA2022 = 6.67430(15)e-11
- Fractional deficit in G: dG/G = -6.39571e-4 (-28.458 sigma)
- Equivalent fractional deficit in ell_P (or D_L): dell_P/ell_P = -3.19837e-4
- Compares magnitude against 1-loop QED radiative scales (alpha/(2*pi), alpha/(4*pi),
  alpha/(8*pi)) and next-order depth expansion (delta0/V13)^2, establishing that:
  (1) Interpreted as an exact all-orders formula, tree-level §07.7 is falsified at 28.46 sigma.
  (2) As a leading-order (0.064%) approximation, the deficit sits directly at the 1-loop
      electromagnetic radiative scale O(alpha/(4*pi)) ~ 5.81e-4 (and O(alpha/(8*pi)) ~ 2.90e-4
      for the linear length/mass scale ell_0 ~ 1/m_e).
"""
import math

from vp_phi99_depth_forcing import V9, V11, V13

H = 6.62607015e-34
C = 299792458.0
ME = 9.1093837139e-31
HBAR = H / (2 * math.pi)
G_REF = 6.67430e-11
U_REF = 0.00015e-11
ALPHA_INV_CODATA2022 = 137.035999177
ALPHA = 1.0 / ALPHA_INV_CODATA2022

PHI = (1.0 + math.sqrt(5.0)) / 2.0
DELTA0 = (math.sqrt(5.0) - 2.0) / 2.0
OMEGA8 = 8.0


def main():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled.")

    exponent = V9 * V11
    assert exponent == 99
    depth = OMEGA8 * (PHI ** exponent) * (1.0 + DELTA0 / V13)
    ell0 = H / (38.0 * ME * C)
    ell_p = ell0 / depth
    g_d0 = (C ** 3) * (ell_p ** 2) / HBAR

    rel_g = (g_d0 - G_REF) / G_REF
    sigma_g = (g_d0 - G_REF) / U_REF
    rel_len = math.sqrt(g_d0 / G_REF) - 1.0

    # Benchmark physical radiative & higher-order scales (no fitting)
    qed_2pi = ALPHA / (2.0 * math.pi)   # Schwinger 1-loop magnetic scale ~1.161e-3
    qed_4pi = ALPHA / (4.0 * math.pi)   # 1-loop loop factor ~5.807e-4
    qed_8pi = ALPHA / (8.0 * math.pi)   # half-loop linear mass/length scale ~2.904e-4
    depth_2nd = (DELTA0 / V13) ** 2     # next-order (delta0/V13)^2 ~8.24e-5

    assert math.isclose(g_d0, 6.67003130982696e-11, rel_tol=1e-12)
    assert -6.40e-4 < rel_g < -6.39e-4
    assert -28.46 < sigma_g < -28.45
    assert -3.20e-4 < rel_len < -3.19e-4

    # Diagnostic order-of-magnitude checks
    ratio_g_to_4pi = abs(rel_g) / qed_4pi
    ratio_len_to_8pi = abs(rel_len) / qed_8pi
    assert 1.05 < ratio_g_to_4pi < 1.15, f"Unexpected ratio {ratio_g_to_4pi}"
    assert 1.05 < ratio_len_to_8pi < 1.15, f"Unexpected ratio {ratio_len_to_8pi}"
    assert abs(rel_g) > 5.0 * depth_2nd  # too large for a single (delta0/V13)^2 term alone

    print(f"G_D0={g_d0:.12e}  G_CODATA2022={G_REF:.5e}  sigma={sigma_g:.3f}")
    print(f"rel_G={rel_g:.6e}  rel_ellP={rel_len:.6e}")
    print(f"alpha/(4pi)={qed_4pi:.6e} (|rel_G|/(alpha/4pi)={ratio_g_to_4pi:.4f})")
    print(f"alpha/(8pi)={qed_8pi:.6e} (|rel_ellP|/(alpha/8pi)={ratio_len_to_8pi:.4f})")
    print(f"(delta0/V13)^2={depth_2nd:.6e}")
    print("PASS_STEP3_NEWTON_G_ANOMALY_AUDIT")


if __name__ == "__main__":
    main()
