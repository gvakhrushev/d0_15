# D0 Repository Guidelines

## Core Verification Commands (English-Only, Stdlib Core)

Run all checks from the repository root:

```bash
# 1. All 18 core Python certificates (pure Python 3 stdlib, strict warnings)
python3 -B -W error 04_CERTIFICATES/vp_run_all_core_tracks.py

# 2. Repository integrity, book markdown/link audit, and status board
python3 -B tools/validate_repo.py
python3 -B tools/check_status_board.py

# 3. Lean 4.30.0 constructive Track 1-17 spine (0 errors, 0 warnings, 0 sorry)
cd 03_FORMALIZATION && lake build D0.GRClosure.M1RealizationBoundary D0.GRClosure.NonlinearCurved4DGR D0.GRClosure.CliffordSpinLorentz D0.Condensed.TorusSpectralPropinquity D0.Condensed.GoldenRGFlow
```

## Non-Negotiable Rules

1. **Preserve `# GR_closed=false`:** General continuum GR closure on arbitrary smooth 4D Lorentzian manifolds remains open (7 Class A bridges in `02_REGISTRY/ASSUMPTIONS_STRATIFICATION.md`).
2. **Respect the empirical freeze:** `05_EXPERIMENTS/`, `BOOK_04`, `BOOK_08`, and `BOOK_09` are frozen and quarantined from core claims. Do not alter frozen empirical formulas or passports unless explicitly requested.
3. **Zero `sorry`, zero custom axioms:** All 27 constructive Track 1–17 Lean modules (`15 D0.GRClosure.*` + `12 D0.Condensed.*`) must compile cleanly with `0 sorry` and `0` custom axioms. See `02_REGISTRY/LEAN_DEPTH_CLASSIFICATION.md`.
4. **English-only core & zero broken links:** Keep `README.md`, `00_CORE_PAPER/D0_CORE_PAPER.md`, `01_BOOKS/*.md`, `02_REGISTRY/STATUS_BOARD.md`, and `02_REGISTRY/ASSUMPTIONS_STRATIFICATION.md` in clean English with zero broken links or hardcoded historical GitHub SHA blob URLs.
