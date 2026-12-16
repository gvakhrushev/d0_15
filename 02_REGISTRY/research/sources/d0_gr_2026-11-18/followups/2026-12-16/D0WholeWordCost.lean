import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.LinearCombination
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Algebra.BigOperators.Ring.Finset

/-! Scalar Bellman estimates for the full positive path tree. -/
namespace D0WholeWordCost
open Finset

variable {p x : ℝ}

theorem range (p0 : 0 < p) (root : p+p^2=1) :
    3/5 < p ∧ p < 2/3 := by
  constructor <;> nlinarith

theorem recurrence (p0 : 0 < p) (root : p+p^2=1)
    (x0 : 0 ≤ x) (xmax : x ≤ 2*p^3) :
    0 ≤ 2*p^3-(1-2*p^4)*x ∧ 2*p^3-(1-2*p^4)*x ≤ 2*p^3 := by
  have r := range p0 root
  have c : 0 < 1-2*p^4 := by
    have h : p^4 = 2-3*p := by linear_combination (p^2-p+2)*root
    linarith
  constructor
  · nlinarith [mul_nonneg (show 0 ≤ p^4 by positivity) x0]
  · linarith [mul_nonneg c.le x0]

theorem gaps (p0 : 0 < p) (root : p+p^2=1)
    (xmax : x ≤ 2*p^3) :
    p^9 ≤ p^5 - p^4*x ∧
    p^9 ≤ p^4 - p^3*x ∧
    p^9 ≤ p^3 - 2*p^3*x ∧
    p^9 ≤ 2*p^3 - (1-p^4)*x := by
  have h8 : p^5 - 2*p^7 = p^8 := by linear_combination -(p^6+p^5)*root
  have h7 : p^4 - 2*p^6 = p^7 := by linear_combination -(p^5+p^4)*root
  have h9 : p^3 - 4*p^6 = p^9 := by linear_combination -(p^7-p^6+2*p^5+p^4+p^3)*root
  have r := range p0 root
  have low : p^9 < p^8 := by nlinarith [mul_pos (show 0 < p^8 by positivity) (show 0 < 1-p by linarith)]
  have mid : p^8 < p^7 := by nlinarith [mul_pos (show 0 < p^7 by positivity) (show 0 < 1-p by linarith)]
  have e : 0 ≤ 1-p^4 := by
    have h : p^4 = 2-3*p := by linear_combination (p^2-p+2)*root
    linarith
  refine ⟨?_,?_,?_,?_⟩
  · nlinarith [mul_le_mul_of_nonneg_left xmax (show 0 ≤ p^4 by positivity)]
  · nlinarith [mul_le_mul_of_nonneg_left xmax (show 0 ≤ p^3 by positivity)]
  · nlinarith [mul_le_mul_of_nonneg_left xmax (show 0 ≤ p^3 by positivity)]
  · nlinarith [mul_le_mul_of_nonneg_left xmax e, show 0 < p^7 by positivity]

theorem telescoping {ι : Type*} [Fintype ι] (q c f loss : ι → ℝ)
    (v : ℝ) (one : ∑ i, q i = 1) (pos : ∀ i, 0 ≤ q i)
    (row : ∀ i, loss i ≤ c i + f i - v) :
    (∑ i, q i * loss i) ≤ (∑ i, q i * c i) + (∑ i, q i * f i) - v := by
  have h := sum_le_sum (s := univ) (fun i _ => mul_le_mul_of_nonneg_left (row i) (pos i))
  simp_rw [mul_sub, mul_add, sum_sub_distrib, sum_add_distrib, ← sum_mul, one, one_mul] at h
  exact h

end D0WholeWordCost
