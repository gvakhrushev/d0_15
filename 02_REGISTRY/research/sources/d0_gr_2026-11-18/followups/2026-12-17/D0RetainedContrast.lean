import Mathlib

/-!
Loss of a repeated contrast and the induced error in one binary probability.
The inversion keeps the actual product, including its possible small scale.
-/

namespace D0RetainedContrast

variable {b ε : ℝ}

/-- An upper bound on the loss after n identical factors. -/
theorem loss_upper (hb : 0 ≤ b) (h1 : b ≤ 1) (n : ℕ) :
    1 - b ^ n ≤ (n : ℝ) * (1 - b) := by
  induction n with
  | zero => simp
  | succ n ih =>
    have hp : b ^ n ≤ 1 := pow_le_one₀ hb h1
    rw [pow_succ, Nat.cast_succ]
    linarith only [ih, mul_le_mul_of_nonneg_right hp (sub_nonneg.mpr h1)]

/-- The reverse comparison costs a factor of the retained product. -/
theorem loss_lower (hb : 0 ≤ b) (h1 : b ≤ 1) (n : ℕ) :
    (n : ℝ) * (1 - b) * b ^ n ≤ 1 - b ^ n := by
  induction n with
  | zero => simp
  | succ n ih =>
    have hp : b ^ (n + 1) ≤ b ^ n := by
      rw [pow_succ]
      exact mul_le_of_le_one_right (pow_nonneg hb _) h1
    have hstep := mul_le_mul_of_nonneg_left hp (sub_nonneg.mpr h1)
    rw [Nat.cast_succ, pow_succ]
    rw [pow_succ] at hstep
    linarith only [mul_le_mul_of_nonneg_right ih hb, hstep,
      mul_nonneg (sub_nonneg.mpr h1) (sub_nonneg.mpr
        (show b ^ n ≤ 1 from pow_le_one₀ hb h1))]

/-- No lower bound on b independent of n is substituted. -/
theorem loss_inverse (hb : 0 ≤ b) (h1 : b ≤ 1) {n : ℕ} (hp : 0 < b ^ n) :
    (n : ℝ) * (1 - b) ≤ (1 - b ^ n) / b ^ n :=
  (le_div_iff₀ hp).mpr (loss_lower hb h1 n)

/-- A response bounded above by the product controls the per-factor deficit. -/
theorem response_inverse (hb : 0 ≤ b) (h1 : b ≤ 1) {n : ℕ} {r : ℝ}
    (hr : r ≤ b ^ n) (hloss : 1 - r ≤ ε) (he : ε < 1) :
    (n : ℝ) * (1 - b) ≤ ε / (1 - ε) := by
  rw [le_div_iff₀ (sub_pos.mpr he)]
  calc
    (n : ℝ) * (1 - b) * (1 - ε) ≤ (n : ℝ) * (1 - b) * b ^ n :=
      mul_le_mul_of_nonneg_left (by linarith only [hr, hloss])
        (mul_nonneg (Nat.cast_nonneg _) (sub_nonneg.mpr h1))
    _ ≤ 1 - b ^ n := loss_lower hb h1 n
    _ ≤ ε := by linarith only [hr, hloss]

variable {x u y v : ℝ}

/-- Squared chord between two real unit vectors with inner product b. -/
theorem chord (hx : x ^ 2 + u ^ 2 = 1) (hy : y ^ 2 + v ^ 2 = 1)
    (hd : b = x * y + u * v) :
    2 * (1 - b) = (x - y) ^ 2 + (u - v) ^ 2 := by
  linarith only [hx, hy, hd]

/-- The determinant of the pair bounds the difference of squared coordinates. -/
theorem probability_loss (hx : x ^ 2 + u ^ 2 = 1) (hy : y ^ 2 + v ^ 2 = 1)
    (hd : b = x * y + u * v) :
    (x ^ 2 - y ^ 2) ^ 2 ≤ 2 * (1 - b) := by
  have hdet : b ^ 2 + (x * v - u * y) ^ 2 = 1 := by
    rw [hd]
    linear_combination (y ^ 2 + v ^ 2) * hx + hy
  have hsum : (x * v + u * y) ^ 2 + (x * y - u * v) ^ 2 = 1 := by
    linear_combination (y ^ 2 + v ^ 2) * hx + hy
  have hfac : (x * v - u * y) * (x * v + u * y) = x ^ 2 - y ^ 2 := by
    linear_combination x ^ 2 * hy - y ^ 2 * hx
  rw [← hfac, mul_pow]
  calc
    _ ≤ (x * v - u * y) ^ 2 :=
      mul_le_of_le_one_right (sq_nonneg _) (by linarith only [hsum, sq_nonneg (x * y - u * v)])
    _ ≤ 2 * (1 - b) := by linarith only [hdet, sq_nonneg (1 - b)]

/-- No sign choice on either vector is needed beyond the overlap hypothesis. -/
theorem probability_response (hx : x ^ 2 + u ^ 2 = 1) (hy : y ^ 2 + v ^ 2 = 1)
    (hd : b = x * y + u * v) (hb : 0 ≤ b) {n : ℕ} {r : ℝ}
    (hr : r ≤ b ^ n) (hloss : 1 - r ≤ ε) (he : ε < 1) :
    (n : ℝ) * (x ^ 2 - y ^ 2) ^ 2 ≤ 2 * (ε / (1 - ε)) := by
  have h1 : b ≤ 1 := by
    linarith only [chord hx hy hd, sq_nonneg (x - y), sq_nonneg (u - v)]
  linarith only [mul_le_mul_of_nonneg_left (probability_loss hx hy hd)
    (Nat.cast_nonneg n : 0 ≤ (n : ℝ)), response_inverse hb h1 hr hloss he]

end D0RetainedContrast
