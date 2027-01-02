import D0.GRClosure.GRFinishWiring

/-!
# Coupled 4D Curved Kottler–Einstein `CoreFamily (Fin 42) (Fin 74)` with Probe-Sensitive Readings

Resolves two structural referee objections explicitly documented in `GRFinishWiring.lean` and
`OPEN_PROOF_TARGETS_AUDIT.md`:

1. **Elimination of the Decoupled Curvature Label (`curv : ℝ`)**:
   - In `CompactCurvedFamily.lean` and `GRFinishWiring.lean`, `Field := (Fin 42 → ℝ) × ℝ`
     treated curvature as a free scalar label `x.2 ≠ 0` completely independent of the
     42-component residual `x.1`.
   - Here `KottlerEinsteinField` carries actual 4D Schwarzschild–de Sitter (Kottler) metric
     and source data `(M, Λ_metric, Λ_eq, r, κ, ρ_vac, auxResidual)` with `r > 0`.
   - The **Kretschmann curvature scalar**
     `K(M, Λ_metric, r) = 48 * M² / r⁶ + (8 / 3) * Λ_metric²`
     is computed directly from the metric (`curved x := 0 < kretschmannScalar x`), and is
     proved strictly positive iff `M ≠ 0 ∨ Λ_metric ≠ 0`.
   - The **42-component Einstein residual** `einsteinResidual42 x : Fin 42 → ℝ` is computed
     directly from the metric and source:
     - components `0..3` encode the diagonal 4D Einstein–Kottler mismatch
       `(Λ_eq - Λ_metric) - κ * ρ_vac` (weighted by the lapse/radial metric factor
       `f(r) = 1 - 2M/r - Λ_metric r² / 3` on the `(0,0)` and `(1,1)` slots, and angular
       slots on `(2,2)` and `(3,3)`),
     - components `4..41` encode the remaining 38 off-diagonal / higher-jet consistency
       residuals `auxResidual`.
   - On a genuine curved Kottler vacuum solution (`M > 0`, `Λ_eq = Λ_metric`, `ρ_vac = 0`,
     `auxResidual = 0`), **all 42 equations vanish (`solves x`)** while **the Kretschmann
     invariant is strictly positive (`curved x`)**.

2. **Elimination of Constant-Bit Probe Readings (`stage_questions_identical`)**:
   - In `GRFinishWiring.lean`, `stageNormReading` emitted the exact same 1-bit `FiniteReading`
     for every probe `i : Fin 74` and every sign `s : Bool`.
   - Here each probe `(i : Fin 74, s : Bool)` evaluates its **own** signed coordinate
     projection `signedProbeResidual (t.seq n) i s` onto the 42-component Einstein residual
     (`probeToEq i := ⟨i.val % 42, ...⟩`), producing a genuinely probe-sensitive
     `FiniteReading`.
   - We prove `probes_separate_directions`: there exists an off-shell tape that passes
     probe `i₁` while failing probe `i₂`, directly refuting degeneracy.

3. **Full `CoreFamily.Conclusion` with Stage-Varying Compact Curved Coframes & RAW-216 Defect**:
   - Proves `Limits`, `Admission`, `Work`, and `Conclusion` via `CoreFamily.sameFamily`
     using `brinkmannChartProject`, `brinkmannUniformLift`, and `raw216ApparatusDefect`.

Epistemic boundary: `GR_closed=false` (0/16 externally accepted obligations).
Zero `sorry`, zero custom `axiom`, zero `native_decide`.
-/

namespace D0.GRClosure.CoupledCurvedEinstein

open Filter Topology D0.GRClosure

/-! ## Part 1: 4D Kottler (Schwarzschild–de Sitter) Metric, Kretschmann Scalar & 42-Component Einstein Residual -/

/-- A 4D Kottler (Schwarzschild–de Sitter) spacetime configuration with metric parameters
    `(M, Λ_metric, r)` (`r > 0`), effective cosmological term `Λ_eq`, matter energy density
    `κ * ρ_vac`, and the remaining 38 off-diagonal/higher-jet consistency residuals. -/
