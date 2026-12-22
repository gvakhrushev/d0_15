/-!
# ASSUMP-FROBENIUS-1877

The intended statement classifies finite-dimensional associative real
division algebras up to isomorphism. This record stores a proposition
and its witness. The finite calculation in `FrobeniusDivision3D` does
not invoke it or choose an algebra as a physical carrier.
-/

namespace D0.Bridge

namespace BridgeAssumption

structure FrobeniusDivision3D where
  onlyRealComplexQuaternion : Prop
  cited : onlyRealComplexQuaternion

end BridgeAssumption

abbrev FrobeniusDivision3D := BridgeAssumption.FrobeniusDivision3D

end D0.Bridge
