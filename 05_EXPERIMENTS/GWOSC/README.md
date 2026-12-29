# Merger mass-loss comparison

[Book 07 §07.48](../../01_BOOKS/BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0748-merger-mass-loss-in-a-fixed-catalog) gives the formula, selection and interpretation. The only input specification is [gwosc_manifest.json](gwosc_manifest.json).

Run from the repository root with Python 3. The first command downloads the 23 MB public archive if the cache is absent, checks both SHA-256 hashes, reads only the named member and compares all three outputs with the checked-in files. The second deliberately exits with status 1 when any complete event is outside the formula's domain.

```sh
python3 -B 04_CERTIFICATES/vp_ligo_merger_mass_defect_current_catalog.py --mode clean_BBH_run --fetch --check
python3 -B 04_CERTIFICATES/vp_ligo_merger_mass_defect_current_catalog.py --mode all_catalog_run
```

Running without options checks only whether the pinned table is present. An absent file gives `SKIP`. A mismatched file raises an error. Only `--mode clean_BBH_run --write` or its `gwosc_current` alias updates the tracked tables.

- [Selected rows](ligo_current_mass_defect_results.csv) use source-frame masses in solar masses and dimensionless effective spin. The residual is predicted minus catalog loss. Decimal results are rounded to 12 places after computing the statistics.
- [Exclusions](ligo_current_mass_defect_anomalies.csv) give the first failed condition per event. An empty domain flag means prediction was never attempted. A search statistic of zero counts as present. The mass threshold is a proxy for the population, without a claim of event classification.
- [Summary](ligo_current_mass_defect_summary.json) includes the broader domain and the old missing-spin convention applied to the same snapshot. The unrestricted comparison has three invalid predictions among 324 complete events. The historical convention selects 338. [Earlier repository outputs](https://github.com/gvakhrushev/d0_15/tree/be88bf4e895fbc15e12269d47662cc7f318efdf3/05_EXPERIMENTS/GWOSC) came without a reproducible input pin.

The [offline sensitivity check](sensitivity/README.md) compares the component sum and the separate total mass on identical events. It gives results by release, exact limits on changes of ranking and a correction to two rounded values in the audit.

The tables adapt the LIGO Scientific Collaboration, Virgo Collaboration and KAGRA Collaboration [GWOSC Event Portal Snapshots, v25](https://doi.org/10.5281/zenodo.25386521) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Event identifiers and release names come from the snapshot. Selection, predictions, exclusions and error statistics are calculated here.
