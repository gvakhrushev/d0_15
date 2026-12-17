import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-!
Scalar algebra of balanced signed questions, the variance argument on the
upper eigenspace and the price change on a pair of delayed copies. These
statements do not assume that the interventions are physically available.
-/
namespace D0JointStationarity

theorem balanced (x y pos neg : ℝ) :
    (pos*(x+y)^2 + neg*(x-y)^2)/2 =
    (pos+neg)*(x^2+y^2)/2 + (pos-neg)*x*y := by ring

theorem pair_factor (q z t : ℝ) :
    (1-z*q*(1+t))*(1-z*q*(1-t)) = (1-z*q)^2 - (z*q)^2*t^2 := by ring

theorem tail (x a : ℝ) (h : a^2*x^2 ≤ 1/2) :
    |x/(1-a^2*x^2)-x| ≤ 2*a^2*|x|^3 := by
  have hd : 0 < 1-a^2*x^2 := by linarith
  rw [div_sub' hd.ne', abs_div, abs_of_pos hd, div_le_iff₀ hd]
  rw [show x - (1-a^2*x^2)*x = a^2*x^3 by ring,
      abs_mul, abs_of_nonneg (sq_nonneg a), abs_pow]
  have hn := mul_nonneg (sq_nonneg a) (pow_nonneg (abs_nonneg x) 3)
  nlinarith [mul_nonneg hn (sub_nonneg.mpr h)]

/-- w is the squared projection on the full upper eigenspace including memory.
u,d are distances from the expectation to the top and the lower spectrum.
Use d=0 when the expectation itself lies in the lower spectral band. -/
theorem variance (w u d gap : ℝ) (hw : 0 ≤ w) (hw' : w ≤ 1)
    (hg : 0 ≤ gap) (hs : gap ≤ u+d) :
    w*(1-w)*gap^2 ≤ w*u^2+(1-w)*d^2 := by
  have hp := mul_nonneg hw (sub_nonneg.mpr hw')
  calc
    _ ≤ w*(1-w)*(u+d)^2 :=
      mul_le_mul_of_nonneg_left (pow_le_pow_left₀ hg hs 2) hp
    _ ≤ _ := by nlinarith [sq_nonneg (w*u-(1-w)*d)]

theorem force_product (w gap : ℝ) (hw : 0 < w) (hw' : w ≤ 1)
    (hg : 0 < gap) (stationary : w*(1-w)*gap^2 ≤ 0) : w = 1 := by
  by_contra h
  have hlt : w < 1 := lt_of_le_of_ne hw' h
  exact (not_lt.mpr stationary)
    (mul_pos (mul_pos hw (sub_pos.mpr hlt)) (pow_pos hg 2))

theorem common_weight (r s w e : ℝ) (hr : 1/2+e/2 ≤ r)
    (hs : 1/2+e/2 ≤ s) (h : r+s-1 ≤ w) : e ≤ w := by linarith

theorem vacancy_drop (z t d : ℝ) (hz : 0 < z) (ht : 0 < t)
    (hd : 0 < d) : -Real.log (1+z*t*d) < 0 := by
  have h : 1 < 1+z*t*d := lt_add_of_pos_right _ (mul_pos (mul_pos hz ht) hd)
  exact neg_neg_of_pos (Real.log_pos h)

end D0JointStationarity
