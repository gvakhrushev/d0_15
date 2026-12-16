import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! Algebra used in the single-sector test. The physical assumptions are external. -/
namespace D0SingleSector
open Finset

theorem variance {ι : Type*} [Fintype ι] (m x : ι → ℝ)
    (pos : ∀ i, 0 < m i)
    (one : ∑ i, m i * x i = ∑ i, m i)
    (two : ∑ i, m i * x i ^ 2 = ∑ i, m i) :
    ∀ i, x i = 1 := by
  have h : ∑ i, m i * (x i - 1)^2 = 0 := by
    calc
      _ = ∑ i, (m i * x i ^ 2 - 2 * (m i * x i) + m i) := by
        apply sum_congr rfl
        intro i _
        ring
      _ = 0 := by rw [sum_add_distrib, sum_sub_distrib, ← mul_sum, one, two]; ring
  intro i
  have h0 := (sum_eq_zero_iff_of_nonneg
    (fun i (_ : i ∈ (univ : Finset ι)) => mul_nonneg (pos i).le (sq_nonneg (x i - 1)))).mp h i (mem_univ i)
  have h1 := (mul_eq_zero.mp h0).resolve_left (pos i).ne'
  exact sub_eq_zero.mp (sq_eq_zero_iff.mp h1)

theorem two_grams {a b c d l r : ℝ} (ha : 0 < a) (hb : 0 < b)
    (first : -a * b + c * d = 0) (flip : -l * a * b + r * c * d = 0) :
    l = r := by
  have e : c * d = a * b := by linarith
  apply mul_right_cancel₀ (mul_pos ha hb).ne'
  linarith [congrArg (fun x : ℝ => r * x) e]

theorem spin_area {a b : ℝ} (hn : a ≠ 0 ∨ b ≠ 0) :
    0 < a * a - b * (-b) := by
  rcases hn with h | h
  · nlinarith [sq_pos_of_ne_zero h, sq_nonneg b]
  · nlinarith [sq_pos_of_ne_zero h, sq_nonneg a]

theorem angle {a b c d : ℝ} (hc : 0 < c) (hd : 0 < d)
    (first : a * c = b * c) (na : a^2 + c^2 = 1) (nb : b^2 + d^2 = 1) :
    a = b ∧ c = d := by
  have ab := mul_right_cancel₀ hc.ne' first
  subst b
  exact ⟨rfl, by nlinarith⟩

theorem split {s t x y : ℝ} (hs : 0 < s) (ht : 0 < t)
    (hangle : s * (x-y) * t = 0) : x = y := by
  exact sub_eq_zero.mp ((mul_eq_zero.mp
    ((mul_eq_zero.mp hangle).resolve_right ht.ne')).resolve_left hs.ne')

#print axioms variance
#print axioms two_grams
#print axioms spin_area
#print axioms angle
#print axioms split
end D0SingleSector
