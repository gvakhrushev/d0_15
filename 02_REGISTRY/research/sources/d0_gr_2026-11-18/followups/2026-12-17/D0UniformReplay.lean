import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! The exact echo, uniform polynomial replay and the loss comparison.
    The actual wire claims and physical assumptions are separate. -/
namespace D0UniformReplay

def echo (p a q : ℝ) : ℝ := p * (1-q) + a*p*q

theorem signal (p a q : ℝ) (hp : 3/5 < p) (ha : 3/4 < a)
    (hu : a < 1) (hq : q ≤ 1/2) : 1/2 < echo p a q := by
  have pm : 0 < p := by linarith
  have pos := mul_pos pm (sub_pos.mpr hu)
  have bd := mul_le_mul_of_nonneg_left hq pos.le
  have pa := mul_lt_mul_of_pos_left ha pm
  unfold echo
  linarith

theorem decrease (p a q t : ℝ) :
    echo p a q - echo p a t = p*(1-a)*(t-q) := by
  unfold echo
  ring

-- Norm is preserved when a leading signal factor is stripped.
theorem strip (x a b : ℝ) :
    (x*a + (1-x^2)*b)^2 + (1-x^2)*(-a+x*b)^2 = a^2+(1-x^2)*b^2 := by
  ring

-- An upper bound for the product deficit with no inverse amplification.
theorem product_step (u v a b : ℝ) (hv : v ≤ 1)
    (hu' : u ≤ 1) (a' : 1-u ≤ a) (b' : 1-v ≤ b) :
    1-u*v ≤ a+b := by
  have k := mul_nonneg (sub_nonneg.mpr hu') (sub_nonneg.mpr hv)
  linarith

-- The secant comparison forces nonzero return at every old nonzero rank.
theorem compare (J Jstar Jtest W Wtest w e loss tau cost : ℝ)
    (lower : w*e ≤ J-Jstar) (upper : Jtest-Jstar ≤ loss)
    (choice : J+W ≤ Jtest+Wtest+tau) (extra : Wtest-W ≤ cost)
    (gap : loss+tau+cost < w) (positive : 0 < w) : e < 1 := by
  by_contra ht
  have h := mul_le_mul_of_nonneg_left (le_of_not_gt ht) positive.le
  linarith

-- Real scalar version of subtracting the normal to a branch isometry.
theorem branch (x j y v : ℝ) (hy : y ≠ 0) :
    j*v = (2*(y*x)*v)/(2*y) + (j-x)*v := by
  have nn : 2*y ≠ 0 := mul_ne_zero (by linarith) hy
  rw [show (2*(y*x)*v)/(2*y) = x*v from (div_eq_iff nn).mpr (by ring)]
  ring

end D0UniformReplay
