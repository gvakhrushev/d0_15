import EarlierUse

/-! The original sharp row has an early arm e and a full-support
distribution w² of names. The remaining vector of every history
may include arbitrary other apparatus and its phase. -/
namespace D0.Independent.Echo.Single
open Finset
open scoped RealInnerProductSpace
noncomputable section

variable {X E : Type} [Fintype X] [NormedAddCommGroup E] [InnerProductSpace ℝ E]
    (g : Gate) (w : X → ℝ) (e : E) (f : X → E)

def mean := ∑ i, w i^2 • f i
def lost := 1 - ‖g.a^2 • e + g.b^2 • mean w f‖^2
def change := ∑ i, w i^2*‖e-f i‖^2

variable (unit : ∑ i, w i^2 = 1) (early : ‖e‖ = 1) (each : ∀ i, ‖f i‖ = 1)

include unit each in
theorem bound : ‖mean w f‖ ≤ 1 := by
  unfold mean
  refine (norm_sum_le _ _).trans ?_
  simp only [norm_smul,each,mul_one,Real.norm_eq_abs,abs_pow,sq_abs,unit]
  exact le_rfl

include unit early each in
theorem difference : change w e f = 2 - 2 * ⟪e,mean w f⟫ := by
  calc
    _ = ∑ i, (2*w i^2 - 2*⟪e,w i^2 • f i⟫) := by
      apply sum_congr rfl
      intro i _
      rw [norm_sub_sq_real,real_inner_smul_right,early,each]
      ring
    _ = _ := by rw [sum_sub_distrib,← mul_sum,unit,mul_one,← mul_sum,← inner_sum,mean]

include unit early each in
theorem loss_value :
    lost g w e f = g.a^2*g.b^2*change w e f + g.b^4*(1-‖mean w f‖^2) := by
  rw [lost,norm_add_sq_real,difference w e f unit early each,
    norm_smul,norm_smul,early,real_inner_smul_left,real_inner_smul_right]
  simp only [Real.norm_eq_abs,abs_pow,sq_abs]
  linear_combination -(g.a^2+g.b^2+1)*g.one

include unit early each in
theorem cost : g.a^2*g.b^2*change w e f ≤ lost g w e f := by
  rw [loss_value g w e f unit early each]
  exact le_add_of_nonneg_right (mul_nonneg (by positivity)
    (by nlinarith only [bound w f unit each,norm_nonneg (mean w f)]))

include unit early each in
theorem one (i : X) : g.a^2*g.b^2*(w i^2*‖e-f i‖^2) ≤ lost g w e f := by
  apply le_trans _ (cost g w e f unit early each)
  exact mul_le_mul_of_nonneg_left (single_le_sum
    (f := fun x => w x^2 * ‖e-f x‖^2) (fun _ _ => by positivity) (mem_univ i))
    (by positivity)

include unit early each in
theorem all (live : ∀ i, w i ≠ 0) : lost g w e f = 0 ↔ ∀ i, f i = e := by
  constructor
  · intro ok i
    have l := one g w e f unit early each i
    rw [ok] at l
    by_contra ne
    have p := sq_pos_of_pos g.pos
    have a := lt_of_lt_of_le p g.ordered
    exact (mul_pos (mul_pos a p) (mul_pos (sq_pos_of_ne_zero (live i))
      (sq_pos_of_ne_zero (norm_ne_zero_iff.mpr (sub_ne_zero.mpr (Ne.symm ne)))))).not_ge l
  intro h
  simp only [lost,mean,h,← sum_smul,unit,one_smul,← add_smul,g.one,early]
  norm_num

end
end D0.Independent.Echo.Single
namespace D0.Independent.Echo.Single
open Finset
open scoped RealInnerProductSpace
noncomputable section

variable {X E : Type} [Fintype X] [NormedAddCommGroup E] [InnerProductSpace ℝ E]
    (g : Gate) (w : X → ℝ) (e : E) (f : X → E)

theorem exact_upper (unit : ∑ i, w i^2 = 1) (early : ‖e‖ = 1) (each : ∀ i, ‖f i‖ = 1) :
    lost g w e f = g.b^2*change w e f - g.b^4*‖e-mean w f‖^2 := by
  rw [loss_value g w e f unit early each,difference w e f unit early each,norm_sub_sq_real,early]
  linear_combination g.b^2*(2-2*⟪e,mean w f⟫)*g.one

end
end D0.Independent.Echo.Single
