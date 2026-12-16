import Mathlib

/-!
Uniform negative sign for the joint port price. Both reference weights
must be positive. The proof uses only rational bounds and log monotonicity.
-/

namespace D0PortRate

noncomputable section

theorem golden_bounds {p : ℝ} (hp : 0 < p) (hg : p + p^2 = 1) :
    3 / 5 ≤ p ∧ p^3 ≤ 1 / 4 ∧ p^10 ≤ 1 / 100 := by
  have hl : 3 / 5 ≤ p := by
    by_contra! hh
    linarith [pow_le_pow_left₀ hp.le hh.le 2]
  have hu : p ≤ 5 / 8 := by
    by_contra! hh
    linarith [pow_le_pow_left₀ (by norm_num : (0 : ℝ) ≤ 5 / 8) hh.le 2]
  exact ⟨hl, (pow_le_pow_left₀ hp.le hu 3).trans (by norm_num),
    (pow_le_pow_left₀ hp.le hu 10).trans (by norm_num)⟩

/-- The correction is at most log(6/5) since w ≥ 1/2 and (6/5)^4 ≥ 2. -/
theorem correction_bound {p : ℝ} (hp : 0 < p) (hc : p^3 ≤ 1 / 4) :
    -(p^3 * Real.log (1-2*p^3)) ≤ Real.log (6/5) := by
  have hl := Real.log_le_log (by norm_num : (0 : ℝ) < 1/2)
    (show (1 : ℝ)/2 ≤ 1-2*p^3 by linarith)
  have hu := Real.log_le_log (by norm_num : (0 : ℝ) < 2)
    (show (2 : ℝ) ≤ (6/5)^4 by norm_num)
  rw [Real.log_div one_ne_zero (by norm_num), Real.log_one] at hl
  rw [Real.log_pow] at hu
  have hw := Real.log_nonpos (show 0 ≤ 1-2*p^3 by linarith)
    (by linarith [pow_pos hp 3])
  have he := mul_le_mul_of_nonpos_right hc hw
  norm_num at hu
  linarith only [he, hl, hu]

theorem port_rate {p Q π0 π1 ε : ℝ} (hp : 0 < p) (hg : p + p^2 = 1)
    (hQ : 0 < Q) (hQu : Q ≤ 207 / 1000)
    (h0 : 0 < π0) (h1 : 0 < π1) (hπ : π0 ≤ π1 / p)
    (hε : ε ≤ Real.log ((1+p^10)/(1-p^10))) :
    Real.log (Q/(1-Q)) + Real.log (π0/π1) - p^3 * Real.log (1-2*p^3) + ε <
      Real.log (54/100) := by
  obtain ⟨hl, hc, ht⟩ := golden_bounds hp hg
  have hq1 : 0 < 1-Q := by linarith
  have hqlog := Real.log_le_log (div_pos hQ hq1)
    (show Q/(1-Q) ≤ 262/1000 by rw [div_le_iff₀ hq1]; linarith)
  have hratio : π0/π1 ≤ 5/3 := by
    rw [div_le_iff₀ h1]
    have hu := (le_div_iff₀ hp).mp hπ
    linarith [mul_le_mul_of_nonneg_left hl h0.le]
  have hplog := Real.log_le_log (div_pos h0 h1) hratio
  have ht1 : 0 < 1-p^10 := by linarith
  have helog := hε.trans (Real.log_le_log (div_pos (by positivity) ht1)
    (show (1+p^10)/(1-p^10) ≤ 101/99 by rw [div_le_iff₀ ht1]; linarith))
  calc
    _ ≤ Real.log (262/1000) + Real.log (5/3) + Real.log (6/5) + Real.log (101/99) := by
      rw [sub_eq_add_neg]
      exact add_le_add (add_le_add (add_le_add hqlog hplog) (correction_bound hp hc)) helog
    _ < Real.log (54/100) := by
      rw [← Real.log_mul (by norm_num) (by norm_num),
        ← Real.log_mul (by norm_num) (by norm_num),
        ← Real.log_mul (by norm_num) (by norm_num)]
      exact Real.log_lt_log (by norm_num) (by norm_num)

end

#print axioms port_rate

end D0PortRate
