import Mathlib.Data.Real.Basic

set_option autoImplicit false

namespace D0.Bridge

/-- The scale is a function on integer stages with real values.
The interpolation proposition and its proof remain explicit inputs. -/
structure BridgeAssumption.SmoothInterpolationAssumptions where
  Coupling : Type
  scale : ℤ → ℝ
  beta : Coupling → Coupling
  interpolation_exists : Prop
  interpolation_valid : interpolation_exists

abbrev SmoothInterpolationAssumptions :=
  BridgeAssumption.SmoothInterpolationAssumptions

end D0.Bridge
