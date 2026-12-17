import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

namespace D0ReadoutError

/-- The scalar step in LB247. The variable s is the square root of
the defect on a two-dimensional block. The premise uses no division
by the trace of a compressed effect. -/
theorem block_bound {h s u v : ℝ}
    (hh : 0 < h) (hh' : h ≤ 1) (hs : 0 ≤ s) (hs' : s ≤ 1 / 2)
    (hu : 0 ≤ u) (hv : 0 ≤ v)
    (hobs : 2 * (max 0 (h * s - u / 2)) ^ 2 ≤
      v * (h * (2 - h) + 2 * (1 - h) * u)) :
    2 * h * s ^ 2 ≤ (2 - h) * (u + v) := by
  have hm : 0 < 2 - h := by linarith
  rcases le_total (h * s) (u / 2) with hsmall | hlarge
  · calc
      2 * h * s ^ 2 = (2 * h * s) * s := by ring
      _ ≤ 2 * h * s := mul_le_of_le_one_right (by positivity) (by linarith)
      _ ≤ u + v := by linarith
      _ ≤ (2 - h) * (u + v) := le_mul_of_one_le_left (by positivity) (by linarith)
  · rw [max_eq_right (sub_nonneg.mpr hlarge)] at hobs
    have ha : 0 ≤ 1 - h := sub_nonneg.mpr hh'
    have hb : 0 ≤ 1 - 2 * s := by linarith
    have hd : 0 < h * (2 - h) + 2 * (1 - h) * u := by positivity
    have hrem : 0 ≤ h * u * ((1 - h) ^ 2 +
        ((2 - h) + (1 - h) * (1 + 2 * s)) * (1 - 2 * s)) +
        (2 - h) * (2 * (1 - h) + 1 / 2) * u ^ 2 := by positivity
    apply le_of_mul_le_mul_right _ hd
    linarith only [hrem, mul_le_mul_of_nonneg_left hobs hm.le]

end D0ReadoutError
