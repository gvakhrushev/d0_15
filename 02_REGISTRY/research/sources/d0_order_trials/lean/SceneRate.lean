import Stationary
import Mathlib.Analysis.SpecialFunctions.Pow.Real

/-! Strict uniform gap from the arithmetic of the 718 directed edges. -/
noncomputable section
namespace D0.Stationary
open D0.ScenePrice

/-- Only the two characteristic polynomials and isolating intervals.
The rate k is linked to those same roots. -/
structure Scale (p r k : ℝ) : Prop where
  golden : p^2 = p+1
  lo : 1.618 < p
  hi : p < 1.6181
  root : r^3 = 359*r+2574
  left : 21.83 < r
  right : r < 21.84
  rate : p^k = r

variable {p r k : ℝ} (h : Scale p r k)
include h

theorem counts_est (n : ℕ) (s : Zone) :
    9*r^n ≤ 10*(entries n s : ℝ) ∧ 10*(entries n s : ℝ) ≤ 11*r^n := by
  have eq : ∀ i, r^(i+3) = 359*r^(i+1) + 2574*r^i := by
    intro i
    rw [pow_add,h.root,pow_succ]
    ring
  have rr : (21.83:ℝ)^2 ≤ r^2 ∧ r^2 ≤ (21.84:ℝ)^2 := by
    constructor
    · exact pow_le_pow_left₀ (by norm_num) h.left.le _
    · exact pow_le_pow_left₀ (by linarith [h.left]) h.right.le _
  suffices ∀ i, (9*r^i ≤ 10*(entries i s : ℝ) ∧ 10*(entries i s : ℝ) ≤ 11*r^i) ∧
      (9*r^(i+1) ≤ 10*(entries (i+1) s : ℝ) ∧ 10*(entries (i+1) s : ℝ) ≤ 11*r^(i+1)) ∧
      (9*r^(i+2) ≤ 10*(entries (i+2) s : ℝ) ∧ 10*(entries (i+2) s : ℝ) ≤ 11*r^(i+2))
      from (this n).1
  intro i
  induction i with
  | zero =>
    cases s <;> norm_num [entries,D0.Fourteen.counts] <;>
      (repeat' constructor) <;> linarith [h.left, h.right]
  | succ i ih =>
    refine ⟨ih.2.1, ih.2.2, ?_⟩
    change 9*r^(i+3) ≤ 10*(entries (i+3) s : ℝ) ∧ 10*(entries (i+3) s : ℝ) ≤ 11*r^(i+3)
    rw [step_three,eq]
    push_cast
    constructor <;> linarith [ih.1,ih.2.1]

theorem fib_est (j : ℕ) (hj : 5 ≤ j) :
    7*p^j ≤ 6*(Nat.fib (j+2) : ℝ) ∧ (Nat.fib (j+3) : ℝ) ≤ 2*p^j := by
  have eq : ∀ i : ℕ, p^(i+2) = p^(i+1)+p^i := by
    intro i
    rw [pow_add,h.golden,pow_succ]
    ring
  obtain ⟨j,rfl⟩ := Nat.exists_eq_add_of_le hj
  clear hj
  induction j using Nat.twoStepInduction with
  | zero =>
    have hp := pow_le_pow_left₀ (show 0 ≤ p by linarith [h.lo]) h.hi.le 5
    have lp := pow_le_pow_left₀ (by norm_num) h.lo.le 5
    norm_num
    constructor <;> linarith
  | one =>
    have hp := pow_le_pow_left₀ (show 0 ≤ p by linarith [h.lo]) h.hi.le 6
    have lp := pow_le_pow_left₀ (by norm_num) h.lo.le 6
    norm_num
    constructor <;> linarith
  | more j a b =>
    rw [show 5+(j+2) = 5+j+2 by omega, eq,
        Nat.fib_add_two (n := 5+j+2),
        show 5+j+2+3 = 5+j+3+2 by omega, Nat.fib_add_two (n := 5+j+3)]
    rw [show 5+(j+1) = 5+j+1 by omega,
        show 5+j+1+2 = 5+j+2+1 by omega, show 5+j+1+3 = 5+j+3+1 by omega] at b
    push_cast
    constructor
    · linarith! only [a.1,b.1]
    · linarith! only [a.2,b.2]

theorem scale_tenth : p^((1:ℝ)/10) < (35:ℝ)/33 := by
  have hp : 0 ≤ p := by linarith [h.lo]
  apply (Real.rpow_lt_rpow_iff (Real.rpow_nonneg hp _) (by norm_num) (show (0:ℝ) < (10:ℕ) by norm_num)).mp
  rw [← Real.rpow_mul hp, Real.rpow_natCast]
  norm_num
  linarith [h.hi]

theorem strict_gap : Gap k := by
  intro s n hn
  have pl : 1 < p := by linarith [h.lo]
  have pp : 0 < p := by linarith
  have eq : p ^ (k*(n:ℝ)) = r^n := by rw [Real.rpow_mul pp.le,h.rate,Real.rpow_natCast]
  let j := price s n
  have nf := counts_est h n s
  have f := fib_est h j (five s hn)
  have pos := pow_pos pp j
  have low : (Nat.fib (j+2) : ℝ) < entries n s := by exact_mod_cast edge s hn
  have top : (entries n s : ℝ) ≤ Nat.fib (j+3) := by exact_mod_cast fits s n
  constructor
  · by_contra! hbad
    have few := Real.rpow_le_rpow_of_exponent_le pl.le hbad
    rw [eq,Real.rpow_add pp,Real.rpow_natCast] at few
    have upper : p^j * p^((1:ℝ)/10) < p^j * (35/33) :=
      mul_lt_mul_of_pos_left (scale_tenth h) pos
    change r^n ≤ p^j * _ at few
    linarith
  · by_contra! hbad
    have few := Real.rpow_le_rpow_of_exponent_le pl.le hbad
    rw [eq,Real.rpow_add pp,Real.rpow_natCast,Real.rpow_two,h.golden] at few
    have large := mul_lt_mul_of_pos_left h.lo pos
    change p^j * _ ≤ r^n at few
    linarith

theorem stop_obstruction {Ω : Type*} {P : Set Ω → ℝ}
    {A : Ω → ℕ → ℕ} {z : Ω → ℕ → Zone}
    (funded : ∀ x j, Solvent (A x) (z x) j)
    (law : Law (excess A k) P) :
    ∃ c : ℝ, 0 < c ∧ ∀ n, c ≤ P {x | ∀ d < n,
      A x d + bill (A x) (z x) d (n-d) < A x n} :=
  obstruction (strict_gap h) funded law

#print axioms counts_est
#print axioms fib_est
#print axioms strict_gap
#print axioms stop_obstruction
end D0.Stationary
