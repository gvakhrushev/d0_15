import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring

/-!
Arithmetic exclusions for a golden response on the closed band [0.39, 0.44].
Both exponents range over all integers, including negative powers arising
from ratios of weights. No detector or physical selection law is assumed.
-/

namespace GoldenResponse

variable {p q : ℝ}

private lemma golden_bounds (hp : 0 < p) (hgold : p + p ^ 2 = 1) :
    0.618 < p ∧ p < 0.619 := by
  constructor
  · by_contra! h
    nlinarith [mul_nonneg hp.le (sub_nonneg.mpr h)]
  · by_contra! h
    nlinarith [mul_nonneg hp.le (sub_nonneg.mpr h)]

private lemma odd_gap (hp : 0 < p) (hgold : p + p ^ 2 = 1)
    (hlo : 0.39 ≤ q) (hhi : q ≤ 0.44) (i : ℤ) :
    q ≠ p ^ (2 * i + 1) := by
  obtain ⟨hl, hu⟩ := golden_bounds hp hgold
  have anti := zpow_right_anti₀ hp (show p ≤ 1 by linarith)
  rcases le_or_gt i 0 with hi | hi
  · have h : p ^ (1 : ℤ) ≤ p ^ (2 * i + 1) := anti (by omega)
    rw [zpow_one] at h
    exact ne_of_lt (by linarith)
  · have h : p ^ (2 * i + 1) ≤ p ^ (2 : ℤ) := anti (by omega)
    rw [show p ^ (2 : ℤ) = p ^ (2 : ℕ) from zpow_natCast p 2] at h
    exact ne_of_gt (by linarith)