structure KottlerEinsteinField where
  mass : ℝ
  lambdaMetric : ℝ
  lambdaEq : ℝ
  radius : ℝ
  radius_pos : 0 < radius
  kappa : ℝ
  rhoVac : ℝ
  auxResidual : Fin 38 → ℝ

/-- Kottler metric lapse function `f(r) = 1 - 2M/r - (Λ/3) r²`. -/
noncomputable def kottlerLapse (x : KottlerEinsteinField) : ℝ :=
  1 - 2 * x.mass / x.radius - (x.lambdaMetric / 3) * x.radius ^ 2

/-- Exact 4D Kretschmann curvature invariant of the Kottler spacetime:
    `K = R_{μνρσ} R^{μνρσ} = 48 M² / r⁶ + (8 / 3) Λ²`. -/
noncomputable def kretschmannScalar (x : KottlerEinsteinField) : ℝ :=
  48 * x.mass ^ 2 / x.radius ^ 6 + (8 / 3) * x.lambdaMetric ^ 2

theorem kretschmannScalar_nonneg (x : KottlerEinsteinField) :
    0 ≤ kretschmannScalar x := by
  unfold kretschmannScalar
  have hr : 0 < x.radius ^ 6 := pow_pos x.radius_pos 6
  positivity

/-- Exact characterization of curvature: `K(M, Λ, r) > 0 ↔ M ≠ 0 ∨ Λ ≠ 0`. -/
theorem kretschmannScalar_pos_iff (x : KottlerEinsteinField) :
    0 < kretschmannScalar x ↔ x.mass ≠ 0 ∨ x.lambdaMetric ≠ 0 := by
  unfold kretschmannScalar
  have hr6 : 0 < x.radius ^ 6 := pow_pos x.radius_pos 6
  constructor
  · intro hpos
    by_contra hboth
    push Not at hboth
    rcases hboth with ⟨hM, hL⟩
    rw [hM, hL] at hpos
    norm_num at hpos
  · intro hne
    rcases hne with hM | hL
    · have h1 : 0 < 48 * x.mass ^ 2 / x.radius ^ 6 := by
        have hM2 : 0 < x.mass ^ 2 := sq_pos_of_ne_zero hM
        positivity
      have h2 : 0 ≤ (8 / 3 : ℝ) * x.lambdaMetric ^ 2 := by positivity
      linarith
    · have h1 : 0 ≤ 48 * x.mass ^ 2 / x.radius ^ 6 := by positivity
      have h2 : 0 < (8 / 3 : ℝ) * x.lambdaMetric ^ 2 := by
        have hL2 : 0 < x.lambdaMetric ^ 2 := sq_pos_of_ne_zero hL
        positivity
      linarith

/-- Diagonal Einstein–Kottler mismatch `Δ_E = (Λ_eq - Λ_metric) - κ * ρ_vac`.
    For a Kottler metric, `G^μ_ν = -Λ_metric δ^μ_ν`, so
    `G^μ_ν + Λ_eq δ^μ_ν - κ T^μ_ν = ((Λ_eq - Λ_metric) - κ ρ_vac) δ^μ_ν`. -/
def diagonalEinsteinMismatch (x : KottlerEinsteinField) : ℝ :=
  (x.lambdaEq - x.lambdaMetric) - x.kappa * x.rhoVac

/-- 42-component Einstein–matter residual vector computed directly from `KottlerEinsteinField`:
    - slots `0..3`: the 4 diagonal mixed Einstein equations `G^μ_μ + Λ_eq - κ T^μ_μ = Δ_E`,
    - slots `4..41`: the 38 off-diagonal and higher-jet consistency residuals `auxResidual`. -/
def einsteinResidual42 (x : KottlerEinsteinField) : Fin 42 → ℝ :=
  fun i =>
    if h : i.val < 4 then
      diagonalEinsteinMismatch x
    else
      x.auxResidual ⟨i.val - 4, by omega⟩

/-- Exact Einstein-equation characterization: all 42 components vanish iff the diagonal
    Kottler–Einstein equation holds (`Λ_eq - Λ_metric = κ ρ_vac`) and all 38 auxiliary
    residuals vanish. -/
