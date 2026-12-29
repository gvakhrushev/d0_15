import D0.Condensed.SectionCriterion
import D0.GRClosure.CoreFamily

/-!
# A sufficient finite readout estimate for an abstract family

The discrepancy must be bounded on each unit variation of the actual stage.
The gain, lift and norm come from the stage. No equality of the domains of
distinct stages, fixed truncation rate, or boundedness of the lifts is assumed.
-/

noncomputable section

namespace D0.Condensed.SectionOperator

open Filter Topology D0.GRClosure

/-- A row may vary with the history and stage. The cut and the budget are
uniform over unit variations at that stage. Only the absolute difference needs
a tail bound. Common terms can cancel. -/
structure RowReadout (s : Stage) (p : ℝ) where
  a : ℕ → ℝ
  cut : ℕ
  budget : ℝ
  nonnegative : 0 ≤ budget
  tail : ℝ
  decay : Tendsto a atTop (𝓝 0)
  bound : ∀ j ≥ cut, |a j| ≤ tail
  read : ∀ v : s.V, ‖v‖ = 1 → ∃ x : ℕ → ℝ, Bound p budget x ∧
    |(s.normalized - s.pull) v| ≤
      |(∑' j, a j * x j) - ∑ j ∈ Finset.range cut, a j * x j|

variable {p : ℝ} {E P : Type} {F : CoreFamily E P}

/-- The full operator norm follows by testing the unit sphere, including
the case of a zero-dimensional space with empty sphere. -/
theorem RowReadout.norm_le {s : Stage} (r : RowReadout s p)
    (hp : 0 < p) (h1 : p ≤ 1) :
    ‖s.normalized - s.pull‖ ≤ r.tail * r.budget ^ p⁻¹ := by
  have hd := (abs_nonneg _).trans (r.bound r.cut le_rfl)
  refine ContinuousLinearMap.opNorm_le_of_unit_norm
    (mul_nonneg hd (Real.rpow_nonneg r.nonnegative _)) ?_
  intro v hv
  obtain ⟨x, hx, he⟩ := r.read v hv
  rw [Real.norm_eq_abs]
  exact he.trans (row_error hp h1 r.decay hx hd r.bound)

theorem work_of_row_error (hp : 0 < p) (h1 : p ≤ 1)
    (positive : ∀ t n, 0 < (F.stage t n).gain)
    (right : ∀ t n, Function.RightInverse (F.stage t n).lift (F.stage t n).project)
    (r : ∀ t n, RowReadout (F.stage t n) p)
    (rate : ∀ t, Tendsto (fun n => (1 + ‖(F.stage t n).lift‖) *
      ((r t n).tail * (r t n).budget ^ p⁻¹)) atTop (𝓝 0)) :
    F.Work := by
  refine ⟨positive, right, fun t => ?_⟩
  unfold CoreFamily.small
  exact squeeze_zero (fun n => by positivity)
    (fun n => mul_le_mul_of_nonneg_left ((r t n).norm_le hp h1) (by positivity)) (rate t)

/-- Only the work estimate is replaced. Issuance and both limits remain
assumptions of the very same family. -/
theorem sameFamily_of_row_error (hp : 0 < p) (h1 : p ≤ 1)
    (limits : F.Limits) (admission : F.Admission)
    (positive : ∀ t n, 0 < (F.stage t n).gain)
    (right : ∀ t n, Function.RightInverse (F.stage t n).lift (F.stage t n).project)
    (r : ∀ t n, RowReadout (F.stage t n) p)
    (rate : ∀ t, Tendsto (fun n => (1 + ‖(F.stage t n).lift‖) *
      ((r t n).tail * (r t n).budget ^ p⁻¹)) atTop (𝓝 0)) :
    F.Conclusion :=
  F.sameFamily limits admission (work_of_row_error hp h1 positive right r rate)

end D0.Condensed.SectionOperator
