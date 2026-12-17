import Mathlib

/-!
An orthogonal component may be a whole projected subspace of histories.
The obstruction only tests the prepared input x. Contractivity is needed
to infer adjoint consistency from preservation of its norm.
-/

namespace D0PaidCompression

open scoped InnerProduct RealInnerProductSpace

variable {H V : Type*} [NormedAddCommGroup H] [InnerProductSpace ℝ H] [CompleteSpace H]
    [NormedAddCommGroup V] [InnerProductSpace ℝ V] [CompleteSpace V]
    (C : H →L[ℝ] V) {x z : H}

/-- All orthogonal components have exactly their initial squared weight. -/
theorem consistent_overlap (hx : (C†) (C x) = x) (hz : ⟪x, z⟫ = ‖z‖^2) :
    ⟪C x, C z⟫ = ‖z‖^2 := by
  rw [← ContinuousLinearMap.adjoint_inner_left, hx, hz]

/-- The pairing error on any component is controlled by the adjoint residual. -/
theorem overlap_error (hz : ⟪x, z⟫ = ‖z‖^2) :
    |⟪C x, C z⟫ - ‖z‖^2| ≤ ‖(C†) (C x) - x‖ * ‖z‖ := by
  have h := abs_real_inner_le_norm ((C†) (C x) - x) z
  rw [inner_sub_left, ContinuousLinearMap.adjoint_inner_left, hz] at h
  exact h

theorem residual_lower (hz : ⟪x, z⟫ = ‖z‖^2) (hneg : ⟪C x, C z⟫ ≤ 0) :
    ‖z‖ ≤ ‖(C†) (C x) - x‖ := by
  by_cases hzero : z = 0
  · rw [hzero, norm_zero]
    exact norm_nonneg _
  refine le_of_mul_le_mul_right ?_ (norm_pos_iff.mpr hzero)
  have h := (abs_le.mp (overlap_error C hz)).1
  linarith only [hneg, h]

theorem obstruction (hz : ⟪x, z⟫ = ‖z‖^2) (hne : z ≠ 0) (hneg : ⟪C x, C z⟫ ≤ 0) :
    (C†) (C x) ≠ x := by
  intro hx
  have h := residual_lower C hz hneg
  rw [hx, sub_self, norm_zero] at h
  exact (norm_pos_iff.mpr hne).not_ge h

/-- Quantitative consistency using just a contraction bound.
The squared adjoint residual is at most the lost squared norm. -/
theorem residual_upper (hc : ∀ y, ‖C y‖ ≤ ‖y‖) (u : H) :
    ‖(C†) (C u) - u‖^2 ≤ ‖u‖^2 - ‖C u‖^2 := by
  have hd : ‖(C†) (C u)‖ ≤ ‖C u‖ := by
    by_cases hzero : (C†) (C u) = 0
    · rw [hzero, norm_zero]
      exact norm_nonneg _
    refine le_of_mul_le_mul_right ?_ (norm_pos_iff.mpr hzero)
    rw [← real_inner_self_eq_norm_mul_norm, ContinuousLinearMap.adjoint_inner_left]
    exact (real_inner_le_norm _ _).trans (mul_le_mul_of_nonneg_left (hc _) (norm_nonneg _))
  rw [norm_sub_sq_real, ContinuousLinearMap.adjoint_inner_left, real_inner_self_eq_norm_sq]
  linarith only [pow_le_pow_left₀ (norm_nonneg _) hd 2]

theorem consistency_of_norm (hc : ∀ y, ‖C y‖ ≤ ‖y‖) (hn : ‖C x‖ = ‖x‖) :
    (C†) (C x) = x := by
  have h := residual_upper C hc x
  rw [hn, sub_self] at h
  exact sub_eq_zero.mp (norm_eq_zero.mp (sq_eq_zero_iff.mp (le_antisymm h (sq_nonneg _))))

omit [CompleteSpace H] [CompleteSpace V] in
/-- A stronger loss bound when the complementary input is contractively mapped. -/
theorem norm_loss (hz : ⟪x, z⟫ = ‖z‖^2) (hc : ‖C (x-z)‖ ≤ ‖x-z‖) :
    ‖z‖^2 + ‖C z‖^2 - 2 * ⟪C x, C z⟫ ≤ ‖x‖^2 - ‖C x‖^2 := by
  have h := pow_le_pow_left₀ (norm_nonneg _) hc 2
  rw [map_sub, norm_sub_sq_real, norm_sub_sq_real, hz] at h
  linarith only [h]

/-- Specialization to an arbitrary orthogonally projected pack. -/
theorem projected_obstruction (P : Submodule ℝ H) [P.HasOrthogonalProjection]
    (hne : P.starProjection x ≠ 0) (hneg : ⟪C x, C (P.starProjection x)⟫ ≤ 0) :
    (C†) (C x) ≠ x ∧ ‖P.starProjection x‖ ≤ ‖(C†) (C x) - x‖ := by
  have hz := Submodule.starProjection_inner_eq_zero x _ (P.starProjection_apply_mem x)
  rw [inner_sub_left, real_inner_self_eq_norm_sq, sub_eq_zero] at hz
  exact ⟨obstruction C hz hne hneg, residual_lower C hz hneg⟩

#print axioms projected_obstruction
#print axioms consistency_of_norm
#print axioms norm_loss

end D0PaidCompression
