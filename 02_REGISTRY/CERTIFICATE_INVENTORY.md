# How to Locate a Result Verification

The inventory is assembled from the `python_cert` column of the [claims ledger](claims.csv).
From the repository root you can list the entire inventory or inspect one entry
with its statement, book location, and Lean declarations.

```sh
python3 -B tools/run_registered_certs.py --list
python3 -B tools/research_find.py --claim vp_archive_car_relations.py
python3 -B tools/research_find.py --claim D0-ARCHIVE-CAR-RELATIONS-001
```

The `--list` flag prints CSV to standard output without executing scripts.
For each file in [04_CERTIFICATES](../04_CERTIFICATES) it emits one row per
direct claim link. `release_status` refers to the claim. Files without a direct
claim link have the last two columns empty, making both shared libraries and
standalone book checks visible.

## What Is Reproduced

| Question | Verified example |
|---|---|
| What is covered by Python vs. Lean? | [CAR comparison](research/sources/d0_archive_car_comparison_2026_11_27/check.py) and [Lean](research/sources/d0_archive_car_comparison_2026_11_27/Compare.lean) share one 16-state encoding. In the [metric seam task](../04_CERTIFICATES/vp_archive_tensor_seam_metric_measure.py) Python counts multiplicities on lattices of side 2, 3, and 4, while Lean proves the vanishing transverse difference at every level. |
| How to trace an indirect call? | [Vacuum feedback](../04_CERTIFICATES/vp_closed_vacuum_feedback_full_wave.py) and [quasicrystal phenomenology](../04_CERTIFICATES/vp_quasicrystal_phenomenology_operator_origin.py) invoke groups of child scripts; trace the function call directly in code. |
| How to interpret a legacy name? | [Legacy torus check](../04_CERTIFICATES/vp_toral_time_markov_conjugacy.py) runs a finite prefix test and matrix comparison; [Book 01](../01_BOOKS/BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md) separates topological conjugacy from symbolic coding. |
| What does a status guard check? | [Derivation-boundary guard](../04_CERTIFICATES/vp_external_research_status_guard.py) checks registry statuses and theorem names; verify mathematical scope via [Lean types](LEAN_REFERENCE_AUDIT.md) and proofs. |
| Where are observational comparisons? | [Book 08, §08.48](../01_BOOKS/BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#0848-desi-baryon-acoustic-oscillations) and the [DR2 replay](../05_EXPERIMENTS/DESI/desi_bao_sde_real_data_summary.md) use the 13-measurement vector and covariance; the [legacy v11.33 script](../04_CERTIFICATES/vp_v1133_bao_sde_reproducible_passport.py) requires an external `BAO_DESI_DR2_DATA_MANIFEST.csv` not bundled in this tree. |

## Reading the Run Protocol

The [standard runner](../README.md#reproduce-a-result) executes each directly
registered script once and writes exit statuses and trailing output lines to
local `.build/cert_results.csv`. The [typed Bartholdi check](../04_CERTIFICATES/vp_scene_bartholdi_typed.py)
verifies full determinants and edge-type coefficients; the [general formula](../03_FORMALIZATION/D0/Integration/V15/Feshbach.lean)
is proved in Lean for arbitrary return weights.

In a clean checkout, fetch the two [DESI DR2 tables](../05_EXPERIMENTS/DESI/phi_step_h_desi_dr2_manifest.json) before a full run (required for the [coupled drift and expansion check](../05_EXPERIMENTS/COUPLED_REDSHIFT_EXPANSION/d0_rdec_01_manifest.json)). The fetch command verifies both SHA-256 digests and replays from the local cache on subsequent runs, matching CI.

```sh
python3 -B 04_CERTIFICATES/vp_phi_step_h_desi_dr2.py --fetch --check
python3 -B tools/run_registered_certs.py --workers 6 --timeout 90
```

The [runner](../tools/run_registered_certs.py) distinguishes four outcomes:

- `PASS`: normal exit without skip markers (may verify a counterexample, a scope boundary, or a sub-lemma).
- `SKIP`: at least one stage skipped; inspect inputs and stdout.
- `OPEN`: requires exit code 2, explicit `RESULT: HONEST-OPEN rc=2`, and `PROOF-TARGET` on all linked claims.
- `FAIL` / `TIMEOUT`: requires root-cause investigation; an early skip never masks a later failure.

Using any result inside the GR derivation additionally requires matching the physical data and hypotheses of the [single-execution architecture](research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations).

## Which Checks an Edit Affects

From the repository root, specify the commit and comparison base and pass a fresh report path:

```sh
D=$(mktemp -d "${TMPDIR:-/tmp}/d0-inputs.XXXXXXXX")
python3 -B tools/research_input_closure.py --ref HEAD --base origin/main --report "$D/paths.json"
printf '%s\n' "$D/paths.json"
python3 -B tools/gr_assembly.py impact --base origin/main
```

Uncertain dependencies remain included. `match` indicates agreement with the current file; `historical-match` refers to a pinned historical revision (`read_revision`, `read_path`, `read_sha256` vs. `actual_sha256`, `maintained_status`); `unpinned` has no fixed checksum; `provenance_ok=true` confirms no digest mismatch was found. `impact` lists assembly applications requiring review without executing certificates.

## Reconciling Against Historical Revisions

Replaying research certificates requires commit history. From a working branch, compare against `origin/main` (or pass `--all` to run all research checks):

```sh
python3 -B tools/run_research_certs.py --ref HEAD --base origin/main --workers 2
```

Files are extracted from the target commit into a temporary worktree so uncommitted edits do not enter the replay. For [explicitly listed historical checks](../tools/receipt_inputs.py), pinned inputs are restored from [history](https://github.com/gvakhrushev/d0_15/tree/be88bf4e895fbc15e12269d47662cc7f318efdf3) and recorded in `historical-receipt-inputs.json`. Applicability to current definitions is checked separately via [Lean builds](../03_FORMALIZATION/README.md#check-a-research-proof).

### When a Script Expects an Earlier Book Revision

The [three-result source reduction check](research/certificates/a4d_native_complete_source_reduction_check.py#L74-L91) pins input digests from revision [2270d3eb](https://github.com/gvakhrushev/d0_15/commit/2270d3eb238e0c078c7696548ee3968106adf272) ([manifest](research/sources/d0_pilot_historical_inputs_2026-11-29/MANIFEST.json#L321-L340)). Direct execution against updated books raises `Frozen SHA256 changed` on Book 03; in an isolated replay [run_research_certs.py](../tools/run_research_certs.py#L200-L248) automatically mounts [pilot_historical_inputs.py](../tools/pilot_historical_inputs.py):

```sh
python3 -B - <<'PY'
from pathlib import Path
import subprocess
import sys
import tempfile

sys.path.insert(0, "tools")
from run_research_certs import run_certificate

root = Path.cwd()
sha = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
name = "02_REGISTRY/research/certificates/a4d_native_complete_source_reduction_check.py"
logs = Path(tempfile.mkdtemp(prefix="d0-pilot-"))
out = run_certificate(root, sha, name, logs)
print(out["status"], out["logs"])
if out["status"] != "PASS":
    raise SystemExit(1)
PY
```

Inspect `historical-pilot-inputs.json` and `stdout.log` (100, 23, and 50 checks) in the temporary log directory. Physical price selection remains open.

## Audit History

[Ten archive-lattice checks](ARCHIVE_CERTIFICATE_REVIEW.md) ·
[November audit of 19 indirectly invoked scripts](CERTIFICATE_CONSUMER_AUDIT_2026_11_28.md) ·
[Archived text inventory](../90_ARCHIVE/d0_registry_2026_12_21/CERTIFICATE_INVENTORY.txt) ·
[Historical snapshot with active links](https://github.com/gvakhrushev/d0_15/blob/be88bf4e895fbc15e12269d47662cc7f318efdf3/02_REGISTRY/CERTIFICATE_INVENTORY.md)
