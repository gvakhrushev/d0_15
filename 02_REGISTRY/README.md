# 02_REGISTRY — Machine-Checked Registries & Research Index

This directory holds both the **compact live scientific contract** (claims, assumptions, Lean support, and GR assembly) and a **large historical research archive** under `research/`. Use this index to stay on the live contract.

## 1. Live Contract Files (Active Tier-1 Surface)

| File / Folder | Role |
|---|---|
| [STATUS_BOARD.md](STATUS_BOARD.md) | Canonical public epistemic status (`GR_closed=false`), claim counts, and 5 benchmark comparisons. Checked by `tools/check_status_board.py`. |
| [claims.csv](claims.csv) | Master registry of 889 claims mapped to Lean theorems, Python certificates, and release status. |
| [assumptions.csv](assumptions.csv) & [ASSUMPTIONS_STRATIFICATION.md](ASSUMPTIONS_STRATIFICATION.md) | All 31 explicit bridge/transfer assumptions and where each enters. |
| [formal_support.csv](formal_support.csv) | Support Lean modules (including `D0.Spine` and 2026 bridges) in the verified release closure. |
| [OPEN_PROOF_TARGETS_AUDIT.md](OPEN_PROOF_TARGETS_AUDIT.md) | Active open proof targets separated from release status. |
| [LEAN_DEPTH_CLASSIFICATION.md](LEAN_DEPTH_CLASSIFICATION.md) | Auto-generated Lean source inventory (refreshed by `tools/validate_repo.py --refresh`). |
| [CERTIFICATE_INVENTORY.md](CERTIFICATE_INVENTORY.md) | Coverage of direct and indirect Python certificates. |
| [REVIEW_TESTS.md](REVIEW_TESTS.md) | External referee falsification questions (checked by `tools/check_status_board.py`). |
| [gr_assembly/](gr_assembly/VIEW.md) | 16-obligation GR closure assembly (`GRFinish.lean`, `contract.json`, `applications.json`, `VIEW.md`). |
| [frontier/D0_RESEARCH_MONOGRAPH.md](frontier/D0_RESEARCH_MONOGRAPH.md) | High-level narrative monograph. |
| [research/EXTERNAL_LITERATURE_BRIDGE_ROADMAP_2027_01_01.md](research/EXTERNAL_LITERATURE_BRIDGE_ROADMAP_2027_01_01.md) | Active 2022–2026 external literature roadmap (Tracks A–E + Round 2 cutting-edge modules). |

## 2. Historical & Archival Subdirectories (Do Not Scan Blindly)

| Path | Scale | Role |
|---|---|---|
| `research/sources/` | ~11,042 files (~229 MB) | Preserved primary research workspaces and historical calculation snapshots referenced by `gr_assembly` and `RESEARCH_LEDGER.md`. |
| `research/certificates/` | ~946 files (~18 MB) | Research-stage scripts outside the 57-track core certificate suite (`04_CERTIFICATES/`). |
| `audit_2026_12_29/` | 264 files (~4.7 MB) | Frozen December 2026 audit snapshot referenced by Books 05–09 and `.github/workflows/guards.yml`. |
| `*_2026_11_28.md` | 3 files | Frozen November 2026 assumption/claim/certificate audits. |

## 3. Quick Registry Commands (from repository root)

```sh
python3 -B tools/validate_repo.py
python3 -B tools/check_status_board.py
python3 -B tools/gr_assembly.py finish
python3 -B tools/research_find.py --claim 'M1 predicate'
```
