# PDG/RG scheme passport templates

Use the [four templates](PDG_RG_SCHEME_PASSPORT_TEMPLATES.csv) to specify
a new comparison of the electromagnetic coupling, lepton masses, CKM
parameters or the QCD scale. The label `SCHEME-PASSPORT-CLOSED_TEMPLATE`
records completion of the form design. The table leaves choices such as
the external data edition to the investigator. Before looking at the
comparison, fix the scheme, scale, field content, threshold conventions,
allowed parameters and rejection rule as in [Book 05 §05.11](../../01_BOOKS/BOOK_05_VERIFICATION_STATUS_AND_CERTIFICATE_DISCIPLINE.md#0511-external-data-and-scheme-discipline).
Preserve the original templates.

## Reproduce the registered PDG check

For [Book 05 §05.15.1](../../01_BOOKS/BOOK_05_VERIFICATION_STATUS_AND_CERTIFICATE_DISCIPLINE.md#05151-pdg-strict-passport-protocol),
`D0-PASSPORT-PDG-STRICT-001` has a separate [protocol](../PDG/pdg_strict_protocol.json)
and [data manifest](../PDG/pdg_dataset_manifest.json). The
[program](../../04_CERTIFICATES/vp_pdg_strict_passport.py#L122-L175)
reads the [pinned table](../PDG/data/mass_width_2025.mcd) through the
manifest. It never reads the template CSV.

Run from the repository root with Python and NumPy. Keep assertions enabled.

```sh
python3 -I -B 04_CERTIFICATES/vp_pdg_strict_passport.py
python3 -B 05_EXPERIMENTS/PDG/coverage/check.py --boundaries
```

The first check splits 317 distinct absolute IDs into 262 and 55. It then
searches for a close formula separately for each of twelve measured masses.
It reports no independent score on the 55 held-out IDs. The second check
explains [why the five-percent threshold alone cannot distinguish a prediction
from a fit](../PDG/coverage/README.md#exact-boundary). A successful run
establishes neither a choice of renormalization scheme nor a prediction
of the twelve masses.
