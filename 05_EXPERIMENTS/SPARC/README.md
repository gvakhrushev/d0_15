# SPARC radial response test

For [Book 08 §08.47](../../01_BOOKS/BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#0847-sparc-rotation-curves),
run the [comparison](../../04_CERTIFICATES/vp_sparc_hull_boundary_response_kernel.py#L94-L116)
from the repository root with Python and NumPy.

```sh
python3 -B 04_CERTIFICATES/vp_sparc_hull_boundary_response_kernel.py --fetch --check
```

With a verified cache, omit `--fetch` for an offline check. Without a
cached table, `--check` alone prints `SKIP_SPARC_EXTERNAL_DATA_REQUIRED`
and exits 1. The preceding `PASS_SEAM_GAP_FORM` tests only the two matrices
below. For the rotation curves look for `SPARC_RADIAL_MODEL_ONLY` and check
both `shape_criterion_met` and `two_percent_criterion_met`. They are both
false even when the program exits 0. That exit code confirms reproduction
of the published negative result. The new output goes to
[the local build directory](../../04_CERTIFICATES/cert_runtime.py#L21-L28).

The [manifest](sparc_manifest.json) pins the SPARC mass models used by [Lelli, McGaugh and Schombert (2016)](https://arxiv.org/pdf/1606.09251#page=5). The [earlier test](../../90_ARCHIVE/withdrawn_comparisons_2026_12_21/README.md#model-sources) fixes unit stellar mass-to-light ratios, a five-point minimum and the two criteria below. The [replay](sparc_radial_comparison.json) includes all 175 galaxies and 3,391 rows before the cut and 171 galaxies and 3,375 rows after it.

Sort each curve by radius. Use signed contributions $b_i=\sum_j v_{ij}|v_{ij}|/r_i$ for gas, disk and bulge, following the sign convention of Eq. 2. Keep the two negative total accelerations. Squaring every component as in the earlier calculation loses 361 negative gas signs. The target is $y_i=\max(v_{\rm obs,i}^2/r_i-b_i,0)$. The candidate response is

$$
x_i=e^{-(r_i-r_{i-1})\varphi/r_{\max}}x_{i-1}+\max(b_i-b_{i-1},0),
\qquad x_0=b_0=r_0=0.
$$

Test the within-curve Pearson correlation where both series vary. Fit a single unweighted scale $\gamma=(x^Ty)/(x^Tx)$ over all retained rows. Compare RMS residuals against the zero response in $(\mathrm{km/s})^2/\mathrm{kpc}$.

| Convention | Positive correlations | Median | $\gamma$ | RMS with scale | RMS at zero |
|---|---:|---:|---:|---:|---:|
| Signed | 66/163 | −0.310425 | 0.012512 | 10698.69 | 10727.96 |
| Squared | 65/163 | −0.310425 | 0.012508 | 10697.28 | 10726.54 |

Both conventions fail both criteria. The median must exceed zero with a majority of positive correlations. The fitted RMS must be below 98% of the zero-response RMS. The fit weights rows equally and supplies no inference on mass-to-light ratios or measurement errors.

The commutator example in the same script verifies two matrices only. An independent map from a boundary operator to velocities or lensing is missing. The failure applies to the stated radial model.
