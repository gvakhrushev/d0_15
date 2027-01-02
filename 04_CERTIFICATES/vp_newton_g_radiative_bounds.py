#!/usr/bin/env python3
"""Quantitative radiative-scale exclusion certificate for the -28.46 sigma Newton G anomaly.

Verifies without post-hoc fitting:
1. Fractional deficit (G_CODATA2022 - G_D0) / G_CODATA2022 = +6.395712e-4 +/- 2.247427e-5.
2. In units of 1-loop QED factor alpha/(4*pi): c = 1.1014 +/- 0.0387.
   Pure c = 1 (alpha/(4*pi) alone) is excluded at -2.62 sigma.
   Pure linear alpha/(8*pi) on ell_P (or m_e) is excluded at -2.63 sigma.
3. Standard low-energy fermion 1-loop running of M_P^2 is suppressed by
   (m_e / M_P)^2 ~ 1.75e-45, ruling out direct low-energy m_e running of G.
"""
import math

H = 6.62607015e-34
C = 299792458.0
ME = 9.1093837139e-31
HBAR = H / (2.0 * math.pi)
G_REF = 6.67430e-11
U_REF = 0.00015e-11
ALPHA = 1.0 / 137.035999177
PHI = (1.0 + math.sqrt(5.0)) / 2.0
DELTA0 = (math.sqrt(5.0) - 2.0) / 2.0
V13 = 13.0


def main():
    depth = 8.0 * (PHI ** 99) * (1.0 + DELTA0 / V13)
    ell0 = H / (38.0 * ME * C)
    ell_p = ell0 / depth
    g_d0 = (C ** 3) * (ell_p ** 2) / HBAR

    dG = (G_REF - g_d0) / G_REF
    uG = U_REF / G_REF
    dL = math.sqrt(G_REF / g_d0) - 1.0
    uL = 0.5 * uG

    qed_4pi = ALPHA / (4.0 * math.pi)
    qed_8pi = ALPHA / (8.0 * math.pi)
    c_4pi = dG / qed_4pi
    uc_4pi = uG / qed_4pi
    z_4pi = (qed_4pi - dG) / uG
    z_8pi = (qed_8pi - dL) / uL

    # Planck mass ratio suppression for standard 1-loop running of M_P^2 by m_e
    m_planck = math.sqrt(HBAR * C / G_REF)
    me_over_mp_sq = (ME / m_planck) ** 2

    assert -28.46 < (g_d0 - G_REF) / U_REF < -28.45
    assert 1.10 < c_4pi < 1.103
    assert 0.038 < uc_4pi < 0.040
    assert -2.65 < z_4pi < -2.60
    assert -2.65 < z_8pi < -2.60
    assert me_over_mp_sq < 1e-44

    print(
        f"PASS_NEWTON_G_RADIATIVE_BOUNDS "
        f"c_4pi={c_4pi:.4f}+/-{uc_4pi:.4f} z_alpha4pi={z_4pi:.2f} "
        f"z_alpha8pi={z_8pi:.2f} (me/mP)^2={me_over_mp_sq:.2e}"
    )


if __name__ == "__main__":
    main()
