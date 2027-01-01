# Audit of 19 Certificates Without Direct Names in Books or `claims.csv`

Initial snapshot `e0b8c7a749b38fee67ddf01ff3d88b096d0804f2`, November 28, 2026. "Not directly named in `claims.csv`" does not mean unused: several scripts are invoked by registered aggregators, others serve as shared runtime utilities or standalone narrow controls.

## Subsequent Fixes Applied After the November Snapshot

Current behavior is documented in [CERTIFICATE_INVENTORY.md](CERTIFICATE_INVENTORY.md), and the active DESI DR2 analysis is recorded in [desi_bao_sde_real_data_summary.md](../05_EXPERIMENTS/DESI/desi_bao_sde_real_data_summary.md).

- The legacy DESI demonstration runner now returns `SKIP` cleanly when external inputs are absent, without synthesizing placeholder CSVs, mutating tracked manifests, or emitting spurious physical `FAIL` verdicts.
- Across the vacuum-feedback child scripts, checks use explicit runtime conditionals that remain active under `python -O`, backed by positive and negative mutation tests.

## Map of the 19 Files

| Group | Scripts | Actual consumer / role |
|---|---|---|
| Vacuum feedback (6) | `vp_internal_feedback_resolvent.py`, `vp_feedback_partition_function.py`, `vp_finite_feedback_equation_of_state.py`, `vp_terminal_feedback_modes.py`, `vp_pressure_capacity_balance.py`, `vp_sde_feedback_reduction.py` | Executed by `vp_closed_vacuum_feedback_full_wave.py` (`D0-CVFT-001A`, `D0-CVFT-NOGO-001`). |
| Quasicrystal phenomenology (5) | `vp_quasi_generation_inflation.py`, `vp_archive_phason_dark_matter.py`, `vp_window_offset_chirality.py`, `vp_phason_flip_inertia.py`, `vp_window_fractional_charge.py` | Executed by `vp_quasicrystal_phenomenology_operator_origin.py` (`D0-QUASICRYSTAL-PHENOMENOLOGY-OPERATOR-ORIGIN-001`). |
| Shared runtime (1) | `cert_runtime.py` | Shared library imported across certificates; required. |
| Compatibility wrapper (1) | `vp_finite_spin2_wave_operator.py` | Concrete spin-2 operator wrapper called by `vp_macro_einstein_interface.py` (`D0-GRAVITY-MACRO-EINSTEIN-INTERFACE-001`). |
| Legacy DESI demo runner (1) | `vp_desi_bao_sde_real_data.py` | Referenced by `vp_desi_bao_sde_failure_diagnostics.py` (`D0-PASSPORT-DESI-BAO-001`); not a standalone physical value-runner. |
| Status & conjugacy guards (2) | `vp_external_research_status_guard.py`, `vp_toral_time_markov_conjugacy.py` | Registry scope guards; see [CLAIM_SCOPE_AUDIT_2026_11_28.md](CLAIM_SCOPE_AUDIT_2026_11_28.md). |
| Narrow archive calculations (3) | `vp_archive_graded_rg_extrinsic_curvature.py`, `vp_archive_car_dirac_square.py`, `vp_archive_pseudoinverse_twist.py` | Narrow lattice checks documented in [ARCHIVE_CERTIFICATE_REVIEW.md](ARCHIVE_CERTIFICATE_REVIEW.md). |
