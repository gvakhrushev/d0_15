# Redshift Drift and the Radial Distance Scale

**Conclusion for Book 08.** [Direct observations](../D0_RD_01_PROTOCOL.md) detect no positive drift velocity ($p = 0.00451318$ against the $\alpha = 0.001$ threshold for excluding all non-negative constant rates). [Coupling to radial expansion](../../COUPLED_REDSHIFT_EXPANSION/D0_RDEC_01_PROTOCOL.md) adds a sharp testable consequence: under a single shared ruler $r_d$ and a single physical drift rate across the entire ellipsoid $Q_6 \le 25$,
$$
\frac{r_d}{c}\log\varphi\,\bigl[\rho(0.934) - \rho(2.33)\bigr] > \frac{1}{400}.
$$
A constant rate under that coupling is strictly excluded. If distinct positive rulers $r_i$ are allowed across redshifts, reconciling a constant rate with all six radial DESI DR2 nodes within $Q_6 \le 25$ requires $\max r_i / \min r_i$ between **$1.09504471475$ and $1.09504471476$** (an algebraic compatibility threshold, not evidence of physical ruler evolution).

## Inputs and Replay

Task [WRK-D0-DRIFT-BOUND](https://github.com/gvakhrushev/d0_15/blob/ee049b16d30c03aa2272b15e68f57ae59bf5ac08/00_WORK/tasks/WRK-D0-DRIFT-BOUND.md) audits the transfer into Book 08 (§08.51.2 and §08.51.3) for `D0-DIRECT-REDSHIFT-DRIFT-PASSPORT-001` and `D0-REDSHIFT-DRIFT-EXPANSION-COUPLED-PASSPORT-001` (both retaining status `EMPIRICAL-PASSPORT` across the [audit snapshot](https://github.com/gvakhrushev/d0_15/commit/1cc7a6992de75eafaacb1e1072604421b3f9aca2) and [execution base](https://github.com/gvakhrushev/d0_15/commit/ee049b16d30c03aa2272b15e68f57ae59bf5ac08)).

Requires only the Python 3.9+ standard library on local inputs:

```sh
P=05_EXPERIMENTS/REDSHIFT_DRIFT/coupled_bound
python3 -I -B "$P/check.py"
python3 -I -B "$P/check.py" --json
python3 -I -B "$P/test_check.py"
```

(If the local [DESI DR2 tables](https://data.desi.lbl.gov/public/papers/y3/bao-cosmo-params/README.html) are not cached yet, populate them via `python3 -B 04_CERTIFICATES/vp_phi_step_h_desi_dr2.py --fetch --check`.) The offline checker verifies [SHA-256 digests](frozen.py) of both protocols, [manifests](../d0_rd_01_manifest.json) ([coupled manifest](../../COUPLED_REDSHIFT_EXPANSION/d0_rdec_01_manifest.json)), verdicts, [`DriftBound.lean`](../../../02_REGISTRY/audit_2026_12_29/inputs/DriftBound.lean), and the [audit control](../../../02_REGISTRY/audit_2026_12_29/inputs/drift_control.py) ([output JSON](../../../02_REGISTRY/audit_2026_12_29/inputs/drift_control.json)), deciding all ellipsoid bounds in exact rational arithmetic.

## Direct Redshift-Drift Observations

[`direct.py`](direct.py) parses the 10 selected rows of [Darling (2012), Table 1](https://arxiv.org/pdf/1211.4585v1#page=3) and [Trost et al., §§4.2–4.3](https://arxiv.org/pdf/2603.02318v1#page=5) against [`direct_redshift_drift_measurements.csv`](../direct_redshift_drift_measurements.csv) ($c = 299792458\text{ m/s}$, $365.25\text{ days/yr}$), weighting directly by the published velocity estimates and uncertainties.

### ESPRESSO Baseline Duration

Across all 23 exposures ([Table 1](https://arxiv.org/pdf/2603.02318v1#page=3)), the MJD span from 1A to 3J is $792.79463464\text{ days}$, and S/N-weighted epoch baselines across the 5-, 8-, and 10-exposure groups compare as follows:

| Baseline source | Epoch 2 − Epoch 1 (yr) | Epoch 3 − Epoch 1 (yr) | $J/B$ (pixel, final epoch) |
|---|---:|---:|---:|
| [Published text](https://arxiv.org/pdf/2603.02318v1#page=2) | 0.87 | 1.96 | 4,450,365 |
| From UTC timestamps | 0.869991 | 1.957523 | 4,455,996 |
| From MJD timestamps | 0.878273 | 1.965796 | 4,437,244 |
| Extreme MJD endpoints | — | 2.17055 | 4,018,660 |

### What the Slope Bound Excludes

Across the 11-row primary sample, $B = (|\dot{z}| + 5\sigma_{\dot{z}})T$ and $J = (\varphi - 1)(1 + z)$ give $\min(J/B) = 51{,}023.2493$ (attained on `B0218+357` across all baseline conventions and both `pixel` and `likelihood` ESPRESSO reductions; even an uncompensated backward step $(1 - 1/\varphi)(1 + z) > 3(1 + z)/8$ retains margin $> 30{,}000$). For a step of height $J'$ fitted by weighted linear regression over normalized times $u_i \in [0, 1]$ and weights $w_i > 0$ ($\sum w_i = 1$) with pre-jump weight $L$, the noiseless slope response $\beta$ obeys
$$
\frac{\beta T}{J'} =
\frac{\sum_{i\ \mathrm{before},\, j\ \mathrm{after}} w_i w_j (u_j - u_i)}{\sum_{i < j} w_i w_j (u_j - u_i)^2}
\ge \min(L, 1 - L),
$$
so epoch weight $\ge 1/30{,}000$ on both sides of a step suffices under linear response (whereas adversarial extreme weights $(\varepsilon, 1, 1)$ at $\varepsilon = 10^{-8}$ give $6\varepsilon / (1 + 5\varepsilon) < B/J'$, illustrating why multi-epoch weight distribution and spectral line re-identification govern step sensitivity).

### Continuous Drift Rate and Covariance Sensitivity

Under $\dot{z}/(1 + z) = \rho \log\varphi$ with common velocity $A = c\rho\log\varphi$ ($W = \sum 1/\sigma_i^2$, $N = \sum v_i/\sigma_i^2$, $\widehat{A} = N/W$, $Z = N/\sqrt{W}$):

| Check | Result |
|---|---|
| Combined estimate ($\text{m s}^{-1}\text{ yr}^{-1}$) | $-4.932105 \pm 1.888932$ |
| Goodness-of-fit residual | $Q = 11.01729$ (10 d.o.f., $p = 0.35617$) |
| One-sided detection of $A > 0$ | $1 - \Phi(Z) = 0.99548682$ |
| Exclusion of $A \ge 0$ at $A = 0$ (pixel) | $\Phi(Z) = 0.00451318$ |
| Exclusion of $A \ge 0$ (likelihood) | $\Phi(Z) = 0.00423641$ |
| $99.9\%$ upper bound | $A < 0.905135\text{ m s}^{-1}\text{ yr}^{-1}$, $\rho < 6.27417 \cdot 10^{-9}\text{ yr}^{-1}$ |

Rounding intervals ($\pm 0.05$ for GBT, $\pm 0.005$ for ESPRESSO) enclose $Z \in [-2.776, -2.456]$ (pixel) and $[-2.799, -2.476]$ (likelihood), both strictly above $-\Phi^{-1}(0.999) = -3.090232$. Allowing arbitrary unknown intra-GBT correlations ($|\operatorname{Cov}_{ij}| \le \sigma_i \sigma_j$) while keeping ESPRESSO independent yields worst-case variance
$$
\biggl(\sum_{i \in G} |w_i| \sigma_i\biggr)^2 + w_E^2 \sigma_E^2
$$
($\sigma_{\max} = 3.372825$, $p = 0.071829$ at passport weights; minimizing worst-case variance concentrates GBT weight on `0738+313 A` + `pixel`, giving $-6.69156 \pm 2.04592$, $p = 0.00053643$, which rises back to $p = 0.00100969$ under $+0.13$ inter-instrument correlation).

## DESI DR2 Radial Measurements and Exact Ellipsoid Projection

[`radial.py`](radial.py) extracts the 6 zero-indexed `DH_over_rs` radial rows $I = (2, 4, 6, 8, 10, 11)$ from the 13-entry DESI DR2 mean vector and marginal diagonal covariance $v_i = (1 + z_i)^2 \Sigma_{I_i I_i}$ for $\mu_i = (1 + z_i) m_{I_i}$:

| $i$ | $z_i$ | $\mu_i$ | $v_i$ |
|---|---:|---:|---:|
| 1 | 0.51 | 33.0130497586 | 0.419374324004 |
| 2 | 0.706 | 33.19082570108 | 0.324423966750328 |
| 3 | 0.934 | 34.11865063376 | 0.1511791593180568 |
| 4 | 1.321 | 32.90254601755 | 0.2716324340160772 |
| 5 | 1.484 | 31.83742710576 | 1.655703004875408 |
| 6 | 2.33 | 28.74304709723815902 | 0.11325780416466 |

A constant shape $X_i = C$ achieves $Q_{\min} = 132.01315945$ at $C = 31.78440873$ (5 d.o.f., $p = 8.898 \cdot 10^{-27}$). Projecting $Q_6 \le 25$ onto $(x, y) = (X_3, X_6)$ gives $0 < y < 30.5$ and $x > 1.09 y$, whence $1/y - 1/x > 9/(109 y) > 18/6649 > 1/400$. Under the coupled identity ([§06.40](../../../03_FORMALIZATION/D0/Bridge/RedshiftExpansionArchiveCoupling.lean) and [`signed_rate_test`](../../../02_REGISTRY/audit_2026_12_29/inputs/DriftBound.lean))
$$
\rho(z)\log\varphi = \frac{\dot{z}}{1 + z} = H_0 - \frac{H(z)}{1 + z},
$$
this gives $(r_d / c)\log\varphi\,[\rho(0.934) - \rho(2.33)] = 1/y - 1/x > 1/400$, excluding every non-decreasing drift rate $\rho(z)$ (and requiring growth from $\rho(0) = 0$ followed by decrease if $H(0) = H_0$ and $\rho \ge 0$ is continuous).

## Required Ruler-Scale Variation $R = \max r_i / \min r_i$

Allowing node-dependent rulers $X_i = (1 + z_i) D_H(z_i) / r_i$ ($r_i > 0$) gives $(r_6 / c)\log\varphi\,(\rho_i - \rho_6) = 1/y - (r_6 / r_i)/X_i$. Minimizing the strictly convex cost
$$
\min_{L \le s \le M}\Biggl[\underbrace{\sum_i \max(\mu_i - s, 0)^2 / v_i}_{A(s)} + \underbrace{(f(s) - Y)^2 / b}_{B(s)}\Biggr], \qquad f(s) = \frac{s}{R + d s},
$$
via 72 exact rational derivative-sign bisections yields rigorous outer enclosures over $Q_6 \le 25$:

| Threshold quantity on $Q_6 \le 25$ | Pair $(3, 6)$ only | All six radial nodes |
|---|---|---|
| Minimum of maximum reduced drift difference at $R = 1$ | $(0.00286769385455 \dots 0.00286769385456)$ | $(0.00289196181442 \dots 0.00289196181443)$ |
| Smallest $R$ permitting all differences $\le 1/400$ | $(1.01204719195 \dots 1.01204719196)$ | $(1.01288864239 \dots 1.01288864240)$ |
| Smallest $R$ permitting a common constant rate ($d = 0$) | $(1.09387951533 \dots 1.09387951534)$ | $(1.09504471475 \dots 1.09504471476)$ |

[Unit tests](test_check.py) verify rational witnesses, sign flips, spectrum reuse, `DH`/`DM` swaps, conditional vs marginal covariance, malformed matrices, and Python `-O` assertion safety.
