import D0.SelfReading.RawSceneGraph
import D0.Extensions.ReadoutRepresentationCategory
import Mathlib.Tactic

/-!
# D0-RAW-READOUT-CATEGORY-001 — a dimension and optional fields

The selected record declares dimension 33, with no grading, reality structure
or conditional expectation attached. Its Boolean fields record these choices.
The statement does not construct a faithful representation or an operator R.
-/

namespace D0.SelfReading.RawReadoutRepresentationCategory

open D0.SelfReading.RawSceneGraph

/-- The record under test. -/
def rawResponse : D0.Extensions.ReadoutRepresentationCategory.ReadoutObject :=
  ⟨33, true, true, true, true, false, false, false, true⟩

theorem raw_response_admissible :
    D0.Extensions.ReadoutRepresentationCategory.admissible rawResponse :=
  ⟨rfl, rfl, rfl, rfl, rfl⟩

theorem raw_response_identity :
    D0.Extensions.ReadoutRepresentationCategory.Hom rawResponse rawResponse :=
  D0.Extensions.ReadoutRepresentationCategory.hom_id rawResponse raw_response_admissible

/-- The theorem checks the dimension, the five admissibility flags and the grading flag. -/
theorem raw_readout_terminal_R2 :
    rawResponse.carrierDim = 33 ∧ D0.Extensions.ReadoutRepresentationCategory.admissible rawResponse ∧
      rawResponse.gamma = false :=
  ⟨rfl, raw_response_admissible, rfl⟩

end D0.SelfReading.RawReadoutRepresentationCategory
