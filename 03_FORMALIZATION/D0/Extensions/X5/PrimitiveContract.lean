import Mathlib.Tactic

/-!
# D0-X5-PRIMITIVE-CONTRACT-001 — extension records

The law fields are names. A model record stores a dimension, a count and a flag.
The deletion record stores one name and a proposed number of surviving models.
Applied laws and witnesses need mathematical statements in the individual modules.
The records alone cannot establish consistency, necessity or physical selection.
-/

namespace D0.Extensions.X5

/-- A typed D0-X5 primitive contract. -/
structure PrimitiveContract where
  id : String
  extensionLayer : String
  laws : List String
  carrierDim : ℕ
  deriving Repr, DecidableEq

/-- Well-formedness: D0-X5 layer, at least one law, positive carrier. -/
abbrev PrimitiveContract.wellFormed (c : PrimitiveContract) : Prop :=
  c.extensionLayer = "D0-X5" ∧ c.laws ≠ [] ∧ 0 < c.carrierDim

/-- Metadata for the proposed model. Witnesses are separate proof obligations. -/
structure ModelWitness where
  carrierDim : ℕ
  lawsVerified : ℕ
  nonVacuous : Bool
  deriving Repr, DecidableEq

/-- The flag is set and the recorded counts and dimensions agree. -/
abbrev ModelWitness.complete (m : ModelWitness) (c : PrimitiveContract) : Prop :=
  m.nonVacuous = true ∧ m.lawsVerified = c.laws.length ∧ m.carrierDim = c.carrierDim

/-- Proposed deletion and survivor count. -/
structure DeletionTest where
  law : String
  survivingModels : ℕ
  deriving Repr, DecidableEq

abbrev DeletionTest.lawNecessary (d : DeletionTest) : Prop := 2 ≤ d.survivingModels

/-- Every listed deletion reports at least two survivors. This does not check coverage. -/
def deletionMinimal (tests : List DeletionTest) : Prop := ∀ d ∈ tests, d.lawNecessary

/-- The contract layer tag (used by every lane and by the status discipline). -/
def x5 : String := "D0-X5"

theorem x5_layer : x5 = "D0-X5" := rfl

end D0.Extensions.X5
