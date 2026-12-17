import Mathlib

namespace D0PositiveEndpoint

open scoped InnerProduct RealInnerProductSpace

variable {Y : Type*} [NormedAddCommGroup Y] [InnerProductSpace ℝ Y]
    {A : Y →L[ℝ] Y} (hA : A.IsPositive)

include hA

theorem coercivity (y : Y) :
    ‖A y - y‖ * ‖A y - y‖ ≤ ⟪A (A y) - y, A y - y⟫ := by
  rw [show A (A y) - y = A (A y - y) + (A y - y) by rw [map_sub]; abel,
    inner_add_left, real_inner_self_eq_norm_mul_norm]
  exact le_add_of_nonneg_left (hA.inner_nonneg_left _)

/-- The test space need only contain the first defect. -/
theorem projected_bound (P : Submodule ℝ Y) [P.HasOrthogonalProjection] {y : Y}
    (hw : A y - y ∈ P) :
    ‖A y - y‖ ≤ ‖P.starProjection (A (A y) - y)‖ := by
  by_cases h : A y - y = 0
  · rw [h, norm_zero]
    exact norm_nonneg _
  refine le_of_mul_le_mul_right ?_ (norm_pos_iff.mpr h)
  have he := Submodule.starProjection_inner_eq_zero (A (A y) - y) _ hw
  rw [inner_sub_left, sub_eq_zero] at he
  exact (coercivity hA y).trans (he.trans_le (real_inner_le_norm _ _))

variable {X : Type*} [NormedAddCommGroup X] [InnerProductSpace ℝ X]
    [CompleteSpace X] [CompleteSpace Y] (T : X →L[ℝ] Y)

/-- Neither injectivity of T nor closedness of its range is required. -/
theorem endpoint {x : X} (hr : A (T x) ∈ T.range)
    (ht : (T†) (A (A (T x)) - T x) = 0) : A (T x) = T x := by
  obtain ⟨z, hz⟩ := T.range.sub_mem hr (show T x ∈ T.range from ⟨x, rfl⟩)
  change T z = A (T x) - T x at hz
  have h := coercivity hA (T x)
  rw [← hz, ← ContinuousLinearMap.adjoint_inner_left, ht, inner_zero_left,
    ← sq, sq_nonpos_iff, norm_eq_zero] at h
  exact sub_eq_zero.mp (hz.symm.trans h)

theorem isometry_bound (hi : ∀ z, ‖T z‖ = ‖z‖) {y : Y} (hw : A y - y ∈ T.range) :
    ‖A y - y‖ ≤ ‖(T†) (A (A y) - y)‖ := by
  by_cases h : A y - y = 0
  · rw [h, norm_zero]
    exact norm_nonneg _
  refine le_of_mul_le_mul_right ?_ (norm_pos_iff.mpr h)
  obtain ⟨z, hz⟩ := hw
  change T z = A y - y at hz
  have hb := real_inner_le_norm ((T†) (A (A y) - y)) z
  rw [ContinuousLinearMap.adjoint_inner_left, ← hi z, hz] at hb
  exact (coercivity hA y).trans hb

#print axioms endpoint
#print axioms projected_bound
#print axioms isometry_bound

end D0PositiveEndpoint
