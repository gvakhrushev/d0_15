import Intervals
import Mathlib.Analysis.PSeries

/-! A tested group may grow linearly relative to one marked row even
at T=M². The square growth negative control is on the very same tables. -/
namespace D0.Independent
open Filter Topology D0.GRFinish
noncomputable section
open scoped Classical

namespace Pool
theorem scaled {x : ℝ} (a : Pool x) (k : ℕ) (n : a.width = k * a.q.last.card) :
    a.cutoff = a.τ * k := by
  have h : (a.q.last.card : ℝ) ≠ 0 := by exact_mod_cast a.last.ne'
  rw [cutoff,n,Nat.cast_mul,← mul_assoc, mul_div_cancel_right₀ _ h]
end Pool

namespace Relay

/-- Every regular arithmetic subsequence has infinite harmonic mass.
The slot can be absent at finitely many levels. -/
theorem progression (theta : ℕ → ℝ) (P : ℕ → Prop) (C : ℝ)
    (large : 1 ≤ C) (bound : ∀ᶠ n in atTop, theta n ≤ C*n)
    (pos : ∀ n, 0 < theta n) {m : ℕ} (hm : m ≠ 0) (r : ZMod m)
    (hit : ∀ᶠ n : ℕ in atTop, (n : ZMod m) = r → P n) :
    ¬ Summable (fun n => if P n then min (1:ℝ) (theta n)⁻¹ else 0) := by
  intro h
  apply Real.not_summable_indicator_one_div_natCast hm r
  refine Summable.of_norm_bounded_eventually (h.mul_left C) ?_
  have tc : 0 < C := zero_lt_one.trans_le large
  rw [Nat.cofinite_eq_atTop]
  filter_upwards [hit,bound,eventually_ge_atTop 1] with n yes le one
  have hn : (1:ℝ) ≤ n := by exact_mod_cast one
  have n0 : 0 < (n:ℝ) := zero_lt_one.trans_le hn
  have nonneg : 0 ≤ min (1:ℝ) (theta n)⁻¹ := le_min zero_le_one (inv_nonneg.mpr (pos n).le)
  simp only [Set.indicator,Set.mem_setOf_eq]
  split
  next addr =>
    rw [if_pos (yes addr),Real.norm_eq_abs,abs_of_pos (one_div_pos.mpr n0)]
    by_cases lower : 1 ≤ (theta n)⁻¹
    · rw [min_eq_left lower,mul_one]
      exact (one_div_le_one_div_of_le one_pos hn).trans (by simpa)
    rw [min_eq_right (le_of_not_ge lower),← div_eq_mul_inv]
    exact (div_le_div_iff₀ n0 (pos n)).mpr (by simpa)
  rw [norm_zero]
  split
  · exact mul_nonneg tc.le nonneg
  simp

theorem finite_budget (eps theta : ℕ → ℝ) (e : Summable eps)
    (nn : ∀ n, 0 ≤ eps n) (low : ∀ᶠ n in atTop, 1 ≤ theta n) :
    Summable (fun n => eps n / theta n) := by
  refine Summable.of_norm_bounded_eventually e ?_
  rw [Nat.cofinite_eq_atTop]
  filter_upwards [low] with n h
  rw [Real.norm_eq_abs,abs_of_nonneg (div_nonneg (nn n) (zero_le_one.trans h))]
  exact div_le_self (nn n) h

/-- A family with a nonzero but bounded raw residual can pass if the
group size is too large. The coordinates on the added scalar branch
have exactly this boundedness, even on the link slots. -/
theorem square {x : ℕ → ℝ} (a : ∀ n, Pool (x n)) (C : ℝ)
    (wide : ∀ᶠ n : ℕ in atTop, (n:ℝ)^2 ≤ (a n).cutoff)
    (le : ∀ᶠ n : ℕ in atTop, |x n| ≤ C) : possible a := by
  apply (criterion a).mpr
  have sum := (Real.summable_nat_pow_inv.mpr (show 1 < 2 by decide)).mul_left C
  refine Summable.of_norm_bounded_eventually sum ?_
  rw [Nat.cofinite_eq_atTop]
  filter_upwards [wide,le,eventually_ge_atTop 1] with n w b t
  have k : 0 < n := t
  rw [Real.norm_eq_abs,abs_of_nonneg (a n).bounds.1,← div_eq_mul_inv]
  apply (min_le_right _ _).trans
  exact (div_le_div_of_nonneg_left (abs_nonneg _) (by positivity) w).trans
    (div_le_div_of_nonneg_right b (sq_nonneg _))

end Relay
end
end D0.Independent
