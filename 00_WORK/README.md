# Working Notes (`00_WORK/`)

This directory holds active working specifications and checklists. Legacy AI orchestration scripts (`tools/gr_assembly.py`, `tools/task_dispatch.py`, `tools/task_lifecycle.py`) and archive dumps (`90_ARCHIVE/`, `02_REGISTRY/research/`) were removed during the Track 17 repository cleanup.

## Verification Entry Points

- Core synthesis: `00_CORE_PAPER/D0_CORE_PAPER.md`
- Status & open boundaries: `02_REGISTRY/STATUS_BOARD.md`, `02_REGISTRY/ASSUMPTIONS_STRATIFICATION.md`, `02_REGISTRY/LEAN_DEPTH_CLASSIFICATION.md`, `02_REGISTRY/OPEN_PROOF_TARGETS_AUDIT.md`
- Core runner (18/18 PASS, stdlib only): `python3 -B -W error 04_CERTIFICATES/vp_run_all_core_tracks.py`
- Repository validation: `python3 -B tools/validate_repo.py && python3 -B tools/check_status_board.py`

## Validation Budget

- **Fast local gate (~5 s, pure Python 3 stdlib):** `python3 -B -W error 04_CERTIFICATES/vp_run_all_core_tracks.py` (18/18 PASS), `python3 -B tools/validate_repo.py`, and `python3 -B tools/check_status_board.py`.
- **Lean 4 targeted check:** build only modified or dependent modules under `03_FORMALIZATION/` with `lake build <Module>` (0 errors, 0 warnings, 0 `sorry`, 0 custom axioms).
- **Optional frozen empirical checks (`sympy`):** run inside a local `.venv` with `requirements.txt` installed (`05_EXPERIMENTS/CausalIntervals/check_interval.py`, `check_price.py`).
