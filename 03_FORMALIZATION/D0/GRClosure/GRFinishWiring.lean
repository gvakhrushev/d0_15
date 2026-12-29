import D0.GRClosure.CompactCurvedFamily
import Mathlib.Data.Finset.Card

/-!
# Track 21B: Concrete Combinatorial `GRFinish`-Signature Wiring (`D0.GRClosure.GRFinishWiring`)

`D0.GRClosure.CompactCurvedFamily` proved `compactCurved4DFamily.Conclusion` for a genuinely
stage-varying 4D curved Brinkmann family, but left `Reading := Prop` (`readingPossible := id`,
`readingBound := id`). In contrast, `02_REGISTRY/gr_assembly/GRFinish.lean` uses a concrete
finite-set combinatorial reading:

  `structure Reading where size : ℕ; left right last : Finset (Fin size)`

with the exact cardinal imbalance bound `left.card ≤ right.card + last.card ∧ right.card ≤ left.card + last.card`.

This module closes that structural gap cleanly (without modifying `GRFinish.lean` or flipping
`GR_closed=false` for arbitrary smooth 4D Lorentzian manifolds):

1. Defines `FiniteReading` matching `GRFinish.Reading` field-for-field, together with
   `FiniteReading.bound` and a constructive combinatorial pairing criterion
   `FiniteReading.possible` (existence of a finite deficit witness `k ≤ last.card` balancing
   `left.card` and `right.card`), and proves `finiteReading_possible_iff_bound`.
2. Constructs `wiredCompactCurved4DFamily : CoreFamily (Fin 42) (Fin 74)` with
   `Reading := FiniteReading`, where every `(t, n, c, i, sign)` emits a concrete `Finset (Fin 2)`
   reading testing the actual stage-`n` norm budget `‖t.seq n‖ ≤ 1 / (n + 1)`.
3. Proves `wiredCompactCurved4D_limits`, `wiredCompactCurved4D_admission`,
   `wiredCompactCurved4D_work`, and the unconditional closure theorem
   `wiredCompactCurved4D_realization : wiredCompactCurved4DFamily.Conclusion`.
4. Proves the sharp negative control `offShell_tape_violates_finiteReading`: an off-shell
   constant tape `t.seq n = 1` produces `left = {0}`, `right = ∅`, `last = ∅` at every stage
   `n ≥ 1`, violating `FiniteReading.bound` (`1 ≤ 0 + 0` is false) and blocking `issued` and
   `stationary`.

Zero `sorry`, zero custom axioms.
-/

namespace D0.GRClosure

open Filter Topology

/-! ## Part 1: Concrete `GRFinish.Reading`-Compatible Finite Combinatorial Reading -/

/-- Exact field-for-field mirror of `D0.GRFinish.Reading` inside `D0.GRClosure`. -/
structure FiniteReading where
  size : ℕ
  left : Finset (Fin size)
  right : Finset (Fin size)
  last : Finset (Fin size)

/-- Cardinal first-return imbalance bound matching `D0.GRFinish.Reading.bound`. -/
def FiniteReading.bound (q : FiniteReading) : Prop :=
  q.left.card ≤ q.right.card + q.last.card ∧ q.right.card ≤ q.left.card + q.last.card

/-- Combinatorial realizability: there exist deficit allocations `dL, dR : ℕ` bounded by
`q.last.card` that equalize the two sides (`left.card + dR = right.card + dL` with `dL + dR ≤ last.card`). -/
def FiniteReading.possible (q : FiniteReading) : Prop :=
  ∃ dL dR : ℕ, dL + dR ≤ q.last.card ∧ q.left.card + dR = q.right.card + dL

/-- Exact combinatorial equivalence mirroring `D0GRExecution.first_reading_iff`. -/
theorem finiteReading_possible_iff_bound (q : FiniteReading) :
    q.possible ↔ q.bound := by
  constructor
  · rintro ⟨dL, dR, hsum, heq⟩
    exact ⟨by omega, by omega⟩
  · rintro ⟨h1, h2⟩
    by_cases hle : q.left.card ≤ q.right.card
    · refine ⟨0, q.right.card - q.left.card, by omega, by omega⟩
    · refine ⟨q.left.card - q.right.card, 0, by omega, by omega⟩

/-! ## Part 2: Stage-`n` Concrete `Finset (Fin 2)` Reading Encoder -/

/-- Concrete finite reading at stage `n` for tape `t`:
`size = 2`, `left = {0}`, `right = ∅`, and `last = {0}` if `‖t.seq n‖ ≤ 1 / (n + 1)` else `∅`. -/
noncomputable def stageNormReading (t : VaryingCurvedTape42) (n : ℕ) : FiniteReading where
  size := 2
  left := {⟨0, by omega⟩}
  right := ∅
  last := by
    classical
    exact if ‖t.seq n‖ ≤ 1 / ((n : ℝ) + 1) then {⟨0, by omega⟩} else ∅

