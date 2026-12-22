/-!
# ASSUMP-TOMITA-TAKESAKI

Modular flow needs a specified algebra and state. Identifying that flow
with a physical clock would require an explicit map from the D0 dynamics.
The theorem pairs two supplied witnesses including the identification.
-/

namespace D0.Bridge

namespace BridgeAssumption

structure TomitaModularFlow where
  d0PisotTimeLayer : Prop
  timeEqualsModularFlow : Prop
  d0Witness : d0PisotTimeLayer
  cited : timeEqualsModularFlow

end BridgeAssumption

abbrev TomitaModularFlow := BridgeAssumption.TomitaModularFlow

theorem tomita_modular_flow_conditional (h : TomitaModularFlow) :
    h.d0PisotTimeLayer ∧ h.timeEqualsModularFlow :=
  ⟨h.d0Witness, h.cited⟩

end D0.Bridge
