import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Positivity
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Algebra.Order.BigOperators.Group.Finset

/-! Finite path identities for a change of endpoint credits. No physical
admission or unitarity assumption is inferred from these scalar identities. -/
namespace D0TerminalFrame

theorem edge_forced (c c' i j s t : ℝ) :
    c' - ((i+s)+(j+t))/2 = c - (i+j)/2 ↔ c' = c+(s+t)/2 := by
  constructor <;> intro h <;> linarith

theorem full_shift {u v c i j d : ℝ}
    (h : d = c+(u+v)/2) :
    d-(i+u)-(j+v) = c-i-j-(u+v)/2 := by linarith

theorem splice (a b i u v w : ℝ) :
    (a-(u+v)/2)+(b-(v+w)/2)+(i+v) = (a+b+i)-(u+w)/2 := by ring

theorem unchanged_arrow (h k a b w : ℝ) (hh : 0 < h) (hk : 0 < k) :
    (h*a)*(w/(h*k))*(k*b) = a*w*b := by
  field_simp

theorem full_column {ι : Type} [Fintype ι] (m r : ι → ℝ) (h : ℝ) (hp : 0 < h) :
    (∑ i, m i * r i / h) = 1 ↔ (∑ i, m i * r i) = h := by
  simp only [div_eq_mul_inv, ← Finset.sum_mul]
  rw [← div_eq_mul_inv, div_eq_iff hp.ne', one_mul]

theorem history_mass {u v w : ℝ} (hu : 0 < u) (hv : 0 < v) (a b : ℝ) :
    (a * v / u) * (b * w / v) = a * b * w / u := by
  field_simp

theorem affine_transfer {ι : Type} [Fintype ι] (m a : ι → ℝ)
    (h : ∑ i, m i = 1) (s t : ℝ) :
    (∑ i, m i * (a i*s+(1-a i)*t)) =
    (∑ i, m i*a i)*s+(1-∑ i, m i*a i)*t := by
  calc
    _ = ∑ i, (m i*a i*(s-t) + m i*t) := by
      apply Finset.sum_congr rfl
      intro i _
      ring
    _ = _ := by rw [Finset.sum_add_distrib, ← Finset.sum_mul, ← Finset.sum_mul, h]; ring

theorem telescoped_price (length initial terminal base final : ℝ)
    (h : final = length + (terminal-initial)/2) :
    final - (base+terminal) = length-base-(initial+terminal)/2 := by linarith

theorem min_order (a b u v : ℝ) (hab : a ≤ b) (huv : u < v) :
    a + u < b + v := by linarith

theorem root_not_fixed {s t a : ℝ} (hs : s < 1) (ht : t < 1)
    (ha : 0 ≤ a) (hb : a ≤ 1) : a*s+(1-a)*t < 1 := by
  rcases ha.eq_or_lt with h|h
  · rw [← h]; linarith
  nlinarith [mul_lt_mul_of_pos_left hs h, mul_le_mul_of_nonneg_left ht.le (sub_nonneg.mpr hb)]

/-- Expected terminal factor at a bank input. u is the positive mass
of r=1 and also that of b=1, conditionally on a fixed e. -/
def f (u v x y a b : ℝ) :=
  (1-u)*x+u*((1-v)*y+v*((1-u)*a+u*b))

theorem fill {u v x y a b k : ℝ} (hu : u*(1-u) = k)
    (hb : v*(b-y) = x-y) (ha : v*k*(a-b) = 1-x) :
    f u v x y a b = 1 := by
  unfold f
  rw [← hu] at ha
  linear_combination u*hb + ha

theorem unique {u w v x y a b c d : ℝ}
    (hu : 0 < u) (hw : 0 < w) (hv : 0 < v) (hne : u ≠ w)
    (h : f u v x y a b = f u v x y c d)
    (g : f w v x y a b = f w v x y c d) : a=c ∧ b=d := by
  unfold f at h g
  have aux (t : ℝ) (ht : 0 < t)
      (e : (1-t)*x+t*((1-v)*y+v*((1-t)*a+t*b)) =
           (1-t)*x+t*((1-v)*y+v*((1-t)*c+t*d))) :
      (1-t)*a+t*b = (1-t)*c+t*d := by
    exact mul_left_cancel₀ hv.ne' (add_left_cancel
      (mul_left_cancel₀ ht.ne' (add_left_cancel e)))
  have hu' := aux u hu h
  have hw' := aux w hw g
  have e : (u-w)*(b-a-d+c) = 0 := by linarith
  have r := (mul_eq_zero.mp e).resolve_left (sub_ne_zero.mpr hne)
  have r' : u*(b-a-d+c) = 0 := by rw [r, mul_zero]
  constructor <;> linarith

theorem dark_order {v k x y a b : ℝ} (hv : 0 < v) (hk : 0 < k)
    (hx : x < 1) (hy : y < x)
    (hb : v*(b-y) = x-y) (ha : v*k*(a-b) = 1-x) : y < b ∧ b < a := by
  have h1 : 0 < v*(b-y) := by rw [hb]; exact sub_pos.mpr hy
  have h2 : 0 < v*k*(a-b) := by rw [ha]; exact sub_pos.mpr hx
  constructor
  · by_contra! h
    exact (not_lt_of_ge (mul_nonpos_of_nonneg_of_nonpos hv.le (sub_nonpos.mpr h))) h1
  · by_contra! h
    exact (not_lt_of_ge (mul_nonpos_of_nonneg_of_nonpos
      (mul_pos hv hk).le (sub_nonpos.mpr h))) h2

theorem path_lower {L B d n : ℝ} (bound : B+n ≤ L) (rise : d ≤ n) (bit : d ≤ 1) :
    B-2 ≤ L-3*d := by linarith

theorem terminal_min {L B d n H M l z : ℝ}
    (bound : B+n ≤ L) (rise : d ≤ n) (bit : d ≤ 1)
    (frame : H ≤ M) (cost : z ≤ l) :
    B-2-M+z ≤ L-3*d-H+l := by linarith [path_lower bound rise bit]

theorem source_error {g k p e d t r : ℝ}
    (field : d = g*p+e) (total : t = k*d+r) :
    t - k*g*p = k*e+r := by rw [total,field]; ring

end D0TerminalFrame
