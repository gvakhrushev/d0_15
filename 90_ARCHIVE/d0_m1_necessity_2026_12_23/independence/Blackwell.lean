import TwoOutputs

/-! Only two calibration frequencies need to survive at the terminal
reader. Even unlimited further memory cannot beat the deficiency of
the old binary channel after a correct old verdict. -/
namespace D0.Independent.Echo
open Filter Topology
noncomputable section

namespace Gate
variable (s : Gate)

def direct (u v : ℝ) := s.a^2*u+s.b^2*v
def other (u v : ℝ) := s.b^2*u+s.a^2*v
def risk (r u v : ℝ) := max |s.direct u v| |s.other u v-r|

theorem lower (r u v : ℝ) (pos : 0 ≤ u) :
    s.b^2*r ≤ s.risk r u v := by
  have gain : s.b^2*s.other u v ≤ s.a^2*s.direct u v := by
    unfold other direct
    nlinarith only [mul_le_mul_of_nonneg_right
      (pow_le_pow_left₀ (sq_nonneg _) s.ordered 2) pos]
  have x : s.direct u v ≤ s.risk r u v :=
    (le_abs_self _).trans (le_max_left _ _)
  have y : -(s.other u v-r) ≤ s.risk r u v :=
    (neg_le_abs _).trans (le_max_right _ _)
  linarith only [gain,mul_le_mul_of_nonneg_left x (sq_nonneg s.a),
    mul_le_mul_of_nonneg_left y (sq_nonneg s.b),congrArg (· * s.risk r u v) s.one]

theorem best (r : ℝ) (pos : 0 ≤ r) : s.risk r 0 r = s.b^2*r := by
  have eq : s.a^2*r-r = -(s.b^2*r) := by linarith only [congrArg (· * r) s.one]
  have n := mul_nonneg (sq_nonneg s.b) pos
  simp [risk,direct,other,eq,abs_of_nonneg n]

end Gate

/-- Amplitudes of a single reported event split by the answer on the
origin. All other outputs are allowed. An incorrect or refused answer
counts in the error bound. No diagonality in the e,B basis is assumed. -/
structure Frequency where
  E : Type
  [n : NormedAddCommGroup E]
  [r : NormedSpace ℝ E]
  e : Bool → E
  b : Bool → E

attribute [instance] Frequency.n Frequency.r

namespace Frequency
variable (f : Frequency) (s : Gate)

def early := ‖f.e false‖^2+‖f.e true‖^2
def delayed := ‖f.b false‖^2+‖f.b true‖^2
def miss :=
  ‖s.a • f.b false - s.b • f.e false‖^2 +
  ‖s.b • f.b true + s.a • f.e true‖^2

theorem zero (h : f.miss s ≤ 0) : s.b^2*f.delayed ≤ s.a^2*f.early := by
  unfold miss at h
  have zeros := le_antisymm h (add_nonneg (sq_nonneg _) (sq_nonneg _))
  rw [add_eq_zero_iff_of_nonneg (sq_nonneg _) (sq_nonneg _)] at zeros
  have e := sub_eq_zero.mp (norm_eq_zero.mp (sq_eq_zero_iff.mp zeros.1))
  have g := eq_neg_of_add_eq_zero_left (norm_eq_zero.mp (sq_eq_zero_iff.mp zeros.2))
  have x := congrArg (fun z => ‖z‖^2) e
  have y := congrArg (fun z => ‖z‖^2) g
  simp only [norm_neg,norm_smul,mul_pow,Real.norm_eq_abs,sq_abs] at x y
  unfold delayed early
  linarith only [x,y,mul_le_mul_of_nonneg_right s.ordered (sq_nonneg ‖f.b false‖),
    mul_le_mul_of_nonneg_right s.ordered (sq_nonneg ‖f.e false‖)]

theorem precise (r δ : ℝ) (old : f.miss s ≤ 0)
    (start : f.early ≤ δ) (report : r - f.delayed ≤ δ) : s.b^2*r ≤ δ := by
  linarith only [f.zero s old,mul_le_mul_of_nonneg_left start (sq_nonneg s.a),
    mul_le_mul_of_nonneg_left report (sq_nonneg s.b),congrArg (· * δ) s.one]

theorem robust : s.b^2 * f.delayed ≤ 2 * (s.a^2 * f.early + f.miss s) := by
  have left (x y : f.E) : ‖x‖^2 ≤ 2*(‖y‖^2+‖x-y‖^2) := by
    have bound := pow_le_pow_left₀ (norm_nonneg _) (norm_le_norm_add_norm_sub' x y) 2
    nlinarith only [bound,sq_nonneg (‖y‖-‖x-y‖)]
  have a := left (s.a • f.b false) (s.b • f.e false)
  have b := left (s.b • f.b true) (-(s.a • f.e true))
  simp only [sub_neg_eq_add,norm_neg,norm_smul,mul_pow,Real.norm_eq_abs,sq_abs] at a b
  unfold delayed early miss
  linarith only [a,b,mul_le_mul_of_nonneg_right s.ordered (sq_nonneg ‖f.b false‖),
    mul_le_mul_of_nonneg_right s.ordered (sq_nonneg ‖f.e false‖)]

theorem rough (r δ ε : ℝ) (old : f.miss s ≤ ε)
    (start : f.early ≤ δ) (report : r - f.delayed ≤ δ) :
    s.b^2*r ≤ 2 * (δ + ε) := by
  linarith only [f.robust s,old,mul_le_mul_of_nonneg_left start (sq_nonneg s.a),
    mul_le_mul_of_nonneg_left report (sq_nonneg s.b),congrArg (· * δ) s.one,
    mul_nonneg (sq_nonneg s.b) (le_trans (show 0 ≤ f.early by unfold early; positivity) start)]

end Frequency

end
end D0.Independent.Echo
