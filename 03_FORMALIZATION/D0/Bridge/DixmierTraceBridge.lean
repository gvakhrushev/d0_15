/-!
# ASSUMP-DIXMIER-TRACE

The finite count of exterior basis elements is separate from the choice
of trace, its domain, the operator and its residue. Both propositions
are supplied here. The bare residue obstruction D0-CVFT-F1 has its
own hypotheses.
-/

namespace D0.Bridge

namespace BridgeAssumption

structure DixmierResidue where
  d0CliffordFockCandidate : Prop
  dixmierResidueRecoversFockMultiplicity : Prop
  d0Witness : d0CliffordFockCandidate
  cited : dixmierResidueRecoversFockMultiplicity

end BridgeAssumption

abbrev DixmierResidue := BridgeAssumption.DixmierResidue

theorem dixmier_residue_conditional (h : DixmierResidue) :
    h.d0CliffordFockCandidate ∧ h.dixmierResidueRecoversFockMultiplicity :=
  ⟨h.d0Witness, h.cited⟩

end D0.Bridge
