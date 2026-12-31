# Work Queue & Control Status

Runtime execution status lives in GitHub pull requests; the PR number is the execution ID.

## Repository Task Summary

| Class | PLANNED | IN_PROGRESS | BLOCKED | REVIEW | Total Tracked | WIP (Active / Limit) |
|---|---|---|---|---|---|---|
| CONTROL | 0 | 1 | 0 | 1 | 2 | 2 / 2 |
| EXPENSIVE | 3 | 0 | 0 | 0 | 3 | 0 / 3 |
| WORKER | 1 | 0 | 0 | 0 | 1 | 0 / 10 |
| **Total** | **4** | **1** | **0** | **1** | **6** | **2 / 15** |

## Repository Queue / Control Tasks

| ID | Class | State | Parent | Affected Claims |
|---|---|---|---|---|
| CTRL-A4D-RESOLVED-AFFINE-PROGRAM-WAVE | CONTROL | REVIEW | ROOT | - |
| EXP-A4D-JOINT-RESPONSE-DECOUPLING-MICROSTRUCTURE | EXPENSIVE | PLANNED | CTRL-A4D-RESOLVED-AFFINE-PROGRAM-WAVE | D0-A4D-SECOND-ORDER-ENERGY-COVARIANCE-001 |
| EXP-A4D-RESOLVED-CURVED-STATIONARY-CLOSURE | EXPENSIVE | PLANNED | CTRL-A4D-RESOLVED-AFFINE-PROGRAM-WAVE | D0-A4D-SECOND-ORDER-ENERGY-COVARIANCE-001, D0-AFFINE-CARTAN-PATH-CLOSURE-001 |
| EXP-A4D-RESONANCE-DIVISOR-STRATIFICATION | EXPENSIVE | PLANNED | CTRL-A4D-RESOLVED-AFFINE-PROGRAM-WAVE | D0-A4D-SECOND-ORDER-ENERGY-COVARIANCE-001 |
| WRK-D0-PROOF-ARCHITECTURE-FORMALIZATION | WORKER | PLANNED | CTRL-A4D-RESOLVED-AFFINE-PROGRAM-WAVE | D0-LEAN-CORE-001, D0-LEAN-BRIDGE-001 |
| CTRL-D0-PARALLEL-PROGRAM | CONTROL | IN_PROGRESS | ROOT | - |

## Registry Health & Metrics

- **Assumptions**: 31
- **Legacy Scaffolds Remaining**: 0

### Claims by Exact `release_status`

| Exact `release_status` | Count |
|---|---|
| BRIDGE-ASSUMPTIONS-EXPLICIT | 20 |
| BRIDGE-CALIBRATION | 4 |
| CERT-CLOSED | 187 |
| CORE-FORMALIZED | 393 |
| CORE_BRIDGE_SPLIT | 26 |
| DEPRECATED | 6 |
| EMPIRICAL-PASSPORT | 16 |
| EXTERNAL-BACKGROUND | 1 |
| FORMALISM | 6 |
| NO-GO | 133 |
| NO_GO_PROVED | 6 |
| PASSPORT-CLOSED | 17 |
| PROOF-TARGET | 74 |
| **Total** | **889** |
