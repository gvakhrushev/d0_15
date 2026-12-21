import D0.Probability.HSTExternalInterface

namespace D0

/-- ASSUMP-HST-EXTERNAL at the stage actually used by the consumer. -/
def Bridge.BridgeAssumption.ExternalHSTTheorem (n : ℕ) : Prop :=
  HSTAdmissibleArchive n → ExistsEntropySelectedArchiveKernel n

abbrev ExternalHSTTheorem := Bridge.BridgeAssumption.ExternalHSTTheorem

theorem entropy_kernel_exists_if_HST {n : ℕ}
    (hD0 : HSTAdmissibleArchive n) (hHST : ExternalHSTTheorem n) :
    ExistsEntropySelectedArchiveKernel n := hHST hD0

namespace Bridge

abbrev BridgeAssumption.ExternalHSTAssumptions : Prop := ∀ n, ExternalHSTTheorem n
abbrev ExternalHSTAssumptions := BridgeAssumption.ExternalHSTAssumptions

end Bridge
end D0
