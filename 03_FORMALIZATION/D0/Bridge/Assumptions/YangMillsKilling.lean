import Mathlib.Data.Real.Basic

namespace D0.Bridge

/-- ASSUMP-COMPACT-LIE-KILLING-NEGATIVE. This is the exact sign premise used in
the finite action. Its converse does not characterize compact Lie algebras. -/
abbrev BridgeAssumption.CompactLieKillingNegative {g : Type} (Killing : g → g → ℝ) : Prop :=
  ∀ x : g, Killing x x ≤ 0

abbrev CompactLieKillingNegative {g : Type} (Killing : g → g → ℝ) :=
  BridgeAssumption.CompactLieKillingNegative Killing

end D0.Bridge
