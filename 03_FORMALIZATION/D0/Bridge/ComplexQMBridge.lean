/-!
# ASSUMP-COMPLEX-QM

Here `realQMRuledOut` must refer to a specified rule for composition,
sources and measurements. The field and its proof are inputs. A test
of that rule cannot exclude all real encodings with other product rules.
The theorem only pairs the two supplied witnesses.
-/

namespace D0.Bridge

namespace BridgeAssumption

structure ComplexQMNecessity where
  d0ComplexStructure : Prop
  realQMRuledOut : Prop
  d0Witness : d0ComplexStructure
  cited : realQMRuledOut

end BridgeAssumption

abbrev ComplexQMNecessity := BridgeAssumption.ComplexQMNecessity

theorem complex_qm_conditional (h : ComplexQMNecessity) :
    h.d0ComplexStructure ∧ h.realQMRuledOut :=
  ⟨h.d0Witness, h.cited⟩

end D0.Bridge