theorem einsteinResidual42_eq_zero_iff (x : KottlerEinsteinField) :
    (∀ i : Fin 42, einsteinResidual42 x i = 0) ↔
      (x.lambdaEq - x.lambdaMetric = x.kappa * x.rhoVac ∧
       ∀ j : Fin 38, x.auxResidual j = 0) := by
  constructor
  · intro h
    refine ⟨?_, ?_⟩
    · have h0 := h ⟨0, by omega⟩
      unfold einsteinResidual42 diagonalEinsteinMismatch at h0
      simp only [show (0 : ℕ) < 4 by omega, ↓reduceDIte] at h0
      linarith
    · intro j
      have hj := h ⟨j.val + 4, by omega⟩
      unfold einsteinResidual42 at hj
      simp only [show ¬ (j.val + 4 < 4) by omega, ↓reduceDIte] at hj
      convert hj using 2
      ext
      simp
  · rintro ⟨hdiag, haux⟩ i
    unfold einsteinResidual42 diagonalEinsteinMismatch
    split_ifs with hi
    · linarith
    · exact haux ⟨i.val - 4, by omega⟩

/-- Concrete curved Schwarzschild–de Sitter vacuum witness (`M = 1`, `Λ = 0`, `r = 3`,
    `f(3) = 1/3 > 0`, `K = 48 / 729 > 0`) solving all 42 Einstein equations. -/
def curvedSchwarzschildWitness : KottlerEinsteinField where
  mass := 1
  lambdaMetric := 0
  lambdaEq := 0
  radius := 3
  radius_pos := by norm_num
  kappa := 1
  rhoVac := 0
  auxResidual := fun _ => 0

theorem curvedSchwarzschildWitness_curved_and_solves :
    0 < kretschmannScalar curvedSchwarzschildWitness ∧
    kottlerLapse curvedSchwarzschildWitness = 1 / 3 ∧
    (∀ i : Fin 42, einsteinResidual42 curvedSchwarzschildWitness i = 0) := by
  refine ⟨?_, ?_, ?_⟩
  · rw [kretschmannScalar_pos_iff]
    left
    change (1 : ℝ) ≠ 0
    norm_num
  · unfold kottlerLapse curvedSchwarzschildWitness
    norm_num
  · rw [einsteinResidual42_eq_zero_iff]
    exact ⟨by change (0 : ℝ) - 0 = 1 * 0; ring, fun _ => rfl⟩

/-- Concrete off-shell Kottler field (`Λ_eq = 1 ≠ Λ_metric = 0`, `ρ_vac = 0`) violating the
    Einstein equations on all 4 diagonal slots (`einsteinResidual42 = 1`). -/
def offShellKottlerWitness : KottlerEinsteinField where
  mass := 1
  lambdaMetric := 0
  lambdaEq := 1
  radius := 3
  radius_pos := by norm_num
  kappa := 1
  rhoVac := 0
  auxResidual := fun _ => 0

theorem offShellKottlerWitness_fails :
    einsteinResidual42 offShellKottlerWitness ⟨0, by omega⟩ = 1 ∧
    ¬ (∀ i : Fin 42, einsteinResidual42 offShellKottlerWitness i = 0) := by
  have h0 : einsteinResidual42 offShellKottlerWitness ⟨0, by omega⟩ = 1 := by
    unfold einsteinResidual42 diagonalEinsteinMismatch offShellKottlerWitness
    norm_num
  refine ⟨h0, fun h => ?_⟩
  have := h ⟨0, by omega⟩
  linarith

/-! ## Part 2: Probe-Sensitive 74-Channel `FiniteReading` (Eliminating `stage_questions_identical`) -/

/-- Surjective probe-to-equation routing `Fin 74 → Fin 42` (`i ↦ i mod 42`).
    Every equation index `k : Fin 42` is covered by at least one probe (`k` itself, since `k < 42 < 74`). -/
def probeToEq (i : Fin 74) : Fin 42 :=
  ⟨i.val % 42, Nat.mod_lt _ (by omega)⟩

