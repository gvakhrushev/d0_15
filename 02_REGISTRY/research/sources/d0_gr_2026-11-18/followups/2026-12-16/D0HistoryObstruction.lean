import Mathlib.Analysis.Normed.Operator.Basic

/-!
A source supported mainly on independent historical variations cannot
approximate a current-field pullback that annihilates these variations.
All spaces, the linear maps, and the calibration may change with scale.
-/

namespace D0HistoryObstruction

variable {X Y H : Type*} [NormedAddCommGroup X] [NormedSpace ℝ X]
    [NormedAddCommGroup Y] [NormedSpace ℝ Y]
    [NormedAddCommGroup H] [NormedSpace ℝ H]

/-- Split the source into its restriction to the history and a current
part, in any norm for which the stated comparison holds. -/
theorem obstruction
    (A : X →L[ℝ] Y) (R : Y →L[ℝ] X) (J : H →L[ℝ] X)
    (S : Y →L[ℝ] ℝ) (E : X →L[ℝ] ℝ)
    (t δ : ℝ) (hδ : 0 ≤ δ)
    (hR : ∀ x, A (R x) = x) (hJ : ∀ x, A (J x) = 0)
    (hn : ‖J‖ ≤ 1) (hdom : ‖E‖ ≤ (1 + δ) * ‖E.comp J‖) :
    ‖S‖ ≤ (2 + δ) * (‖R‖ * ‖t • E - S.comp A‖) := by
  let e := t • E - S.comp A
  have ho : t • E.comp J = e.comp J := by
    ext x
    simp [e, hJ]
  have hb : ‖t • E.comp J‖ ≤ ‖e‖ := by
    rw [ho]
    exact (ContinuousLinearMap.opNorm_comp_le _ _).trans
      ((mul_le_mul_of_nonneg_left hn (norm_nonneg e)).trans_eq (mul_one _))
  have hp : 0 ≤ 1 + δ := add_nonneg zero_le_one hδ
  have he : ‖t • E‖ ≤ (1 + δ) * ‖e‖ := by
    rw [norm_smul]
    rw [norm_smul] at hb
    calc
      _ ≤ ‖t‖ * ((1 + δ) * ‖E.comp J‖) :=
        mul_le_mul_of_nonneg_left hdom (norm_nonneg _)
      _ = _ := mul_left_comm _ _ _
      _ ≤ _ := mul_le_mul_of_nonneg_left hb hp
  have hA : ‖S.comp A‖ ≤ (2 + δ) * ‖e‖ := by
    have h : S.comp A = t • E - e := (sub_sub_cancel _ _).symm
    calc
      ‖S.comp A‖ = ‖t • E - e‖ := congrArg norm h
      _ ≤ ‖t • E‖ + ‖e‖ := norm_sub_le _ _
      _ ≤ (1 + δ) * ‖e‖ + ‖e‖ := add_le_add_left he _
      _ = (2 + δ) * ‖e‖ := by
        rw [show (2 : ℝ) + δ = 1 + δ + 1 by
              rw [add_right_comm, one_add_one_eq_two], add_mul (1 + δ) 1, one_mul]
  have hs : S = (S.comp A).comp R := by
    ext x
    simp [hR]
  calc
    ‖S‖ = ‖(S.comp A).comp R‖ := congrArg norm hs
    _ ≤ ‖S.comp A‖ * ‖R‖ := ContinuousLinearMap.opNorm_comp_le _ _
    _ ≤ ((2 + δ) * ‖e‖) * ‖R‖ := mul_le_mul_of_nonneg_right hA (norm_nonneg _)
    _ = _ := by rw [mul_assoc, mul_comm ‖e‖]

end D0HistoryObstruction
