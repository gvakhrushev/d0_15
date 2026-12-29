import D0.Bridge.Assumptions.SmoothInterpolation

/- The symbols ℤ and ℝ are introduced as implicit types in this Lean module.
   This file needs no theorem or axioms other than the published declaration. -/
namespace D0Audit
open D0.Bridge.BridgeAssumption
set_option pp.explicit true in
#print D0.Bridge.BridgeAssumption.SmoothInterpolationAssumptions
set_option pp.explicit true in
#check @SmoothInterpolationAssumptions.scale
theorem smooth_input_absurd (h : SmoothInterpolationAssumptions) : False :=
  Empty.elim (@SmoothInterpolationAssumptions.scale h Unit Empty ())
theorem smooth_input_empty : ¬ Nonempty SmoothInterpolationAssumptions :=
  fun ⟨h⟩ => smooth_input_absurd h
#print axioms smooth_input_empty
end D0Audit