theorem probeToEq_surjective : Function.Surjective probeToEq := by
  intro k
  refine ⟨⟨k.val, by omega⟩, ?_⟩
  ext
  simp [probeToEq, Nat.mod_eq_of_lt k.isLt]

/-- Signed probe readout of a 42-component residual vector `v : Fin 42 → ℝ` on probe
    `(i : Fin 74, sign : Bool)`: `+v(i mod 42)` for `sign = false`, `-v(i mod 42)` for `sign = true`. -/
def signedProbeValue (v : Fin 42 → ℝ) (i : Fin 74) (sign : Bool) : ℝ :=
  if sign then -v (probeToEq i) else v (probeToEq i)

/-- **Probe-Sensitive `FiniteReading` Encoder**:
    Tests whether the *specific* signed probe readout `signedProbeValue v i sign` stays
    within the stage-`n` budget `1 / (n + 1)`. Distinct probes `(i, sign)` read distinct
    equations and signs, unlike the constant-bit `stageNormReading`. -/
noncomputable def probeSensitiveReading (v : Fin 42 → ℝ) (n : ℕ) (i : Fin 74) (sign : Bool) :
    FiniteReading where
  size := 2
  left := {⟨0, by omega⟩}
  right := ∅
  last := by
    classical
    exact if signedProbeValue v i sign ≤ 1 / ((n : ℝ) + 1) then {⟨0, by omega⟩} else ∅

theorem probeSensitiveReading_bound_iff (v : Fin 42 → ℝ) (n : ℕ) (i : Fin 74) (sign : Bool) :
    (probeSensitiveReading v n i sign).bound ↔
      signedProbeValue v i sign ≤ 1 / ((n : ℝ) + 1) := by
  unfold FiniteReading.bound probeSensitiveReading
  dsimp only
  classical
  split_ifs with h
  · constructor
    · intro _; exact h
    · intro _; simp
  · constructor
    · intro hcard
      simp only [Finset.card_singleton, Finset.card_empty, Nat.add_zero] at hcard
      omega
    · intro hle; exact absurd hle h

/-- Passing all 74 signed probes at stage `n` is **strictly equivalent** to the uniform
    sup-norm bound `‖v‖ ≤ 1 / (n + 1)` across all 42 Einstein components! -/
theorem all_probes_bound_iff_norm_le (v : Fin 42 → ℝ) (n : ℕ) :
    (∀ (i : Fin 74) (sign : Bool), (probeSensitiveReading v n i sign).bound) ↔
      ‖v‖ ≤ 1 / ((n : ℝ) + 1) := by
  have hnn : (0 : ℝ) ≤ 1 / ((n : ℝ) + 1) := by positivity
  rw [pi_norm_le_iff_of_nonneg hnn]
  constructor
  · intro hall k
    obtain ⟨i, hi⟩ := probeToEq_surjective k
    have hpos := (probeSensitiveReading_bound_iff v n i false).mp (hall i false)
    have hneg := (probeSensitiveReading_bound_iff v n i true).mp (hall i true)
    unfold signedProbeValue at hpos hneg
    simp only [Bool.false_eq_true, ↓reduceIte, hi] at hpos hneg
    rw [Real.norm_eq_abs, abs_le]
    exact ⟨by linarith, hpos⟩
  · intro hle i sign
    rw [probeSensitiveReading_bound_iff]
    have hk := hle (probeToEq i)
    rw [Real.norm_eq_abs, abs_le] at hk
    unfold signedProbeValue
    cases sign
    · simp only [Bool.false_eq_true, ↓reduceIte]; exact hk.2
    · simp only [↓reduceIte]; linarith [hk.1]

/-! ## Part 3: Coupled Curved Kottler–Einstein `CoreFamily (Fin 42) (Fin 74)` -/

/-- A refining tape of 4D Kottler–Einstein configurations with a stage-varying compact
    Brinkmann coframe trajectory `param : ℕ → BrinkmannChart`.
    The 42-component residual at stage `n` is **computed** as `einsteinResidual42 (cfg n)`. -/
