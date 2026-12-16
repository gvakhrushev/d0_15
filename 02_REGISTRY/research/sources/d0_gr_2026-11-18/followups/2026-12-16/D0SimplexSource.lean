import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Positivity
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Algebra.BigOperators.Ring.Finset

/-! Algebra of a paid simplex experiment. The geometric synthesis,
    inverse map and equality of heat are proved separately in the argument. -/
namespace D0SimplexSource
open Finset

variable {ι : Type} [Fintype ι]

theorem affine (u : ℝ) (m q : ι → ℝ) :
    (1-∑ i, m i)*u + ∑ i, m i*q i =
    u + ∑ i, m i*(q i-u) := by
  simp only [mul_sub, sum_sub_distrib, ← sum_mul]
  ring

theorem weights (a b c s : ℝ) (rot : c^2 + s^2 = 1) :
    (b*c+a*s)^2-b^2 = (a^2-b^2)*s^2+a*b*(2*s*c) ∧
    (b*c-a*s)^2-b^2 = (a^2-b^2)*s^2-a*b*(2*s*c) := by
  constructor <;> nlinarith only [congrArg (fun t : ℝ => b^2*t) rot]

theorem measured_ratio (z q l c d : ℝ)
    (hp : 1-z*(q+c*d) ≠ 0) :
    ((1-z*(q+(c-l)*d))-(1-z*(q+(c+l)*d))) /
      ((1-z*(q+(c-l)*d))+(1-z*(q+(c+l)*d))) =
    l*z*d/(1-z*(q+c*d)) := by
  rw [show 1-z*(q+(c-l)*d) + (1-z*(q+(c+l)*d)) = 2*(1-z*(q+c*d)) by ring]
  field_simp
  ring

theorem exact_unwarp (T z q l c d : ℝ)
    (hd : 1-z*q ≠ 0) (hl : l ≠ 0) (ht : T*(1-z*(q+c*d)) = l*z*d) :
    l+c*T ≠ 0 ∧ T/(l+c*T) = z*d/(1-z*q) := by
  have e : T*(1-z*q) = z*d*(l+c*T) := by linarith
  have hu : l+c*T ≠ 0 := by
    intro h
    rw [h, mul_zero] at e
    have ht0 := (mul_eq_zero.mp e).resolve_right hd
    apply hl
    simpa [ht0] using h
  exact ⟨hu, (div_eq_div_iff hu hd).mpr e⟩

theorem pair_slope (z q l c d : ℝ) :
    (1-z*(q+(c-l)*d)) - (1-z*(q+(c+l)*d)) = 2*l*z*d := by ring

noncomputable def best (c l : ℝ) (x : ℝ) : ℝ := if x < 0 then c+l else c-l

theorem best_bounds (c l x : ℝ) (hc : 0 ≤ c) :
    (l-c)*|x| ≤ -(best c l x*x) ∧ -(best c l x*x) ≤ (l+c)*|x| := by
  unfold best
  split
  · next h =>
      rw [abs_of_neg h]
      constructor <;> nlinarith [mul_nonpos_of_nonneg_of_nonpos hc h.le]
  · next h =>
      rw [abs_of_nonneg (le_of_not_gt h)]
      constructor <;> nlinarith [mul_nonneg hc (le_of_not_gt h)]

theorem simultaneous (c l lo hi : ℝ) (m x : ι → ℝ)
    (hc : 0 ≤ c) (hl : c < l) (h : ∀ i, lo ≤ m i ∧ m i ≤ hi)
    (hp : 0 ≤ lo) :
    lo*(l-c)*(∑ i, |x i|) ≤ ∑ i, m i * (-(best c l (x i)*x i)) ∧
    (∑ i, m i * (-(best c l (x i)*x i))) ≤ hi*(l+c)*(∑ i, |x i|) := by
  rw [mul_sum, mul_sum]
  constructor
  · apply sum_le_sum
    intro i _
    rw [mul_assoc]
    exact mul_le_mul (h i).1 (best_bounds c l (x i) hc).1
      (mul_nonneg (sub_nonneg.mpr hl.le) (abs_nonneg _)) (hp.trans (h i).1)
  · apply sum_le_sum
    intro i _
    rw [mul_assoc hi]
    exact (mul_le_mul_of_nonneg_left (best_bounds c l (x i) hc).2
      (hp.trans (h i).1)).trans
        (mul_le_mul_of_nonneg_right (h i).2 (mul_nonneg (by linarith) (abs_nonneg _)))

theorem converse_gap (c l lo : ℝ) (m x : ι → ℝ)
    (hc : 0 ≤ c) (hl : c < l) (hp : 0 < lo) (hi : ℝ)
    (h : ∀ i, lo ≤ m i ∧ m i ≤ hi)
    (hpaid : ∀ f : ι → Bool, 0 ≤ ∑ i, m i * ((if f i then c+l else c-l)*x i)) :
    ∀ i, x i = 0 := by
  have hb := (simultaneous c l lo hi m x hc hl h hp.le).1
  have hmin := hpaid (fun i => decide (x i < 0))
  simp only [decide_eq_true_eq] at hmin
  simp only [best, mul_neg, sum_neg_distrib] at hb
  have hsum : (∑ i, |x i|) ≤ 0 :=
    nonpos_of_mul_nonpos_right (hb.trans (neg_nonpos.mpr hmin)) (mul_pos hp (sub_pos.mpr hl))
  intro i
  exact abs_nonpos_iff.mp ((single_le_sum (f := fun j => |x j|)
    (fun j _ => abs_nonneg _) (mem_univ i)).trans hsum)

end D0SimplexSource
