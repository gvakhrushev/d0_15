import D0.Dynamics.ToralAutomorphism
import D0.Claims.Signature31Split
import Mathlib.Tactic

/-!
# D0-POSTCORE-LEPTON-SELECTOR-MAXIMALITY-NOGO-001

Fix two orbit sizes and three target labels. The target count agrees
with two finite counts in the model. Turning that agreement into a map
to physical generations would require another argument.
-/

namespace D0.Extensions.LeptonSelectorExtension

def orbitSizes : List ℕ := [4, 3]

/-- Number of requested labels. -/
def numGenerations : ℕ := 3

theorem numGenerations_eq_trace :
    (numGenerations : ℤ) = Matrix.trace (D0.Dynamics.T ^ 2) := by
  rw [D0.Dynamics.trace_T2]; rfl

theorem numGenerations_eq_zone_count :
    numGenerations = (Finset.univ.image D0.Claims.zone31).card := by
  native_decide

/-- The two given reciprocal labels differ. -/
theorem orbit_exponents_distinct : (1 / 4 : ℚ) ≠ 1 / 3 := by norm_num

theorem two_orbits : orbitSizes.length = 2 := by decide

theorem orbits_fewer_than_generations : orbitSizes.length < numGenerations := by decide

theorem lepton_selector_extension_nogo :
    (1 / 4 : ℚ) ≠ 1 / 3 ∧ orbitSizes.length = 2 ∧ orbitSizes.length < numGenerations :=
  ⟨orbit_exponents_distinct, two_orbits, orbits_fewer_than_generations⟩

end D0.Extensions.LeptonSelectorExtension
