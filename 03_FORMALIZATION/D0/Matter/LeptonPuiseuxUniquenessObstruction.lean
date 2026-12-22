import D0.Edge.RamificationFromUeEffCompanion
import D0.Matter.LeptonGreenPuiseuxOwner
import Mathlib.Tactic
import Mathlib.Data.Fin.Rev
import Mathlib.LinearAlgebra.Matrix.Reindex

/-!
# D0-LEPTON-PUISEUX-UNIQUENESS-OBSTRUCTION-001 — labelled matrices

The two matrices differ as arrays. Reversing the basis takes one to the
other for every `λ`. The example therefore leaves the identification
of a conjugacy-invariant physical observable open (Book 04 §04.8).
-/

namespace D0.Matter

open D0.Edge Matrix

/-- Companion in reverse order. -/
def companionC4Alt (lam : ℚ) : Matrix (Fin 4) (Fin 4) ℚ :=
  !![0, 0, 0, lam; 1, 0, 0, 0; 0, 1, 0, 0; 0, 0, 1, 0]

/-- The change of basis preserves the entire algebra of matrices. -/
theorem companionC4Alt_reindex (lam : ℚ) :
    companionC4Alt lam = reindexAlgEquiv ℚ ℚ Fin.revPerm (companionC4 lam) := by
  ext i j
  fin_cases i <;> fin_cases j <;> rfl

theorem companionC4Alt_cyclic (lam : ℚ) :
    (companionC4Alt lam) ^ 4 = lam • (1 : Matrix (Fin 4) (Fin 4) ℚ) := by
  rw [companionC4Alt_reindex, ← map_pow, companionC4_cyclic, map_smul, map_one]

theorem companionC4Alt_nilpotent_at_zero : (companionC4Alt 0) ^ 4 = 0 := by
  rw [companionC4Alt_cyclic, zero_smul]

/-- **The two operators are DISTINCT for every `λ`.** They differ in entry `(0,1)`: `companionC4` has a
`1` there (the forward shift), `companionC4Alt` has a `0`. -/
theorem companionC4_ne_alt (lam : ℚ) : companionC4Alt lam ≠ companionC4 lam := by
  intro h
  have h01 : (companionC4Alt lam) 0 1 = (companionC4 lam) 0 1 := by rw [h]
  simp [companionC4Alt, companionC4] at h01

/-- The power identity leaves the entries in fixed coordinates ambiguous. -/
theorem branch_index_does_not_determine_operator (lam : ℚ) :
    ∃ A B : Matrix (Fin 4) (Fin 4) ℚ,
      A ≠ B ∧
      A ^ 4 = lam • (1 : Matrix (Fin 4) (Fin 4) ℚ) ∧
      B ^ 4 = lam • (1 : Matrix (Fin 4) (Fin 4) ℚ) :=
  ⟨companionC4Alt lam, companionC4 lam,
   companionC4_ne_alt lam, companionC4Alt_cyclic lam, companionC4_cyclic lam⟩

/-- Historical interface for the assigned row and distinct witnesses. -/
structure ForbiddenShortcut where
  exactRow : ℚ × ℚ × ℚ
  hRow : exactRow = (0, 1 / 4, 1 / 3)
  manyToOne : ∃ A B : Matrix (Fin 4) (Fin 4) ℚ, A ≠ B ∧
    A ^ 4 = (1 : ℚ) • (1 : Matrix (Fin 4) (Fin 4) ℚ) ∧
    B ^ 4 = (1 : ℚ) • (1 : Matrix (Fin 4) (Fin 4) ℚ)

def leptonPuiseuxForbiddenShortcut : ForbiddenShortcut :=
  ⟨(0, 1 / 4, 1 / 3), rfl, branch_index_does_not_determine_operator 1⟩

/-- The row and the two matrices, with their common power identity. -/
theorem lepton_puiseux_uniqueness_obstruction :
    (p_e = 0 ∧ p_mu = 1 / 4 ∧ p_tau = 1 / 3)
      ∧ (∀ lam : ℚ, (companionC4 lam) ^ 4 = lam • (1 : Matrix (Fin 4) (Fin 4) ℚ))
      ∧ (∀ lam : ℚ, (companionC4Alt lam) ^ 4 = lam • (1 : Matrix (Fin 4) (Fin 4) ℚ))
      ∧ (∀ lam : ℚ, companionC4Alt lam ≠ companionC4 lam)
      ∧ (∀ lam : ℚ, ∃ A B : Matrix (Fin 4) (Fin 4) ℚ,
            A ≠ B ∧ A ^ 4 = lam • (1 : Matrix (Fin 4) (Fin 4) ℚ)
                  ∧ B ^ 4 = lam • (1 : Matrix (Fin 4) (Fin 4) ℚ)) :=
  ⟨puiseux_exponent_row, companionC4_cyclic, companionC4Alt_cyclic, companionC4_ne_alt,
   branch_index_does_not_determine_operator⟩

end D0.Matter
