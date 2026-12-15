import Mathlib.Data.Real.Basic
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-!
A lower bound on the response at one of two common test points.
Each copy may have a different nonnegative price ratio. The choice
of test point is made once, after the weighted sums have been formed.
-/

namespace D0PriceSpread

noncomputable def w (x t : ℝ) : ℝ := (x - t) / (1 + x * t)

variable {a b t : ℝ}

private theorem denom_pos (hx : 0 < a) (ht : 0 ≤ t) : 0 < 1 + a * t :=
  add_pos_of_pos_of_nonneg one_pos (mul_nonneg hx.le ht)

/-- Exact difference with both denominators retained. -/
theorem spread_eq (ha : 0 < a) (hab : a < b) (ht : 0 ≤ t) :
    w b t - w a t = (b - a) * (1 + t ^ 2) / ((1 + a * t) * (1 + b * t)) := by
  unfold w
  rw [div_sub_div _ _ (denom_pos (ha.trans hab) ht).ne' (denom_pos ha ht).ne']
  ring

/-- The lower bound is independent of the price ratio. -/
theorem spread_ge (ha : 0 < a) (hab : a < b) (ht : 0 ≤ t) :
    (b - a) / (1 + b ^ 2) ≤ w b t - w a t := by
  have hb := denom_pos (ha.trans hab) ht
  rw [spread_eq ha hab ht, div_le_div_iff₀ (add_pos_of_pos_of_nonneg one_pos (sq_nonneg b))
    (mul_pos (denom_pos ha ht) hb)]
  rw [mul_assoc (b - a) (1 + t ^ 2)]
  apply mul_le_mul_of_nonneg_left _ (sub_nonneg.mpr hab.le)
  calc
    _ ≤ (1 + b * t) * (1 + b * t) :=
      mul_le_mul_of_nonneg_right
        (add_le_add_right (mul_le_mul_of_nonneg_right hab.le ht) _) hb.le
    _ ≤ (1 + t ^ 2) * (1 + b ^ 2) := by nlinarith [sq_nonneg (b - t)]

private theorem half_spread {x y d : ℝ} (h : d ≤ x - y) :
    d / 2 ≤ max x (-y) := by
  linarith [le_max_left x (-y), le_max_right x (-y)]

theorem one_test (ha : 0 < a) (hab : a < b) (ht : 0 ≤ t) :
    (b - a) / (2 * (1 + b ^ 2)) ≤ max (w b t) (-w a t) := by
  rw [div_mul_eq_div_div_swap (b - a) (2 : ℝ) (1 + b ^ 2)]
  exact half_spread (spread_ge ha hab ht)

/-- One of the two tests works for all copies in aggregate.
The weights are nonnegative and common to the two tests. -/
theorem common_test {ι : Type*} (I : Finset ι) (s t : ι → ℝ)
    (ha : 0 < a) (hab : a < b)
    (hs : ∀ i ∈ I, 0 ≤ s i) (ht : ∀ i ∈ I, 0 ≤ t i) :
    (∑ i ∈ I, s i) * ((b - a) / (2 * (1 + b ^ 2))) ≤
      max (∑ i ∈ I, s i * w b (t i)) (-(∑ i ∈ I, s i * w a (t i))) := by
  rw [div_mul_eq_div_div_swap (b - a) (2 : ℝ) (1 + b ^ 2), ← mul_div_assoc]
  apply half_spread
  rw [Finset.sum_mul, ← Finset.sum_sub_distrib]
  apply Finset.sum_le_sum
  intro i hi
  rw [← mul_sub]
  exact mul_le_mul_of_nonneg_left (spread_ge ha hab (ht i hi)) (hs i hi)

end D0PriceSpread
