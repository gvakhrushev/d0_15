import Mathlib.Tactic
import Mathlib.LinearAlgebra.Matrix.Trace
import Mathlib.Analysis.SpecialFunctions.Sqrt

/-!
# D0-MULTIPARTITE-LORENTZIAN-001

The quotient on the zone indicators can be symmetrized for positive sizes.
The Lean statements give the entrywise conjugation, the identity S = vvᵀ − D,
symmetry and zero trace. For k ≥ 2 positive sizes this quadratic form is
negative on v-perp and positive on the all-ones vector, which gives the
inertia argument in Book 06 §06.36.1. A zero size spoils strict negativity.
This proof does not use the converse graph characterization or select time.
-/

namespace D0.Combinatorics

open Matrix BigOperators

variable {k : ℕ}

/-- Equitable quotient with zero diagonal. -/
def multipartiteQuotient (n : Fin k → ℝ) : Matrix (Fin k) (Fin k) ℝ :=
  fun i j => if i = j then 0 else n j

/-- Off-diagonal entries are the products of square roots of sizes. -/
noncomputable def symmetrisedQuotient (n : Fin k → ℝ) : Matrix (Fin k) (Fin k) ℝ :=
  fun i j => if i = j then 0 else Real.sqrt (n i) * Real.sqrt (n j)

/-- Outer product of the square-root vector minus the diagonal of sizes. -/
noncomputable def rankOneMinusDiag (n : Fin k → ℝ) : Matrix (Fin k) (Fin k) ℝ :=
  fun i j => Real.sqrt (n i) * Real.sqrt (n j) - (if i = j then n i else 0)

theorem symmetrised_eq_rankOneMinusDiag (n : Fin k → ℝ) (hn : ∀ i, 0 ≤ n i) :
    symmetrisedQuotient n = rankOneMinusDiag n := by
  funext i j
  unfold symmetrisedQuotient rankOneMinusDiag
  by_cases h : i = j
  · subst h
    simp [Real.mul_self_sqrt (hn i)]
  · simp [h]

/-- Conjugation on an off-diagonal entry for positive sizes. -/
theorem conjugated_entry (n : Fin k → ℝ) (hn : ∀ i, 0 < n i) (i j : Fin k) (hij : i ≠ j) :
    Real.sqrt (n i) * (multipartiteQuotient n i j) / Real.sqrt (n j)
      = Real.sqrt (n i) * Real.sqrt (n j) := by
  unfold multipartiteQuotient
  rw [if_neg hij]
  have hj : Real.sqrt (n j) ≠ 0 := ne_of_gt (Real.sqrt_pos.mpr (hn j))
  have h2 : Real.sqrt (n j) * Real.sqrt (n j) = n j := Real.mul_self_sqrt (le_of_lt (hn j))
  calc Real.sqrt (n i) * n j / Real.sqrt (n j)
      = Real.sqrt (n i) * (Real.sqrt (n j) * Real.sqrt (n j)) / Real.sqrt (n j) := by rw [h2]
    _ = Real.sqrt (n i) * Real.sqrt (n j) := by field_simp

theorem symmetrisedQuotient_symm (n : Fin k → ℝ) :
    (symmetrisedQuotient n).transpose = symmetrisedQuotient n := by
  funext i j
  unfold symmetrisedQuotient Matrix.transpose
  by_cases h : i = j
  · subst h; simp
  · simp [h, Ne.symm h, mul_comm]

theorem symmetrisedQuotient_trace_zero (n : Fin k → ℝ) :
    Matrix.trace (symmetrisedQuotient n) = 0 := by
  unfold Matrix.trace symmetrisedQuotient
  simp

def sceneSizes : Fin 3 → ℝ := ![9, 11, 13]

theorem scene_is_an_instance : sceneSizes 0 = 9 ∧ sceneSizes 1 = 11 ∧ sceneSizes 2 = 13 := by
  refine ⟨rfl, rfl, rfl⟩

theorem multipartite_lorentzian (n : Fin k → ℝ) (hn : ∀ i, 0 ≤ n i) :
    symmetrisedQuotient n = rankOneMinusDiag n ∧
    (symmetrisedQuotient n).transpose = symmetrisedQuotient n ∧
    Matrix.trace (symmetrisedQuotient n) = 0 :=
  ⟨symmetrised_eq_rankOneMinusDiag n hn, symmetrisedQuotient_symm n,
   symmetrisedQuotient_trace_zero n⟩

end D0.Combinatorics
