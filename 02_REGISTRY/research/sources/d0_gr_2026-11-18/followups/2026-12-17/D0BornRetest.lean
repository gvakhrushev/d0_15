import Mathlib

/-!
Two real outcome amplitudes and the accepted components of an orthogonal
test column. The slope identities are hypotheses about the physical test.
The weighted bounds include the endpoints q = 0 and q = 1.
-/

namespace D0BornRetest

variable {q a₀ a₁ y₀ y₁ t f : ℝ}

/-- The two opposite changes of probability fix the accepted squared norm. -/
theorem slope_square (ha₀ : a₀ ^ 2 = 1 - q) (ha₁ : a₁ ^ 2 = q)
    (ht₀ : -t = 2 * a₀ * y₀) (ht₁ : t = 2 * a₁ * y₁) :
    4 * q * (1 - q) * (y₀ ^ 2 + y₁ ^ 2) = t ^ 2 := by
  have h₀ : 4 * (1 - q) * y₀ ^ 2 = t ^ 2 := by
    calc
      _ = (2 * a₀ * y₀) ^ 2 := by rw [← ha₀]; ring
      _ = t ^ 2 := by rw [← ht₀]; ring
  have h₁ : 4 * q * y₁ ^ 2 = t ^ 2 := by
    rw [← ha₁, ht₁]
    ring
  linear_combination q * h₀ + (1 - q) * h₁

/-- The derivative of the squared real return, with no division by an amplitude. -/
theorem feedback_slope {A B C dC : ℝ} (hC : C = A * a₀ + B * a₁)
    (hdC : dC = A * y₀ + B * y₁)
    (ht₀ : -t = 2 * a₀ * y₀) (ht₁ : t = 2 * a₁ * y₁) :
    a₀ * a₁ * (2 * C * dC) = C * (B * a₀ - A * a₁) * t := by
  rw [hC, hdC]
  linear_combination -A * a₁ * (A * a₀ + B * a₁) * ht₀ -
    B * a₀ * (A * a₀ + B * a₁) * ht₁

/-- Extra accepted components can only increase the false-positive rate. -/
theorem false_positive (ha₀ : a₀ ^ 2 = 1 - q) (ha₁ : a₁ ^ 2 = q)
    (ht₀ : -t = 2 * a₀ * y₀) (ht₁ : t = 2 * a₁ * y₁)
    (hf : y₀ ^ 2 + y₁ ^ 2 ≤ f) :
    t ^ 2 ≤ 4 * q * (1 - q) * f := by
  rw [← slope_square ha₀ ha₁ ht₀ ht₁]
  apply mul_le_mul_of_nonneg_left hf
  rw [← ha₀, ← ha₁]
  positivity

theorem false_positive_lower (ha₀ : a₀ ^ 2 = 1 - q) (ha₁ : a₁ ^ 2 = q)
    (ht₀ : -t = 2 * a₀ * y₀) (ht₁ : t = 2 * a₁ * y₁)
    (hf : y₀ ^ 2 + y₁ ^ 2 ≤ f) (hq : 0 < q) (hq' : q < 1) :
    t ^ 2 / (4 * q * (1 - q)) ≤ f := by
  have hp : 0 < 1 - q := sub_pos.mpr hq'
  rw [div_le_iff₀ (by positivity), mul_comm f]
  exact false_positive ha₀ ha₁ ht₀ ht₁ hf

/-- A common budget for the covered directions bounds their total squared slope. -/
theorem covered_directions {ι : Type*} (s : Finset ι) {u v d : ι → ℝ}
    (ha₀ : a₀ ^ 2 = 1 - q) (ha₁ : a₁ ^ 2 = q)
    (ht₀ : ∀ i ∈ s, -d i = 2 * a₀ * u i) (ht₁ : ∀ i ∈ s, d i = 2 * a₁ * v i)
    (hf : ∑ i ∈ s, (u i ^ 2 + v i ^ 2) ≤ f) :
    ∑ i ∈ s, d i ^ 2 ≤ 4 * q * (1 - q) * f := by
  calc
    _ = 4 * q * (1 - q) * ∑ i ∈ s, (u i ^ 2 + v i ^ 2) := by
      rw [Finset.mul_sum]
      exact Finset.sum_congr rfl fun i hi =>
        (slope_square ha₀ ha₁ (ht₀ i hi) (ht₁ i hi)).symm
    _ ≤ _ := by
      apply mul_le_mul_of_nonneg_left hf
      rw [← ha₀, ← ha₁]
      positivity

end D0BornRetest