private lemma nonneg_gap (hp : 0 < p) (hgold : p + p ^ 2 = 1)
    (hlo : 0.39 ≤ q) (hhi : q ≤ 0.44) (i j : ℤ) (hj : 0 ≤ j) :
    q * (1 - p ^ (2 * j)) ^ 2 ≠ p ^ (2 * i + 1) := by
  obtain ⟨hl, hu⟩ := golden_bounds hp hgold
  have hp1 : p ≤ 1 := by linarith
  have anti := zpow_right_anti₀ hp hp1
  have hpos : 0 < p ^ (2 * j) := zpow_pos hp _
  have hle : p ^ (2 * j) ≤ 1 := zpow_le_one₀ hp hp1 (by omega)
  rcases le_or_gt i 0 with hi | hi
  · have h : p ^ (1 : ℤ) ≤ p ^ (2 * i + 1) := anti (by omega)
    rw [zpow_one] at h
    have hsq : (1 - p ^ (2 * j)) ^ 2 ≤ 1 := by nlinarith
    exact ne_of_lt ((mul_le_of_le_one_right (by linarith : 0 ≤ q) hsq).trans_lt
      (by linarith))
  by_cases hzero : j = 0
  · subst j
    simpa using (zpow_pos hp (2 * i + 1)).ne
  by_cases hone : j = 1
  · subst j
    rw [show 2 * i + 1 = 2 * (i - 1) + 1 + 2 by ring, zpow_add₀ hp.ne']
    rw [mul_one, show p ^ (2 : ℤ) = p ^ (2 : ℕ) from zpow_natCast p 2,
      show 1 - p ^ 2 = p by linarith]
    exact fun h => odd_gap hp hgold hlo hhi (i - 1) (mul_right_cancel₀ (pow_ne_zero _ hp.ne') h)
  have h4 : p ^ (2 * j) ≤ p ^ (4 : ℤ) := anti (by omega)
  have h3 : p ^ (2 * i + 1) ≤ p ^ (3 : ℤ) := anti (by omega)
  rw [show p ^ (4 : ℤ) = p ^ (4 : ℕ) from zpow_natCast p 4] at h4
  rw [show p ^ (3 : ℤ) = p ^ (3 : ℕ) from zpow_natCast p 3] at h3
  have he3 : p ^ 3 = 2 * p - 1 := by nlinarith [congrArg (p * ·) hgold]
  have he4 : p ^ 4 = 2 - 3 * p := by nlinarith [congrArg (p * ·) he3]
  have hsq : 0.85 ^ 2 ≤ (1 - p ^ (2 * j)) ^ 2 := by
    exact pow_le_pow_left₀ (by norm_num) (by linarith) _
  exact ne_of_gt (lt_of_lt_of_le (by linarith : p ^ (2 * i + 1) < 0.39 * 0.85 ^ 2)
    (mul_le_mul hlo hsq (sq_nonneg _) (by linarith)))

/-- The squared difference of two even powers cannot give this odd power. -/
theorem squared_gap (hp : 0 < p) (hgold : p + p ^ 2 = 1)
    (hlo : 0.39 ≤ q) (hhi : q ≤ 0.44) (i j : ℤ) :
    q * (1 - p ^ (2 * j)) ^ 2 ≠ p ^ (2 * i + 1) := by
  rcases le_or_gt 0 j with hj | hj
  · exact nonneg_gap hp hgold hlo hhi i j hj
  intro h
  apply nonneg_gap hp hgold hlo hhi (i - 2 * j) (-j) (by omega)
  have hinv : p ^ (2 * j) * p ^ (2 * -j) = 1 := by
    rw [← zpow_add₀ hp.ne', show 2 * j + 2 * -j = 0 by ring, zpow_zero]
  calc
    _ = q * ((1 - p ^ (2 * j)) * p ^ (2 * -j)) ^ 2 := by
      rw [sub_mul, one_mul, hinv, sub_sq_comm]
    _ = p ^ (2 * i + 1) * (p ^ (2 * -j)) ^ 2 := by rw [mul_pow, ← mul_assoc, h]
    _ = _ := by rw [sq, ← zpow_add₀ hp.ne', ← zpow_add₀ hp.ne']; congr 1; ring

/-- The alternative terminal mass cannot sum to one on the same band. -/
theorem complement_gap (hp : 0 < p) (hgold : p + p ^ 2 = 1)
    (hlo : 0.39 ≤ q) (hhi : q ≤ 0.44) (i j : ℤ) :
    1 ≠ p ^ (2 * i + 1) + p ^ (2 * j) * (1 - q) := by
  obtain ⟨hl, hu⟩ := golden_bounds hp hgold
  have hp1 : p ≤ 1 := by linarith
  have anti := zpow_right_anti₀ hp hp1
  have hpos : 0 < p ^ (2 * j) := zpow_pos hp _
  have hodd : 0 < p ^ (2 * i + 1) := zpow_pos hp _
  rcases lt_trichotomy j 0 with hj | hj | hj
  · have h : 1 ≤ p ^ (2 * j) * p ^ (2 : ℤ) := by
      rw [← zpow_add₀ hp.ne']
      exact one_le_zpow_of_nonpos₀ hp hp1 (by omega)
    rw [show p ^ (2 : ℤ) = p ^ (2 : ℕ) from zpow_natCast p 2] at h
    have ht := mul_lt_mul_of_pos_left (show p ^ 2 < 1 - q by linarith) hpos
    exact ne_of_lt (by linarith)
  · subst j
    rw [mul_zero, zpow_zero, one_mul]
    exact fun h => odd_gap hp hgold hlo hhi i (by linarith)
  · rcases lt_or_ge i 0 with hi | hi
    · have h : 1 ≤ p ^ (2 * i + 1) := one_le_zpow_of_nonpos₀ hp hp1 (by omega)
      exact ne_of_lt (by linarith [mul_pos hpos (show 0 < 1 - q by linarith)])
    · have h1 : p ^ (2 * i + 1) ≤ p ^ (1 : ℤ) := anti (by omega)
      have h2 : p ^ (2 * j) ≤ p ^ (2 : ℤ) := anti (by omega)
      rw [zpow_one] at h1
      rw [show p ^ (2 : ℤ) = p ^ (2 : ℕ) from zpow_natCast p 2] at h2
      exact ne_of_gt (by linarith [mul_pos hpos (show 0 < q by linarith)])

end GoldenResponse