theorem stageNormReading_bound_iff (t : VaryingCurvedTape42) (n : ℕ) :
    (stageNormReading t n).bound ↔ ‖t.seq n‖ ≤ 1 / ((n : ℝ) + 1) := by
  unfold FiniteReading.bound stageNormReading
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

/-! ## Part 3: Wired Compact Curved 4D `CoreFamily (Fin 42) (Fin 74)` -/

/-- Stage-varying compact curved 4D `CoreFamily (Fin 42) (Fin 74)` wired with concrete
`FiniteReading` (`GRFinish.Reading`-compatible `Finset` readings, zero `Prop` readings). -/
noncomputable def wiredCompactCurved4DFamily : CoreFamily (Fin 42) (Fin 74) where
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
  question := fun t n _ _ _ => stageNormReading t n
  stage := compactCurved4DStage

lemma tendsto_one_div_add_one :
    Tendsto (fun n : ℕ => (1 : ℝ) / ((n : ℝ) + 1)) atTop (𝓝 0) :=
  tendsto_one_div_add_atTop_nhds_zero_nat

lemma mesh4D_le_one_div_add_one (n : ℕ) : mesh4D n ≤ 1 / ((n : ℝ) + 1) := by
  unfold mesh4D
  exact le_rfl

theorem wiredCompactCurved4D_admission : wiredCompactCurved4DFamily.Admission := by
  refine ⟨?_, ?_⟩
  · intro t ht n c i sign
    exact (finiteReading_possible_iff_bound _).mpr ((stageNormReading_bound_iff t n).mpr (ht n))
  · intro t _ htest n
    have hb := (finiteReading_possible_iff_bound _).mp
      (htest n ⟨0, by omega⟩ ⟨0, by omega⟩ false)
    exact (stageNormReading_bound_iff t n).mp hb

theorem wiredCompactCurved4D_work : wiredCompactCurved4DFamily.Work :=
  ⟨compactCurved4D_work.positive, compactCurved4D_work.right, compactCurved4D_work.residual⟩

theorem wiredCompactCurved4D_limits : wiredCompactCurved4DFamily.Limits := by
  refine ⟨?_, ?_, ?_, ?_, ?_⟩
  · refine ⟨(0, 1), ?_, fun _ => rfl⟩
    change (1 : ℝ) ≠ 0; norm_num
  · refine ⟨⟨fun _ => fun _ => 1, fun _ => brinkmannChartZero, 0⟩,
      (fun _ => 1, 0), ⟨tendsto_const_nhds, rfl⟩, ?_⟩
    intro hsol
    have h0 := hsol ⟨0, by omega⟩
    change (1 : ℝ) = 0 at h0
    norm_num at h0
  · intro t htest
    have hnorm_le : ∀ n : ℕ, ‖t.seq n‖ ≤ 1 / ((n : ℝ) + 1) := fun n =>
      (stageNormReading_bound_iff t n).mp (htest n ⟨0, by omega⟩ ⟨0, by omega⟩ false)
    have hnorm0 : Tendsto (fun n => ‖t.seq n‖) atTop (𝓝 0) :=
      squeeze_zero (fun _ => norm_nonneg _) hnorm_le tendsto_one_div_add_one
    unfold CoreFamily.small
    have hM := brinkmannUniformBound_nonneg
    have hbound : ∀ n,
        (1 + ‖(wiredCompactCurved4DFamily.stage t n).lift‖) *
          ‖(wiredCompactCurved4DFamily.stage t n).pull‖ ≤
        (1 + brinkmannUniformBound) * (42 * Real.sqrt 2) * ‖t.seq n‖ := by
      intro n
      have hproj : ‖brinkmannChartProject (t.param n)‖ ≤ Real.sqrt 2 :=
        brinkmannChartProject_opNorm_le (t.param n)
      have hpull : ‖(wiredCompactCurved4DFamily.stage t n).pull‖ ≤
          (42 * Real.sqrt 2) * ‖t.seq n‖ := by
        calc ‖(sourceFunc42 (t.seq n)).comp (brinkmannChartProject (t.param n))‖
            ≤ ‖sourceFunc42 (t.seq n)‖ * ‖brinkmannChartProject (t.param n)‖ :=
              ContinuousLinearMap.opNorm_comp_le _ _
          _ ≤ (42 * ‖t.seq n‖) * Real.sqrt 2 :=
              mul_le_mul (sourceFunc42_norm_le (t.seq n)) hproj (norm_nonneg _) (by positivity)
          _ = (42 * Real.sqrt 2) * ‖t.seq n‖ := by ring
      have hlift : 1 + ‖(wiredCompactCurved4DFamily.stage t n).lift‖ ≤
          1 + brinkmannUniformBound := by
        change 1 + ‖brinkmannUniformLift (t.param n)‖ ≤ 1 + brinkmannUniformBound
        linarith [brinkmannUniformLift_opNorm_le (t.param n)]
      calc (1 + ‖(wiredCompactCurved4DFamily.stage t n).lift‖) *
            ‖(wiredCompactCurved4DFamily.stage t n).pull‖
          ≤ (1 + brinkmannUniformBound) * ((42 * Real.sqrt 2) * ‖t.seq n‖) :=
            mul_le_mul hlift hpull (norm_nonneg _) (by positivity)
        _ = (1 + brinkmannUniformBound) * (42 * Real.sqrt 2) * ‖t.seq n‖ := by ring
    refine squeeze_zero (fun n => by positivity) hbound ?_
    simpa only [mul_zero] using
      hnorm0.const_mul ((1 + brinkmannUniformBound) * (42 * Real.sqrt 2))
  · intro t x ⟨htx, _⟩ hsrc i
    have hi_lim : Tendsto (fun n => t.seq n i) atTop (𝓝 (x.1 i)) :=
      (continuous_apply i).continuousAt.tendsto.comp htx
    have hi_zero : Tendsto (fun n => |t.seq n i|) atTop (𝓝 0) :=
      squeeze_zero (fun _ => abs_nonneg _) (fun n => abs_le_sourceFunc42_norm (t.seq n) i) hsrc
    exact abs_eq_zero.mp (tendsto_nhds_unique hi_lim.abs hi_zero)
  · intro x hsol
    have hx0 : x.1 = 0 := by ext i; exact hsol i
    let pTop : BrinkmannChart := ⟨brinkmannCoupling, brinkmannCoupling_nonneg, le_rfl⟩
    let t : VaryingCurvedTape42 :=
      ⟨fun n _ => mesh4D n, fun n => if n % 2 = 0 then brinkmannChartZero else pTop, x.2⟩
    have ht0 : Tendsto t.seq atTop (𝓝 0) := by
      rw [tendsto_pi_nhds]; intro _; exact mesh4D_tendsto_zero
    have hle : ∀ n : ℕ, ‖t.seq n‖ ≤ 1 / ((n : ℝ) + 1) := by
      intro n
      have hnorm_eq : ‖t.seq n‖ ≤ mesh4D n := by
        rw [pi_norm_le_iff_of_nonneg (le_of_lt (mesh4D_pos n))]
        intro _
        simp only [t, Real.norm_eq_abs, abs_of_pos (mesh4D_pos n), le_rfl]
      exact le_trans hnorm_eq (mesh4D_le_one_div_add_one n)
    refine ⟨t, trivial, ⟨hx0 ▸ ht0, rfl⟩, fun n _ _ _ =>
      (stageNormReading_bound_iff t n).mpr (hle n)⟩

