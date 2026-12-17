import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Positivity

/-! Algebra used in the two-ruler task. These lemmas do not assert
that the task is compulsory or identify a physical archive. -/
namespace D0RulerLoop

noncomputable def mismatch (m n : ℝ) :=
  ((1+m)/2)*((1-n)/2) + ((1-m)/2)*((1+n)/2)

theorem mismatch_law (m n : ℝ) : mismatch m n = (1-m*n)/2 := by
  unfold mismatch
  ring

theorem independent_balance (a b c d e f : ℝ) :
    let g := fun x y => a+b*x+c*y+d*x^2+e*x*y+f*y^2
    (g 1 1 + g (-1) 1 + g 1 (-1) + g (-1) (-1))/4 = a+d+f := by
  dsimp
  ring

-- The two reader equations force fair readings on the non-null sector.
theorem reader (m n q : ℝ) (hq : q ≠ 0)
    (u : 3/2*n*q = 0) (v : 3/2*m*q = 0) :
    m = 0 ∧ n = 0 ∧ mismatch m n = 1/2 := by
  have a := (mul_eq_zero.mp u).resolve_right hq
  have b := (mul_eq_zero.mp v).resolve_right hq
  have hm : m = 0 := by linarith
  have hn : n = 0 := by linarith
  rw [mismatch_law, hm, hn]
  exact ⟨rfl,rfl,by ring⟩

theorem mixed_row (a b da db q dq : ℝ) :
    (-3/2)*((1-a*b)*dq-(da*b+a*db)*q) =
    (-3/2)*dq+(3/2)*a*b*dq+(3/2)*b*q*da+(3/2)*a*q*db := by ring

-- a = admission, p = fresh terminal frequency, b = return AND admission.
theorem replay_error (p a b : ℝ) (hp : 0 ≤ p) (ha : p ≤ a)
    (hb : a^2 ≤ b) : (a-p)^2 ≤ b-p*a := by
  nlinarith [mul_nonneg hp (sub_nonneg.mpr ha)]

theorem replay_exact (p a b : ℝ) (hp : 0 ≤ p) (ha : p ≤ a)
    (hb : a^2 ≤ b) (h : b = p*a) : a = p := by
  have aux := replay_error p a b hp ha hb
  nlinarith [sq_nonneg (a-p)]

theorem gain_lower (z q : ℝ) (hz : 0 < z) (hq : q ≤ 1/4) :
    0 < z^2*(1-2*q) := by
  have h : 0 < 1-2*q := by linarith
  positivity

end D0RulerLoop
