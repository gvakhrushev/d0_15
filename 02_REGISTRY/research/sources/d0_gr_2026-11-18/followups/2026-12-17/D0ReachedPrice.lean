import Mathlib

/-!
Adjoint defects on a commuting transition. Exactness of U on the given
input and that of V on its image are separate hypotheses. The residual
outside U U† is retained even when U is contractive.
-/

namespace D0ReachedPrice

open scoped InnerProduct RealInnerProductSpace

noncomputable section

variable {H K H' K' : Type*}
    [NormedAddCommGroup H] [InnerProductSpace ℝ H] [CompleteSpace H]
    [NormedAddCommGroup K] [InnerProductSpace ℝ K] [CompleteSpace K]
    [NormedAddCommGroup H'] [InnerProductSpace ℝ H'] [CompleteSpace H']
    [NormedAddCommGroup K'] [InnerProductSpace ℝ K'] [CompleteSpace K']

def defect (L : H →L[ℝ] K) (x : H) : H := (L†) (L x) - x

def birthLeak (U : H →L[ℝ] H') (z : H') : H' := z - U ((U†) z)

section Transition

variable (L : H →L[ℝ] K) (M : H' →L[ℝ] K') (U : H →L[ℝ] H') (V : K →L[ℝ] K')
    (square : ∀ a, V (L a) = M (U a)) {x : H}

include square

/-- Both defects of the transition maps appear in the pullback. -/
theorem pullback_general (a : H) :
    (U†) (defect M (U a)) = defect L a + (L†) (defect V (L a)) - defect U a := by
  have h : ∀ z, (U†) ((M†) z) = (L†) ((V†) z) := by
    intro z
    apply ext_inner_right ℝ
    intro y
    simp only [ContinuousLinearMap.adjoint_inner_left, square]
  unfold defect
  rw [map_sub, h, ← square a, map_sub]
  abel

variable (hu : (U†) (U x) = x)

include hu

theorem pullback (hv : (V†) (V (L x)) = L x) :
    (U†) (defect M (U x)) = defect L x := by
  rw [pullback_general L M U V square x]
  simp only [defect, hu, hv, sub_self, map_zero, add_zero, sub_zero]

theorem transfer_general :
    defect M (U x) =
      U (defect L x + (L†) (defect V (L x))) + birthLeak U (defect M (U x)) := by
  rw [birthLeak, pullback_general L M U V square x, show defect U x = 0 from sub_eq_zero.mpr hu,
    sub_zero]
  abel

theorem transfer (hv : (V†) (V (L x)) = L x) :
    defect M (U x) = U (defect L x) + birthLeak U (defect M (U x)) := by
  rw [birthLeak, pullback L M U V square hu hv]
  abel

theorem coisometry_transfer (hv : (V†) (V (L x)) = L x) (hco : ∀ y, U ((U†) y) = y) :
    defect M (U x) = U (defect L x) := by
  rw [transfer L M U V square hu hv, birthLeak, hco, sub_self, add_zero]

/-- The output transition may have a nonzero defect at L x. -/
theorem transfer_bound (hc : ∀ a, ‖U a‖ ≤ ‖a‖) :
    ‖defect M (U x)‖ ≤ ‖defect L x‖ + ‖L†‖ * ‖defect V (L x)‖ +
      ‖birthLeak U (defect M (U x))‖ := by
  calc
    _ = ‖U (defect L x + (L†) (defect V (L x))) + birthLeak U (defect M (U x))‖ :=
      congrArg norm (transfer_general L M U V square hu)
    _ ≤ _ := norm_add_le_of_le
      ((hc _).trans (norm_add_le_of_le le_rfl ((L†).le_opNorm _))) le_rfl

end Transition

section Terminal

variable (M : H' →L[ℝ] K') (P : Submodule ℝ H') [P.HasOrthogonalProjection]
    (hcomm : ∀ a, (M†) (M (P.starProjection a)) = P.starProjection ((M†) (M a)))

include hcomm

/-- A sharp logical projection commuting with M†M preserves the defect identity. -/
theorem projected_defect (y : H') :
    defect M (P.starProjection y) = P.starProjection (defect M y) := by
  rw [defect, defect, hcomm, map_sub]

/-- All test vectors are allowed, including an independently projected pack. -/
theorem terminal_pairing {y : H'} (hy : defect M y = 0) (z : H') :
    ⟪M (P.starProjection y), M z⟫ = ⟪P.starProjection y, z⟫ := by
  have h := projected_defect M P hcomm y
  rw [hy, map_zero, defect, sub_eq_zero] at h
  rw [← ContinuousLinearMap.adjoint_inner_left, h]

theorem terminal_error (y z : H') :
    |⟪M (P.starProjection y), M z⟫ - ⟪P.starProjection y, z⟫| ≤
      ‖defect M y‖ * ‖z‖ := by
  have h := abs_real_inner_le_norm (defect M (P.starProjection y)) z
  have hl := (projected_defect M P hcomm y)
  have hn : ‖defect M (P.starProjection y)‖ ≤ ‖defect M y‖ := by
    rw [hl]
    exact P.norm_starProjection_apply_le _
  have hb := h.trans (mul_le_mul_of_nonneg_right hn (norm_nonneg _))
  rw [defect, inner_sub_left, ContinuousLinearMap.adjoint_inner_left] at hb
  exact hb

end Terminal

end

#print axioms coisometry_transfer
#print axioms transfer_bound
#print axioms terminal_pairing
#print axioms terminal_error

end D0ReachedPrice
