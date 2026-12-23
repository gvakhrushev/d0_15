import OrderApplication

/-! Reciprocity at a single real or complex input. An unchanged
reference makes phase observable. No assumption of an involution
on the memory or on the idle channel is used. -/
namespace D0.Independent.Echo.Single
open scoped ComplexInnerProductSpace
noncomputable section

variable {H : Type} [NormedAddCommGroup H] [InnerProductSpace ℂ H]

def meter (q : ℝ) (x y : H) := ‖((1-q : ℝ) : ℂ) + q * ⟪x,y⟫‖^2

theorem self (q : ℝ) (x : H) (unit : ‖x‖ = 1) : meter q x x = 1 := by
  rw [meter,inner_self_eq_norm_sq_to_K,unit]
  simp

theorem expansion (q : ℝ) (x y : H) (ux : ‖x‖ = 1) (uy : ‖y‖ = 1) :
    1 - meter q x y = q*(1-q)*‖x-y‖^2 + q^2*(1-‖⟪x,y⟫‖^2) := by
  rw [meter,norm_sub_sq (𝕜 := ℂ),ux,uy]
  change 1 - ‖((1-q : ℝ) : ℂ) + q * ⟪x,y⟫‖^2 =
    q*(1-q)*(1^2-2*⟪x,y⟫.re+1^2) + q^2*(1-‖⟪x,y⟫‖^2)
  simp only [Complex.sq_norm,Complex.normSq_apply,Complex.add_re,Complex.add_im,
    Complex.mul_re,Complex.mul_im,Complex.ofReal_im,Complex.ofReal_re]
  ring

theorem limits (q : ℝ) (x y : H) (ux : ‖x‖ = 1) (uy : ‖y‖ = 1) :
    q*(1-q)*‖x-y‖^2 ≤ 1-meter q x y ∧ 1-meter q x y ≤ q*‖x-y‖^2 := by
  have small := norm_inner_le_norm (𝕜 := ℂ) x y
  rw [ux,uy,one_mul] at small
  have non : 0 ≤ 1-‖⟪x,y⟫‖^2 := by nlinarith only [small,norm_nonneg ⟪x,y⟫]
  have up : 1-‖⟪x,y⟫‖^2 ≤ ‖x-y‖^2 := by
    rw [norm_sub_sq (𝕜 := ℂ),ux,uy]
    change _ ≤ 1^2 - 2*⟪x,y⟫.re + 1^2
    rw [Complex.sq_norm,Complex.normSq_apply]
    nlinarith only [sq_nonneg (1-⟪x,y⟫.re),sq_nonneg ⟪x,y⟫.im]
  rw [expansion q x y ux uy]
  exact ⟨le_add_of_nonneg_right (mul_nonneg (sq_nonneg q) non),
    by nlinarith only [mul_le_mul_of_nonneg_left up (sq_nonneg q)]⟩

theorem same (q : ℝ) (small : 0 < q) (hole : q < 1)
    (x y : H) (ux : ‖x‖ = 1) (uy : ‖y‖ = 1) : meter q x y = 1 ↔ x = y := by
  constructor
  · intro h
    have u := (limits q x y ux uy).1
    rw [h,sub_self] at u
    by_contra neq
    exact (mul_pos (mul_pos small (sub_pos.mpr hole))
      (sq_pos_of_ne_zero (norm_ne_zero_iff.mpr (sub_ne_zero.mpr neq)))).not_ge u
  rintro rfl
  exact self _ _ ux

variable (S N : H →ₗᵢ[ℂ] H) (q : ℝ) (z : H)

def reverse (y : H) := meter q (S z) y - meter q (N (N z)) (S y)

theorem across (y : H) : reverse S N q z y =
    meter q (S (S z)) (S y) - meter q (N (N z)) (S y) := by
  simp only [reverse,meter,S.inner_map_map]

theorem single (small : 0 < q) (hole : q < 1) (unit : ‖z‖ = 1) :
    (∃ y, ‖y‖ = 1 ∧ reverse S N q z y ≠ 0) ↔ S (S z) ≠ N (N z) := by
  constructor
  · rintro ⟨y,_,d⟩ eq
    exact d (by rw [across,eq,sub_self])
  intro ne
  have u : ‖S z‖ = 1 := (S.norm_map _).trans unit
  refine ⟨S z,u,?_⟩
  rw [reverse,self q _ u,sub_ne_zero,ne_comm]
  exact mt (same q small hole _ _ (by simpa using unit) (by simpa using unit)).mp (Ne.symm ne)

theorem scale (unit : ‖z‖ = 1) :
    q*(1-q)*‖S (S z)-N (N z)‖^2 ≤ reverse S N q z (S z) ∧
      reverse S N q z (S z) ≤ q*‖S (S z)-N (N z)‖^2 := by
  rw [reverse,self q _ ((S.norm_map _).trans unit),norm_sub_rev]
  exact limits q _ _ (by simpa using unit) (by simpa using unit)

end
end D0.Independent.Echo.Single
