# DESI DR2 and the two windows of Book 08

**Retrospective distance-shape comparison.** The earlier three-row example used the observations themselves as the reference model and had no survey covariance. Its [printed rejection](../../90_ARCHIVE/withdrawn_comparisons_2026_12_21/DESI/desi_bao_sde_real_data_summary.md) is withdrawn. The original [release contract](../BAO_SDE_REPRODUCIBILITY_CONTRACT/D0_V11_34_BAO_SDE_REPRODUCIBILITY_CONTRACT.md) and the separate [PHI-P_DESI_01](PHI_P_DESI_01_PROTOCOL.md) test retain their own definitions.

Run from the repository root with the Python dependencies installed.

```sh
python3 -B 04_CERTIFICATES/vp_desi_bao_sde_real_data.py --fetch --check
```

The [manifest](phi_step_h_desi_dr2_manifest.json) pins the [DESI DR2 Gaussian BAO](https://data.desi.lbl.gov/public/papers/y3/bao-cosmo-params/README.html) mean and covariance. Both SHA-256 hashes, all 13 redshift and observable labels in release order, symmetry and positive definiteness are checked. The last pair is $D_H,D_M$. Removing `--fetch` requires a local cache. Removing `--check` prints a new diagnostic without comparing the [stored result](desi_bao_sde_real_data_summary.json).

### Choices made for this comparison

1. Fix the flat, low-redshift matter and cosmological-constant background at $\Omega_m=0.31559480312316$, the [historical D0-COSMO-004 point](../../90_ARCHIVE/withdrawn_comparisons_2026_12_21/README.md#model-sources). Radiation and curvature are omitted.
2. Apply the log-Gaussian pair of §08.12.1 with $\lambda_\pm=3/2\pm\sqrt{10}/40$. Set $\xi_5=\varphi^{-5}$ and subtract the value of the pair at zero times $\exp[-(z/\xi_5)^2]$, so $\Theta(0)=0$. These are additional transfer choices. Set $\Theta=0$ for the reference. Each control shifts both centres in $\lambda$ by one signed half-gap, keeping amplitudes and widths unchanged.
3. Form $g_H=e^{-\Theta}/\sqrt{1+\Omega_m[(1+z)^3-1]}$, $g_M=\int_0^z g_H(t)\,dt$ and $g_V=(zg_M^2g_H)^{1/3}$. Assemble $g$ in the same order as the data. Given $C=LL^T$, minimize $\|L^{-1}(y-ag)\|^2$ over the common scale $a=c/(H_0r_d)$ separately for each shape. All four optima are positive. This uses **one fitted amplitude per comparison** despite the manifest's `no_refit` flag for the distinct step test. Neither $H_0$ nor $r_d$ is determined separately.

| Fixed shape | $\chi^2$ | Gaussian upper tail for 12 degrees of freedom |
|---|---:|---:|
| Flat reference | 14.413197 | 0.2751 |
| Two windows | 4.254112 | 0.9784 |
| Shift down | 9.806712 | 0.6329 |
| Shift up | 10.560010 | 0.5670 |

Both principal shapes are compatible with the vector under this diagnostic. The difference $-10.159085$ has no discovery significance assigned. The shapes are non-nested, the inputs were selected retrospectively and the reference matter density is fixed. The tails describe the calculation conditional on a fixed shape. They do not account for model selection. This exercise supplies no independent physical derivation of the redshift map, equation of state or observational error model. See the [DESI analysis](https://arxiv.org/abs/2503.14738) for its own parameter inference.
