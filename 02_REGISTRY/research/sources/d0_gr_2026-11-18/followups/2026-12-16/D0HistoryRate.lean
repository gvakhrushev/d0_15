import Mathlib

/-!
Parity of independent flips and a uniform logarithmic slope.
The two bounds on the fiber weights are hypotheses. Their common positive
scale is arbitrary. No rule for choosing a physical price is assumed.
-/

namespace D0HistoryRate

noncomputable section

variable {p q r A W0 W10 : ℝ}

theorem golden_bounds (hp : 0 < p) (hg : p + p^2 = 1) :
    618 / 1000 ≤ p ∧ p ≤ 619 / 1000 ∧ 1 - 2*p = -p^3 ∧
    0 ≤ 1 - 2*p^3 ∧ 1 - 2*p^3 ≤ 529 / 1000 ∧ p^10 ≤ 9 / 1000 := by
  have hlo : 618 / 1000 ≤ p := by
    by_contra! hh
    nlinarith [pow_le_pow_left₀ hp.le hh.le 2]
  have hhi : p ≤ 619 / 1000 := by
    by_contra! hh
    nlinarith [pow_le_pow_left₀ (by norm_num : (0 : ℝ) ≤ 619 / 1000) hh.le 2]
  have hd : 1 - 2*p = -p^3 := by
    linear_combination (p - 1) * hg
  refine ⟨hlo, hhi, hd, ?_, ?_, ?_⟩
  · linarith
  · linarith
  · exact (pow_le_pow_left₀ hp.le hhi 10).trans (by norm_num)

theorem phi_ratio (hp : 0 < p) (hg : p + p^2 = 1) {φ : ℝ} (hφ : φ = 1/p) :
    (φ^3 - 1) / (φ^3 + 1) = p := by
  rw [hφ, div_eq_iff (by positivity)]
  field_simp
  linear_combination -(p^2 + 1) * hg

/-- Probability of odd parity after n independent Bernoulli(p) trials. -/
def oddProb (p : ℝ) : ℕ → ℝ
  | 0 => 0
  | n + 1 => p * (1 - oddProb p n) + (1 - p) * oddProb p n

theorem parity_exact (p : ℝ) (n : ℕ) :
    oddProb p n = (1 - (1 - 2*p)^n) / 2 := by
  induction n with
  | zero => simp [oddProb]
  | succ n ih =>
    rw [oddProb, ih, pow_succ]
    ring

theorem parity_bound (hp : 0 < p) (hg : p + p^2 = 1) {k : ℕ} (hk : 1 ≤ k) :
    |(1 - 2*p)^(k+1)| ≤ p^6 ∧ (1 - (1 - 2*p)^(k+1)) / 2 ≤ 1 - 2*p^3 := by
  obtain ⟨hl, hu, hd, _, _, _⟩ := golden_bounds hp hg
  have hab : |1 - 2*p| ≤ 1 := abs_le.mpr ⟨by linarith, by linarith⟩
  have hm := pow_le_pow_of_le_one (abs_nonneg _) hab (show 2 ≤ k+1 by omega)
  rw [← abs_pow, sq_abs] at hm
  have hh := (neg_le_abs _).trans hm
  refine ⟨hm.trans_eq ?_, by linarith⟩
  rw [hd]
  ring

/-- The numerical gap is uniform in the parity length and common scale. -/
theorem weight_gap (hp : 0 < p) (hg : p + p^2 = 1)
    (hr : r ≤ 1 - 2*p^3) (hA : 0 < A)
    (h0 : A * ((1-r) * (1-p^10)) ≤ W0)
    (h10 : W10 ≤ A * (r * (1-2*p^3) * (1+p^10))) :
    W10 < p * W0 ∧ 101 / 100 * W10 < p * W0 := by
  obtain ⟨hl, _, _, hc, hcu, ht⟩ := golden_bounds hp hg
  have hr' := hr.trans hcu
  have hleft : 471 / 1000 * (991 / 1000) ≤ (1-r) * (1-p^10) :=
    mul_le_mul (by linarith) (by linarith) (by norm_num) (by linarith)
  have hright : r * (1-2*p^3) * (1+p^10) ≤ 529 / 1000 * (529 / 1000) * (1009 / 1000) :=
    mul_le_mul (mul_le_mul hr' hcu hc (by norm_num)) (by linarith)
      (by positivity) (by norm_num)
  have hw := (mul_le_mul_of_nonneg_left hleft hA.le).trans h0
  have hx := h10.trans (mul_le_mul_of_nonneg_left hright hA.le)
  have hy := mul_le_mul hl hw (by positivity) hp.le
  constructor <;> linarith only [hx, hy, hA]

/-- A fiber ratio alone suffices. The upper endpoint may be anywhere below one. -/
theorem log_of_ratio (hp : 0 < p) (hg : p + p^2 = 1) (hq : p^2 ≤ q)
    (hq1 : q < 1) (h10 : 0 < W10) (hgap : 101 / 100 * W10 ≤ p * W0) :
    Real.log (101 / 100) ≤ Real.log (q * W0 / ((1-q) * W10)) := by
  have hw : 0 < W0 := pos_of_mul_pos_right (lt_of_lt_of_le (by positivity) hgap) hp.le
  have hqp : (1-q) * p ≤ q := by
    have hd := (golden_bounds hp hg).2.2.1
    linarith [mul_le_mul_of_nonneg_right hq hp.le]
  apply Real.log_le_log (by norm_num)
  rw [le_div_iff₀ (mul_pos (sub_pos.mpr hq1) h10)]
  calc
    _ = (1-q) * (101 / 100 * W10) := by ring
    _ ≤ (1-q) * (p * W0) := mul_le_mul_of_nonneg_left hgap (sub_pos.mpr hq1).le
    _ = (1-q) * p * W0 := by ring
    _ ≤ q * W0 := mul_le_mul_of_nonneg_right hqp hw.le

theorem history_rate (hp : 0 < p) (hg : p + p^2 = 1)
    {k : ℕ} (hk : 1 ≤ k) (hr : r = oddProb p (k+1)) (hA : 0 < A)
    (h0 : A * ((1-r) * (1-p^10)) ≤ W0)
    (h10 : W10 ≤ A * (r * (1-2*p^3) * (1+p^10)))
    (hw : 0 < W10) (hq : p^2 ≤ q) (hq1 : q < 1 / 2) :
    W10 < p * W0 ∧ Real.log (101 / 100) ≤ Real.log (q * W0 / ((1-q) * W10)) := by
  have hr' := (hr.trans (parity_exact p (k+1))).trans_le (parity_bound hp hg hk).2
  obtain ⟨hgt, hgap⟩ := weight_gap hp hg hr' hA h0 h10
  exact ⟨hgt, log_of_ratio hp hg hq (by linarith) hw hgap.le⟩

end

#print axioms phi_ratio
#print axioms history_rate

end D0HistoryRate
