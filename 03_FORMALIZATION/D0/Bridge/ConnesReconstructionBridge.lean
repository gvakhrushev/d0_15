/-!
# ASSUMP-CONNES-RECONSTRUCTION

The result pairs two supplied propositions. Application would require
a concrete spectral triple with the reconstruction hypotheses, a metric
comparison and control of a limit. The spectrum alone supplies none of
these maps. See Book 07 §07.26 for the finite metric.
-/

namespace D0.Bridge

namespace BridgeAssumption

structure ConnesReconstruction where
  d0FiniteSpectralTriple : Prop
  metricEqualsSpectrum : Prop
  d0Witness : d0FiniteSpectralTriple
  cited : metricEqualsSpectrum

end BridgeAssumption

abbrev ConnesReconstruction := BridgeAssumption.ConnesReconstruction

theorem connes_reconstruction_conditional (h : ConnesReconstruction) :
    h.d0FiniteSpectralTriple ∧ h.metricEqualsSpectrum :=
  ⟨h.d0Witness, h.cited⟩

end D0.Bridge