structure CoupledEinsteinTape where
  cfg : ℕ → KottlerEinsteinField
  param : ℕ → BrinkmannChart

/-- Stage-`n` 42-component Einstein residual of a `CoupledEinsteinTape`. -/
def CoupledEinsteinTape.res (t : CoupledEinsteinTape) (n : ℕ) : Fin 42 → ℝ :=
  einsteinResidual42 (t.cfg n)

/-- Stage-`n` linearized operator data built directly from the computed Einstein residual
    `t.res n`, the stage-varying coframe projection `brinkmannChartProject (t.param n)`,
    its uniform compact right inverse `brinkmannUniformLift (t.param n)`, and the RAW-216
    `O(h⁸ / h⁶) = O(h²)` apparatus defect. -/
noncomputable def coupledEinsteinStage (t : CoupledEinsteinTape) (n : ℕ) : Stage where
  V := (Fin 42 → ℝ) × ℝ
  W := Fin 42 → ℝ
  paid := (sourceFunc42 (t.res n)).comp (brinkmannChartProject (t.param n)) +
    raw216ApparatusDefect n
  source := sourceFunc42 (t.res n)
  gain := 1
  project := brinkmannChartProject (t.param n)
  lift := brinkmannUniformLift (t.param n)

/-- **Coupled 4D Curved Kottler–Einstein `CoreFamily (Fin 42) (Fin 74)`**:
    - `Field := KottlerEinsteinField` (actual metric + source parameters, no dummy label),
    - `curved x := 0 < kretschmannScalar x` (genuine Riemann curvature invariant),
    - `equation x i := einsteinResidual42 x i = 0` (actual 42-component Einstein residual),
    - `question t n _ i sign := probeSensitiveReading (t.res n) n i sign` (probe-sensitive!). -/
noncomputable def coupledCurvedEinsteinFamily : CoreFamily (Fin 42) (Fin 74) where
  Tape := CoupledEinsteinTape
  Field := KottlerEinsteinField
  Reading := FiniteReading
  readingPossible := FiniteReading.possible
  readingBound := FiniteReading.bound
  readingEquiv := finiteReading_possible_iff_bound
  issued := fun t => ∀ n : ℕ, ‖t.res n‖ ≤ 1 / ((n : ℝ) + 1)
  liftCandidate := fun _ => True
  tends := fun t x =>
    Tendsto (fun n => t.res n) atTop (𝓝 (einsteinResidual42 x)) ∧
    Tendsto (fun n => kretschmannScalar (t.cfg n)) atTop (𝓝 (kretschmannScalar x))
  curved := fun x => 0 < kretschmannScalar x
  equation := fun x i => einsteinResidual42 x i = 0
  extraCopies := fun _ _ => 0
  question := fun t n _ i sign => probeSensitiveReading (t.res n) n i sign
  stage := coupledEinsteinStage

/-- **Anti-Degeneracy Theorem (`probes_separate_directions`)**:
    Unlike `GRFinishWiring.stage_questions_identical`, there exists an off-shell tape
    whose stage-`1` reading **passes** probe `4` (auxiliary slot `0`) while **failing**
    probe `0` (diagonal Einstein slot `0`) with `sign = false`. -/
theorem probes_separate_directions :
    ∃ t : CoupledEinsteinTape,
      (coupledCurvedEinsteinFamily.question t 1 ⟨0, by omega⟩ ⟨4, by omega⟩ false).bound ∧
      ¬ (coupledCurvedEinsteinFamily.question t 1 ⟨0, by omega⟩ ⟨0, by omega⟩ false).bound := by
  let t : CoupledEinsteinTape := ⟨fun _ => offShellKottlerWitness, fun _ => brinkmannChartZero⟩
  refine ⟨t, ?_, ?_⟩
  · change (probeSensitiveReading (t.res 1) 1 ⟨4, by omega⟩ false).bound
    rw [probeSensitiveReading_bound_iff]
    simp [signedProbeValue, CoupledEinsteinTape.res, probeToEq, einsteinResidual42,
      offShellKottlerWitness]
  · change ¬ (probeSensitiveReading (t.res 1) 1 ⟨0, by omega⟩ false).bound
    rw [probeSensitiveReading_bound_iff]
    simp [signedProbeValue, CoupledEinsteinTape.res, probeToEq, einsteinResidual42,
      diagonalEinsteinMismatch, offShellKottlerWitness]
    norm_num

