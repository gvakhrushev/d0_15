import Mathlib.Tactic
import Mathlib.LinearAlgebra.Matrix.Trace
import Mathlib.Analysis.SpecialFunctions.Sqrt

/-!
# D0-MULTIPARTITE-LORENTZIAN-001

The quotient on the zone indicators can be symmetrized for positive sizes.
Entrywise conjugation gives S = vvᵀ − D, where vᵢ = √nᵢ. The form is
strictly negative on nonzero vectors perpendicular to v. For k ≥ 2 positive
sizes the vector with coordinates 1/vᵢ gives a positive value. This gives the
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

/-- The quadratic form of the actual symmetric quotient, in rescaled coordinates. -/
theorem quotient_form (n x : Fin k → ℝ) (hn : ∀ i, 0 ≤ n i) :
    x ⬝ᵥ (symmetrisedQuotient n *ᵥ x) =
    (∑ i, Real.sqrt (n i) * x i)^2 - ∑ i, (Real.sqrt (n i) * x i)^2 := by
  let y (i : Fin k) := Real.sqrt (n i) * x i
  have row (i : Fin k) :
      (symmetrisedQuotient n *ᵥ x) i = Real.sqrt (n i) * (∑ j, y j) - n i * x i := by
    rw [symmetrised_eq_rankOneMinusDiag n hn]
    simp [mulVec, dotProduct, rankOneMinusDiag, y, sub_mul, ite_mul,
      Finset.sum_sub_distrib, mul_assoc, Finset.mul_sum]
  change (∑ i, x i * (symmetrisedQuotient n *ᵥ x) i) = (∑ i, y i)^2 - ∑ i, y i^2
  rw [sq, Finset.sum_mul, ← Finset.sum_sub_distrib]
  refine Finset.sum_congr rfl fun i _ => ?_
  rw [row]
  unfold y
  rw [mul_pow, Real.sq_sqrt (hn i)]
  ring

/-- Strict negativity on the hyperplane orthogonal to the square-root vector. -/
theorem quotient_negative (n x : Fin k → ℝ) (hn : ∀ i, 0 < n i)
    (hx : x ≠ 0) (hz : ∑ i, Real.sqrt (n i) * x i = 0) :
    x ⬝ᵥ (symmetrisedQuotient n *ᵥ x) < 0 := by
  obtain ⟨i, hi⟩ : ∃ i, x i ≠ 0 := by
    by_contra! h
    exact hx (funext h)
  rw [quotient_form n x (fun j => (hn j).le), hz, zero_pow (by decide), zero_sub, neg_lt_zero]
  exact Finset.sum_pos' (fun j _ => sq_nonneg _) ⟨i, Finset.mem_univ i,
    sq_pos_of_ne_zero (mul_ne_zero (Real.sqrt_pos.mpr (hn i)).ne' hi)⟩

/-- With at least two nonempty parts, the rescaled all-ones vector is positive. -/
theorem quotient_positive (n : Fin k → ℝ) (hn : ∀ i, 0 < n i) (hk : 2 ≤ k) :
    let x := fun i => (Real.sqrt (n i))⁻¹
    0 < x ⬝ᵥ (symmetrisedQuotient n *ᵥ x) := by
  dsimp only
  have one (i : Fin k) : Real.sqrt (n i) * (Real.sqrt (n i))⁻¹ = 1 :=
    mul_inv_cancel₀ (Real.sqrt_pos.mpr (hn i)).ne'
  rw [quotient_form n _ (fun j => (hn j).le)]
  simp only [one, one_pow, Finset.sum_const, Finset.card_univ, Fintype.card_fin,
    nsmul_eq_mul, mul_one]
  have hk' : (2 : ℝ) ≤ k := by exact_mod_cast hk
  nlinarith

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
