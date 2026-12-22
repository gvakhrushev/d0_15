import Mathlib.Data.Real.Basic
import Mathlib.Analysis.SpecialFunctions.Exp
import Mathlib.Tactic

namespace D0.Geometry

/-- With the raw exponentials retained, changing the step can be
compensated exactly by rescaling the response. -/
theorem raw_tick_response_iff {N : Type} (η : ℝ) (G H : (N → ℝ) → (N → ℝ)) :
    (∀ x i, Real.exp (η * G x i) = Real.exp (H x i)) ↔ H = η • G := by
  constructor
  · intro he
    funext x i
    exact (Real.exp_injective (he x i)).symm
  · rintro rfl x i
    rfl

/-- Positive-tick specialization retained for the archive interface. -/
theorem eta_absorbs_into_response {N : Type} (η : ℝ) (hη : η > 0)
    (L_pinv : (N → ℝ) → (N → ℝ)) (L_scaled : (N → ℝ) → (N → ℝ))
    (h_scaled : L_scaled = η • L_pinv) (x : N → ℝ) (i : N) :
    Real.exp (η * (L_pinv x i)) = Real.exp (L_scaled x i) :=
  (raw_tick_response_iff η L_pinv L_scaled).mpr h_scaled x i

end D0.Geometry
