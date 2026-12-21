import Mathlib.LinearAlgebra.Matrix.Notation
import Mathlib.LinearAlgebra.Matrix.Trace
import Mathlib.LinearAlgebra.Matrix.Determinant.Basic
import Mathlib.Tactic
import D0.Cosmology.ArchiveContractionCriterion

/-!
# Finite covers and the two-mode window

Compare the pushforward of uniform mass with uniform mass downstairs.
The scalar in the proposed substitution is a product of eigenvalues.
No hypothesis identifies an archive bonding map with this product.
-/

namespace D0.Integration.V15.Refinement

open Matrix

variable {H V : Type*} [Fintype H] [Fintype V] [DecidableEq V]

/-- Relative mass above one point after pushing forward uniform counting measure. -/
def massRatio (p : H → V) (v : V) : ℚ :=
  (Fintype.card {i // p i = v} : ℚ) * Fintype.card V / Fintype.card H

/-- All fibres together account for every input exactly once. -/
theorem sum_massRatio [Nonempty H] (p : H → V) :
    (∑ v, massRatio p v) = Fintype.card V := by
  have h : (∑ v, (Fintype.card {i // p i = v} : ℚ)) = Fintype.card H := by
    exact_mod_cast (Fintype.card_sigma.symm.trans (Fintype.card_congr
      (Equiv.sigmaFiberEquiv p)))
  have hH : (Fintype.card H : ℚ) ≠ 0 := by positivity
  simp only [massRatio, ← Finset.sum_div, ← Finset.sum_mul, h]
  field_simp

/-- No surjectivity or constant fibre size is needed for this direction. -/
theorem constant_ratio_one [Nonempty H] (p : H → V) (c : ℚ)
    (hc : ∀ v, massRatio p v = c) : c = 1 := by
  haveI : Nonempty V := Nonempty.map p inferInstance
  have h := sum_massRatio p
  simp only [hc, Finset.sum_const, Finset.card_univ, nsmul_eq_mul] at h
  exact mul_left_cancel₀ (by positivity : (Fintype.card V : ℚ) ≠ 0) (by simpa using h)

/-- The ordinary double cover of the triangle. -/
theorem regular_cover_fibre :
    ∀ v : Fin 3, Fintype.card {i : Fin 6 // i.val % 3 = v.val} = 2 := by decide

def regularCoverRatio : ℚ := 1

theorem regular_cover_ratio_one [Nonempty H] (p : H → V) (m : ℕ)
    (hp : ∀ v, Fintype.card {i // p i = v} = m) (v : V) :
    massRatio p v = regularCoverRatio := by
  apply constant_ratio_one p
  intro w
  simp only [massRatio, hp]

/-- Product on the active two-dimensional spectrum. -/
def archiveWindow : ℚ := 359 / 160

theorem archive_window_not_measure_preserving : archiveWindow ≠ regularCoverRatio := by
  norm_num [archiveWindow, regularCoverRatio]

/-- D0-ARCHIVE-REGULAR-REFINEMENT-NOGO-001 excludes this exact identification.
It does not decide whether the archive contracts or has regular bonding maps. -/
theorem window_not_uniform_gain [Nonempty H] (p : H → V) :
    ¬ ∀ v, (massRatio p v : ℝ) =
        (3 / 2 - Real.sqrt 10 / 40) * (3 / 2 + Real.sqrt 10 / 40) := by
  intro h
  apply archive_window_not_measure_preserving
  apply constant_ratio_one p
  intro v
  have hv := h v
  rw [D0.Cosmology.ArchiveContractionCriterion.window_product] at hv
  unfold archiveWindow
  apply Rat.cast_injective (α := ℝ)
  push_cast
  exact hv

/-- D0-STURMIAN-REFINEMENT still needs an identification of bonding maps. -/
def sturmianIncidence : Matrix (Fin 2) (Fin 2) ℤ := !![1, 1; 1, 0]

theorem sturmian_golden_tower :
    sturmianIncidence.det = -1 ∧ sturmianIncidence.trace = 1 := by
  norm_num [sturmianIncidence, det_fin_two, trace_fin_two]

end D0.Integration.V15.Refinement
