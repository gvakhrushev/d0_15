import D0.Spectral.DarkArchiveStructure

/-!
# ASSUMP-KERNEL-CHARGE-LOCALIZATION

A proposed interpretation on K(9,11,13). Supply the six actual state vectors,
a common charge readout through the three zone sums, and kernel membership for
the sixth field. Zero at zero is essential. A scalar charge need not separate
all zone profiles, so a neutral field need not lie in the adjacency kernel.
-/

namespace D0.Bridge
open D0.Spectral.DarkArchiveStructure

structure BridgeAssumption.KernelChargeLocalizationAssumption (X : Fin 6 → ℚ) where
  state : Fin 6 → Fin 33 → ℚ
  read : (Fin 3 → ℚ) → ℚ
  zero : read 0 = 0
  represents : ∀ i, X i = read (zoneSum (state i))
  kernel : ∀ u, ∑ w, adj u w * state 5 w = 0

abbrev KernelChargeLocalizationAssumption := BridgeAssumption.KernelChargeLocalizationAssumption

theorem neutral_of_kernel_localization {X : Fin 6 → ℚ}
    (h : KernelChargeLocalizationAssumption X) : X 5 = 0 := by
  have hb : zoneSum (h.state 5) = 0 := funext ((kernel_iff_balanced _).mp h.kernel)
  rw [h.represents, hb, h.zero]

end D0.Bridge
