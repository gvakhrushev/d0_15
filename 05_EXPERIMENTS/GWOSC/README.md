# Merger mass-loss comparison

[Book 07 §07.48](../../01_BOOKS/BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0748-merger-mass-loss-in-a-fixed-catalog) gives the formula, selection and interpretation. The only input specification is [gwosc_manifest.json](gwosc_manifest.json).

## Reproduce the selected sample

Run the [catalog check](../../04_CERTIFICATES/vp_ligo_merger_mass_defect_current_catalog.py#L187-L244)
from the repository root with Python 3. If the table is missing, `--fetch`
downloads the 23 MB archive, checks its SHA-256 and reads only the named
member. With a cached table the program checks the table hash directly.
In either case `--check` compares all three published files without updating
them. Omit `--fetch` for an offline run with the pinned table.

```sh
python3 -B 04_CERTIFICATES/vp_ligo_merger_mass_defect_current_catalog.py --mode clean_BBH_run --fetch --check
```

Look for `PASS_LIGO_D0_MERGER_MASS_DEFECT_CURRENT_CLEAN_BBH` and 315
selected events. Stop if this check fails. A missing table with `--check`
returns 1. A hash mismatch raises an error. Without options the program
only probes the cache. Only `--write` in the clean mode or its `gwosc_current`
alias updates the tracked tables.

## Check the domain on the full catalog

After the preceding check, run this separately.

```sh
python3 -B 04_CERTIFICATES/vp_ligo_merger_mass_defect_current_catalog.py --mode all_catalog_run
```

On this snapshot expect exit 1, `FAIL_LIGO_D0_MERGER_MASS_DEFECT_CURRENT`
and three entries in `invalid_selected` among 324 complete events. Check
the [domain test](../../04_CERTIFICATES/vp_ligo_merger_mass_defect_current_catalog.py#L129-L153)
and those event IDs against the summary. A missing cache in this mode prints
`SKIP_GWOSC_EXTERNAL_DATA_REQUIRED` and returns **0** without scoring any
events. The exit code alone cannot identify a successful replay.

- [Selected rows](ligo_current_mass_defect_results.csv) use source-frame masses in solar masses and dimensionless effective spin. The residual is predicted minus catalog loss. Decimal results are rounded to 12 places after computing the statistics.
- [Exclusions](ligo_current_mass_defect_anomalies.csv) give the first failed condition per event. An empty domain flag means prediction was never attempted. A search statistic of zero counts as present. The mass threshold is a proxy for the population, without a claim of event classification.
- [Summary](ligo_current_mass_defect_summary.json) includes the broader domain and the old missing-spin convention applied to the same snapshot. The unrestricted comparison has three invalid predictions among 324 complete events. The historical convention selects 338. [Earlier repository outputs](https://github.com/gvakhrushev/d0_15/tree/be88bf4e895fbc15e12269d47662cc7f318efdf3/05_EXPERIMENTS/GWOSC) came without a reproducible input pin.

The [offline sensitivity check](sensitivity/README.md) compares the component sum and the separate total mass on identical events. It gives results by release, exact limits on changes of ranking and a correction to two rounded values in the audit.

The tables adapt the LIGO Scientific Collaboration, Virgo Collaboration and KAGRA Collaboration [GWOSC Event Portal Snapshots, v25](https://doi.org/10.5281/zenodo.25386521) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Event identifiers and release names come from the snapshot. Selection, predictions, exclusions and error statistics are calculated here.
