# Audit of the $-28.46\sigma$ Newton's Constant $G$ Anomaly (`BOOK_07` §07.7)

This audit evaluates the discrepancy between the tree-level depth formula for Newton's constant $G$ in [BOOK_07 §07.7](../01_BOOKS/BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#077-a-depth-proposal-and-its-newton-comparison) and the CODATA 2022 reference value without introducing any post-hoc fit parameters.

## 1. Exact Tree-Level Discrepancy

From [vp_single_section_gravity_completion.py](../04_CERTIFICATES/vp_single_section_gravity_completion.py) and [vp_step3_newton_g_anomaly_audit.py](../04_CERTIFICATES/vp_step3_newton_g_anomaly_audit.py):

$$
D_L = 8\,\varphi^{99}\left(1 + \frac{\delta_0}{V_{13}}\right), \qquad
\ell_0 = \frac{h}{38\,m_e\,c}, \qquad
\ell_P = \frac{\ell_0}{D_L}, \qquad
G^{\mathrm{D0}} = \frac{c^3 \ell_P^2}{\hbar}.
$$

| Quantity | Value |
| --- | ---: |
| Tree-level $G^{\mathrm{D0}}$ | $6.67003131 \times 10^{-11}\ \mathrm{m^3\,kg^{-1}\,s^{-2}}$ |
| CODATA 2022 $G_{\mathrm{ref}}$ | $6.67430(15) \times 10^{-11}\ \mathrm{m^3\,kg^{-1}\,s^{-2}}$ |
| Absolute deviation $\Delta G$ | $-4.26869 \times 10^{-14}\ \mathrm{m^3\,kg^{-1}\,s^{-2}}$ |
| Significance $(\Delta G)/u_{\mathrm{ref}}$ | **$-28.458\sigma$** |
| Relative deficit $\Delta G / G_{\mathrm{ref}}$ | **$-6.39571 \times 10^{-4}$** ($-0.06396\%$) |
| Equivalent linear deficit $\Delta \ell_P / \ell_{P,\mathrm{ref}}$ | **$-3.19837 \times 10^{-4}$** ($-0.03198\%$) |

## 2. Comparison Against Physical Scales (No Fitting)

Because $G^{\mathrm{D0}} \propto \ell_0^2 / D_L^2 \propto m_e^{-2} D_L^{-2}$, any unmodeled relative shift of $+3.198 \times 10^{-4}$ in the bare-to-dressed electron mass calibration $m_e$ or $-3.198 \times 10^{-4}$ in the depth multiplier $D_L$ shifts $G$ by the full $28.46\sigma$. Comparing against standard physical scales:

| Benchmark scale | Magnitude | Ratio to $|\Delta G / G_{\mathrm{ref}}|$ or $|\Delta \ell_P / \ell_P|$ |
| --- | ---: | --- |
| 1-loop QED loop factor $\alpha / (4\pi)$ | $5.80705 \times 10^{-4}$ | $|\Delta G / G| / (\alpha / 4\pi) \approx 1.1014$ |
| Linear 1-loop factor $\alpha / (8\pi)$ | $2.90352 \times 10^{-4}$ | $|\Delta \ell_P / \ell_P| / (\alpha / 8\pi) \approx 1.1015$ |
| Schwinger scale $\alpha / (2\pi)$ | $1.16141 \times 10^{-3}$ | $|\Delta G / G| / (\alpha / 2\pi) \approx 0.5507$ |
| Next-order depth term $(\delta_0 / V_{13})^2$ | $8.24 \times 10^{-5}$ | $7.76\times$ too small alone (if coefficient is $O(1)$) |

## 3. Honest Epistemic Verdict

1. **If interpreted as an exact all-orders formula**, the §07.7 depth proposal is **strictly falsified at $-28.46\sigma$** by CODATA 2022.
2. **If interpreted as a leading-order (tree-level) calibration**, the $-6.396 \times 10^{-4}$ deficit sits directly at the 1-loop electromagnetic radiative scale $O(\alpha / (4\pi)) \approx 5.81 \times 10^{-4}$ (corresponding to an $O(\alpha / (8\pi))$ radiative dressing of the electron mass scale $m_e$ entering $\ell_0 = h/(38 m_e c)$).
3. **Required derivation (open)**: No ad-hoc radiative prefactor is added to `BOOK_07` or `STATUS_BOARD.md`. Closing this gap requires deriving the exact 1-loop running/dressing coefficient of $m_e$ (or the spectral action $a_2$ renormalization) directly from the D0 action and verifying whether the predicted coefficient matches $1.101 \times \alpha/(4\pi)$ to within $1\sigma$ ($\pm 2.25 \times 10^{-5}$).
