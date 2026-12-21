/-!
# ASSUMP-RIEFFEL-GHP

A sequence of finite metrics requires a stated comparison distance
and a convergence estimate. Smoothness is another hypothesis. The two
fields below are arbitrary propositions with witnesses. Their conjunction
does not construct a limiting space.
-/

namespace D0.Bridge

namespace BridgeAssumption

structure RieffelGHPContinuum where
  d0FiniteInternalQuantumMetric : Prop
  ghpCauchyConvergesToSmooth : Prop
  d0Witness : d0FiniteInternalQuantumMetric
  cited : ghpCauchyConvergesToSmooth

end BridgeAssumption

abbrev RieffelGHPContinuum := BridgeAssumption.RieffelGHPContinuum

theorem rieffel_ghp_continuum_conditional (h : RieffelGHPContinuum) :
    h.d0FiniteInternalQuantumMetric ∧ h.ghpCauchyConvergesToSmooth :=
  ⟨h.d0Witness, h.cited⟩

end D0.Bridge
