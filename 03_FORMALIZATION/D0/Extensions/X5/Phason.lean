import D0.Extensions.X5.PrimitiveContract
import D0.Extensions.ArchiveCoordinateExtension
import D0.Cosmology.ArchiveContractionCriterion
import D0.Core.Phi
import Mathlib.Data.Real.Sqrt
import Mathlib.Tactic

/-!
# D0-X5-P1 — pressure and energy roles

The window product is 359/160 and the two ratios differ. These computations
leave the choice of physical pressure and energy roles open.
-/

namespace D0.Extensions.X5.Phason

open D0 D0.Extensions.X5

/-- The PhasonPressureEnergy contract (HYP, D0-X5). -/
def peContract : PrimitiveContract :=
  ⟨"PRIM-PHASON-PRESSURE-ENERGY-ROLE-ASSIGNMENT", "D0-X5",
   ["energy-domain-nonzero", "pressure-typed", "response-positive", "galois-sign", "phi-semigroup-typed"], 2⟩

theorem pe_wellFormed : peContract.wellFormed := ⟨rfl, by decide, by decide⟩

/-- Concrete model: the `S_DE` 2-mode sector window product `359/160` (the two pressure/energy eigendirections). -/
theorem pe_model_window :
    (3 / 2 - Real.sqrt 10 / 40) * (3 / 2 + Real.sqrt 10 / 40) = 359 / 160 :=
  D0.Extensions.ArchiveCoordinateExtension.window_product

def peModel : ModelWitness := ⟨2, 5, true⟩
theorem pe_model_complete : peModel.complete peContract := ⟨rfl, by decide, rfl⟩

/-- Record the proposed deletion. The numerical threshold is checked below. -/
def pe_deletion : DeletionTest := ⟨"galois-sign", 2⟩
theorem pe_deletion_necessary : pe_deletion.lawNecessary := by decide
/-- The two ratios differ, `w_A ≠ w_B`. -/
theorem pe_deletion_models_differ :
    (361 / 359 - 12 * Real.sqrt 10 / 359 : ℝ) ≠ 361 / 359 + 12 * Real.sqrt 10 / 359 :=
  D0.Cosmology.ArchiveContractionCriterion.w_underdetermined

/-- Record checks and the displayed comparison. -/
theorem phason_pe_x5_terminal :
    peContract.wellFormed ∧ peModel.complete peContract ∧ pe_deletion.lawNecessary ∧
      (361 / 359 - 12 * Real.sqrt 10 / 359 : ℝ) ≠ 361 / 359 + 12 * Real.sqrt 10 / 359 :=
  ⟨pe_wellFormed, pe_model_complete, pe_deletion_necessary, pe_deletion_models_differ⟩

end D0.Extensions.X5.Phason
