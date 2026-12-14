import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Data.Real.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-!
Finite detector bound IW26 and the exact mean cancellation in IW25.
The final result derives the diagonal estimate of IW9 from the two reader
bounds. Cancellation uses two conditional means. No independence is needed.
-/

namespace RetainedInput

variable {ι : Type*}

/-- The summands on a zero-mass leaf vanish, including the quotient. -/
theorem weighted_cauchy (w : Finset ι) (N d s : ι → ℝ)
    (hs : ∀ i ∈ w, 0 ≤ s i) (hzero : ∀ i ∈ w, s i = 0 → d i = 0) :
    (∑ i ∈ w, N i * d i) ^ 2 ≤
      (∑ i ∈ w, N i ^ 2 * s i) * ∑ i ∈ w, d i ^ 2 / s i := by
  apply Finset.sum_sq_le_sum_mul_sum_of_sq_le_mul
  · exact fun i hi => mul_nonneg (sq_nonneg _) (hs i hi)
  · exact fun i hi => div_nonneg (sq_nonneg _) (hs i hi)
  · intro i hi
    by_cases h : s i = 0
    · simp [h, hzero i hi h]
    · rw [mul_pow, mul_assoc, mul_div_cancel₀ _ h]

/-- IW26 with the diagonal part of IW9 after multiplication by T.
Here d is the difference of the two masses and s their sum. -/
theorem iw26 (w : Finset ι) (N m₀ m₁ : ι → ℝ) (p e T M α : ℝ)
    (h₀ : ∀ i ∈ w, 0 ≤ m₀ i) (h₁ : ∀ i ∈ w, 0 ≤ m₁ i)
    (hp : 0 ≤ p) (hT : 0 < T) (hM : 0 < M) (hα : α ≠ 0)
    (herr : p ^ 3 * (∑ i ∈ w, (m₁ i - m₀ i) ^ 2 / (m₁ i + m₀ i)) ≤ e * T) :
    p ^ 3 * M * α ^ 2 * |(∑ i ∈ w, N i * (m₁ i - m₀ i)) / (T * M * α)| ^ 2 ≤
      e * ((∑ i ∈ w, N i ^ 2 * (m₁ i + m₀ i)) / (T * M)) := by
  let d := fun i => m₁ i - m₀ i
  let s := fun i => m₁ i + m₀ i
  have hs : ∀ i ∈ w, 0 ≤ s i := fun i hi => add_nonneg (h₁ i hi) (h₀ i hi)
  have hz : ∀ i ∈ w, s i = 0 → d i = 0 := by
    intro i hi h
    change m₁ i + m₀ i = 0 at h
    change m₁ i - m₀ i = 0
    linarith [h₀ i hi, h₁ i hi]
  let D := ∑ i ∈ w, N i * d i
  let S := ∑ i ∈ w, N i ^ 2 * s i
  have hS : 0 ≤ S := Finset.sum_nonneg fun i hi => mul_nonneg (sq_nonneg _) (hs i hi)
  have hbound : p ^ 3 * D ^ 2 ≤ S * (e * T) := by
    calc
      p ^ 3 * D ^ 2 ≤ p ^ 3 * (S * ∑ i ∈ w, d i ^ 2 / s i) :=
        mul_le_mul_of_nonneg_left (weighted_cauchy w N d s hs hz) (pow_nonneg hp _)
      _ = S * (p ^ 3 * ∑ i ∈ w, d i ^ 2 / s i) := mul_left_comm _ _ _
      _ ≤ S * (e * T) := mul_le_mul_of_nonneg_left herr hS
  change p ^ 3 * M * α ^ 2 * |D / (T * M * α)| ^ 2 ≤ e * (S / (T * M))
  rw [sq_abs]
  calc
    _ = p ^ 3 * D ^ 2 / (T ^ 2 * M) := by field_simp
    _ ≤ S * (e * T) / (T ^ 2 * M) :=
      div_le_div_of_nonneg_right hbound (mul_nonneg (sq_nonneg _) hM.le)
    _ = _ := by field_simp

/-- Exact IW24 implies the first identity of IW25 for either sign of Δ.
No lower bound on either input's share of the total mass is used. -/
theorem iw25_exact_means (w : Finset ι) (N m₀ m₁ : ι → ℝ) (Z₀ Z₁ M α Δ : ℝ)
    (h₀ : 0 < Z₀) (h₁ : 0 < Z₁) (hM : 0 < M) (hα : α ≠ 0)
    (hmean₀ : (∑ i ∈ w, N i * m₀ i) / Z₀ = -(M * Δ))
    (hmean₁ : (∑ i ∈ w, N i * m₁ i) / Z₁ = M * Δ) :
    (∑ i ∈ w, N i * (m₁ i - m₀ i)) / ((Z₀ + Z₁) * M * α) = Δ / α := by
  simp_rw [mul_sub, Finset.sum_sub_distrib]
  rw [(div_eq_iff h₁.ne').mp hmean₁, (div_eq_iff h₀.ne').mp hmean₀]
  have hT : 0 < Z₀ + Z₁ := add_pos h₀ h₁
  field_simp
  ring

/-- Split the real overlap of two input vectors over the two possible
guesses.  The hypotheses on u and v are Cauchy for the two effects.
The four masses are correct x, wrong x, wrong y, correct y. -/
theorem binary_reader (u v a b c d : ℝ)
    (hu : u ^ 2 ≤ a * c) (hv : v ^ 2 ≤ b * d)
    (ha : 0 ≤ a) (hb : 0 ≤ b) (hc : 0 ≤ c) (hd : 0 ≤ d) :
    (u + v) ^ 2 ≤ (a + b + c + d) * (b + c) := by
  have prod := mul_le_mul hu hv (sq_nonneg _) (mul_nonneg ha hc)
  have hsq : (2*u*v)^2 ≤ (a*b + c*d)^2 := by
    nlinarith [sq_nonneg (a*b - c*d)]
  have cross : 2*u*v ≤ a*b + c*d :=
    le_of_sq_le_sq hsq (add_nonneg (mul_nonneg ha hb) (mul_nonneg hc hd))
  nlinarith [sq_nonneg (b+c)]

