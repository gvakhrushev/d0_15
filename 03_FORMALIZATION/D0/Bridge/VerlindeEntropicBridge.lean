/-!
# ASSUMP-VERLINDE-ENTROPIC

This is a proposed physical interpretation. Both the entropy statement
and the common origin of the two effects are inputs. Pairing them gives
no field equation, source, normalization or continuum limit.
-/

namespace D0.Bridge

namespace BridgeAssumption

structure VerlindeEntropicGravity where
  d0ArchiveEntropy : Prop
  darkAndGravityFromOneEntropy : Prop
  d0Witness : d0ArchiveEntropy
  cited : darkAndGravityFromOneEntropy

end BridgeAssumption

abbrev VerlindeEntropicGravity := BridgeAssumption.VerlindeEntropicGravity

theorem verlinde_entropic_conditional (h : VerlindeEntropicGravity) :
    h.d0ArchiveEntropy ∧ h.darkAndGravityFromOneEntropy :=
  ⟨h.d0Witness, h.cited⟩

end D0.Bridge
