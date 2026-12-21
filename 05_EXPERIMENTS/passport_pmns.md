# PMNS angles from the proposed golden corrections

**The three formulas do not all fall inside the quoted one-sigma intervals.**
All three lie inside each of the four sets of individual three-sigma ranges below. These are marginal comparisons. No joint likelihood or statistical preference for this family follows.

## Formulas and source of the earlier discrepancy

Write $s_{ij}=\sin^2\theta_{ij}$ and $\delta_0=(\sqrt5-2)/2$.
The model in Book 04 §04.5.5 gives

| Quantity | Formula | Value |
|---|---|---:|
| $s_{12}$ | $1/3-2\delta_0^2$ | 0.30546929 |
| $s_{13}$ | $\varphi^{-5}/4$ | 0.02254249 |
| $s_{23}$ | $1/2+\delta_0/2$ | 0.55901699 |

The historical check divided the last two residuals by 0.0007 and 0.020. Those project tolerances gave ratios of 0.85 and 0.10. At the same central values, [NuFIT 6.0, Table 1](https://arxiv.org/pdf/2410.05380#page=8) gives $s_{13}=0.02195^{+0.00054}_{-0.00058}$ and $s_{23}=0.561^{+0.012}_{-0.015}$. The reactor value lies above 0.02249. Its displacement divided by the quoted upper error is 1.097.

## Comparisons at fixed normal ordering

Use the published boundaries directly. The two selections in each release differ in their treatment of atmospheric data. SK denotes Super-Kamiokande.

| Source and selection | Outside the quoted 1σ interval | Published 1σ interval for that quantity | Published 3σ range |
|---|---|---|---|
| [6.0, IC19 without SK](https://www.nu-fit.org/sites/default/files/v60.tbl-parameters.pdf) | $s_{13}$ | 0.02137–0.02249 | 0.02023–0.02376 |
| [6.0, IC24 with SK](https://www.nu-fit.org/sites/default/files/v60.tbl-parameters.pdf) | $s_{23}$ | 0.457–0.487 | 0.435–0.585 |
| [6.1, IC23 without SK](https://www.nu-fit.org/sites/default/files/v61.tbl-parameters.pdf) | $s_{23}$ | 0.456–0.487 | 0.432–0.587 |
| [6.1, IC24 with SK](https://www.nu-fit.org/sites/default/files/v61.tbl-parameters.pdf) | $s_{23}$ | 0.456–0.487 | 0.435–0.584 |

[NuFIT 6.1](https://www.nu-fit.org/node/309) reports intervals relative to a local minimum for each ordering. A single error width around one minimum cannot be extrapolated to infer an exclusion across octants.

The project window for $s_{12}$ is 0.300–0.311. The [first JUNO result](https://arxiv.org/abs/2511.14593) gives $0.3092\pm0.0087$ and the [updated JUNO analysis](https://arxiv.org/abs/2609.37895v2) gives $0.3036\pm0.0064$. The absolute differences from the model are 0.43 and 0.29 in units of the corresponding errors. Do not count successive analyses or overlapping data sets as independent confirmations.

## What would distinguish the rule?

Changing only the solar exponent to one gives $1/3-2\delta_0\simeq0.0973$. Allowing the coefficient to change too gives $1/3-\delta_0/4\simeq0.30382$, also inside both JUNO intervals. Thus the data test a specified pair of exponent and coefficient. A physical derivation must fix both independently.

The [finite sign theorem](../03_FORMALIZATION/D0/Matter/PMNSSeamTopology.lean) checks the chosen signs. The common factor $\xi_5=\varphi^{-5}$ is recorded in `D0-XI5-CROSS-SECTOR-001`. The phase conjecture $\delta_{\rm CP}\simeq\pi_0$ remains `D0-PMNS-DELTACP-PI0-001`.

## Replay

The first two checks support `D0-PMNS-DELTA0-NUFIT-001`. The third reproduces the historical tolerances and tests the stronger reading in `D0-PMNS-SEAM-TOPOLOGY-001`.

```sh
python3 -B 04_CERTIFICATES/vp_pmns_delta0_nufit.py
python3 -B 04_CERTIFICATES/vp_pmns_baseline_correction.py
python3 -B 04_CERTIFICATES/vp_pmns_seam_topology.py
```
