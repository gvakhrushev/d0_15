import Mathlib.Tactic
import Mathlib.Analysis.SpecialFunctions.Sqrt

/-!
# D0-PHI-HURWITZ-CLASS-CANONIZATION-001

Restrict the continued fraction to one repeated positive digit n.
Minimizing the discriminant n² + 4 then selects n = 1 without assuming the
balance equation. The digit 2 gives a different positive quadratic root.

This uses a prescribed family and order. The external approximation
bound, its equivalence class and a reason to impose this choice in the
physical problem remain separate. See Book 01 §01.6.1a and §01.21.1.
-/

namespace D0.NumberTheory

open Real

noncomputable def periodOneValue (n : ℕ) : ℝ := ((n : ℝ) + Real.sqrt ((n : ℝ) ^ 2 + 4)) / 2

def periodOneDisc (n : ℕ) : ℕ := n ^ 2 + 4

theorem periodOneValue_isRoot (n : ℕ) :
    (periodOneValue n) ^ 2 - (n : ℝ) * (periodOneValue n) - 1 = 0 := by
  have h : (0 : ℝ) ≤ (n : ℝ) ^ 2 + 4 := by positivity
  have hs : Real.sqrt ((n : ℝ) ^ 2 + 4) ^ 2 = (n : ℝ) ^ 2 + 4 := Real.sq_sqrt h
  unfold periodOneValue
  field_simp
  nlinarith [hs]

theorem periodOneValue_pos (n : ℕ) (hn : 1 ≤ n) : 0 < periodOneValue n := by
  have h : (0 : ℝ) ≤ (n : ℝ) ^ 2 + 4 := by positivity
  have h1 : (1 : ℝ) ≤ (n : ℝ) := by exact_mod_cast hn
  have := Real.sqrt_nonneg ((n : ℝ) ^ 2 + 4)
  unfold periodOneValue
  linarith

theorem periodOneDisc_strict_mono {m n : ℕ} (h : m < n) : periodOneDisc m < periodOneDisc n := by
  unfold periodOneDisc
  have : m ^ 2 < n ^ 2 := Nat.pow_lt_pow_left h (by norm_num)
  omega

theorem periodOneDisc_one : periodOneDisc 1 = 5 := by decide

theorem periodOneDisc_min {n : ℕ} (hn : 1 ≤ n) (hne : n ≠ 1) : periodOneDisc 1 < periodOneDisc n :=
  periodOneDisc_strict_mono (by omega)

theorem canonical_equation_is_golden :
    (periodOneValue 1) ^ 2 - (periodOneValue 1) - 1 = 0 := by
  have h := periodOneValue_isRoot 1
  simpa using h

theorem periodOneValue_one_eq_phi : periodOneValue 1 = (1 + Real.sqrt 5) / 2 := by
  unfold periodOneValue
  norm_num

theorem period_two_is_a_genuine_rival :
    periodOneDisc 2 = 8 ∧ periodOneDisc 2 ≠ periodOneDisc 1 ∧
    periodOneValue 2 = 1 + Real.sqrt 2 := by
  refine ⟨by decide, by decide, ?_⟩
  unfold periodOneValue
  have : ((2 : ℕ) : ℝ) ^ 2 + 4 = 8 := by norm_num
  rw [this]
  have h8 : Real.sqrt 8 = 2 * Real.sqrt 2 := by
    rw [show (8 : ℝ) = 2 ^ 2 * 2 by norm_num, Real.sqrt_mul (by positivity),
      Real.sqrt_sq (by norm_num)]
  rw [h8]
  push_cast
  ring

theorem hurwitz_class_canonization :
    periodOneDisc 1 = 5 ∧
    (∀ n : ℕ, 1 ≤ n → n ≠ 1 → periodOneDisc 1 < periodOneDisc n) ∧
    periodOneValue 1 = (1 + Real.sqrt 5) / 2 ∧
    ((periodOneValue 1) ^ 2 - (periodOneValue 1) - 1 = 0) ∧
    periodOneDisc 2 = 8 :=
  ⟨periodOneDisc_one, fun _ hn hne => periodOneDisc_min hn hne,
   periodOneValue_one_eq_phi, canonical_equation_is_golden, by decide⟩

end D0.NumberTheory
