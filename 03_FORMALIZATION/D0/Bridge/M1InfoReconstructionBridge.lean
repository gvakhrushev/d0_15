/-!
# ASSUMP-M1-INFO-RECONSTRUCTION

A reconstruction theorem needs its complete operational postulates and
a realization by the D0 objects. The two witnesses below are supplied.
The conclusion contains no implication from M1 to quantum theory.
-/

namespace D0.Bridge

namespace BridgeAssumption

structure M1InfoReconstruction where
  m1FiniteCapacity : Prop
  reconstructsComplexQM : Prop
  d0Witness : m1FiniteCapacity
  cited : reconstructsComplexQM

end BridgeAssumption

abbrev M1InfoReconstruction := BridgeAssumption.M1InfoReconstruction

theorem m1_info_reconstruction_conditional (h : M1InfoReconstruction) :
    h.m1FiniteCapacity ∧ h.reconstructsComplexQM :=
  ⟨h.d0Witness, h.cited⟩

end D0.Bridge
