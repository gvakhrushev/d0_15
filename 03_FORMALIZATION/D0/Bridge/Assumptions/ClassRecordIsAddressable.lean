import Mathlib.Logic.ExistsUnique

/-!
# ASSUMP-CLASS-RECORD-IS-ADDRESSABLE

The class record must pick out one address among all candidates. A record
can influence the detector without having this property. An application
supplies its actual readout predicate and proves uniqueness for that readout.

The concrete use is `D0.Core.WRecArchitecture.card_base_forced_wrec`.
Rotation and relabelling of that readout are distinct hypotheses.
-/

namespace D0.Bridge

namespace BridgeAssumption

structure ClassRecordIsAddressableAssumption {α : Type} (read : α → Prop) : Prop where
  unique : ∃! address, read address

end BridgeAssumption

abbrev ClassRecordIsAddressableAssumption {α : Type} (read : α → Prop) :=
  BridgeAssumption.ClassRecordIsAddressableAssumption read

end D0.Bridge
