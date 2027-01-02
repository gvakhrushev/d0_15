# tools/ — CLI Entrypoints, Guards & Verification Helpers

The `tools/` directory contains 57 operational scripts and 44 unit-test suites (`test_*.py`). Use the primary CLI entrypoints below for day-to-day work; the remaining modules are internal libraries or specialized CI guards.

## 1. Primary CLI Entrypoints

| Command | Purpose |
|---|---|
| `python3 -B tools/validate_repo.py [--refresh]` | Full repository integrity check: CSV schemas, Lean import closure, book markdown/link audit, claim-strength lint, generated views, and Lean depth inventory. |
| `python3 -B tools/check_status_board.py` | Verifies `02_REGISTRY/STATUS_BOARD.md` counts and `REVIEW_TESTS.md` coverage against `claims.csv` and `gr_assembly`. |
| `python3 -B tools/gr_assembly.py <finish\|check\|why\|progress\|firewall\|next>` | GR assembly status, obligation provenance, PR progress guard, and `#334` firewall checks. |
| `python3 -B tools/lean_task_build.py <narrow MODULE\|final>` | Incremental narrow Lean 4.30 builds and full integration builds with Lake cache locking. |
| `python3 -B tools/research_find.py <query>` | Search claims (`--claim`), book sections (`§07.53`), presupposition graphs (`--graph`), and Lean import graphs (`--imports`). |
| `python3 -B tools/repo_health_audit.py` | Fast architecture & refactoring hygiene report: `D0.Spine` stats, duplicate `.lean` basenames, oversized modules (>1,000 lines), and directory bloat metrics. |

## 2. Script Groups

- **Validation & Integrity Guards**: `validate_repo.py`, `check_status_board.py`, `lint_claim_strength.py`, `book_markdown_audit.py`, `csv_integrity.py`, `frontier_links.py`, `check_criteria.py`, `check_tree_budget.py`, `check_book_trials.py`, `check_research_intake_pins.py`, `check_resonance_candidate_intake.py`, `validate_agent_protocol.py`, `validate_pr_contract.py`, `validate_work.py`.
- **GR Assembly & Checkpoint Engine**: `gr_assembly.py`, `gr_finish.py`, `gr_firewall.py`, `gr_progress.py`, `gr_drafts.py`, `gr_synthesis.py`, `gr_archive.py`, `gr_consult.py`, `gr_team.py`, `gr_withdrawal.py`, `check_native_checkpoint_compatibility.py`, `CheckGRFinish.lean`.
- **Lean & Certificate Runners**: `lean_task_build.py`, `lean_build_scope.py`, `audit_lean_claim_references.py`, `generate_lean_views.py`, `formalization_debt_audit.py`, `run_registered_certs.py`, `run_research_certs.py`, `replay_f4_cached.py`, `ci_replay_reuse.py`.
- **Search, Registry & Book Indexes**: `research_find.py`, `research_claims.py`, `research_graph.py`, `research_imports.py`, `research_citations.py`, `research_input_closure.py`, `registry_views.py`, `book_claim_coverage.py`, `book_ownership_index.py`, `assumption_review.py`, `d0_helper_routes.py`, `d0_status_model.py`.
- **Work Queue & Task Dispatch**: `task_dispatch.py`, `task_lifecycle.py`, `task_queue.py`, `task_brief_scaffold.py`, `render_work_status.py`, `prune_merged_branches.py`.
- **Test Suites**: `python3 -m unittest discover -s tools -p 'test_*.py'` runs all 44 tooling unit tests (including `test_repo_health_audit.py`).
