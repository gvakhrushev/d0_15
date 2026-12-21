import D0.Probability.HSTExternalInterface

namespace D0.Bridge

/-- ASSUMP-HST-EXTERNAL. A statement about a specified law and actual martingale
moments. The proof in Book 06 supplies strict convex domination for the cross. -/
abbrev BridgeAssumption.ExternalHSTAssumptions : Prop := ∀ n, D0.ExternalHSTTheorem n

abbrev ExternalHSTAssumptions := BridgeAssumption.ExternalHSTAssumptions

end D0.Bridge
