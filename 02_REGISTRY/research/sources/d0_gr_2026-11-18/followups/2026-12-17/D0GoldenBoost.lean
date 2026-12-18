import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.NoncommRing

namespace D0GoldenBoost

theorem xor_turn (u v c s : ℝ) :
    (u*(c*u-s*v) + v*(s*u+c*v), u*(s*u+c*v)-v*(c*u-s*v)) =
      (c*(u^2+v^2), s*(u^2+v^2)) := by
  apply Prod.ext <;> dsimp <;> ring

theorem character_four (a b c d : ℝ) (ha : a*a = 1) (hb : b*b = 1)
    (hc : c*c = 1) (hd : d*d = 1) :
    3*(a+b+c+d)-(b*c*d+a*c*d+a*b*d+a*b*c) = (3-a*b*c*d)*(a+b+c+d) := by
  linear_combination b*c*d*ha + a*c*d*hb + a*b*d*hc + a*b*c*hd

theorem words (u v : ℝ) :
    (8*(u+v)+8*(u-v), 8*(u+v)-8*(u-v)) = (16*u,16*v) := by
  apply Prod.ext <;> dsimp <;> ring

theorem words_inverse (x y : ℝ) :
    ((x+y)/2+(x-y)/2,(x+y)/2-(x-y)/2) = (x,y) := by
  apply Prod.ext <;> dsimp <;> ring

theorem cancelled_sign (a b : ℝ) (ha : a*a = 1) (ab : a+b = 0) :
    a*b = -1 := by
  linear_combination a*ab-ha

theorem exchanged_sign (a b : ℝ) (ha : a*a = 1) (hb : b*b = 1)
    (ab : a+b ≠ 0) : a*b = 1 := by
  have h : (a-b)*(a+b)=0 := by linear_combination ha-hb
  have k := (mul_eq_zero.mp h).resolve_right ab
  rwa [sub_eq_zero.mp k]

theorem fixed_double (x y r s : ℝ) (hx : x ≠ 0) (hy : y ≠ 0)
    (h : (x^2+r*y^2)^2 - 4*s*x^2*y^2 = (x^2-r*y^2)^2) : s = r := by
  have hz : (s-r) * (4*x^2*y^2) = 0 := by linear_combination -h
  exact sub_eq_zero.mp ((mul_eq_zero.mp hz).resolve_right
    (mul_ne_zero (mul_ne_zero (by norm_num) (pow_ne_zero 2 hx)) (pow_ne_zero 2 hy)))

theorem plane_norm (x y r : ℝ) :
    (x^2+r*y^2)^2-r*(2*x*y)^2=(x^2-r*y^2)^2 := by ring

theorem plane_inverse (m n r x y : ℝ) :
    m*(m*x+r*n*y)-r*n*(n*x+m*y)=(m^2-r*n^2)*x ∧
    m*(n*x+m*y)-n*(m*x+r*n*y)=(m^2-r*n^2)*y := by
  constructor <;> ring

theorem plane_interval (m n r x y : ℝ) :
    (m*x+r*n*y)^2-r*(n*x+m*y)^2=(m^2-r*n^2)*(x^2-r*y^2) := by ring

theorem fixed_boost (p : ℝ) (hp : p+p^2=1) :
    p^2-p^4=p^3 ∧ p^2+p^4=(1+2*p)*p^3 ∧
    (1+2*p)^2=5 ∧ (1+2*p)-2=p^3 := by
  constructor
  · linear_combination -p^2*hp
  constructor
  · linear_combination -p^2*hp
  constructor
  · linear_combination 4*hp
  · linear_combination (1-p)*hp

theorem boost_rigidity (d x y z : ℝ) (h : d^2 = 5)
    (first : d^2*x+4*d*y+4*z=x)
    (second : 2*d*x+(d^2+4)*y+2*d*z=y) : y=0 ∧ z= -x := by
  have a : x+d*y+z=0 := by linear_combination (first-x*h)/4
  have b : d*x+4*y+d*z=0 := by linear_combination (second-y*h)/2
  have c : y=0 := by linear_combination d*a-b-y*h
  rw [c] at a
  exact ⟨c, by linarith⟩

theorem cross_block (d x y : ℝ) (h : d^2 = 5) (a : d*x+2*y=x)
    (b : 2*x+d*y=y) : x=0 ∧ y=0 := by
  have f : (d-1)^2-4 ≠ 0 := by
    intro k
    have : d=1 := by nlinarith
    nlinarith
  have s : ((d-1)^2-4)*x=0 := by linear_combination (d-1)*a-2*b
  have k := (mul_eq_zero.mp s).resolve_left f
  rw [k] at a
  exact ⟨k,by linarith⟩

