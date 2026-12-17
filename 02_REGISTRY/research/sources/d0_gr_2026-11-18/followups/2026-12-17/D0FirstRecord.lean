import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-! Algebra for the single-release calculation. The clock, physical
admission, spectral reduction and analytic convergence remain external. -/
namespace D0FirstRecord

theorem leakage_compression (q n x : ℝ) :
    n*q - (n*q^2 + q*(1-q)*x) = q*(1-q)*(n-x) := by ring

theorem schur_column (z q t b : ℝ) :
    (1-z*q)*(1-z*((1-q)*t+b)) - z^2*q*(1-q)*t =
    (1-z*q)*(1-z*b)-z*(1-q)*t := by ring

theorem response_iff (z s g : ℝ) (hz : 0 < z) (hu : z < 1)
    (lo : z*s ≤ g) (hi : (1-z)*g ≤ z*s) :
    0 < g ↔ 0 < s := by
  constructor
  · intro hg
    have hg' := mul_pos (sub_pos.mpr hu) hg
    by_contra h
    exact (not_lt.mpr (mul_nonpos_of_nonneg_of_nonpos hz.le (le_of_not_gt h)))
      (lt_of_lt_of_le hg' hi)
  · intro hs
    exact lt_of_lt_of_le (mul_pos hz hs) lo

theorem echo_positive (q n s : ℝ) (hq : 0 < q) (hl : q < 1) (hn : 0 < n) :
    0 < 4*q*(1-q)*s/n ↔ 0 < s := by
  have ha : 0 < 4*q*(1-q) := mul_pos (by positivity) (sub_pos.mpr hl)
  rw [lt_div_iff₀ hn, zero_mul, mul_pos_iff_of_pos_left ha]

theorem same_trace (q : ℝ) :
    q+(1-q)+1=2 ∧ 2-(q^2+(1-q)^2+1)=2*q*(1-q) := by
  constructor <;> ring

theorem price_gap (z q : ℝ) :
    (1-z*q)*(1-z*(1-q))*(1-z)^4 - (1-z)^5 =
    (1-z)^4*z^2*q*(1-q) := by ring

theorem overlap (p a b : ℝ) :
    p^3*a - p^3*b - p^3*b + p^3*a = 2*p^3*(a-b) := by ring

theorem centred (y w t d : ℝ) :
    (1-w)*(y+w*t*d)+w*(y-(1-w)*t*d)=y := by ring

theorem same_initial_fact (p q e : ℝ) (hp : 0 < p) (hu : p < 1)
    (hq : q < 1) (hs : 2*e < p^2*(1-q)) :
    ¬ p*(1-q) ≤ 2*e ∧ ¬ p^2*(1-q) ≤ 2*e := by
  have h : p^2 < p := by nlinarith
  exact ⟨not_le.mpr (lt_trans hs (mul_lt_mul_of_pos_right h (sub_pos.mpr hq))),
    not_le.mpr hs⟩

theorem consistent_mass (a r c : ℝ) (hr : r ≠ 0) :
    a + ((1+(c-a)/r)-1)*r=c := by
  rw [add_sub_cancel_left, div_mul_cancel₀ _ hr]
  ring

end D0FirstRecord
