import D0.Condensed.SectionCriterion

/-!
# Estimates before passage to a measure integral

The weights may have either sign. All quantities are sums of powers
and the same estimates apply at q = p as well as at q < p.
-/

noncomputable section

namespace D0.Condensed.MeasureKernel

open SectionOperator

variable {p q B c : ℝ} {ι : Type*} [Fintype ι] {w : ι → ℝ}

/-- Bound the cost with exponent p using a bound with exponent q. -/
theorem power_bound (hq : 0 < q) (hqp : q ≤ p) (hw : ∑ a, |w a| ^ q ≤ c) :
    ∑ a, |w a| ^ p ≤ c ^ (p/q) := by
  have hp := hq.trans_le hqp
  have hr : 0 < q / p := div_pos hq hp
  have hn : 0 ≤ ∑ a, |w a| ^ p :=
    Finset.sum_nonneg fun a _ => Real.rpow_nonneg (abs_nonneg _) _
  have h := abs_sum_rpow_le hr ((div_le_one hp).mpr hqp) Finset.univ
    (fun a => |w a| ^ p)
  rw [abs_of_nonneg hn] at h
  have he (a : ι) : abs (|w a| ^ p) ^ (q/p) = |w a| ^ q := by
    rw [abs_of_nonneg (Real.rpow_nonneg (abs_nonneg _) _),
      ← Real.rpow_mul (abs_nonneg _), mul_div_cancel₀ _ hp.ne']
  simp_rw [he] at h
  have hb := Real.rpow_le_rpow (Real.rpow_nonneg hn _) (h.trans hw) (inv_pos.mpr hr).le
  rwa [Real.rpow_rpow_inv hn hr.ne', inv_div] at hb

theorem variation_bound (hq : 0 < q) (h1 : q ≤ 1) (hw : ∑ a, |w a| ^ q ≤ c) :
    ∑ a, |w a| ≤ c ^ q⁻¹ := by
  simpa only [Real.rpow_one, one_div] using power_bound hq h1 hw

/-- One bound works simultaneously for every finite output cut. -/
theorem tagged_bound (hq : 0 < q) (hqp : q ≤ p) (h1 : p ≤ 1)
    (hB : 0 ≤ B) (hw : ∑ a, |w a| ^ q ≤ c)
    {f : ι → ℕ → ℝ} (hf : ∀ a, Bound p B (f a)) :
    Bound p (B * c ^ (p/q)) (fun i => ∑ a, w a * f a i) := by
  intro n
  calc
    _ ≤ ∑ i ∈ Finset.range n, ∑ a, |w a * f a i| ^ p :=
      Finset.sum_le_sum fun i _ => abs_sum_rpow_le (hq.trans_le hqp) h1 _ _
    _ = ∑ a, |w a| ^ p * ∑ i ∈ Finset.range n, |f a i| ^ p := by
      rw [Finset.sum_comm]
      apply Finset.sum_congr rfl
      intro a _
      rw [Finset.mul_sum]
      apply Finset.sum_congr rfl
      intro i _
      rw [abs_mul, Real.mul_rpow (abs_nonneg _) (abs_nonneg _)]
    _ ≤ ∑ a, |w a| ^ p * B :=
      Finset.sum_le_sum fun a _ =>
        mul_le_mul_of_nonneg_left (hf a n) (Real.rpow_nonneg (abs_nonneg _) _)
    _ ≤ B * c ^ (p/q) := by
      rw [← Finset.sum_mul, mul_comm _ B]
      exact mul_le_mul_of_nonneg_left (power_bound hq hqp hw) hB

theorem tagged_error (hq : 0 < q) (h1 : q ≤ 1) (hw : ∑ a, |w a| ^ q ≤ c)
    {u v : ι → ℝ} {d : ℝ} (hd : 0 ≤ d) (hu : ∀ a, |u a - v a| ≤ d) :
    |(∑ a, w a * u a) - ∑ a, w a * v a| ≤ c ^ q⁻¹ * d := by
  rw [← Finset.sum_sub_distrib]
  calc
    _ ≤ ∑ a, |w a * u a - w a * v a| := Finset.abs_sum_le_sum_abs _ _
    _ ≤ ∑ a, |w a| * d := by
      apply Finset.sum_le_sum
      intro a _
      rw [← mul_sub, abs_mul]
      exact mul_le_mul_of_nonneg_left (hu a) (abs_nonneg _)
    _ ≤ c ^ q⁻¹ * d := by
      rw [← Finset.sum_mul]
      exact mul_le_mul_of_nonneg_right (variation_bound hq h1 hw) hd

end D0.Condensed.MeasureKernel
