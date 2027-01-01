# External Reference Editions and Limits of Numerical Comparison

[WRK-D0-CALIBRATION-REFERENCES](https://github.com/gvakhrushev/d0_15/blob/a770ce058d77efc60a909856719687d672998095/00_WORK/tasks/WRK-D0-CALIBRATION-REFERENCES.md) · [Book 07, §07.7](../../01_BOOKS/BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#077-a-depth-proposal-and-its-newton-comparison) · [$\alpha$ passport](../passport_alpha.md) · [PMNS passport](../passport_pmns.md) · [SI calibration boundary](../../03_FORMALIZATION/D0/Bridge/SICalibrationBoundary.lean)

**Summary for the books.** On CODATA 2022 inputs, the depth proposal for $G$ passes the legacy $0.1\%$ relative window while sitting at $-28.46$ standard uncertainties of the CODATA reference value. Two historical comparisons of $\alpha^{-1}$ whose tolerance equals the shift between CODATA editions automatically pass for *every* number strictly between the two editions. Under normal neutrino mass ordering (NO), in each of the four NuFIT 6.0/6.1 variants one of the three $\sin^2\theta_{ij}$ values lies outside its univariate $1\sigma$ interval while all three lie inside their published $3\sigma$ intervals. None of these checks establishes joint statistical significance or theoretical necessity of the candidate formulas.

## Newton's Constant and the Inverse Fine-Structure Constant

The [reference table](codata.csv) records values from the NIST CODATA [2018](https://physics.nist.gov/cuu/Constants/ArchiveASCII/allascii_2018.txt) (released [20 May 2019](https://physics.nist.gov/cuu/Reference/history.html)) and [2022](https://physics.nist.gov/cuu/Constants/Table/allascii.txt) (released [20 May 2024](https://physics.nist.gov/cuu/Constants/bibliography.html)) ASCII releases:

| Edition | $m_e$ ($10^{-31}\text{ kg}$) | $G$ ($10^{-11}\text{ m}^3\text{ kg}^{-1}\text{ s}^{-2}$) | $\alpha^{-1}$ | Full ASCII table SHA-256 |
|---|---:|---:|---:|---|
| 2018 | 9.1093837015(28) | 6.67430(15) | 137.035999084(21) | `8c47c05db62c4d314a5244db51a47b4831616e55a8d357ced373a8620ff43be1` |
| 2022 | 9.1093837139(28) | 6.67430(15) | 137.035999177(21) | `77fb90e66c40db3e6eb16630bc9c88e4c7c8beddbe5e71be406f2f26e3f67e67` |

With exact SI constants $h = 6.62607015 \cdot 10^{-34}\text{ J}\cdot\text{s}$ and $c = 299792458\text{ m/s}$, $\varphi = (1 + \sqrt{5})/2$, and $\delta_0 = (\sqrt{5} - 2)/2$:
$$
D_L = 8\varphi^{99}(1 + \delta_0 / 13), \qquad
\ell_0 = \frac{h}{38 m_e c}, \qquad
G_* = \frac{c^3}{\hbar}\left(\frac{\ell_0}{D_L}\right)^2 = \frac{2\pi h c}{(38 m_e D_L)^2},
$$
giving on CODATA 2022 inputs $D_L \simeq 3.951771012846 \cdot 10^{21}$, $\ell_0 \simeq 6.385026935211 \cdot 10^{-14}\text{ m}$, and $\ell_0 / D_L \simeq 1.615738086659 \cdot 10^{-35}\text{ m}$. For $\alpha^{-1}$ (with `12/5` in radians):
$$
a_* = \alpha_*^{-1} = 359\varphi^{-2} - \varphi^{-5} + \varphi^{-17}\bigl(1 + \ln\varphi\,\sin(12/5)\bigr).
$$

[`check.py`](check.py) (using $359\varphi^{-2} - \varphi^{-5} = 726 - 364\varphi$, Machin's formula, and Taylor series) and [`independent.py`](independent.py) (90-digit Arb ball arithmetic, agreeing to $< 10^{-64}$ relative difference) verify:

| Quantity | Edition | Computed value | Relative offset $x_*/x_{\rm ref} - 1$ | Offset in $u_{\rm ref}$ units |
|---|---|---:|---:|---:|
| $G_*$ (SI) | 2018 | $6.67003132798594 \cdot 10^{-11}$ | $-6.39568496 \cdot 10^{-4}$ | $-28.45781$ |
| $G_*$ (SI) | 2022 | $6.67003130982700 \cdot 10^{-11}$ | $-6.39571217 \cdot 10^{-4}$ | $-28.45793$ |
| $a_*$ | 2018 | $137.03599915097946$ | $+4.88772724 \cdot 10^{-10}$ | $+3.18950$ |
| $a_*$ | 2022 | $137.03599915097946$ | $-1.89881065 \cdot 10^{-10}$ | $-1.23907$ |

Varying $m_e$ by $\pm 1 u(m_e)$ in 2022 moves $G_*$ only across $[6.67003130572660, \, 6.67003131392741] \cdot 10^{-11}\text{ SI}$ (`D0-BRIDGE-SI-CALIBRATION-BOUNDARY-001` records this calibration boundary). Comparing $1/a_*$ directly to published $\alpha$ rows flips the sign to $-3.25722\,u_{\rm ref}$ (2018) and $+1.28823\,u_{\rm ref}$ (2022).

## Discriminating Rule for the Next CODATA Edition

For any two historical editions $x < y$ with shift $r = y - x$, the intersection $(x - r, x + r) \cap (y - r, y + r)$ equals $(x, y)$, so *every* point $x + q r$ ($0 < q < 1$) passes both historical shift tests. Accordingly, `D0-ALPHA-MEASUREMENT-LIMIT-001` ([`vp_alpha_measurement_limit.py`](../../04_CERTIFICATES/vp_alpha_measurement_limit.py), [Issue #13](https://github.com/gvakhrushev/d0_15/issues/13)) pins a fixed future window on the next CODATA central value $a_{\rm next}$ of $\alpha^{-1}$:
$$
|a_{\rm next} - 137.035999151| < 0.000000093
\quad\Longleftrightarrow\quad
137.035999058 < a_{\rm next} < 137.035999244
$$
(strict inequalities; endpoints fail).

## Neutrino Mixing Angles (NuFIT 6.0 / 6.1 and JUNO)

Comparing the dimensionless candidates $s_{ij} = \sin^2\theta_{ij}$:
$$
s_{12} = \tfrac{1}{3} - 2\delta_0^2 = 0.3054692883\ldots, \qquad
s_{13} = \varphi^{-5} / 4 = 0.02254248594\ldots, \qquad
s_{23} = \tfrac{1}{2} + \delta_0 / 2 = 0.5590169944\ldots
$$
against [`nufit.csv`](nufit.csv) ([September 2024](https://www.nu-fit.org/node/294) and [November 2025](https://www.nu-fit.org/node/309) releases):

| NuFIT release & dataset | Outside $1\sigma$ (NO) | Published $1\sigma$ and $3\sigma$ intervals for that angle (NO) | Outside $1\sigma$ (IO) |
|---|---|---|---|
| [6.0, IC19 without SK](https://www.nu-fit.org/sites/default/files/v60.tbl-parameters.pdf#page=1) | $s_{13}$ | $0.02137\text{--}0.02249$ and $0.02023\text{--}0.02376$ | none |
| [6.0, IC24 with SK](https://www.nu-fit.org/sites/default/files/v60.tbl-parameters.pdf#page=1) | $s_{23}$ | $0.457\text{--}0.487$ and $0.435\text{--}0.585$ | none |
| [6.1, IC23 without SK](https://www.nu-fit.org/sites/default/files/v61.tbl-parameters.pdf#page=1) | $s_{23}$ | $0.456\text{--}0.487$ and $0.432\text{--}0.587$ | none |
| [6.1, IC24 with SK](https://www.nu-fit.org/sites/default/files/v61.tbl-parameters.pdf#page=1) | $s_{23}$ | $0.456\text{--}0.487$ and $0.435\text{--}0.584$ | none |

`D0-PMNS-DELTA0-NUFIT-001` evaluates NO (switching to IO post hoc is not permitted; the double-octant $\Delta\chi^2$ profile for $s_{23}$ places $s_{23}$ at $+5.236$ right-$1\sigma$ widths from the lower-octant minimum while remaining inside the published $3\sigma$ interval). Direct [JUNO solar measurements](juno.csv) under NO (overlapping event sets; the first sample is already included in [NuFIT 6.1](https://www.nu-fit.org/sites/default/files/v61.release-notes.pdf#page=2)):

| JUNO analysis | Data-taking span and livetime | $s_{12}$ | Signed offset ($\sigma$ units) |
|---|---|---|---:|
| [2511.14593v1, pp. 11, 14–15, 26](https://arxiv.org/pdf/2511.14593v1#page=15) | 26 Aug – 02 Nov 2025, 59.1 d | $0.3092 \pm 0.0087$ | $-0.429$ |
| [2609.37895v2, pp. 4, 9–10](https://arxiv.org/pdf/2609.37895v2#page=10) | 30 Aug 2025 – 18 May 2026, 207.2 d | $0.3036 \pm 0.0064$ | $+0.292$ |

## Git Commit Chronology

| Commit | File | Git blob SHA |
|---|---|---|
| [`03c4abbc4`](https://github.com/gvakhrushev/d0_15/commit/03c4abbc4bce7fa9dab61ff3ac062574856dec71) (2026-06-06) | `vp_single_section_gravity_completion.py` | `8cc715afc0f7d3c6280ce8f85d2f797c0ac22fb3` |
| [`b824b067d`](https://github.com/gvakhrushev/d0_15/commit/b824b067dec22bc293f270fe051a58573098212e) (2026-06-14) | `vp_pmns_delta0_nufit.py` | `f0282dca22a4255273616cd80c076629bb7cac88` |
| [`3f50304e6`](https://github.com/gvakhrushev/d0_15/commit/3f50304e641f8292171142f35a4a288299b9476a) (2026-06-17) | `passport_pmns.md` | `7483da63305cbb6da609be91d910002147766768` |
| [`fe4d00637`](https://github.com/gvakhrushev/d0_15/commit/fe4d006375420da6cbdf919f7a6766df001a1684) (2026-06-17) | `vp_seam_holonomy_alpha.py` | `3af333872d4ff2335074b3ca191d0efdd3f7ec8d` |
| [`fe4d00637`](https://github.com/gvakhrushev/d0_15/commit/fe4d006375420da6cbdf919f7a6766df001a1684) (2026-06-17) | `vp_alpha_measurement_limit.py` | `15247629bad74807f0cedb812117e611f082e455` |
| [`b048e7fc5`](https://github.com/gvakhrushev/d0_15/commit/b048e7fc532ed7c56f1599929d65c7d407865bcb) (2026-06-18) | `vp_alpha_measurement_limit.py` | `54ac53a87fca16b7a54beeae491cadeb1d41eabd` |

CODATA 2022 values and the first JUNO release (`2511.14593v1`, Nov 2025) predate the June 2026 commits, whereas the second JUNO release (`2609.37895v2`, Sep/Dec 2026) postdates the June 2026 `[0.300, 0.311]` window. [Archived audit controls](../../02_REGISTRY/audit_2026_12_29/inputs/controls.json) match all downstream consumers across `1cc7a6992`..`a770ce058`.

## Replay

Offline from the repository root with Python 3.11:

```bash
P=05_EXPERIMENTS/calibration_references
python3 -B "$P/check.py"
python3 -B "$P/test_calibration.py"
python3 -BOO "$P/test_calibration.py"
python3 -B 04_CERTIFICATES/vp_single_section_gravity_completion.py
python3 -B 04_CERTIFICATES/vp_seam_holonomy_alpha.py
python3 -B 04_CERTIFICATES/vp_alpha_measurement_limit.py
python3 -B 04_CERTIFICATES/vp_pmns_delta0_nufit.py
python3 -B 04_CERTIFICATES/vp_pmns_baseline_correction.py
python3 -B 04_CERTIFICATES/vp_si_calibration_boundary.py
```

Optional 90-digit Arb verification (`python-flint`) and synthetic next-CODATA threshold checks:

```bash
python3 -B "$P/independent.py"
python3 -B "$P/check.py" --future-inverse-alpha 137.035999059
python3 -B "$P/check.py" --future-inverse-alpha 137.035999058
```

(Exit code `0` for `137.035999059`, `1` for endpoint `137.035999058`, and `2` for malformed inputs such as passing $\alpha$ instead of $\alpha^{-1}$.)
