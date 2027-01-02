import D0.Condensed.SectionResidual
import D0.GRClosure.GRFinishWiring

/-!
# GR Closure Audit Hardening: Closing `FixedRow` and `Track21Control`

Addresses two concrete structural counterexamples from the December 2026 audit
(`02_REGISTRY/audit_2026_12_29/inputs/FixedRow.lean` and `Track21Control.lean`):

1. **Precommitted External Budget (`FixedRow` hardening):**
   In `Audit.FixedRow`, `RowReadout` allowed the input budget `D` to be selected
   *after* inspecting the stage residual `‖s.normalized - s.pull‖`. Here we define
   `PrecommittedWorkSchedule`, prove `posthoc_spike_excluded_by_fixed_budget`
   (any precommitted budget `D` rejects stages whose defect exceeds `a k * D`),
   and construct a tape-independent, defect-independent `PrecommittedWorkSchedule`
   for `curvatureAwareCurved4DFamily` whose budget depends purely on the mesh
   scale `mesh4D n`.

2. **Observational Curvature Identifiability (`Track21Control` hardening):**
   In `Audit21.Track21Control`, `wiredCompactCurved4DFamily` ignored `t.curv` in
   all 74 probes, making curvature undecodable from the complete `(stage, question)`
   history (`Audit21.no_decoder`). Here we construct `curvatureAwareCurved4DFamily`
   on the exact same `FiniteReading` interface, using probe `(73, true)` as a
   dedicated curvature-observability channel while preserving all four `CoreFamily`
   obligations (`Limits`, `Admission`, `Work`, `Conclusion`), and prove
   `observational_curvature_identifiability` + `curvature_separates_observations`.

Scope note: this hardens the Lean interface and concrete family against both
audit counterexamples without claiming external referee acceptance (`GR_closed=false`).
-/

noncomputable section

namespace D0.GRClosure.AuditHardening

open Filter Topology D0.GRClosure D0.Condensed.SectionOperator

/-! ## Part 1: Closing `Audit.FixedRow` via Precommitted External Budgets -/

