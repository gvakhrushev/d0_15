import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Tactic.Linarith

/-!
Two paid lines and one realized credit. Costs are rescaled to natural
log units. A single comparison of expected log scores suffices. Neither
outcome-wise credit bounds nor equality of the forecast and measured
distribution are hypotheses of two_lines.
-/

namespace D0.PriceCalibration

open Real Finset

variable {X : Type*} [Fintype X]

/-- Strict propriety against a positive subprobability. -/
theorem log_unique (m u : X → ℝ) (hm : ∀ x, 0 < m x) (hu : ∀ x, 0 < u x)
    (mass : ∑ x, m x = 1) (kraft : ∑ x, u x ≤ 1)
    (score : 0 ≤ ∑ x, m x * (log (u x) - log (m x))) : u = m := by
  have upper (x : X) : m x * (log (u x) - log (m x)) ≤ u x - m x := by
    rw [← log_div (hu x).ne' (hm x).ne']
    have h := mul_le_mul_of_nonneg_left (log_le_sub_one_of_pos (div_pos (hu x) (hm x))) (hm x).le
    rwa [mul_sub, mul_div_cancel₀ _ (hm x).ne', mul_one] at h
  funext x
  by_contra hx
  have small : m x * (log (u x) - log (m x)) < u x - m x := by
    rw [← log_div (hu x).ne' (hm x).ne']
    have h := mul_lt_mul_of_pos_left (log_lt_sub_one_of_pos (div_pos (hu x) (hm x))
      (mt (div_eq_one_iff_eq (hm x).ne').mp hx)) (hm x)
    rwa [mul_sub, mul_div_cancel₀ _ (hm x).ne', mul_one] at h
  have hsum : ∑ y, m y * (log (u y) - log (m y)) < ∑ y, (u y - m y) :=
    sum_lt_sum (fun y _ => upper y) ⟨x, mem_univ _, small⟩
  rw [sum_sub_distrib, mass] at hsum
  linarith

/-- z is the log of the absolute normalizer. log q = I - C - z.
The old clock code w needs only the Kraft bound. -/
theorem average_two_lines (m w q C I : X → ℝ) (z : ℝ)
    (hm : ∀ x, 0 < m x) (hw : ∀ x, 0 < w x) (hq : ∀ x, 0 < q x)
    (mass : ∑ x, m x = 1) (kraft : ∑ x, w x ≤ 1) (prob : ∑ x, q x = 1)
    (charges : 0 ≤ ∑ x, m x * (C x + 2 * log (w x)))
    (credit : ∑ x, m x * (I x + log (m x)) ≤ 0)
    (forecast : ∀ x, log (q x) = I x - C x - z)
    (absolute : 0 ≤ z)
    (test : 0 ≤ ∑ x, m x * (log (q x) - log (w x))) :
    w = m ∧ q = m ∧ z = 0 ∧
    ∀ x, C x - I x = -log (m x) := by
  have identity :
      (∑ x, m x * (log (q x) - log (w x))) =
      (∑ x, m x * (log (w x) - log (m x))) +
      (∑ x, m x * (I x + log (m x))) -
      (∑ x, m x * (C x + 2 * log (w x))) - z := by
    have hn : z = ∑ x, m x * z := by rw [← sum_mul, mass, one_mul]
    conv_rhs => rw [hn, ← sum_add_distrib, ← sum_sub_distrib, ← sum_sub_distrib]
    apply sum_congr rfl
    intro x _
    rw [forecast x]
    ring
  have base : w = m := by
    apply log_unique m w hm hw mass kraft
    linarith
  subst w
  have eq := log_unique m q hm hq mass prob.le test
  subst q
  simp only [sub_self, mul_zero, sum_const_zero] at identity
  have z0 : z = 0 := by linarith
  exact ⟨rfl, rfl, z0, fun x => by linarith [forecast x]⟩

/-- Pointwise charge bounds determine the work and the credit separately. -/
theorem two_lines (m w q C I : X → ℝ) (z : ℝ)
    (hm : ∀ x, 0 < m x) (hw : ∀ x, 0 < w x) (hq : ∀ x, 0 < q x)
    (mass : ∑ x, m x = 1) (kraft : ∑ x, w x ≤ 1) (prob : ∑ x, q x = 1)
    (charges : ∀ x, -2 * log (w x) ≤ C x)
    (credit : ∑ x, m x * (I x + log (m x)) ≤ 0)
    (forecast : ∀ x, log (q x) = I x - C x - z)
    (absolute : 0 ≤ z)
    (test : 0 ≤ ∑ x, m x * (log (q x) - log (w x))) :
    w = m ∧ q = m ∧ z = 0 ∧
    ∀ x, C x = -2 * log (m x) ∧ I x = -log (m x) := by
  have hmean := sum_nonneg (s := univ) (f := fun x => m x * (C x + 2 * log (w x)))
    (fun x _ => mul_nonneg (hm x).le (by linarith [charges x]))
  obtain ⟨hw', hq', z0, _⟩ :=
    average_two_lines m w q C I z hm hw hq mass kraft prob hmean credit forecast absolute test
  subst w
  subst q
  have hz (x : X) : z ≤ I x + log (m x) := by linarith [forecast x, charges x]
  refine ⟨rfl, rfl, z0, ?_⟩
  intro x
  have h : m x * (I x + log (m x)) ≤ 0 :=
    (single_le_sum (f := fun y => m y * (I y + log (m y)))
      (fun y _ => mul_nonneg (hm y).le (absolute.trans (hz y))) (mem_univ x)).trans credit
  have hclip : I x + log (m x) ≤ 0 := nonpos_of_mul_nonpos_right h (hm x)
  constructor <;> linarith [forecast x, hz x]

end D0.PriceCalibration
