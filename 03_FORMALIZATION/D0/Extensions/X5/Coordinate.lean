import D0.Extensions.X5.PrimitiveContract
import D0.Extensions.ArchiveCoordinateExtension
import D0.Core.Phi
import Mathlib.Tactic

/-!
# D0-X5-P2 — two internal clock readings

At one step phi - 1 differs from 1. A cocycle at all times, its normalization
and its connection to an observed redshift need separate arguments.
-/

namespace D0.Extensions.X5.Coordinate

open D0 D0.Extensions.X5

/-- The PhasonCoordinate contract (HYP, D0-X5). -/
def coordContract : PrimitiveContract :=
  ⟨"PRIM-PHASON-COORDINATE-FUNCTOR", "D0-X5",
   ["cocycle-composition", "symmetry-equivariant", "readout-compatible", "normalization-internal"], 1⟩

theorem coord_wellFormed : coordContract.wellFormed := ⟨rfl, by decide, by decide⟩

/-- Concrete model: φ-tick cocycle value `z(1) = φ − 1` (`≠ 1` since `φ < 2`). -/
theorem coord_model_z1 : phi - 1 ≠ 1 := D0.Extensions.ArchiveCoordinateExtension.coordinate_cocycle_divergent

def coordModel : ModelWitness := ⟨1, 4, true⟩
theorem coord_model_complete : coordModel.complete coordContract := ⟨rfl, by decide, rfl⟩

/-- Record the proposed deletion. The numerical threshold is checked below. -/
def coord_deletion : DeletionTest := ⟨"normalization-internal", 2⟩
theorem coord_deletion_necessary : coord_deletion.lawNecessary := by decide

/-- **Redshift passport boundary (P2-E).** The physical redshift reading is external-passport-only: the
internal coordinate `φ−1 ≠ 1` is well-defined but is not equated to observed `z`. -/
theorem coordinate_x5_terminal :
    coordContract.wellFormed ∧ coordModel.complete coordContract ∧ coord_deletion.lawNecessary ∧
      (phi - 1 ≠ 1) :=
  ⟨coord_wellFormed, coord_model_complete, coord_deletion_necessary, coord_model_z1⟩

end D0.Extensions.X5.Coordinate
