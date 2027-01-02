# Audit Hardening (`FixedRow`, `Track21Control`, `AnyCalibration`) and Degree-5 Crossed-Null Cubic Rescue

Date: 2027-01-01
Scope: Theoretical remediation of the three highest-leverage gaps identified in `02_REGISTRY/audit_2026_12_29/AUDIT_RU.md` and `02_REGISTRY/gr_assembly/VIEW.md`. No changes to acceptance decisions (`GR_closed=false`, `0/16` external acceptances).

## 1. Closing `FixedRow` and `Track21Control` (`D0/GRClosure/AuditHardening.lean`)

Lean module: `03_FORMALIZATION/D0/GRClosure/AuditHardening.lean` (pending local `lake build` verification).

- **`Audit.FixedRow` hardening (`PrecommittedWorkSchedule`):** Moves the coefficient row `a`, cutoff `cut`, tail bound `tail`, and external input budget `budget` to a single schedule declared across the entire family before inspecting stage defects.
  - `posthoc_spike_excluded_by_fixed_budget`: proves that once `(a, k, D)` is precommitted externally, any stage with `‖s.normalized - s.pull‖ > a k * D` cannot admit a `RowReadout` with that schedule.
  - `compactCurved4D_precommittedSchedule`: constructs an explicit tape-independent, defect-independent schedule (`p = 1`, `a j = 1/(j+1)`, `cut = 0`, `tail = 1`, `budget _ n = geometricMeshBudget n`) depending solely on `mesh4D n`, and discharges `CoreFamily.Work` from it.
- **`Audit21.Track21Control` hardening (`curvatureAwareCurved4DFamily`):** Retains the exact `FiniteReading` interface (`size, left, right, last`) and dedicates channel `(i = 73, sign = true)` to `curvatureProbeReading`, encoding `right = {0}` iff `t.curv ≠ 0` while keeping `bound` satisfied for both flat and curved tapes whenever `‖t.seq n‖ ≤ 1/(n+1)`.
  - Proves all four obligations: `curvatureAwareCurved4D_limits`, `curvatureAwareCurved4D_admission`, `curvatureAwareCurved4D_work` (via `PrecommittedWorkSchedule`), and `curvatureAwareCurved4D_realization : Conclusion`.
  - Proves `observational_curvature_identifiability` (direct resolution of `Audit21.no_decoder`) and `curvature_separates_observations` (direct refutation of `Audit21.same_observations`) using `curvatureDecoder` acting solely on `(stage, question)`.

Scope boundary: this hardens the Lean interface and concrete 4D family against both audit counterexamples; external referee acceptance of the physical realization remains open (`GR_closed=false`).

## 2. Closing `AnyCalibration` (`D0/Foundation/CostUniqueness.lean`)

Lean module: `03_FORMALIZATION/D0/Foundation/CostUniqueness.lean` (pending local `lake build` verification).

Identifies the exact minimal operational axiom missing between M1 sufficiency and cost-scale uniqueness: **disjoint-support additivity** (`Disjoint s t → cost (s ∪ t) = cost s + cost t`) together with single-site isotropy and positive unit cost (`AdditiveIsotropicMaskCost`).

- `cost_eq_unit_mul_card`: every such cost equals `C.cost {none} * s.card`.
- `trajectory_order_invariant`: any two such scales induce the exact same preorder on all finite trajectories for all tasks and path lengths.
- `prospectiveExecution_transport`: transports any `ProspectiveExecution` optimum under `C₁` directly to an exact `ProspectiveExecution` optimum under `C₂` with the same chosen trajectory.
- `anyCalibration_low_violates_disjoint_add`: sharpness proof that `AnyCalibration.low` strictly violates disjoint-support additivity for every `k ≥ 1` (`5k + 1 < 8k + 1` on `halfMask k false` and `insert none (halfMask k true)`).

Scope boundary: this closes the *scale-selection* gap (`AnyCalibration`) once prospective minimization is assumed; deriving prospective minimization itself from M1 record sufficiency remains an explicit separate layer (`ProspectiveExecution.lean`).

## 3. Degree-5 Crossed-Null `double-null` Cubic Free-Mode Rescue

Artifacts:
- Verifier (pure stdlib `fractions.Fraction`, zero float/modular approximations): `02_REGISTRY/gr_assembly/sources/d0_double_null_degree5_cubic_rescue_2027-01-01/check_degree5_cubic_rescue.py`
- Exact rational witness: `02_REGISTRY/gr_assembly/sources/d0_double_null_degree5_cubic_rescue_2027-01-01/degree5_exact_witness.json`

Prior state: `check_degree5_ward_selected_branch.py` showed that the pinned RREF representative through order 4 has a nonzero coframe-gradient Ward source at `[a^3*b^2]` and `[a^2*b^3]`.

New all-branch findings (exact `F_p` analysis verified by 2-prime CRT reconstruction and standalone exact-`Q` replay):
1. **Degree-4 free modes alone are insufficient:** varying only `ker L_5` at `(3,1), (1,3), (2,2)` yields image rank `13` and cannot cancel either `Ward(3,2)` or `Ward(2,3)`.
2. **The obstruction is a branch artifact, not a 6-plaquette action no-go:** varying 6 compatible cubic free homogeneous modes at `(2,1)` and `(1,2)` (with zero `(3,0)/(0,3)` modes and zero degree-4 kernel shifts) identically cancels both `Ward(3,2)` and `Ward(2,3)` and makes all 40 original Euler rows solvable at `[a^3*b^2]` and `[a^2*b^3]` with spatial-degree-`≤7` corrections (`L_7` rank `1014 / 1440`).
3. **Standalone exact-`Q` certificate:** `check_degree5_cubic_rescue.py` replays `degree5_exact_witness.json` on all 45 integer points of the degree-`≤8` simplex and certifies that all 40 original Euler rows vanish identically in `Q[x,y]` at all 15 retained amplitude coefficients: `(0,0), (1,0), (0,1), (2,0), (0,2), (1,1), (2,1), (1,2), (3,0), (0,3), (2,2), (3,1), (1,3), (3,2), (2,3)` (`EXACT_Q_DEGREE5_CUBIC_RESCUE_PASS`).

Witness summary (exact rational nonzero counts / max denominators):
- `(2,1)` deg 3: 31 / 768
- `(1,2)` deg 3: 30 / 192
- `(2,2)` deg 5: 174 / 3072
- `(3,1)` deg 5: 4 / 3072
- `(1,3)` deg 5: 4 / 384
- `(3,2)` deg 7: 174 / 184320
- `(2,3)` deg 7: 164 / 20480

Scope boundary: certifies exact polynomial vanishing through `[a^3*b^2]` and `[a^2*b^3]` at `h = 1`; degree-6+ continuation (`[a^4*b^2]`, `[a^3*b^3]`, `[a^2*b^4]`), all-order convergence, and physical D0 action selection remain open.
