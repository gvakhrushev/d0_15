import D0.IM.ContinuumFromFractalTick
import D0.Cosmology.ArchiveConvexity

/-!
# D0-IM-PRED-001 — opposite signs for two observables of one prescribed transfer

Use the archive itself for the increment and its ratio to the active amount
for relative growth. No observational fit or physical clock is used here.
-/

namespace D0.IM

open D0

/-- Archive increment after `n` ticks: `ΔBₙ = (1/φ)^{n+2}` (`= (1−1/φ)·(1/φ)ⁿ`). -/
noncomputable def predIncrement (n : ℕ) : ℝ := phi⁻¹ ^ (n + 2)

/-- The driving φ-identity: `1 − 1/φ = (1/φ)²` (the trace fraction equals the squared rate). -/
theorem pred_one_sub_inv_eq_sq : 1 - phi⁻¹ = phi⁻¹ ^ 2 := by
  rw [phi_inv_eq_primitiveRoot]; linear_combination -primitive_root_satisfies

/-- Compute the actual change of the same complementary coordinate. -/
theorem pred_increment_eq (n : ℕ) :
    ladderComplement (n + 1) - ladderComplement n = predIncrement n := by
  unfold ladderComplement predIncrement
  rw [pow_succ, pow_add, ← pred_one_sub_inv_eq_sq]
  ring

theorem pred_growth_eq (n : ℕ) :
    ladderComplement n / ladderAmount n = D0.Cosmology.archiveGrowth n := by
  have hp : 0 < phi := by linarith [phi_gt_one]
  simp only [ladderComplement, ladderAmount, D0.Cosmology.archiveGrowth, inv_pow]
  field_simp

theorem pred_increment_pos (n : ℕ) : 0 < predIncrement n :=
  pow_pos ladder_rate_mem_unit.1 _

/-- Closed form of the second difference: `ΔBₙ₊₁ − ΔBₙ = (1/φ)^{n+2}·(1/φ − 1)`. -/
theorem pred_second_difference (n : ℕ) :
    predIncrement (n + 1) - predIncrement n = phi⁻¹ ^ (n + 2) * (phi⁻¹ - 1) := by
  unfold predIncrement; ring

/-- **Absolute deceleration:** `Δ²Bₙ < 0` for every `n` (the increment strictly decreases). -/
theorem pred_second_difference_neg (n : ℕ) : predIncrement (n + 1) - predIncrement n < 0 := by
  rw [pred_second_difference]
  exact mul_neg_of_pos_of_neg (pred_increment_pos n) (sub_neg.mpr ladder_rate_mem_unit.2)

/-- **Relative acceleration:** the relative archive `φⁿ−1` has strictly positive second difference —
reused verbatim from `D0.Cosmology.archive_growth_strictly_convex` (opposite sign to the absolute one). -/
theorem pred_relative_accelerates (n : ℕ) :
    D0.Cosmology.archiveGrowth (n + 2) - 2 * D0.Cosmology.archiveGrowth (n + 1)
      + D0.Cosmology.archiveGrowth n > 0 :=
  D0.Cosmology.archive_growth_strictly_convex n

/-- **D0-IM-PRED-001.** `1 − 1/φ = (1/φ)²`; the archive increment is strictly positive and strictly
decelerating for every `n`; and the relative archive ratio strictly accelerates (opposite signs). -/
theorem fractal_continuum_predictions_cert :
    (1 - phi⁻¹ = phi⁻¹ ^ 2) ∧
    (∀ n : ℕ, 0 < predIncrement n) ∧
    (∀ n : ℕ, predIncrement (n + 1) - predIncrement n < 0) ∧
    (∀ n : ℕ, D0.Cosmology.archiveGrowth (n + 2) - 2 * D0.Cosmology.archiveGrowth (n + 1)
      + D0.Cosmology.archiveGrowth n > 0) :=
  ⟨pred_one_sub_inv_eq_sq, pred_increment_pos, pred_second_difference_neg, pred_relative_accelerates⟩

end D0.IM
