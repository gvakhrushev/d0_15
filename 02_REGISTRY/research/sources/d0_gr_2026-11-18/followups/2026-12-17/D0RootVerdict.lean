import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Ring

namespace D0RootVerdict

/-- The common score cannot distinguish claims with opposite correct answers. -/
theorem error_lower (s : ℝ) {b : ℝ} (hb : 0 ≤ b) (hb' : b ≤ 1) :
    min s (1 - s) ≤ s * b + (1 - s) * (1 - b) := by
  calc
    _ = min s (1 - s) * b + min s (1 - s) * (1 - b) := by ring
    _ ≤ _ := add_le_add
      (mul_le_mul_of_nonneg_right (min_le_left _ _) hb)
      (mul_le_mul_of_nonneg_right (min_le_right _ _) (sub_nonneg.mpr hb'))

theorem error_positive {s b : ℝ} (hs : 0 < s) (hs' : s < 1) (hb : 0 ≤ b) (hb' : b ≤ 1) :
    0 < s * b + (1 - s) * (1 - b) :=
  (lt_min hs (sub_pos.mpr hs')).trans_le (error_lower s hb hb')

variable {I : Type*} [Fintype I]

noncomputable def mean (p q : I → ℝ) : ℝ := ∑ i, p i * q i

theorem variance (p q : I → ℝ) (hp : ∑ i, p i = 1) :
    ∑ i, p i * (q i - mean p q) ^ 2 = (∑ i, p i * q i ^ 2) - mean p q ^ 2 := by
  calc
    _ = ∑ i, (p i * q i ^ 2 - p i * q i * (2 * mean p q) + p i * mean p q ^ 2) := by
      apply Finset.sum_congr rfl
      intro i _
      ring
    _ = _ := by
      rw [Finset.sum_add_distrib, Finset.sum_sub_distrib, ← Finset.sum_mul,
        ← Finset.sum_mul, hp, mean]
      ring

theorem zero_on_support (p q : I → ℝ) (hp : ∀ i, 0 ≤ p i)
    (hz : ∑ i, p i * (q i - mean p q) ^ 2 = 0) (i : I) (hi : 0 < p i) :
    q i = mean p q := by
  have h := (Finset.sum_eq_zero_iff_of_nonneg
    (fun j _ => mul_nonneg (hp j) (sq_nonneg (q j - mean p q)))).mp hz i (Finset.mem_univ i)
  exact sub_eq_zero.mp (sq_eq_zero_iff.mp ((mul_eq_zero.mp h).resolve_left hi.ne'))

theorem moments_equal (p q : I → ℝ) (hp : ∀ i, 0 ≤ p i) (hs : ∑ i, p i = 1)
    (he : ∑ i, p i * q i ^ 2 = mean p q ^ 2) (i : I) (hi : 0 < p i) :
    q i = mean p q := by
  apply zero_on_support p q hp _ i hi
  rw [variance p q hs, he, sub_self]

end D0RootVerdict
