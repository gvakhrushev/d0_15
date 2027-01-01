# Core13: Joint Mass Perturbations and Exact Cell Boundaries

**Conclusion for §04.T.** In exact arithmetic, varying any single one of the twelve masses across its entire published PDG uncertainty interval keeps both circle-radius ratios strictly inside the acceptance window $(0.5, 1.5)$. When simultaneous perturbations are permitted, shifting $b$ by $+1\text{ MeV}$ and $d$ by $-0.05\text{ MeV}$ (well inside their joint uncertainty box and inside the unit normalized $\ell_2$ error ball) drops $v$ below $0.24$, below the lower threshold $0.5$. This refutes universal joint-box and unit-ball robustness of the diagnostic while leaving the standalone geometric theorem [`D0-TORUS-CORE13-GEOMETRY-001`](../../../03_FORMALIZATION/D0/Geometry/TorusCore13GeometryOrigin.lean) and [Book 04, §04.T](../../../01_BOOKS/BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#04t-toruscore13-matter-integration-boundary) intact.

The [task brief](https://github.com/gvakhrushev/d0_15/blob/6837b603ec6e346173aa1b5361c7a2d5e236283e/00_WORK/tasks/WRK-D0-CORE13-JOINT-ERRORS.md) audits the empirical diagnostic [`vp_core13_shell_geometry_passport.py`](../../../04_CERTIFICATES/vp_core13_shell_geometry_passport.py) (`D0-PASSPORT-CORE13-001`).

## Replay

From the repository root with [project dependencies](../../../requirements.txt) (NumPy and `python-flint`):

```sh
P=05_EXPERIMENTS/PDG/core13_bounds
python3 -B 04_CERTIFICATES/vp_core13_shell_geometry_passport.py
python3 -I -B "$P/check.py"
python3 -I -B "$P/check.py" --json
python3 -I -B "$P/test_check.py"
```

The [audit snapshot](https://github.com/gvakhrushev/d0_15/commit/1cc7a6992de75eafaacb1e1072604421b3f9aca2) and [execution base](https://github.com/gvakhrushev/d0_15/commit/6837b603ec6e346173aa1b5361c7a2d5e236283e) match across both registry rows, the geometry module, passport, [manifest](../pdg_dataset_manifest.json), [2025 mass table](../data/mass_width_2025.mcd#L44-L56), and [protocol](../core13_geometry_protocol.json), reusing the [exact value ordering](../coverage/exact_grid.py) from [PR #585](https://github.com/gvakhrushev/d0_15/pull/585). [Five SHA-256 hashes](passport.py) are verified offline prior to parsing, cross-checking the [initial audit](../../../02_REGISTRY/audit_2026_12_29/data.md), [interval bounds](../../../02_REGISTRY/audit_2026_12_29/inputs/core13_interval.json), and [label-permutation control](../../../02_REGISTRY/audit_2026_12_29/inputs/core13_rank_exact.py) with fixed labels.

## Four Corners of the $(b, d)$ Perturbation Experiment

| $b$ (MeV) | $d$ (MeV) | Selected $|n|$ for $b$ and $d$ | $u$ | $v$ | Outcome |
|---:|---:|---|---:|---:|---|
| 4183 | 4.70 | 0 and 2 | 1.069452207 | 0.973254723 | Pass |
| 4184 | 4.70 | 16 and 2 | 1.122248204 | 1.126419695 | Pass |
| 4183 | 4.65 | 0 and 11 | 1.075145099 | 1.202269463 | Pass |
| 4184 | 4.65 | 16 and 11 | 1.101815513 | 0.238062409 | Fail |

The [compact witness](witness.json) records the three fitted radii to $10^{-9}$ tolerance. Under the joint shift, $R_C$ drops from $17.06172$ to $4.17337$. The normalized shifts are $z_b = 1/7$ and $z_d = -5/7$, with squared Euclidean norm $26/49 < 1$. In-memory perturbations modify only the 18-character GeV mass column before passing records through the unmodified parser and `run_certificate`; reversing row order produces identical verdicts.

## Exact Cell Selection Over $\mathbb{Z}[\varphi]$

All 12 positive central masses and symmetric error columns are parsed at fixed column widths (node 1 is the null anchor $(0, 0)$; nodes 2–13 carry absolute PDGIDs `5, 1, 15, 24, 13, 3, 4, 23, 11, 2, 6, 25`). For $m$ in MeV, the nearest logarithmic grid point $t = 2^n \varphi^k \kappa$ ($-16 \le n, k \le 16$, $\kappa \in \{1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144\}$) is selected across all 11,979 formulas (9,900 distinct values; [verified in `cells.py`](cells.py)).

After scaling by $2^{16}$, every grid point lies in $\mathbb{Z}[\varphi]$, so logarithmic midpoints between neighbors $t_1 < t_2$ reduce exactly to the sign of $m^2 - t_1 t_2$, with ties broken by $(|n| + |k| + \operatorname{rank}(\kappa), |n|, |k|, \kappa, n, k)$ ($\operatorname{rank} \ge 1$). Within the published PDG intervals, $|n| = 16$ for $b$ is selected strictly between $b_-$ and $b_+$, while for $d$, $|n| = 11$ is selected strictly below $d_-$ and $|n| = 9$ strictly above $d_+$ (at the exact boundary midpoints, $0$ and $7$ win the tie-breaker):

| Threshold | Exact mass (MeV) | Decimal value |
|---|---|---:|
| $b_-$ | $256\varphi\sqrt{102}$ | 4183.383618513217 |
| $b_+$ | $256\varphi^2\sqrt{39}$ | 4185.501956987409 |
| $d_-$ | $\sqrt{240/\varphi^5}$ | 4.651965874754 |
| $d_+$ | $\sqrt{408/\varphi^6}$ | 4.768339409097 |

## Arb Interval Enclosures and Circle Rank

[Rigorous interval bounds](circles.py) use 192-bit Arb ball arithmetic with horizontal coordinate $|n|$ and vertical coordinate
$$
H(m) = \frac{\log_{10}\!\bigl(2^{23}(2\pi)^3 \varphi^{233/4} m / 0.51099895\bigr)}{\varphi - 1.5}
$$
unwrapped modulo 13 into $[y_7 - 6.5, y_7 + 6.5)$ around node 7. Node shells $A = (1, 2, 3, 10, 11)$, $B = (4, 5, 8, 9)$, and $C = (2, 3, 12, 13)$ are fitted algebraically via $U = (2x, 2y, \mathbf{1})$ and $s_i = x_i^2 + y_i^2$. Centering $x$ and shifting $y$ gives $\det(U^\top U) = 16 N S T$ ($S = x^\top x$, $w = (I - \mathbf{1}\mathbf{1}^\top / N - x x^\top / S)y$, $T = w^\top w$) and
$$
c_y = \frac{w^\top s}{2T}, \qquad
c_x = \frac{x^\top s}{2S} - \frac{x^\top y}{S} c_y, \qquad
R^2 = \frac{\sum_i (s_i - 2 c_y y_i)}{N} + c_x^2 + c_y^2.
$$
Across all 108 horizontal combinations for $A$, 1 for $B$, and 12 for $C$ (with 3, 5, and 5 bisection levels), $R^2 > 0$ and $\det(U^\top U)$ strictly exceeds $400{,}000$, $4{,}000$, and $100$ respectively. The ratios $u = R_A / (\varphi^2 R_B)$ and $v = R_C / (\varphi^4 R_B)$ satisfy $0.962 < u < 1.155$ everywhere, while for $v$:

| $(|n|_b, |n|_d)$ pair | Enclosure for $v$ | Conclusion |
|---|---|---|
| 10 of 12 pairs (excluding the two below) | $0.665 < v < 1.403$ | Every point passes |
| $(16, 11)$ | $0.226 < v < 0.252$ | Every point fails |
| $(16, 9)$, remaining masses at central values | $0.4965 < v < 0.4991$ | Entire 2D cell fails |
| $(16, 9)$, $b = 4184$, $t = 172850$, $H = 125300$, others central | $0.5007 < v < 0.5010$ | Flips back to pass for all $d > d_+$ in range |

## Minimal Joint Perturbation Norms

Let $z_i = (m_i - m_i^0)/e_i$ ($x = z_b$, $y = z_d$) and define
$$
a = \frac{b_- - 4183}{7}, \qquad A = \frac{b_+ - 4183}{7}, \qquad
B = \frac{4.70 - d_-}{0.07}, \qquad D = \frac{d_+ - 4.70}{0.07},
$$
satisfying $0 < a < 1/7 < A < B < 5/7 < D < 1$. Failure inside the box requires $a < x < A$ together with either $y < -B$ (sufficient for all other masses) or $y > D$ (sufficient at central remaining masses), yielding exact infima over all failing perturbations:

| Norm | Exact infimum | Rigorous decimal enclosure |
|---|---|---|
| $\ell_\infty$ | $B$ | $(0.6862017892315356 \dots 0.6862017892315359)$ |
| $\ell_2$ | $\sqrt{a^2 + B^2}$ | $(0.6883866830609369 \dots 0.6883866830609372)$ |
| $\ell_1$ | $a + B$ | $(0.7410044339768211 \dots 0.7410044339768214)$ |

## Correlation Ellipsoids Containing a Failure

For any correlated ellipsoid $z = L w$ ($\|w\|_2 \le 1$, unit-length rows of $L$, correlation $\rho = u_b \cdot u_d$), the 2D projection is $(\rho - x y)^2 \le (1 - x^2)(1 - y^2)$ ($|x|, |y| \le 1$). Setting $x = \sin\alpha$, $-y = \sin\beta$ ($0 < \alpha < \beta \le \pi/2$), a failure exists inside the unit ellipsoid if and only if $\rho$ lies in the open interval
$$
-A B - \sqrt{(1 - A^2)(1 - B^2)} < \rho < -a B + \sqrt{(1 - a^2)(1 - B^2)},
$$
i.e., approximately $(-0.924624416, \, 0.688712413)$ (which strictly contains the second-branch interval $(-0.162696, \, 0.551165)$).

## Floating-Point Rounding Boundaries

At degenerate ties such as $2^4 \varphi^{-4} \cdot 2 = 2^5 \varphi^{-4} = 2^2 \varphi^{-4} \cdot 8$ (near $d = 4.667$ vs $4.670\text{ MeV}$), 1-ULP floating-point logarithm differences can switch between $(2, -4, 8)$ and $(4, -4, 2)$ (both already enclosed by the Arb radius bounds). Moreover, two distinct 18-character GeV strings on opposite sides of $b_- / 1000$ (`4.1833836185132169` and `4.1833836185132170`) round to the exact same IEEE 754 `binary64` float near `0x1.0bbc8ea508baep+2`, demonstrating an unavoidable `binary64` input-parsing boundary tested in [`test_check.py`](test_check.py). All four corners and both mixed-cell configurations agree between exact and floating-point modes.