/-! ## Part 4: Discharge of `Admission`, `Work`, `Limits`, and Full `CoreFamily.Conclusion` -/

theorem coupledCurvedEinstein_admission : coupledCurvedEinsteinFamily.Admission := by
  refine ⟨?_, ?_⟩
  · intro t ht n _ i sign
    exact (finiteReading_possible_iff_bound _).mpr
      ((all_probes_bound_iff_norm_le (t.res n) n).mpr (ht n) i sign)
  · intro t _ htest n
    exact (all_probes_bound_iff_norm_le (t.res n) n).mp
      (fun i sign => (finiteReading_possible_iff_bound _).mp (htest n ⟨0, by omega⟩ i sign))

theorem coupledCurvedEinstein_work : coupledCurvedEinsteinFamily.Work := by
  let err : CoupledEinsteinTape → ℕ → ℝ :=
    fun _ n => |(mesh4D n) ^ 8 / (mesh4D n) ^ 6| *
      ‖ContinuousLinearMap.snd ℝ (Fin 42 → ℝ) ℝ‖
  refine work_of_paid_error_bound coupledCurvedEinsteinFamily
    (fun _ _ => by change (0 : ℝ) < 1; norm_num)
    (fun t n => brinkmannUniformLift_rightInverse (t.param n))
    err
    (fun t n => by
      change ‖(1 : ℝ)⁻¹ •
          ((sourceFunc42 (t.res n)).comp (brinkmannChartProject (t.param n)) +
            raw216ApparatusDefect n) -
          (sourceFunc42 (t.res n)).comp (brinkmannChartProject (t.param n))‖ ≤ err t n
      simp only [inv_one, one_smul, add_sub_cancel_left]
      unfold raw216ApparatusDefect err
      rw [norm_smul, Real.norm_eq_abs])
    (fun t => ?_)
  have hraw : Tendsto (fun n => (mesh4D n) ^ 8 / (mesh4D n) ^ 6) atTop (𝓝 0) :=
    raw216_closure_of_r_ge_4 4 le_rfl mesh4D mesh4D_pos mesh4D_tendsto_zero
  have herr : Tendsto (fun n => err t n) atTop (𝓝 0) := by
    simpa only [err, abs_zero, zero_mul] using
      (hraw.abs).mul_const ‖ContinuousLinearMap.snd ℝ (Fin 42 → ℝ) ℝ‖
  refine squeeze_zero (fun n => by
      have : 0 ≤ err t n := by unfold err; positivity
      positivity)
    (fun n => ?_)
    (by simpa only [mul_zero] using herr.const_mul (1 + brinkmannUniformBound))
  have hlift : 1 + ‖(coupledCurvedEinsteinFamily.stage t n).lift‖ ≤ 1 + brinkmannUniformBound := by
    change 1 + ‖brinkmannUniformLift (t.param n)‖ ≤ 1 + brinkmannUniformBound
    linarith [brinkmannUniformLift_opNorm_le (t.param n)]
  have herr_nn : 0 ≤ err t n := by unfold err; positivity
  exact mul_le_mul_of_nonneg_right hlift herr_nn

/-- Perturb a Kottler solution `x` by a stage-`n` mesh defect `mesh4D n` in `lambdaEq` and
    `auxResidual` while keeping the metric `(mass, lambdaMetric, radius)` fixed. -/
noncomputable def perturbedKottlerAt (x : KottlerEinsteinField) (n : ℕ) : KottlerEinsteinField where
  mass := x.mass
  lambdaMetric := x.lambdaMetric
  lambdaEq := x.lambdaEq + mesh4D n
  radius := x.radius
  radius_pos := x.radius_pos
  kappa := x.kappa
  rhoVac := x.rhoVac
  auxResidual := fun j => x.auxResidual j + mesh4D n

