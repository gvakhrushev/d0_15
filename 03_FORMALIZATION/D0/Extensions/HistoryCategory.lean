import Mathlib.Tactic

/-!
# Hist_D0 — relation on history records

A record contains a depth and two flags. Mor compares the depths and checks
both flags at both endpoints. The relation is reflexive on admissible records
and transitive. No history map, readout or preserved invariant is constructed.
-/

namespace D0.Extensions.HistoryCategory

/-- A history index and declarations about its invariants and choices. -/
structure HistObject where
  level : ℕ
  invariants : Bool       -- the six preserved invariants all present
  noChosenData : Bool     -- no root/orientation/label/window/coordinate

/-- Registered number of invariant names. -/
def invariantCount : ℕ := 6
theorem six_invariants : invariantCount = 6 := by decide

/-- An admissible refinement morphism `X ⟶ Y` (Y coarser): depth non-increasing, invariants on both, no chosen data. -/
def Mor (X Y : HistObject) : Prop :=
  Y.level ≤ X.level ∧ X.invariants = true ∧ Y.invariants = true ∧
    X.noChosenData = true ∧ Y.noChosenData = true

/-- Identity morphism on an admissible object. -/
theorem mor_id (X : HistObject) (hi : X.invariants = true) (hc : X.noChosenData = true) : Mor X X :=
  ⟨le_refl _, hi, hi, hc, hc⟩

/-- Composition (refinement order is transitive). -/
theorem mor_comp {X Y Z : HistObject} (h₁ : Mor X Y) (h₂ : Mor Y Z) : Mor X Z :=
  ⟨le_trans h₂.1 h₁.1, h₁.2.1, h₂.2.2.1, h₁.2.2.2.1, h₂.2.2.2.2⟩

/-- A morphism that introduces chosen data is not admissible. -/
theorem chosen_data_rejected {X Y : HistObject} (h : X.noChosenData = false) : ¬ Mor X Y := by
  rintro ⟨_, _, _, hc, _⟩; rw [h] at hc; exact Bool.noConfusion hc

end D0.Extensions.HistoryCategory
