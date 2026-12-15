import Mathlib.Data.Real.Basic

/-!
A scalar obstruction to comparing two responses through one common lift.
The numbers x and y are the alternative responses along the common
and contrast variations. Both must use the very same multiplier t.
No sign condition on t, x, y or either target response is needed.
-/

namespace D0CommonLift

variable {x y s t d δ E B : ℝ}

/-- A single contrast bound controls the rescaled common response.
The proof does not divide by the calibration or either response. -/
theorem rescaled_bound (hδ : 0 ≤ δ) (hx : |x| ≤ δ * d) (hy : d ≤ |y|) (t : ℝ) :
    |t * x| ≤ δ * |t * y| := by
  rw [abs_mul, abs_mul, mul_left_comm δ]
  exact mul_le_mul_of_nonneg_left
    (hx.trans (mul_le_mul_of_nonneg_left hy hδ)) (abs_nonneg t)

/-- Two independent error budgets, with F bounding the entire rescaled
contrast. This also covers d = 0 and a vanishing calibration. -/
theorem common_bound {F : ℝ} (hδ : 0 ≤ δ) (hx : |x| ≤ δ * d) (hy : d ≤ |y|)
    (hs : |t * x - s| ≤ E) (hc : |t * y| ≤ F) :
    |s| ≤ E + δ * F := by
  calc
    |s| = |(s - t * x) + t * x| := by rw [sub_add_cancel]
    _ ≤ |s - t * x| + |t * x| := abs_add_le _ _
    _ ≤ E + δ * F := add_le_add (by rwa [abs_sub_comm])
      ((rescaled_bound hδ hx hy t).trans (mul_le_mul_of_nonneg_left hc hδ))

/-- A signed target contrast b with known absolute bound B and the same
comparison error E on each variation. -/
theorem bounded_contrast {b : ℝ} (hδ : 0 ≤ δ) (hx : |x| ≤ δ * d) (hy : d ≤ |y|)
    (hs : |t * x - s| ≤ E) (hc : |t * y - b| ≤ E) (hb : |b| ≤ B) :
    |s| ≤ E + δ * (E + B) := by
  apply common_bound hδ hx hy hs
  calc
    |t * y| = |(t * y - b) + b| := by rw [sub_add_cancel]
    _ ≤ |t * y - b| + |b| := abs_add_le _ _
    _ ≤ E + B := add_le_add hc hb

/-- A zero target contrast gives a calibration-independent obstruction. -/
theorem zero_contrast (hδ : 0 ≤ δ) (hx : |x| ≤ δ * d) (hy : d ≤ |y|)
    (hs : |t * x - s| ≤ E) (hc : |t * y| ≤ E) :
    |s| ≤ (1 + δ) * E := by
  rw [add_mul, one_mul]
  exact common_bound hδ hx hy hs hc

end D0CommonLift
