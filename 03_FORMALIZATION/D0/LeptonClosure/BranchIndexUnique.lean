import Mathlib.Data.Fin.VecNotation
import Mathlib.Logic.Function.Iterate
import Mathlib.Tactic

/-!
# D0-LEPTON-CYCLIC-GENERATOR-001

The two given permutations have orders four and three. For an exponent
one must also specify how the matrix depends on the parameter. See
`vp_lepton_branch_index_unique.py` for two families with identical
endpoints and different exponents. The name of the final theorem is
retained for compatibility.
-/

namespace D0.LeptonClosure.BranchIndexUnique

def C4 : Fin 4 → Fin 4 := ![1, 2, 3, 0]
def C3 : Fin 3 → Fin 3 := ![1, 2, 0]

theorem C4_order_four : (∀ i, C4^[4] i = i) ∧ (∃ i, C4^[2] i ≠ i) ∧ (∃ i, C4^[1] i ≠ i) := by
  refine ⟨?_, ?_, ?_⟩ <;> decide

theorem C3_order_three : (∀ i, C3^[3] i = i) ∧ (∃ i, C3^[1] i ≠ i) := by
  refine ⟨?_, ?_⟩ <;> decide

/-- The two orders differ. -/
theorem indices_distinct : (4 : ℕ) ≠ 3 := by decide

/-- Cycle tests at the fixed permutation. No parametrized operator occurs here. -/
theorem lepton_branch_index_unique :
    (∀ i, C4^[4] i = i) ∧ (∃ i, C4^[2] i ≠ i) ∧
    (∀ i, C3^[3] i = i) ∧ (∃ i, C3^[1] i ≠ i) ∧ (4 : ℕ) ≠ 3 :=
  ⟨C4_order_four.1, C4_order_four.2.1, C3_order_three.1, C3_order_three.2, indices_distinct⟩

end D0.LeptonClosure.BranchIndexUnique