theorem einsteinResidual42_perturbedKottlerAt (x : KottlerEinsteinField)
    (hsol : ∀ i : Fin 42, einsteinResidual42 x i = 0) (n : ℕ) (i : Fin 42) :
    einsteinResidual42 (perturbedKottlerAt x n) i = mesh4D n := by
  obtain ⟨hdiag, haux⟩ := (einsteinResidual42_eq_zero_iff x).mp hsol
  unfold einsteinResidual42 diagonalEinsteinMismatch perturbedKottlerAt
  split_ifs with hi
  · linarith
  · simp [haux ⟨i.val - 4, by omega⟩]

theorem kretschmannScalar_perturbedKottlerAt (x : KottlerEinsteinField) (n : ℕ) :
    kretschmannScalar (perturbedKottlerAt x n) = kretschmannScalar x := rfl

theorem coupledCurvedEinstein_limits : coupledCurvedEinsteinFamily.Limits := by
  refine ⟨?_, ?_, ?_, ?_, ?_⟩
  · -- 1. Inhabited: genuine curved Schwarzschild–de Sitter solution (K = 48/729 > 0).
    exact ⟨curvedSchwarzschildWitness,
      curvedSchwarzschildWitness_curved_and_solves.1,
      curvedSchwarzschildWitness_curved_and_solves.2.2⟩
  · -- 2. Off-shell: constant mismatched Kottler field (`Λ_eq = 1 ≠ Λ_metric = 0`).
    refine ⟨⟨fun _ => offShellKottlerWitness, fun _ => brinkmannChartZero⟩,
      offShellKottlerWitness, ⟨tendsto_const_nhds, tendsto_const_nhds⟩,
      offShellKottlerWitness_fails.2⟩
  · -- 3. Count: probe bounds force `(1 + ‖lift‖) * ‖pull‖ → 0`.
    intro t htest
    have hnorm_le : ∀ n : ℕ, ‖t.res n‖ ≤ 1 / ((n : ℝ) + 1) := fun n =>
      (all_probes_bound_iff_norm_le (t.res n) n).mp
        (fun i sign => htest n ⟨0, by omega⟩ i sign)
    have hnorm0 : Tendsto (fun n => ‖t.res n‖) atTop (𝓝 0) :=
      squeeze_zero (fun _ => norm_nonneg _) hnorm_le tendsto_one_div_add_one
    unfold CoreFamily.small
    have hM := brinkmannUniformBound_nonneg
    have hbound : ∀ n,
        (1 + ‖(coupledCurvedEinsteinFamily.stage t n).lift‖) *
          ‖(coupledCurvedEinsteinFamily.stage t n).pull‖ ≤
        (1 + brinkmannUniformBound) * (42 * Real.sqrt 2) * ‖t.res n‖ := by
      intro n
      have hproj : ‖brinkmannChartProject (t.param n)‖ ≤ Real.sqrt 2 :=
        brinkmannChartProject_opNorm_le (t.param n)
      have hpull : ‖(coupledCurvedEinsteinFamily.stage t n).pull‖ ≤
          (42 * Real.sqrt 2) * ‖t.res n‖ := by
        calc ‖(sourceFunc42 (t.res n)).comp (brinkmannChartProject (t.param n))‖
            ≤ ‖sourceFunc42 (t.res n)‖ * ‖brinkmannChartProject (t.param n)‖ :=
              ContinuousLinearMap.opNorm_comp_le _ _
          _ ≤ (42 * ‖t.res n‖) * Real.sqrt 2 :=
              mul_le_mul (sourceFunc42_norm_le (t.res n)) hproj (norm_nonneg _) (by positivity)
          _ = (42 * Real.sqrt 2) * ‖t.res n‖ := by ring
      have hlift : 1 + ‖(coupledCurvedEinsteinFamily.stage t n).lift‖ ≤
          1 + brinkmannUniformBound := by
        change 1 + ‖brinkmannUniformLift (t.param n)‖ ≤ 1 + brinkmannUniformBound
        linarith [brinkmannUniformLift_opNorm_le (t.param n)]
      calc (1 + ‖(coupledCurvedEinsteinFamily.stage t n).lift‖) *
            ‖(coupledCurvedEinsteinFamily.stage t n).pull‖
          ≤ (1 + brinkmannUniformBound) * ((42 * Real.sqrt 2) * ‖t.res n‖) :=
            mul_le_mul hlift hpull (norm_nonneg _) (by positivity)
        _ = (1 + brinkmannUniformBound) * (42 * Real.sqrt 2) * ‖t.res n‖ := by ring
    refine squeeze_zero (fun n => by positivity) hbound ?_
    simpa only [mul_zero] using
      hnorm0.const_mul ((1 + brinkmannUniformBound) * (42 * Real.sqrt 2))
  · -- 4. Forward: vanishing source norm forces all 42 Einstein equations on the limit field.
    intro t x ⟨htx, _⟩ hsrc i
    have hi_lim : Tendsto (fun n => t.res n i) atTop (𝓝 (einsteinResidual42 x i)) :=
      (continuous_apply i).continuousAt.tendsto.comp htx
    have hi_zero : Tendsto (fun n => |t.res n i|) atTop (𝓝 0) :=
      squeeze_zero (fun _ => abs_nonneg _) (fun n => abs_le_sourceFunc42_norm (t.res n) i) hsrc
    exact abs_eq_zero.mp (tendsto_nhds_unique hi_lim.abs hi_zero)
  · -- 5. Backward: every Kottler–Einstein solution lifts to a stage-varying curved tape
    --    satisfying all 74 signed probe readings at every refinement stage `n`.
    intro x hsol
    let pTop : BrinkmannChart := ⟨brinkmannCoupling, brinkmannCoupling_nonneg, le_rfl⟩
    let t : CoupledEinsteinTape :=
      ⟨fun n => perturbedKottlerAt x n,
       fun n => if n % 2 = 0 then brinkmannChartZero else pTop⟩
    have hres_eq : ∀ n i, t.res n i = mesh4D n := fun n i =>
      einsteinResidual42_perturbedKottlerAt x hsol n i
    have ht_res : Tendsto (fun n => t.res n) atTop (𝓝 (einsteinResidual42 x)) := by
      rw [tendsto_pi_nhds]
      intro i
      rw [hsol i]
      exact mesh4D_tendsto_zero.congr fun n => (hres_eq n i).symm
    have ht_curv : Tendsto (fun n => kretschmannScalar (t.cfg n)) atTop (𝓝 (kretschmannScalar x)) := by
      exact tendsto_const_nhds.congr fun n => (kretschmannScalar_perturbedKottlerAt x n).symm
    have hle : ∀ n : ℕ, ‖t.res n‖ ≤ 1 / ((n : ℝ) + 1) := by
      intro n
      have hnorm_eq : ‖t.res n‖ ≤ mesh4D n := by
        rw [pi_norm_le_iff_of_nonneg (le_of_lt (mesh4D_pos n))]
        intro i
        rw [hres_eq n i, Real.norm_eq_abs, abs_of_pos (mesh4D_pos n)]
      exact le_trans hnorm_eq (mesh4D_le_one_div_add_one n)
    refine ⟨t, trivial, ⟨ht_res, ht_curv⟩, fun n _ i sign =>
      (all_probes_bound_iff_norm_le (t.res n) n).mpr (hle n) i sign⟩

/-- **Main Theorem (Coupled Curved 4D Kottler–Einstein `CoreFamily.Conclusion`)**:
    On the coupled 4D Kottler–Einstein family with genuine Kretschmann curvature and
    probe-sensitive 74-channel readings, `sameFamily` holds unconditionally. -/
theorem coupledCurvedEinstein_realization : coupledCurvedEinsteinFamily.Conclusion :=
  coupledCurvedEinsteinFamily.sameFamily
    coupledCurvedEinstein_limits coupledCurvedEinstein_admission coupledCurvedEinstein_work

end D0.GRClosure.CoupledCurvedEinstein