theorem causal_branches (x y : ℝ) :
    ((x+y)^2*(x-y)^2,(x^2+y^2)^2-(2*x*y)^2) =
      ((x^2-y^2)^2,(x^2-y^2)^2) := by
  apply Prod.ext <;> dsimp <;> ring

theorem signed_pair_derivative (k u v : ℝ) (hk : k ≠ 0) :
    (2*k*(u/(2*k)),2*k*(v/(2*k)))=(u,v) := by
  apply Prod.ext <;> dsimp <;> field_simp

theorem reciprocal_unit (u v : ℝ) :
    (u+v)^2/(u-v)^2=((u+v)/(u-v))^2 ∧
    (u-v)^2*((u+v)/(u-v))=u^2-v^2 := by
  exact ⟨(div_pow _ _ _).symm, by field_simp; ring⟩

theorem unit_recovery (x y : ℝ) (h : x+y ≠ 0) :
    (1+(x-y)/(x+y))*y=(1-(x-y)/(x+y))*x := by field_simp; ring

theorem triangle_column (x y z u : ℝ) :
    (x^2-y^2)*((x^2+y^2)*z+2*x*y*u)=
    ((x^2-y^2)*(x^2+y^2))*z+(x^2-y^2)*2*x*y*u := by ring

theorem shifted_inverse (c d v x y : ℝ) :
    c*d*(c*d*x + d*v*y)-d*v*(c*d*y)=(c*d)^2*x := by ring

theorem toggle_shift (x y k : ℝ) (h : x^2+y^2 ≠ 0)
    (read : 2*x*y = (x^2+y^2)*k) :
    2*x*y/(x^2+y^2)=k := by
  apply (div_eq_iff h).mpr
  rw [read,mul_comm]

theorem duty_scale (a b c d : ℝ) (ha : a ≠ 0) (hb : b ≠ 0) (hc : c ≠ 0)
    (hd : d ≠ 0) : b/a*(c/b)*(d/c)*(a/d)=1 := by field_simp

theorem weight_constant (x : ℝ) :
    ((x^6*x*(x*x)^8)^4)=x^92 := by ring

theorem product_reversal {R : Type*} [Ring R] (q p r s : R)
    (u : q*r=1) (v : p*s=1) : (q*p)*(s*r)=1 := by
  rw [mul_assoc, ← mul_assoc p, v, one_mul, u]

theorem opposite_mark {R : Type*} [Ring R] (t c a b : R)
    (tc : t*c=c*t) (a1 : a*b=1) :
    (t*a)*(b*c)=c*t := by rw [mul_assoc, ← mul_assoc a, a1, one_mul, tc]

theorem compensated (p u v : ℝ) (hp : p+p^2=1) (h : u^2+v^2=1) :
    (u^2-p*v^2)*(p^4*u^2+p^2*v^2) = p^4*(1-(1+p)^2*v^4) := by
  have k : p^2=p^4*(2+p) := by
    linear_combination -(p^3+p^2)*hp
  have w : p^4*u^2+p^2*v^2=p^4*(1+(1+p)*v^2) := by
    linear_combination p^4*h + v^2*k
  rw [w,show u^2-p*v^2=1-(1+p)*v^2 by linarith]
  ring

theorem mass_price (a f d z : ℝ) :
    (1-z+z^2*(a+f*d)*(1-(a+f*d))) - (1-z+z^2*a*(1-a)) =
     z^2*f*d*(1-2*a-f*d) := by ring

theorem sensitivity (x y dx dy : ℝ) :
    (x*dy+y*dx)-dy = (x-1)*dy + y*dx := by ring


theorem adjacent_residue (u v x y : ℝ) :
    (u-1)*x+(v-1)*y=(u-1)*(x+y)+(v-u)*y := by ring

theorem numerator_bound (h u v x y : ℝ) (hu : |u-1| ≤ h^2)
    (hv : |v-u| ≤ h^3) (hx : |x+y| ≤ h) (hy : |y| ≤ 1) :
    |(u-1)*x+(v-1)*y| ≤ 2*h^3 := by
  rw [adjacent_residue]
  apply (abs_add_le _ _).trans
  rw [abs_mul, abs_mul]
  have h0 := mul_le_mul hu hx (abs_nonneg _) (sq_nonneg _)
  have h1 := mul_le_mul hv hy (abs_nonneg _) ((abs_nonneg _).trans hv)
  linarith

theorem weight_telescope (k a b c d : ℝ) (left : k*a=b) (right : k*c=d) :
    a*d=b*c := by rw [← left, ← right]; ring

theorem common_power (x y : ℝ) :
    (x^2-y^2)*((x^2+y^2)^2-(2*x*y)^2)=(x^2-y^2)^3 := by ring

end D0GoldenBoost
