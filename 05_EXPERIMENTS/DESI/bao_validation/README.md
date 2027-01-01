# DESI DR2 BAO: How Much of the Gain Survives on Held-Out Data

[WRK-D0-BAO-VALIDATION](https://github.com/gvakhrushev/d0_15/blob/a770ce058d77efc60a909856719687d672998095/00_WORK/tasks/WRK-D0-BAO-VALIDATION.md) · [Book 08, §08.48](../../../01_BOOKS/BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#0848-desi-baryon-acoustic-oscillations) · retrospective validation for independent acceptance

**Conclusion.** Across seven redshift blocks held out one at a time, the two-window profile yields a smaller total prediction error than flat $\Lambda\mathrm{CDM}$. When $\Omega_m$ is re-estimated in every training fold, $71.09\%$ of the net gain comes from $z = 0.706$. When that block is completely removed and cross-validation is re-run from scratch, the advantage drops from $7.111$ to $0.468$, with each profile winning three of the six remaining blocks. Under a fixed background, the advantage is substantially more stable.

| Background and blocks | Flat full fit | Two-window full fit | Flat held-out error | Two-window held-out error | Error difference | Two-window block wins |
|---|---:|---:|---:|---:|---:|---:|
| Fixed, 7 | 14.413197 | 4.254112 | 17.290616 | 5.043899 | −12.246717 | 6/7 |
| Free, 7 | 10.271041 | 3.792437 | 12.967019 | 5.855823 | −7.111196 | 6/7 |
| Fixed, 6 | 8.836739 | 4.080334 | 10.084993 | 5.065362 | −5.019630 | 5/6 |
| Free, 6 | 5.859592 | 3.712943 | 7.050699 | 6.582933 | −0.467767 | 3/6 |

Throughout, differences are reported as "two-window minus flat". Each full fit uses all measurements in the corresponding row. Held-out evaluation removes one block per fold; neither component of a held-out pair enters parameter estimation. The full sets contain 13 or 11 measurements.

## Why Subtracting One Block Error Is Insufficient

| $z$ | Fixed background | Free background | Fixed without $0.706$ | Free without $0.706$ |
|---:|---:|---:|---:|---:|
| 0.295 | +1.598416 | +1.119570 | +1.339212 | +1.958604 |
| 0.510 | −1.124753 | −1.903955 | −1.166278 | −0.690292 |
| 0.706 | −6.374117 | −5.055291 | — | — |
| 0.934 | −2.033009 | −0.838946 | −2.776792 | −1.539124 |
| 1.321 | −1.177463 | −0.205529 | −0.876958 | −0.281030 |
| 1.484 | −0.328711 | −0.115743 | −0.034890 | +0.069430 |
| 2.330 | −2.807081 | −0.111301 | −1.503925 | +0.014645 |

Simply subtracting the $0.706$ fold contribution leaves the $0.706$ data inside the remaining training folds. Under a free background, that naive remainder is $-2.055905$; fitting once to the other 11 measurements gives $-2.146649$, matching the [initial audit](../../../02_REGISTRY/audit_2026_12_29/data.md); running full held-out cross-validation without $0.706$ gives $-0.467767$. Under a fixed background, the three corresponding numbers are $-5.872601$, $-4.756405$, and $-5.019630$ ($0.706$ share: $52.05\%$).

**Block-selection sensitivity.** Because $z = 0.706$ was identified post hoc, the [deletion scan](deletions.py) enumerates all whole-block deletions up to the smallest deletion cardinality that flips the sign of the total held-out error difference. Full cross-validation is re-executed on every retained subset, reusing cached fits only when the training data match identically:

- Under a free background, every single-block deletion preserves the negative sign. Three of the 21 two-block deletions flip the sign: deleting $0.706$ together with $0.934$ gives $+3.819769$, with $1.321$ gives $+0.109412$, and with $2.330$ gives $+0.133574$.
- Under a fixed background, all single-block and two-block deletions preserve the sign. Among the 35 three-block deletions, only deleting $\{0.706, 0.934, 2.330\}$ produces a positive difference ($+0.503159$).
- This defines the exact sensitivity boundary for this dataset, these two profiles, and whole-block cross-validation; subset enumeration does not establish a new statistical significance level.

## Data and Consumers

The [manifest](../phi_step_h_desi_dr2_manifest.json) pins the DESI DR2 GCcomb [mean vector](https://github.com/CobayaSampler/bao_data/blob/bb0c1c9009dc76d1391300e169e8df38fd1096db/desi_bao_dr2/desi_gaussian_bao_ALL_GCcomb_mean.txt) and [covariance matrix](https://github.com/CobayaSampler/bao_data/blob/bb0c1c9009dc76d1391300e169e8df38fd1096db/desi_bao_dr2/desi_gaussian_bao_ALL_GCcomb_cov.txt) by SHA-256 (`9ac154ab583ce759c0f7eef3c978c7c70a6ead2d18774caceadf1a350a640585` and `252a143274c8a07c78694c119617d36594f6d7965d00319ca611c6ffb886e509`, matching byte-for-byte).

[Input parsing](bao_inputs.py) verifies the ordered $(z, \text{observable})$ pairs: row 0 is $D_V$, followed by five $(D_M, D_H)$ pairs, and the final pair ordered as $(D_H, D_M)$. The covariance matrix is symmetric positive-definite and strictly block-diagonal across distinct redshifts $z$ (retaining full $2 \times 2$ covariance within each pair). Held-out errors across different folds share training rows, so their sum is a cross-validated prediction loss and must not be assigned a full-sample $\chi^2$ distribution.

[Book 08, §08.51.1](../../../01_BOOKS/BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#08511-two-tests-of-the-redshift-proposal) consumes the same tables for a distinct question (`D0-PHI-STEP-H-DESI-DR2-001`): using zero-indexed radial rows `2, 4, 6, 8, 10, 11` and their inverted covariance submatrix, `floor(log_phi(1 + z))` yields steps `0, 1, 1, 1, 1, 2` and reproduces the pinned [verdict](../phi_step_h_desi_dr2_verdict.json) ($\chi^2 = 7631.137391$ on 5 d.o.f., `REJECT_DIRECT_PHYSICAL_STEP_H`). Because both checks share underlying rows, the two statistics cannot be summed as independent evidence.

[§08.48](../desi_bao_sde_real_data_summary.json) corresponds to `D0-PASSPORT-DESI-BAO-001`, whose status remains `OPEN`. Post-hoc cross-validation does not establish independent out-of-sample predictive power, mechanism uniqueness, or preregistered confirmation, which require frozen forecasts tested against future observations.

## Calculation and Numerical Control

1. In [both profiles](bao_fit.py), $h(z) = \exp[-\theta(z)] / \sqrt{1 + \Omega_m((1+z)^3 - 1)}$, with either $\theta = 0$ or the fixed two-window log-Gaussian profile normalized to $\theta(0) = 0$. Observables $(D_H, D_M, D_V)$ use $h$, $m(z) = \int_0^z h(u)\,du$, and $(z m^2 h)^{1/3}$, with one overall distance scale $s$ estimated separately per profile and per training fold.
2. On training rows $T$ with Cholesky factor $L L^\top = C_{TT}$, setting $u = L^{-1} y_T$ and $g = L^{-1} v_T$ gives the exact linear-scale optimum $s = u^\top g / (g^\top g) > 0$ with residual $u - s g \perp g$. The fixed background uses $\Omega_m = 0.31559480312316$; the free background searches $\Omega_m \in [0.05, 0.65]$ across endpoints and roots of $-2 s (u - s g)^\top g'$, then evaluates the held-out block $J$ as $(y_J - s v_J)^\top C_{JJ}^{-1} (y_J - s v_J)$ with zero refitting.
3. The [full-interval check](range_check.py) rules out missed interior minima on $[0.05, 0.65]$: under positive quadrature weights, each distance component is decreasing and log-convex in $\Omega_m$, and entrywise non-negativity of $L^{-1}$ preserves decrease and convexity for every component of $g$.
4. On any subinterval $[a, b]$, chord deviation is bounded by $\epsilon = (b - a)\|g'(b) - g'(a)\| / 4$. Using $s \le \|u\| / \|g(b)\|$, any unit vector $e$ yields the residual-norm lower bound
   $$
   e^\top u - \frac{\|u\|}{\|g(b)\|}\bigl[\max(0, e^\top g(a), e^\top g(b)) + \epsilon\bigr].
   $$
   Subintervals allowing an improvement exceeding $10^{-7}$ in the training sum of squares are bisected recursively; any unclosed subinterval raises an error (in floating-point quadrature arithmetic).
5. The [reference table](reference.csv), pinned [prior to the primary validator](https://github.com/gvakhrushev/d0_15/commit/4dcd6ad99dc965ea6adffc18693b68d12391311c), stores 8 full fits and 52 block-deletion training folds. An [independent solver](independent.py) using adaptive $\log(1+z)$ integration and explicit training covariance inversion reproduces all 60 fits and all 91 block-deletion comparisons (primary quadrature: 96-node Gauss–Legendre in $z$, cross-checked at 128 nodes).

## Replay from Repository Root

Requires Python with NumPy and SciPy (`requirements.txt`) and the two pinned DESI DR2 tables at the manifest paths (pass `--data /path/to/tables` for an alternate directory, or populate the local cache via `python3 -B 04_CERTIFICATES/vp_desi_bao_sde_real_data.py --fetch --check` when network access is enabled):

```bash
P=05_EXPERIMENTS/DESI/bao_validation
python3 -B "$P/check.py"
python3 -B "$P/check.py" --json
python3 -B "$P/independent.py"
python3 -B "$P/test_validation.py"
python3 -B 04_CERTIFICATES/vp_desi_bao_sde_real_data.py --check
python3 -B 04_CERTIFICATES/vp_phi_step_h_desi_dr2.py --check
```

The [validator](check.py) cross-checks the baseline verdicts, [archived audit figures](../../../02_REGISTRY/audit_2026_12_29/inputs/bao.json), `reference.csv`, and deletion bounds; [unit tests](test_validation.py) test held-out isolation, quadrature order, row/covariance permutations, exact fixed-background deletion formulas, malformed inputs, non-SPD matrices, and suboptimal minima. Across the [audit snapshot](https://github.com/gvakhrushev/d0_15/commit/1cc7a6992de75eafaacb1e1072604421b3f9aca2) and [execution base](https://github.com/gvakhrushev/d0_15/commit/a770ce058d77efc60a909856719687d672998095), direct training-row evaluation agrees with the [archived control script](../../../02_REGISTRY/audit_2026_12_29/inputs/bao_control.py) within the $2 \cdot 10^{-6}$ held-out optimization tolerance.