/-- The two encodings give opposite signs to all off-diagonal terms
in the real overlap. An arbitrary hidden imaginary part is allowed. -/
theorem iw9_leaf (p k d s z errPlus errMinus : ℝ)
    (hk : k ^ 2 = p ^ 3) (hs : 0 ≤ s)
    (hp : (k*d + z)^2 ≤ s * errPlus) (hm : (k*d - z)^2 ≤ s * errMinus)
    (hep : 0 ≤ errPlus) (hem : 0 ≤ errMinus) :
    p^3 * (d^2 / s) ≤ (errPlus + errMinus) / 2 := by
  rcases hs.eq_or_lt with h | h
  · rw [← h, div_zero, mul_zero]
    exact div_nonneg (add_nonneg hep hem) (by norm_num)
  rw [← mul_div_assoc, div_le_iff₀ h, ← hk]
  nlinarith [sq_nonneg z]

/-- The finite signed test from the two reader bounds, without assuming
IW9, control preservation, orthogonality of columns, or independence.
The quantities errPlus and errMinus sum the two unnormalised errors per setting. -/
theorem retained_input_test (w : Finset ι) (N m₀ m₁ z errPlus errMinus : ι → ℝ)
    (p k e T M α : ℝ) (hp : 0 ≤ p) (hk : k ^ 2 = p ^ 3)
    (hT : 0 < T) (hM : 0 < M) (hα : α ≠ 0)
    (h₀ : ∀ i ∈ w, 0 ≤ m₀ i) (h₁ : ∀ i ∈ w, 0 ≤ m₁ i)
    (hep : ∀ i ∈ w, 0 ≤ errPlus i) (hem : ∀ i ∈ w, 0 ≤ errMinus i)
    (hplus : ∀ i ∈ w, (k*(m₁ i - m₀ i) + z i)^2 ≤ (m₁ i + m₀ i) * errPlus i)
    (hminus : ∀ i ∈ w, (k*(m₁ i - m₀ i) - z i)^2 ≤ (m₁ i + m₀ i) * errMinus i)
    (ep : ∑ i ∈ w, errPlus i ≤ e * T) (em : ∑ i ∈ w, errMinus i ≤ e * T) :
    p ^ 3 * M * α ^ 2 * |(∑ i ∈ w, N i * (m₁ i - m₀ i)) / (T * M * α)| ^ 2 ≤
      e * ((∑ i ∈ w, N i ^ 2 * (m₁ i + m₀ i)) / (T * M)) := by
  apply iw26 w N m₀ m₁ p e T M α h₀ h₁ hp hT hM hα
  rw [Finset.mul_sum]
  apply le_trans (b := ∑ i ∈ w, (errPlus i + errMinus i) / 2)
  · exact Finset.sum_le_sum fun i hi =>
      iw9_leaf p k _ _ (z i) _ _ hk (add_nonneg (h₁ i hi) (h₀ i hi))
        (hplus i hi) (hminus i hi) (hep i hi) (hem i hi)
  simp_rw [div_eq_mul_inv]
  rw [← Finset.sum_mul, Finset.sum_add_distrib, ← div_eq_mul_inv]
  linarith

/-- IW31. A single normalized state after registration.  The input hlocal
is Cauchy on each block, bounding the correlation x in the second setting.
Neither control-state orthogonality nor a product assumption is needed. -/
theorem iw31 (w : Finset ι) (N d s x : ι → ℝ) (e : ℝ)
    (hs : ∀ i ∈ w, 0 ≤ s i) (ht : ∑ i ∈ w, s i = 1)
    (hlocal : ∀ i ∈ w, x i ^ 2 + d i ^ 2 ≤ s i ^ 2)
    (he : ∑ i ∈ w, x i = 1 - 2*e) :
    (∑ i ∈ w, N i * d i) ^ 2 ≤
      4*e*(1-e) * ∑ i ∈ w, N i ^ 2 * s i := by
  have hdz : ∀ i ∈ w, s i = 0 → d i = 0 := by
    intro i hi hz
    nlinarith [hlocal i hi, sq_nonneg (x i)]
  have hxz : ∀ i ∈ w, s i = 0 → x i = 0 := by
    intro i hi hz
    nlinarith [hlocal i hi, sq_nonneg (d i)]
  have htogether : (∑ i ∈ w, x i ^ 2 / s i) + (∑ i ∈ w, d i ^ 2 / s i) ≤ 1 := by
    rw [← Finset.sum_add_distrib, ← ht]
    apply Finset.sum_le_sum
    intro i hi
    rw [← add_div]
    rcases (hs i hi).eq_or_lt with h | h
    · rw [← h, div_zero]
    rw [div_le_iff₀ h, ← sq]
    exact hlocal i hi
  have hx := weighted_cauchy w (fun _ => 1) x s hs hxz
  simp only [one_mul, one_pow, ht, he] at hx
  have hd : (∑ i ∈ w, d i ^ 2 / s i) ≤ 4*e*(1-e) := by
    nlinarith
  rw [mul_comm]
  exact (weighted_cauchy w N d s hs hdz).trans
    (mul_le_mul_of_nonneg_left hd
      (Finset.sum_nonneg fun i hi => mul_nonneg (sq_nonneg _) (hs i hi)))

end RetainedInput
