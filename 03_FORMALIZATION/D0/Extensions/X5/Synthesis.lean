import D0.Extensions.X5.Base
import D0.Extensions.X5.Grading
import D0.Extensions.X5.History
import D0.Extensions.X5.Lepton
import D0.Extensions.X5.Phason
import D0.Extensions.X5.Coordinate
import D0.Extensions.FivePrimitiveSemanticDependence
import Mathlib.Tactic

/-!
# D0-X5-SYNTHESIS-001 — checking the five extension records

The compatibility flag in this instance is computed from the records.
It checks dimensions, law names, counts and deletion references. The declared
P1 to P2 entry is checked in a separate table. Neither check supplies a
common physical model or proves the necessity of the named laws.
-/

namespace D0.Extensions.X5.Synthesis

open D0.Extensions.X5

/-- Bind a contract to the corresponding metadata and proposed deletion. -/
def slotData : Slot → PrimitiveContract × ModelWitness × DeletionTest
  | .grading => (Grading.gammaNCContract, Grading.gammaNCModel, Grading.gammaNC_deletion)
  | .history => (History.histContract, History.histModel, History.hist_deletion)
  | .leptonBranch => (Lepton.branchContract, Lepton.branchModel, Lepton.branch_deletion)
  | .phasonPE => (Phason.peContract, Phason.peModel, Phason.pe_deletion)
  | .phasonCoord => (Coordinate.coordContract, Coordinate.coordModel, Coordinate.coord_deletion)

/-- This is a record check. In particular, the named deletion must refer to
a listed law. It cannot establish that the surviving models satisfy any law. -/
def validRecord (c : PrimitiveContract) (m : ModelWitness) (d : DeletionTest) : Bool :=
  decide (c.wellFormed ∧ c.id ≠ "" ∧ c.laws.Nodup ∧ "" ∉ c.laws ∧
    m.complete c ∧ d.law ∈ c.laws ∧ d.lawNecessary)

def fullModel : D0X5Extension where
  contracts s := some (slotData s).1
  compatible := decide (∀ s : Slot,
    validRecord (slotData s).1 (slotData s).2.1 (slotData s).2.2 = true)

/-- All five slots are populated. -/
theorem full_model_all_present : ∀ s, (fullModel.contracts s).isSome := by
  intro s; rfl

/-- Each contract and its attached records pass the structural checks. -/
theorem x5_compatible_joint_model :
    Grading.gammaNCContract.wellFormed ∧ History.histContract.wellFormed ∧
      Lepton.branchContract.wellFormed ∧ Phason.peContract.wellFormed ∧
      Coordinate.coordContract.wellFormed ∧ fullModel.compatible = true :=
  ⟨Grading.gammaNC_wellFormed, History.hist_wellFormed, Lepton.branch_wellFormed,
    Phason.pe_wellFormed, Coordinate.coord_wellFormed, by decide⟩

/-- The registered relation has one edge, from P1 to P2. -/
theorem x5_dependence :
    D0.Extensions.FivePrimitiveSemanticDependence.edgeCount = 1 ∧
      D0.Extensions.FivePrimitiveSemanticDependence.dep 3 4 = true ∧
      D0.Extensions.FivePrimitiveSemanticDependence.dep 4 3 = false :=
  ⟨D0.Extensions.FivePrimitiveSemanticDependence.one_edge,
    D0.Extensions.FivePrimitiveSemanticDependence.p1_p2_asymmetric.1,
    D0.Extensions.FivePrimitiveSemanticDependence.p1_p2_asymmetric.2⟩

/-- One proposed deletion per slot has a recorded count of at least two. -/
theorem x5_all_deletion_minimal :
    Grading.gammaNC_deletion.lawNecessary ∧ History.hist_deletion.lawNecessary ∧
      Lepton.branch_deletion.lawNecessary ∧ Phason.pe_deletion.lawNecessary ∧
      Coordinate.coord_deletion.lawNecessary :=
  ⟨Grading.gammaNC_deletion_necessary, History.hist_deletion_necessary,
    Lepton.branch_deletion_necessary, Phason.pe_deletion_necessary, Coordinate.coord_deletion_necessary⟩

end D0.Extensions.X5.Synthesis
