import D0.Core.Phi
import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.RingTheory.Algebraic.Integral

namespace D0.Bridge

/-- ASSUMP-LINDEMANN-LNPHI. The required instance of Lindemann–Weierstrass
is passed as a hypothesis. This declaration does not assert a proof. -/
abbrev BridgeAssumption.LindemannLnPhiAssumption : Prop :=
  Transcendental ℚ (Real.log D0.phi)

abbrev LindemannLnPhiAssumption := BridgeAssumption.LindemannLnPhiAssumption

end D0.Bridge
