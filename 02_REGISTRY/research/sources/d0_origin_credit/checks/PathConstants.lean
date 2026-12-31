import PathWindowsLaw

/-!
Rational margins for the two possible starting zones needed to
move a tick across a prescribed date. All recurrences and isolating
intervals are the original ones.
-/
noncomputable section
namespace D0.Origin.Path
open D0.ScenePrice D0.Stationary D0.Far D0.Bias D0.JointTest D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open Filter
open scoped Classical Topology

variable {Ω : Type} {D : ProspectiveDynamics} {x : Run D Ω} {v : Ω}
  {p r k : ℝ} {N w d i j n K L M c b : ℕ} {P : VerificationProtocol}
  {t u : Dictionary d d} {z z' : Zone}


variable (h : Scale p r k)
include h

theorem root_interval : 21.837 < r ∧ r < 21.838 := by
  have rp : 0 < r := by linarith [h.left]
  have grow (x : ℝ) (le : 21.83 ≤ x) : 0 < r^2+r*x+x^2-359 := by
    nlinarith [h.left]
  constructor
  · by_contra! bad
    have neg := mul_nonpos_of_nonpos_of_nonneg (sub_nonpos.mpr bad)
      (grow 21.837 (by norm_num)).le
    linarith [h.root]
  by_contra! bad
  have big := mul_nonneg (sub_nonneg.mpr bad) (grow 21.838 (by norm_num)).le
  linarith [h.root]

theorem capacities (j : ℕ) (le : 12 ≤ j) :
    1.17*p^j ≤ (Nat.fib (j+2):ℝ) ∧ (Nat.fib (j+3):ℝ) ≤ 1.895*p^j := by
  have advanceP (i : ℕ) : p^(i+2) = p^(i+1)+p^i := by
    rw [pow_add,h.golden,pow_succ]
    ring
  have pp : 0 < p := by linarith [h.lo]
  obtain ⟨j,rfl⟩ := Nat.exists_eq_add_of_le le
  clear le
  induction j using Nat.twoStepInduction with
  | zero =>
    have hi := pow_le_pow_left₀ pp.le h.hi.le 12
    have lo := pow_le_pow_left₀ (by norm_num) h.lo.le 12
    norm_num
    constructor <;> linarith
  | one =>
    have hi := pow_le_pow_left₀ pp.le h.hi.le 13
    have lo := pow_le_pow_left₀ (by norm_num) h.lo.le 13
    norm_num
    constructor <;> linarith
  | more i a b =>
    rw [show 12+(i+2) = 12+i+2 by omega,advanceP,Nat.fib_add_two (n:=12+i+2),
      show 12+i+2+3 = 12+i+3+2 by omega,Nat.fib_add_two (n:=12+i+3)]
    rw [show 12+(i+1) = 12+i+1 by omega,show 12+i+1+2 = 12+i+2+1 by omega,
      show 12+i+1+3 = 12+i+3+1 by omega] at b
    push_cast
    constructor
    · linarith only [a.1,b.1]
    · linarith only [a.2,b.2]

theorem beyond (n : ℕ) (big : 4 ≤ n) (s : Zone) (l u : ℝ)
    (start : ∀ m ∈ ({4,5,6} : Finset ℕ),
      l*(21.838:ℝ)^m ≤ (entries m s:ℝ) ∧ (entries m s:ℝ) ≤ u*(21.837:ℝ)^m)
    (ll : 0 ≤ l) (uu : 0 ≤ u) :
    l*r^n ≤ (entries n s:ℝ) ∧ (entries n s:ℝ) ≤ u*r^n := by
  have eq (i : ℕ) : r^(i+3) = 359*r^(i+1)+2574*r^i := by
    rw [pow_add,h.root,pow_succ]
    ring
  have base (m : ℕ) (hm : m ∈ ({4,5,6} : Finset ℕ)) :
      l*r^m ≤ (entries m s:ℝ) ∧ (entries m s:ℝ) ≤ u*r^m :=
    ⟨(mul_le_mul_of_nonneg_left (pow_le_pow_left₀ (by linarith [h.left])
      (root_interval h).2.le m) ll).trans (start m hm).1,
      (start m hm).2.trans (mul_le_mul_of_nonneg_left (pow_le_pow_left₀ (by norm_num)
        (root_interval h).1.le m) uu)⟩
  induction n using Nat.strong_induction_on with
  | h m ih =>
    by_cases small : m ≤ 6
    · exact base _ (by simp; omega)
    obtain ⟨i,rfl⟩ := Nat.exists_eq_add_of_le' (show 3 ≤ m by omega)
    have a := ih i (by omega) (by omega)
    have b := ih (i+1) (by omega) (by omega)
    rw [step_three,eq]
    push_cast
    constructor <;> linarith only [a.1,a.2,b.1,b.2]

#print axioms D0.Origin.Path.root_interval
#print axioms D0.Origin.Path.capacities
#print axioms D0.Origin.Path.beyond
end D0.Origin.Path
