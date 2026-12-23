import Bright

/-! Square-root overlap of two finite laws. For each outcome we keep
all environment modes. The two hidden components are simultaneous for
one input. The other input factors on the hidden side. -/
namespace D0.Independent
open scoped RealInnerProductSpace
open Finset
noncomputable section

namespace Bright
variable {E J : Type} [NormedAddCommGroup E] [InnerProductSpace ℝ E] [Fintype J]

def affinity (a b c : J → E) :=
  ∑ j, ‖a j‖ * Real.sqrt (‖b j‖^2 + ‖c j‖^2)

omit [InnerProductSpace ℝ E] in
theorem affinity_pos (a b c : J → E) : 0 ≤ affinity a b c :=
  sum_nonneg fun _ _ => mul_nonneg (norm_nonneg _) (Real.sqrt_nonneg _)

theorem two (a b c : J → E) :
    (∑ j, ⟪a j,b j⟫)^2 + (∑ j, ⟪a j,c j⟫)^2 ≤ affinity a b c ^ 2 := by
  let w : J → ℂ := fun j => ⟨⟪a j,b j⟫,⟪a j,c j⟫⟩
  have h : ‖∑ j, w j‖ ≤ affinity a b c := by
    refine (norm_sum_le _ _).trans (sum_le_sum fun j _ => ?_)
    apply le_of_sq_le_sq _ (mul_nonneg (norm_nonneg _) (Real.sqrt_nonneg _))
    rw [Complex.sq_norm,Complex.normSq_apply,mul_pow,Real.sq_sqrt (by positivity),mul_add]
    exact add_le_add
      (by simpa only [w,pow_two,one_mul] using sector (a j) (b j) 1 ⟪a j,b j⟫ _ rfl (one_mul _).symm)
      (by simpa only [w,pow_two,one_mul] using sector (a j) (c j) 1 ⟪a j,c j⟫ _ rfl (one_mul _).symm)
  have k := pow_le_pow_left₀ (norm_nonneg _) h 2
  rw [Complex.sq_norm,Complex.normSq_apply,Complex.re_sum,Complex.im_sum] at k
  simpa only [w,pow_two] using k

/-- u and v are the hidden amplitudes in the common launch. In the
signed launch the first sector has probability q. Its scalar overlap
with the common launch is s*q, by restriction of that same history. -/
structure Experiment (J E : Type) [Fintype J] [NormedAddCommGroup E]
    [InnerProductSpace ℝ E] (s p q : ℝ) where
  a : J → E
  b : J → E
  c : J → E
  u : ℝ
  v : ℝ
  first : u^2 = p
  second : v^2 = 1-p
  one : u*(∑ j, ⟪a j,b j⟫) = s*q
  other : v*(∑ j, ⟪a j,c j⟫) = s*(1-q)

theorem square {x y u v p q s : ℝ} (first : u^2 = p) (second : v^2 = 1-p)
    (one : u*x = s*q) (other : v*y = s*(1-q)) :
    s^2*(q-p)^2 = p*(1-p)*(x^2+y^2-s^2) := by
  calc
    _ = (1-p)*(s*q)^2 + p*(s*(1-q))^2 - p*(1-p)*s^2 := by ring
    _ = _ := by rw [← one,← other,mul_pow,mul_pow,first,second]; ring

namespace Experiment
variable {s p q : ℝ} (z : Experiment J E s p q)

def value := affinity z.a z.b z.c

theorem excess : s^2*(q-p)^2 ≤ p*(1-p)*(z.value^2-s^2) := by
  rw [square z.first z.second z.one z.other]
  have pos : 0 ≤ p := z.first ▸ sq_nonneg _
  have sub : 0 ≤ 1-p := z.second ▸ sq_nonneg _
  exact mul_le_mul_of_nonneg_left (sub_le_sub (two z.a z.b z.c) (le_refl _)) (mul_nonneg pos sub)

theorem marginal (live : s ≠ 0) (old : z.value^2 ≤ s^2) : q = p := by
  have pos : 0 ≤ p := z.first ▸ sq_nonneg _
  have sub : 0 ≤ 1-p := z.second ▸ sq_nonneg _
  have eq := z.excess.trans (mul_nonpos_of_nonneg_of_nonpos
    (mul_nonneg pos sub) (sub_nonpos.mpr old))
  exact sub_eq_zero.mp (sq_eq_zero_iff.mp
    (le_antisymm (nonpos_of_mul_nonpos_right eq (sq_pos_of_ne_zero live)) (sq_nonneg _)))

end Experiment
end Bright
end
end D0.Independent
