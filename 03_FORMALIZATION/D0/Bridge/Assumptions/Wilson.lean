/-!
# ASSUMP-WILSON-LATTICE-1974

The field names a proposed exclusivity premise. Wilson's lattice
construction exemplifies one framework and does not prove that premise.
The word and scale calculation in `vp_lattice_finiteness_bridge.py` is
independent of this record.
-/

namespace D0.Bridge

namespace BridgeAssumption

structure WilsonLatticeRigor where
  nonperturbativeGaugeOnlyOnFiniteLattice : Prop
  cited : nonperturbativeGaugeOnlyOnFiniteLattice

end BridgeAssumption

abbrev WilsonLatticeRigor := BridgeAssumption.WilsonLatticeRigor

end D0.Bridge
