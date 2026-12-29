import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.FieldSimp

/- Exact controls on the six-dimensional DESI radial ellipsoid, projected
   to z=0.934 and 2.33. Inputs are external measurements in their original units.
   No Gaussian inference or data provenance is encoded in this lemma. -/
namespace D0Audit.Drift
noncomputable section

def x0 : ℝ := 1.934 * 17.64149464
def y0 : ℝ := 3.33 * 8.631545674846294
def a : ℝ := 1.934^2 * 0.0404183878
def b : ℝ := 3.33^2 * 0.0102136194

lemma linbound {u v : ℝ} (h : u^2/a + v^2/b ≤ 25) (s t : ℝ) :
    (s*u+t*v)^2 ≤ 25*(s^2*a + t^2*b) := by
  have ha : a > 0 := by norm_num [a]
  have hb : b > 0 := by norm_num [b]
  calc
    _ ≤ (u^2/a + v^2/b)*(s^2*a + t^2*b) := by
      field_simp
      nlinarith only [sq_nonneg (s*v*a-t*u*b)]
    _ ≤ _ := mul_le_mul_of_nonneg_right h (by positivity)

theorem fixed_shape_fails {x y : ℝ}
    (h : (x-x0)^2/a + (y-y0)^2/b ≤ 25) :
    0 < y ∧ 1.09*y < x ∧ 1/400 < 1/y-1/x := by
  let u := x-x0
  let v := y-y0
  have hx : u^2 ≤ 3.78 := by
    have e : (1*u + 0*v)^2 ≤ 25*((1:ℝ)^2*a + 0^2*b) := linbound h 1 0
    simp only [zero_mul, one_mul,add_zero] at e
    exact le_trans e (by norm_num [a,b])
  have hy : v^2 ≤ 2.84 := by
    have e : (0*u + 1*v)^2 ≤ 25*((0:ℝ)^2*a + 1^2*b) := linbound h 0 1
    simp only [zero_mul, one_mul,zero_add] at e
    exact le_trans e (by norm_num [a,b])
  have hc : (u-v)^2 ≤ 6.62 := by
    simpa only [one_mul,neg_one_mul,sub_eq_add_neg] using
      (linbound h 1 (-1)).trans (show 25*((1:ℝ)^2*a+(-1)^2*b) ≤ 6.62 by norm_num [a,b])
  have hd : (u-1.09*v)^2 ≤ 7.15 := by
    simpa only [one_mul,neg_mul,sub_eq_add_neg] using
      (linbound h 1 (-1.09)).trans (show 25*((1:ℝ)^2*a+(-1.09)^2*b) ≤ 7.15 by norm_num [a,b])
  have h1 : u < 2 := by nlinarith only [hx, sq_nonneg (u-2)]
  have h2 : v < 1.7 := by nlinarith only [hy, sq_nonneg (v-1.7)]
  have h3 : -1.7 < v := by nlinarith only [hy, sq_nonneg (v+1.7)]
  have h4 : -2.58 < u-v := by nlinarith only [hc, sq_nonneg (u-v+2.58)]
  have h5 : -2.68 < u-1.09*v := by nlinarith only [hd, sq_nonneg (u-1.09*v+2.68)]
  dsimp [u,v,x0,y0] at h1 h2 h3 h4 h5
  have py : 0 < y := by linarith
  have px : 0 < x := by linarith
  have bx : x < 36.2 := by linarith
  have by' : y < 30.5 := by linarith
  have bxy : x*y < 36.2*30.5 := by
    exact (mul_lt_mul_of_pos_right bx py).trans (mul_lt_mul_of_pos_left by' (by norm_num))
  refine ⟨py, by linarith, ?_⟩
  field_simp
  linarith

theorem signed_rate_test {x y p q C k : ℝ}
    (h : (x-x0)^2/a + (y-y0)^2/b ≤ 25)
    (hx : k*p = C-1/x) (hy : k*q = C-1/y) :
    1/400 < k*(p-q) := by
  rw [mul_sub,hx,hy]
  linarith [(fixed_shape_fails h).2.2]

theorem zero_rate_at_origin {H r : ℝ} (h : r = H-H/(1+0)) : r=0 := by simpa using h
#print axioms fixed_shape_fails
#print axioms signed_rate_test
end
end D0Audit.Drift
