import Mathlib.Data.Real.Basic
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.FieldSimp

/-! Algebra for the endpoint probe. Identification of the physical
    endpoint prices with these expressions is a separate hypothesis. -/

namespace D0ZeroReturnProbe

theorem dark (p : ℝ) (hp : p^2+p = 1) :
    1-p-2*p^2+p^3+p^4 = 0 := by
  linear_combination (p^2-1) * hp

theorem middle (a : ℝ) (ha : a^4+a^2 = 1) :
    1+a^2-2*a^3+2*a^4-2*a^5+a^6-a^8 = 4*a^2-2*a := by
  linear_combination (-a^4+2*a^2-2*a-1) * ha

/-- Two independent suffixes remove even unknown position-dependent prices. -/
theorem contrast (back top g a b c d : ℝ) :
    (back+top+a+d) + (back+top+b+c) -
    (back+top-g+a+c) - (back+top+b+d) = g := by ring

/-- The factor 4 cannot be dropped for an error measured at each end. -/
theorem interaction_error (u v w x e : ℝ) (hu : |u| ≤ e)
    (hv : |v| ≤ e) (hw : |w| ≤ e) (hx : |x| ≤ e) :
    |u+v-w-x| ≤ 4*e := by
  rw [abs_le] at *
  constructor <;> linarith

theorem scalar_calibration (r a h : ℝ) (ha : 0 < a) (hh : 0 ≤ h) :
    r * (1 - a / (a+h)) = r*h/(a+h) := by
  have hd : 0 < a+h := by linarith
  field_simp
  ring

/-- A spherical change of variables, with e the real inner product,
    y2 the squared norm and h a positive square root. -/
theorem inverse_sphere (e t y2 h : ℝ) (hh : h^2 = 1-t^2*(y2-e^2)) :
    (t*e+h)^2 - 2*t*(t*e+h)*e + t^2*y2 = 1 := by
  linear_combination hh

theorem nonzero_length (h e t y2 : ℝ) (hh : h^2 = 1-t^2*(y2-e^2))
    (h0 : 0 < h) (ht : t^2*y2 < 1) : 0 < t*e+h := by
  by_contra! hle
  have h1 : 0 ≤ -(t*e+h)*(h-t*e) :=
    mul_nonneg (by linarith) (by linarith)
  nlinarith only [hh, ht, h1]

/-- At fixed n the tangent of L*n - t*y is orthogonal to the column.
    The second equation is the differentiated scalar normalization. -/
theorem radial (d t dt h L dL : ℝ) (hh : h*L = 1+t*d)
    (hL : h*dL = dt*d) :
    (1+t*d)*dL = L*dt*d := by
  rw [← hh]
  linear_combination L * hL

theorem positive_slope (q t d : ℝ)
    (h : 0 < q - t*(1-q)) (h1 : 0 ≤ t) (h2 : d ≤ 1) (hq : q ≤ 1) :
    0 < q - t*d*(1-q) := by
  have hh := mul_nonneg (mul_nonneg h1 (sub_nonneg.mpr h2)) (sub_nonneg.mpr hq)
  linarith

/-- The chronological frame may remain nonidentity on the archive. -/
theorem paired_frame {M : Type*} [Monoid M] (V B U A : M)
    (ha : A*U = 1) :
    (V * B * A) * U = V * B := by rw [mul_assoc, ha, mul_one]

/-- No strictly increasing rescaling of two separate tariffs can
    make the second preference reverse with the first choice. -/
theorem reversal (a b c d : ℝ) (f : ℝ → ℝ) (hf : StrictMono f)
    (left : f (a+c) < f (a+d)) (right : f (b+d) < f (b+c)) : False := by
  have h₁ := hf.lt_iff_lt.mp left
  have h₂ := hf.lt_iff_lt.mp right
  linarith

end D0ZeroReturnProbe