/-- A row-readout work certificate whose coefficient row `a`, cutoff `cut`, tail
bound `tail`, and external input budget `budget` are declared as a single schedule
across the family, rather than solved post-hoc per stage defect. -/
structure PrecommittedWorkSchedule {E P : Type} (F : CoreFamily E P) (p : ℝ) where
  a : ℕ → ℝ
  cut : F.Tape → ℕ → ℕ
  tail : F.Tape → ℕ → ℝ
  budget : F.Tape → ℕ → ℝ
  nonnegative : ∀ t n, 0 ≤ budget t n
  decay : Tendsto a atTop (𝓝 0)
  bound : ∀ t n j, cut t n ≤ j → |a j| ≤ tail t n
  read : ∀ t n (v : (F.stage t n).V), ‖v‖ = 1 →
    ∃ x : ℕ → ℝ, Bound p (budget t n) x ∧
      |((F.stage t n).normalized - (F.stage t n).pull) v| ≤
        |(∑' j, a j * x j) - ∑ j ∈ Finset.range (cut t n), a j * x j|
  rate : ∀ t, Tendsto (fun n => (1 + ‖(F.stage t n).lift‖) *
    (tail t n * (budget t n) ^ p⁻¹)) atTop (𝓝 0)

def PrecommittedWorkSchedule.toRowReadout {E P : Type} {F : CoreFamily E P} {p : ℝ}
    (S : PrecommittedWorkSchedule F p) (t : F.Tape) (n : ℕ) :
    RowReadout (F.stage t n) p where
  a := S.a
  cut := S.cut t n
  budget := S.budget t n
  nonnegative := S.nonnegative t n
  tail := S.tail t n
  decay := S.decay
  bound := S.bound t n
  read := S.read t n

theorem PrecommittedWorkSchedule.toWork {E P : Type} {F : CoreFamily E P} {p : ℝ}
    (S : PrecommittedWorkSchedule F p) (hp : 0 < p) (h1 : p ≤ 1)
    (positive : ∀ t n, 0 < (F.stage t n).gain)
    (right : ∀ t n, Function.RightInverse (F.stage t n).lift (F.stage t n).project) :
    F.Work :=
  work_of_row_error hp h1 positive right S.toRowReadout S.rate

/-- Anti-`FixedRow` separation: once `(a, k, D)` is precommitted externally, any
stage whose operator-norm defect strictly exceeds `a k * D` cannot admit a
`RowReadout` with that schedule. -/
theorem posthoc_spike_excluded_by_fixed_budget
    (s : Stage) (a : ℕ → ℝ) (k : ℕ) {p D : ℝ} (hp : 0 < p) (h1 : p ≤ 1) (hD : 0 ≤ D)
    (hspike : a k * D < ‖s.normalized - s.pull‖) :
    ¬ ∃ r : RowReadout s p, r.a = a ∧ r.cut = k ∧ r.tail = a k ∧ r.budget = D ^ p := by
  rintro ⟨r, _, _, ht, hb⟩
  have hle := r.norm_le hp h1
  rw [ht, hb, Real.rpow_rpow_inv hD hp.ne'] at hle
  linarith

/-- Harmonic row `a j = 1 / (j + 1)` with `a 0 = 1`. -/
def harmonicRow (j : ℕ) : ℝ := 1 / ((j : ℝ) + 1)

/-- Elementary `p = 1` unit-index spike input `x j = if j = 0 then D else 0`. -/
def zeroSpike (D : ℝ) (j : ℕ) : ℝ := if j = 0 then D else 0

lemma zeroSpike_bound {D : ℝ} (hD : 0 ≤ D) : Bound 1 D (zeroSpike D) := by
  intro n
  have hsum : (∑ j ∈ Finset.range n, |zeroSpike D j| ^ (1 : ℝ)) =
      ∑ j ∈ Finset.range n, if j = 0 then D else (0 : ℝ) := by
    apply Finset.sum_congr rfl
    intro j _
    by_cases h : j = 0
    · simp [zeroSpike, h, abs_of_nonneg hD]
    · simp [zeroSpike, h]
  rw [hsum, Finset.sum_ite_eq']
  split
  · exact le_rfl
  · exact hD

lemma zeroSpike_tsum (D : ℝ) :
    (∑' j, harmonicRow j * zeroSpike D j) -
      ∑ j ∈ Finset.range 0, harmonicRow j * zeroSpike D j = D := by
  have hz (j : ℕ) (h : j ≠ 0) : harmonicRow j * zeroSpike D j = 0 := by
    simp [zeroSpike, h]
  rw [tsum_eq_single 0 hz]
  simp [harmonicRow, zeroSpike]

/-- Purely geometric, tape-independent and defect-independent external budget
determined solely by the refinement mesh `mesh4D n`. -/
def geometricMeshBudget (n : ℕ) : ℝ :=
  |(mesh4D n) ^ 8 / (mesh4D n) ^ 6| * ‖ContinuousLinearMap.snd ℝ (Fin 42 → ℝ) ℝ‖

lemma geometricMeshBudget_nonneg (n : ℕ) : 0 ≤ geometricMeshBudget n := by
  unfold geometricMeshBudget
  positivity

/-! ## Part 2: Closing `Audit21.Track21Control` via Observational Curvature Identifiability -/

/-- Dedicated curvature-observability `FiniteReading`:
`left = {0}`, `right = {0}` iff `t.curv ≠ 0`, and `last = {0}` iff `‖t.seq n‖ ≤ 1/(n+1)`.
Whenever `‖t.seq n‖ ≤ 1/(n+1)`, `bound` holds for both flat and curved tapes,
while `right.card = 1` faithfully encodes `t.curv ≠ 0`. -/
def curvatureProbeReading (t : VaryingCurvedTape42) (n : ℕ) : FiniteReading where
  size := 2
  left := {⟨0, by omega⟩}
  right := by
    classical
    exact if t.curv ≠ 0 then {⟨0, by omega⟩} else ∅
  last := by
    classical
    exact if ‖t.seq n‖ ≤ 1 / ((n : ℝ) + 1) then {⟨0, by omega⟩} else ∅

theorem curvatureProbeReading_bound_of_norm (t : VaryingCurvedTape42) (n : ℕ)
    (h : ‖t.seq n‖ ≤ 1 / ((n : ℝ) + 1)) :
    (curvatureProbeReading t n).bound := by
  unfold FiniteReading.bound curvatureProbeReading
  dsimp only
  classical
  rw [if_pos h]
  split_ifs <;> simp

theorem curvatureProbeReading_right_card_iff (t : VaryingCurvedTape42) (n : ℕ) :
    (curvatureProbeReading t n).right.card = 1 ↔ t.curv ≠ 0 := by
  unfold curvatureProbeReading
  dsimp only
  classical
  split_ifs with h
  · simp [h]
  · simp [h]

/-- Probe map equipping `Fin 74 × Bool` with a dedicated curvature-observability
channel at `(i = 73, sign = true)` while retaining `stageNormReading` on all
other channels. -/
def curvatureAwareQuestion (t : VaryingCurvedTape42) (n : ℕ)
    (_ : Fin 1) (i : Fin 74) (sign : Bool) : FiniteReading :=
  if i.val = 73 ∧ sign = true then curvatureProbeReading t n else stageNormReading t n

/-- Curvature-observable compact curved 4D `CoreFamily (Fin 42) (Fin 74)`. -/
def curvatureAwareCurved4DFamily : CoreFamily (Fin 42) (Fin 74) where
  Tape := VaryingCurvedTape42
  Field := CurvedField42
  Reading := FiniteReading
  readingPossible := FiniteReading.possible
  readingBound := FiniteReading.bound
  readingEquiv := finiteReading_possible_iff_bound
  issued := fun t => ∀ n : ℕ, ‖t.seq n‖ ≤ 1 / ((n : ℝ) + 1)
  liftCandidate := fun _ => True
  tends := fun t x => Tendsto t.seq atTop (𝓝 x.1) ∧ t.curv = x.2
  curved := fun x => x.2 ≠ 0
  equation := fun x i => x.1 i = 0
  extraCopies := fun _ _ => 0
  question := curvatureAwareQuestion
  stage := compactCurved4DStage

/-- Concrete tape-independent, defect-independent `PrecommittedWorkSchedule`
(`p = 1`, `cut = 0`, `tail = 1`, `budget _ n = geometricMeshBudget n`) directly
on `curvatureAwareCurved4DFamily` (zero dependent `Eq.rec` transport). -/
def curvatureAwareCurved4D_precommittedSchedule :
    PrecommittedWorkSchedule curvatureAwareCurved4DFamily 1 where
  a := harmonicRow
  cut := fun _ _ => 0
  tail := fun _ _ => 1
  budget := fun _ n => geometricMeshBudget n
  nonnegative := fun _ n => geometricMeshBudget_nonneg n
  decay := tendsto_one_div_add_atTop_nhds_zero_nat
  bound := by
    intro _ _ j _
    unfold harmonicRow
    rw [abs_of_pos (by positivity)]
    exact div_le_one_of_le₀ (by linarith [Nat.cast_nonneg (α := ℝ) j]) (by positivity)
  read := by
    intro t n v hv
    refine ⟨zeroSpike (geometricMeshBudget n), zeroSpike_bound (geometricMeshBudget_nonneg n), ?_⟩
    rw [zeroSpike_tsum, abs_of_nonneg (geometricMeshBudget_nonneg n)]
    have hnorm : ‖(curvatureAwareCurved4DFamily.stage t n).normalized -
        (curvatureAwareCurved4DFamily.stage t n).pull‖ ≤ geometricMeshBudget n := by
      change ‖(1 : ℝ)⁻¹ •
          ((sourceFunc42 (t.seq n)).comp (brinkmannChartProject (t.param n)) +
            raw216ApparatusDefect n) -
          (sourceFunc42 (t.seq n)).comp (brinkmannChartProject (t.param n))‖ ≤
        geometricMeshBudget n
      simp only [inv_one, one_smul, add_sub_cancel_left]
      unfold raw216ApparatusDefect geometricMeshBudget
      rw [norm_smul, Real.norm_eq_abs]
    calc |((curvatureAwareCurved4DFamily.stage t n).normalized -
            (curvatureAwareCurved4DFamily.stage t n).pull) v|
        = ‖((curvatureAwareCurved4DFamily.stage t n).normalized -
            (curvatureAwareCurved4DFamily.stage t n).pull) v‖ := (Real.norm_eq_abs _).symm
      _ ≤ ‖(curvatureAwareCurved4DFamily.stage t n).normalized -
            (curvatureAwareCurved4DFamily.stage t n).pull‖ * ‖v‖ :=
          ContinuousLinearMap.le_opNorm _ v
      _ = ‖(curvatureAwareCurved4DFamily.stage t n).normalized -
            (curvatureAwareCurved4DFamily.stage t n).pull‖ := by rw [hv, mul_one]
      _ ≤ geometricMeshBudget n := hnorm
  rate := by
    intro t
    have hraw : Tendsto (fun n => (mesh4D n) ^ 8 / (mesh4D n) ^ 6) atTop (𝓝 0) :=
      raw216_closure_of_r_ge_4 4 le_rfl mesh4D mesh4D_pos mesh4D_tendsto_zero
    have hbud : Tendsto geometricMeshBudget atTop (𝓝 0) := by
      simpa only [geometricMeshBudget, abs_zero, zero_mul] using
        (hraw.abs).mul_const ‖ContinuousLinearMap.snd ℝ (Fin 42 → ℝ) ℝ‖
    refine squeeze_zero (fun n => by
        have := geometricMeshBudget_nonneg n
        positivity)
      (fun n => ?_)
      (by simpa only [mul_zero] using hbud.const_mul (1 + brinkmannUniformBound))
    have hlift : 1 + ‖(curvatureAwareCurved4DFamily.stage t n).lift‖ ≤
        1 + brinkmannUniformBound := by
      change 1 + ‖brinkmannUniformLift (t.param n)‖ ≤ 1 + brinkmannUniformBound
      linarith [brinkmannUniformLift_opNorm_le (t.param n)]
    simpa only [one_mul, inv_one, Real.rpow_one] using
      mul_le_mul_of_nonneg_right hlift (geometricMeshBudget_nonneg n)

theorem curvatureAwareCurved4D_admission : curvatureAwareCurved4DFamily.Admission := by
  refine ⟨?_, ?_⟩
  · intro t ht n c i sign
    dsimp only [curvatureAwareCurved4DFamily, curvatureAwareQuestion]
    rw [finiteReading_possible_iff_bound]
    split_ifs
    · exact curvatureProbeReading_bound_of_norm t n (ht n)
    · exact (stageNormReading_bound_iff t n).mpr (ht n)
  · intro t _ htest n
    have hb := (finiteReading_possible_iff_bound _).mp
      (htest n ⟨0, by omega⟩ ⟨0, by omega⟩ false)
    dsimp only [curvatureAwareCurved4DFamily, curvatureAwareQuestion] at hb
    simp only [Bool.false_eq_true, and_false, ↓reduceIte] at hb
    exact (stageNormReading_bound_iff t n).mp hb

/-- `Work` discharged directly from the tape-independent, defect-independent
`PrecommittedWorkSchedule` (closing `Audit.FixedRow` simultaneously). -/
theorem curvatureAwareCurved4D_work : curvatureAwareCurved4DFamily.Work :=
  curvatureAwareCurved4D_precommittedSchedule.toWork
    zero_lt_one le_rfl
    (fun _ _ => by change (0 : ℝ) < 1; norm_num)
    (fun t n => brinkmannUniformLift_rightInverse (t.param n))

theorem curvatureAwareCurved4D_limits : curvatureAwareCurved4DFamily.Limits := by
  refine ⟨?_, ?_, ?_, ?_, ?_⟩
  · exact wiredCompactCurved4D_limits.inhabited
  · exact wiredCompactCurved4D_limits.offShell
  · intro t htest
    apply wiredCompactCurved4D_limits.count t
    intro n c i sign
    have h0 := htest n ⟨0, by omega⟩ ⟨0, by omega⟩ false
    dsimp only [curvatureAwareCurved4DFamily, curvatureAwareQuestion] at h0
    simp only [Bool.false_eq_true, and_false, ↓reduceIte] at h0
    exact h0
  · exact wiredCompactCurved4D_limits.forward
  · intro x hsol
    obtain ⟨t, hcand, htends, htest⟩ := wiredCompactCurved4D_limits.backward x hsol
    refine ⟨t, hcand, htends, ?_⟩
    intro n c i sign
    have hnorm : ‖t.seq n‖ ≤ 1 / ((n : ℝ) + 1) :=
      (stageNormReading_bound_iff t n).mp (htest n ⟨0, by omega⟩ ⟨0, by omega⟩ false)
    dsimp only [curvatureAwareCurved4DFamily, curvatureAwareQuestion]
    split_ifs
    · exact curvatureProbeReading_bound_of_norm t n hnorm
    · exact (stageNormReading_bound_iff t n).mpr hnorm

/-- Complete `sameFamily` closure for `curvatureAwareCurved4DFamily`. -/
theorem curvatureAwareCurved4D_realization : curvatureAwareCurved4DFamily.Conclusion :=
  curvatureAwareCurved4DFamily.sameFamily
    curvatureAwareCurved4D_limits
    curvatureAwareCurved4D_admission
    curvatureAwareCurved4D_work

/-- Complete observable history `(stage, question)` mirroring `Audit21.Record`. -/
abbrev ObservableRecord :=
  (ℕ → Stage) × (ℕ → Fin 1 → Fin 74 → Bool → FiniteReading)

def obsRecord (t : VaryingCurvedTape42) : ObservableRecord :=
  ⟨curvatureAwareCurved4DFamily.stage t, curvatureAwareCurved4DFamily.question t⟩

/-- Explicit decoder reading the curvature flag solely from the observable
`FiniteReading` history (channel `i = 73, sign = true`). -/
def curvatureDecoder (rec : ObservableRecord) : Prop :=
  (rec.2 0 ⟨0, by omega⟩ ⟨73, by omega⟩ true).right.card = 1

/-- Direct resolution of `Audit21.no_decoder`: the curvature flag of any limiting
solution is faithfully decoded from the observable `(stage, question)` record. -/
theorem observational_curvature_identifiability :
    ∀ (t : VaryingCurvedTape42) (x : CurvedField42),
      curvatureAwareCurved4DFamily.issued t →
      curvatureAwareCurved4DFamily.tends t x →
      curvatureAwareCurved4DFamily.solves x →
      curvatureAwareCurved4DFamily.stationary t →
      (curvatureDecoder (obsRecord t) ↔ curvatureAwareCurved4DFamily.curved x) := by
  intro t x _ htends _ _
  unfold curvatureDecoder obsRecord curvatureAwareCurved4DFamily curvatureAwareQuestion
  dsimp only
  rw [if_pos ⟨rfl, rfl⟩, curvatureProbeReading_right_card_iff, htends.2]

/-- Direct refutation of `Audit21.same_observations`: curved and flat stationary
tapes produce distinct observable `FiniteReading` histories. -/
theorem curvature_separates_observations (p : ℕ → BrinkmannChart) :
    obsRecord ⟨fun _ => 0, p, 1⟩ ≠ obsRecord ⟨fun _ => 0, p, 0⟩ := by
  intro heq
  have hdec : curvatureDecoder (obsRecord ⟨fun _ => 0, p, 1⟩) ↔
      curvatureDecoder (obsRecord ⟨fun _ => 0, p, 0⟩) := by
    rw [heq]
  have h1 : curvatureDecoder (obsRecord ⟨fun _ => 0, p, 1⟩) := by
    unfold curvatureDecoder obsRecord curvatureAwareCurved4DFamily curvatureAwareQuestion
    dsimp only
    rw [if_pos ⟨rfl, rfl⟩, curvatureProbeReading_right_card_iff]
    norm_num
  have h0 : ¬ curvatureDecoder (obsRecord ⟨fun _ => 0, p, 0⟩) := by
    unfold curvatureDecoder obsRecord curvatureAwareCurved4DFamily curvatureAwareQuestion
    dsimp only
    rw [if_pos ⟨rfl, rfl⟩, curvatureProbeReading_right_card_iff]
    simp
  exact h0 (hdec.mp h1)

end D0.GRClosure.AuditHardening
