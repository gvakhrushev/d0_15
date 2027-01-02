# How to check a comparison

The [claims ledger](../02_REGISTRY/claims.csv) gives the scope of each
registered result. Start with the claim ID, then look for a protocol,
a data manifest and the exact quantity reported. The status belongs to
that comparison. The [Core Paper draft](../00_CORE_PAPER/D0_CORE_PAPER.md)
covers a different question, the hypotheses of the mathematical models.

| Question | Where to start | First check |
| --- | --- | --- |
| Which operator produced the finite heat trace? | [Finite Hodge manifest](FiniteHodgeComplex/finite_hodge_manifest.json) | Identify the carrier, boundary maps and Laplacian before interpreting the spectrum. |
| Which choices were fixed for the redshift test? | [DESI protocol](DESI/PHI_P_DESI_01_PROTOCOL.md) and [preregistration](DESI/phi_p_desi_01_preregistration.json) | Compare the chosen sample and statistic with the original protocol. Keep later fits separate. |
| Can an independent reader repeat the likelihood calculation? | [BAO/SDE reproducibility contract](BAO_SDE_REPRODUCIBILITY_CONTRACT/D0_V11_34_BAO_SDE_REPRODUCIBILITY_CONTRACT.md) | Verify the data products, hashes and likelihood conventions. Replaying an archived summary alone leaves this check open. |
| Which gravitational-wave manifest applies? | [Earlier record](_DATA_MANIFESTS/gwosc_ligo_merger_mass_defect_manifest.json) and [successor](GWOSC/gwosc_manifest.json) | Follow the supersession link and check the event selection and source of the reference masses. |

Compare the reported quantity, units, direction of the error and sources
of uncertainty with the [status board](../02_REGISTRY/STATUS_BOARD.md).
The [review tests](../02_REGISTRY/REVIEW_TESTS.md) describe what would
challenge the interpretation. A match on a selected data set alone cannot
establish the physical assumptions of the model.

## Scope & Local Data Cache (Tier 2 Quarantine)

All empirical and astrophysical comparisons in this directory belong to
**Tier 2 exploratory phenomenology** and are strictly quarantined from the
Tier 1 mathematical spine (`D0.Spine`, `00_CORE_PAPER/REFEREE_PACKAGE.md`).
Refuting any Tier 2 comparison (including the fixed-depth Newton $G$ ansatz
audited in [newton_g_anomaly_audit.md](newton_g_anomaly_audit.md)) does not
invalidate any Tier 1 Lean theorem.

Large external catalogs live locally under `_EXTERNAL_DATA_CACHE/` (excluded
via `.gitignore`, 0 tracked files); see
[EXTERNAL_DATA_MANIFEST.md](EXTERNAL_DATA_MANIFEST.md) for exact filenames,
sizes, and SHA-256 checksums.
