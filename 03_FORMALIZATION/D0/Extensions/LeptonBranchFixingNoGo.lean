import D0.Extensions.LeptonSelectorExtension
import Mathlib.Tactic

/-!
# D0-LEPTON-BRANCH-FIXING-OPERATOR-OWNER-001

Two orbit labels cannot distinguish three generations. The permutation
has no fixed point on the seven-element set. Its linear representation
still has fixed vectors, including the two orbit indicators. This
obstruction applies only to reading one label per orbit.
-/

namespace D0.Extensions.LeptonBranchFixingNoGo

open D0.Extensions.LeptonSelectorExtension

def numBranches : ℕ := orbitSizes.length

theorem numBranches_eq_two : numBranches = 2 := by decide
theorem numGenerations_eq_three : numGenerations = 3 := rfl

/-- A four-cycle and a three-cycle on disjoint subsets. -/
def sigmaShell : Fin 7 → Fin 7 := ![1, 2, 3, 0, 5, 6, 4]

theorem shell_no_fixed_point : ∀ i, sigmaShell i ≠ i := by decide

theorem no_injective_gen_into_branch :
    ¬ ∃ f : Fin 3 → Fin 2, Function.Injective f := by decide

theorem no_surjective_branch_onto_gen :
    ¬ ∃ g : Fin 2 → Fin 3, Function.Surjective g := by decide

theorem no_bijection_branch_gen :
    ¬ ∃ h : Fin 2 → Fin 3, Function.Bijective h := by decide

/-- The cardinality obstruction with the given numbers of orbits and labels. -/
theorem lepton_branch_fixing_operator_nogo :
    numBranches = 2 ∧ numGenerations = 3 ∧ numBranches < numGenerations
      ∧ (∀ i, sigmaShell i ≠ i)
      ∧ (¬ ∃ f : Fin 3 → Fin 2, Function.Injective f)
      ∧ (¬ ∃ g : Fin 2 → Fin 3, Function.Surjective g)
      ∧ (¬ ∃ h : Fin 2 → Fin 3, Function.Bijective h) :=
  ⟨numBranches_eq_two, numGenerations_eq_three, by decide, shell_no_fixed_point,
   no_injective_gen_into_branch, no_surjective_branch_onto_gen, no_bijection_branch_gen⟩

end D0.Extensions.LeptonBranchFixingNoGo
