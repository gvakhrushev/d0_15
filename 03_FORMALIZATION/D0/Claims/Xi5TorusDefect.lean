import D0.Dynamics.ToralAutomorphism

/-!
# D0-XI5-TORUS-DEFECT-001. The fifth signed return

The comparison below identifies the integer part. The actual defect
identity and its use in the total exponent belong to ToralCompositionSeventeen.
-/

namespace D0.Claims

open D0.Dynamics

/-- The memory-torus address is the fifth Lucas number, `L5 = 11`, and the fifth
time-return of the toral operator is its signed value, `Tr(T^5) = -L5 = -11`. -/
theorem xi5_torus_defect :
    lucas 5 = 11 ∧ Matrix.trace (T ^ 5) = -(lucas 5 : Int) := by
  rw [trace_T5]
  decide

end D0.Claims