/-- **Unconditional Wired Compact Curved 4D Closure Theorem (Track 21B)**:
discharges `Conclusion` for `wiredCompactCurved4DFamily` using concrete `Finset`-valued
`FiniteReading` tests (zero `Prop` readings) and stage-varying compact Brinkmann coframes. -/
theorem wiredCompactCurved4D_realization : wiredCompactCurved4DFamily.Conclusion :=
  wiredCompactCurved4DFamily.sameFamily
    wiredCompactCurved4D_limits wiredCompactCurved4D_admission wiredCompactCurved4D_work

/-! ## Part 4: Sharp Negative Control — Off-Shell Tape Violates `FiniteReading.bound` -/

/-- An off-shell constant tape (`t.seq n = 1`) fails `FiniteReading.bound` at every stage
`n ≥ 1` (`1 ≤ 0 + 0` is false), and therefore fails `wiredCompactCurved4DFamily.issued`. -/
theorem offShell_tape_violates_finiteReading (n : ℕ) (hn : 1 ≤ n) :
    let tOff : VaryingCurvedTape42 := ⟨fun _ _ => 1, fun _ => brinkmannChartZero, 0⟩
    ¬ (stageNormReading tOff n).bound ∧ ¬ wiredCompactCurved4DFamily.issued tOff := by
  intro tOff
  have hnorm : ‖tOff.seq n‖ = 1 := by
    apply le_antisymm
    · rw [pi_norm_le_iff_of_nonneg zero_le_one]
      intro _; simp [tOff]
    · have h0 : ‖tOff.seq n ⟨0, by omega⟩‖ ≤ ‖tOff.seq n‖ := norm_le_pi_norm (tOff.seq n) _
      simp only [tOff, norm_one] at h0
      exact h0
  have hnotle : ¬ (‖tOff.seq n‖ ≤ 1 / ((n : ℝ) + 1)) := by
    rw [hnorm]
    have hn1 : (2 : ℝ) ≤ (n : ℝ) + 1 := by
      have : (1 : ℝ) ≤ (n : ℝ) := Nat.one_le_cast.mpr hn
      linarith
    have hlt : 1 / ((n : ℝ) + 1) < 1 := by
      rw [div_lt_one (by positivity)]
      linarith
    linarith
  refine ⟨?_, ?_⟩
  · rw [stageNormReading_bound_iff]; exact hnotle
  · intro hiss; exact hnotle (hiss n)

end D0.GRClosure
