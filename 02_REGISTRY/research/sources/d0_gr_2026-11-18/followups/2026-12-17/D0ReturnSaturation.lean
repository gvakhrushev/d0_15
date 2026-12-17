import Mathlib.Analysis.InnerProductSpace.Adjoint
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-!
The first and second scalar returns of a contraction detect loss of norm
on the given input in both time directions. No global isometry is assumed.
-/

namespace D0ReturnSaturation

open scoped InnerProductSpace InnerProduct

variable {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E] [CompleteSpace E]
variable {A T : E →L[ℝ] E} {x : E}

/-- The defect uses only the returns at one and two periods. -/
noncomputable def defect (A : E →L[ℝ] E) (x : E) (h : ℝ) : ℝ :=
  1 + ⟪x, A (A x)⟫_ℝ - 4 * h * ⟪x, A x⟫_ℝ + 2 * h ^ 2

theorem defect_identity (A : E →L[ℝ] E) (hx : ‖x‖ = 1) (h : ℝ) :
    defect A x h = (‖A x + (A†) x - (2 * h) • x‖ ^ 2 +
      (1 - ‖A x‖ ^ 2) + (1 - ‖(A†) x‖ ^ 2)) / 2 := by
  unfold defect
  rw [norm_sub_sq_real, norm_add_sq_real, real_inner_smul_right, inner_add_left,
    A.adjoint_inner_right, A.adjoint_inner_left, real_inner_comm x (A (A x)),
    real_inner_comm x (A x), norm_smul, hx, Real.norm_eq_abs, mul_one, sq_abs]
  ring

theorem unit_bounds (hA : ‖A‖ ≤ 1) (hx : ‖x‖ = 1) :
    ‖A x‖ ^ 2 ≤ 1 ∧ ‖(A†) x‖ ^ 2 ≤ 1 := by
  have bound (B : E →L[ℝ] E) (hb : ‖B‖ ≤ 1) : ‖B x‖ ^ 2 ≤ 1 := by
    have h := B.le_opNorm x
    rw [hx, mul_one] at h
    exact pow_le_one₀ (norm_nonneg _) (h.trans hb)
  exact ⟨bound A hA, bound (A†) (by rwa [LinearIsometryEquiv.norm_map])⟩

/-- Each loss separately, and the vector recurrence error, are controlled. -/
theorem defect_bounds (hA : ‖A‖ ≤ 1) (hx : ‖x‖ = 1) (h : ℝ) :
    1 - ‖A x‖ ^ 2 ≤ 2 * defect A x h ∧
    1 - ‖(A†) x‖ ^ 2 ≤ 2 * defect A x h ∧
    ‖A x + (A†) x - (2 * h) • x‖ ^ 2 ≤ 2 * defect A x h := by
  obtain ⟨hy, hz⟩ := unit_bounds hA hx
  have hn := sq_nonneg ‖A x + (A†) x - (2 * h) • x‖
  rw [defect_identity A hx h]
  constructor
  · linarith
  constructor <;> linarith

theorem saturation (hA : ‖A‖ ≤ 1) (hx : ‖x‖ = 1) {h : ℝ} (hd : defect A x h ≤ 0) :
    ‖A x‖ = 1 ∧ ‖(A†) x‖ = 1 ∧ A x + (A†) x = (2 * h) • x := by
  obtain ⟨hy, hz⟩ := unit_bounds hA hx
  obtain ⟨dy, dz, dr⟩ := defect_bounds hA hx h
  have unit (y : E) (hu : ‖y‖ ^ 2 ≤ 1) (hl : 1 - ‖y‖ ^ 2 ≤ 2 * defect A x h) :
      ‖y‖ = 1 := by
    have hs : ‖y‖ ^ 2 = 1 := by linarith
    simpa [Real.sqrt_sq (norm_nonneg y)] using congrArg Real.sqrt hs
  refine ⟨unit _ hy dy, unit _ hz dz, sub_eq_zero.mp (norm_eq_zero.mp ?_)⟩
  exact sq_eq_zero_iff.mp (le_antisymm (by linarith) (sq_nonneg _))

omit [CompleteSpace E] in
theorem power_contraction (hT : ‖T‖ ≤ 1) (m : ℕ) : ‖T ^ m‖ ≤ 1 := by
  induction m with
  | zero =>
    rw [pow_zero]
    exact ContinuousLinearMap.norm_id_le
  | succ m ih =>
    rw [pow_succ]
    exact (norm_mul_le _ _).trans (mul_le_one₀ ih (norm_nonneg T) hT)

/-- Scalar measurements at m and 2m force exact saturation on x. -/
theorem two_returns (hT : ‖T‖ ≤ 1) (hx : ‖x‖ = 1) (m : ℕ) {h : ℝ}
    (h₁ : ⟪x, (T ^ m) x⟫_ℝ = h) (h₂ : ⟪x, (T ^ (2 * m)) x⟫_ℝ = 2 * h ^ 2 - 1) :
    ‖(T ^ m) x‖ = 1 ∧ ‖((T ^ m)†) x‖ = 1 ∧
      (T ^ m) x + ((T ^ m)†) x = (2 * h) • x := by
  apply saturation (power_contraction hT m) hx
  rw [two_mul, pow_add, ContinuousLinearMap.mul_apply] at h₂
  rw [defect, h₁, h₂]
  exact le_of_eq (by ring)

end D0ReturnSaturation
