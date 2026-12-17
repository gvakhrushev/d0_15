import Mathlib.Algebra.Algebra.Basic
import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! Finite core of the two-line substitution. No continuum or physical-access axioms. -/
namespace D0TwoLines

theorem repeated_marks (f : Bool → Bool → Bool)
    (same : f true true = f false false)
    (varies : ¬ (f true true = f false false ∧ f false false = f false true)) :
    f true true ≠ f false true :=
  fun h => varies ⟨same, same.symm.trans h⟩

theorem effective_verdict (b a : Bool) (noReopen : b = true → a = true) :
    (a && !b) = (b != a) := by
  cases b <;> cases a <;> simp_all

theorem interference (p e : ℝ) :
    p^3 * (1+1+2*e) = 2*p^3*(1+e) ∧
    p^3 * (1+1-2*e) = 2*p^3*(1-e) := by
  constructor <;> ring

theorem match_budget (total count k weight : ℝ)
    (eq : total = count * weight) :
    (total + (k-count)*weight) = k*weight := by rw [eq]; ring

theorem swap_derivative (s ds a : ℝ) (hs : 1/2 ≤ s)
    (ha : 0 ≤ a) (hd : ds ≤ -4*a) : 2*s*ds ≤ -4*a := by
  have hn : 0 ≤ 2*s := by linarith
  have h := mul_le_mul_of_nonneg_left hd hn
  nlinarith [mul_nonneg (show 0 ≤ 2*s-1 by linarith) ha]

theorem agreement (mass dist leading perturb : ℝ) (hm : 0 < mass)
    (hn : 0 ≤ dist) (hs : leading ≤ -4*mass*dist)
    (hp : perturb ≤ 2*mass*dist) (h : leading + perturb = 0) : dist = 0 := by
  by_contra he
  have hd := mul_pos hm (lt_of_le_of_ne hn (Ne.symm he))
  linarith

theorem eliminate (u l v du dl d : ℝ) (hu : u = 0) (hl : v + l = 0) :
    d + v*du + l*du + u*dl = d := by
  rw [hu, show l = -v by linarith]
  ring

theorem mixed_direction (m a b : ℝ) (hx : 2*m*a = 1) (hy : 2*m*b = 1) :
    4*m^2*(a*b) = 1 := by
  calc
    _ = (2*m*a)*(2*m*b) := by ring
    _ = 1 := by rw [hx, hy, one_mul]

theorem no_joint_zero (m c e t v : ℝ)
    (hm : 0 < m) (hv : v ≤ 1) (ht : 0 ≤ t)
    (reserve : t/2 ≤ e) (block : c/2 ≤ m*(e+t*v)) :
    c ≤ 6*m*e := by
  have h : t*v ≤ t*1 := mul_le_mul_of_nonneg_left hv ht
  have q : e+t*v ≤ 3*e := by linarith
  linarith [mul_le_mul_of_nonneg_left q hm.le]

theorem correlated_gain (m h c e : ℝ)
    (hm : 0 < m) (hres : c ≤ 6*m*e) :
    c*m*h^2/96 ≤ m^2*h^2*e/16 := by
  have hz : 0 ≤ m*h^2 := mul_nonneg hm.le (sq_nonneg h)
  linarith [mul_le_mul_of_nonneg_right hres hz]

end D0TwoLines
