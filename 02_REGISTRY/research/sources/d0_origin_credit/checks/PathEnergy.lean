import PathWords
import Contexts

/-!
A deterministic witness for any countable family of bounded
predictable tests. Only the active finite prefix of the list enters
the next decision. The averaging below is a finite comparison, not
a source of random names.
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

open D0.Origin.Sequence
variable {s : Zone} {q : ℕ} {plans : ℕ → Plan s} {a : ∀ n : ℕ, Orders n s}

theorem bounded_error (m : Plan s) (h : Scale p r k) (n : ℕ) (u : Orders n s) :
    |m.difference r n u| ≤ n := by
  revert n u
  apply Sequence.chain
  · simp [Plan.difference,Plan.actual,Plan.forecast,readSum]
  intro n u e ih
  rw [Plan.update,Nat.cast_succ]
  refine (abs_add_le _ _).trans (add_le_add ih ?_)
  split
  · exact m.deviation h _ _ _
  norm_num

theorem square_step (m : Plan s) (h : Scale p r k) (n : ℕ) (u : Orders n s) :
    ∑ e, D0.Bias.weight r 1 (arriving n s u) e *
      (m.difference r (n+1) (D0.Bias.attach n s u e))^2 ≤ (m.difference r n u)^2+1 := by
  let w := D0.Bias.weight r 1 (arriving n s u)
  let b e := if m.choose n u then m.out n u e - m.expect r n u else (0:ℝ)
  have center : (∑ e, w e * b e) = 0 := by
    by_cases yes : m.choose n u
    · simp only [b,if_pos yes]
      exact m.centered h n u
    simp [b,yes]
  let z := m.difference r n u
  calc
    _ ≤ ∑ e, (w e * (z^2+1)+(w e*b e)*(2*z)) := by
      apply Finset.sum_le_sum
      intro e _
      have small : |b e| ≤ 1 := by
        unfold b
        split
        · exact m.deviation h _ _ _
        norm_num
      have sq := sq_le_sq.mpr (small.trans (le_abs_self _))
      rw [one_pow] at sq
      rw [Plan.update]
      change w e * (z+b e)^2 ≤ _
      linarith only [mul_le_mul_of_nonneg_left sq (show 0 ≤ w e from (weight_pos h _ _ _).le)]
    _ = _ := by
      rw [Finset.sum_add_distrib,← Finset.sum_mul,← Finset.sum_mul,center,
        show (∑ e, w e) = 1 from weight_sum h _ _,one_mul,zero_mul,add_zero]

def stake (i : ℕ) : ℝ := (1/2:ℝ)^i / ((i:ℝ)^2+1)

def energy (plans : ℕ → Plan s) (r : ℝ) (n : ℕ) (u : Orders n s) :=
  ∑ j ∈ Finset.range n, stake j * ((plans j).difference r n u)^2

theorem invested (n : ℕ) : (∑ j ∈ Finset.range n, stake j) + 2*(1/2:ℝ)^n ≤ 2 := by
  induction n with
  | zero => simp
  | succ n ih =>
    have le : stake n ≤ (1/2:ℝ)^n := by
      unfold stake
      exact div_le_self (by positivity) (by linarith [sq_nonneg (n:ℝ)])
    rw [Finset.sum_range_succ,pow_succ]
    linarith

theorem opened (m : Plan s) (h : Scale p r k) (n : ℕ) (u : Orders n s) :
    stake n * (m.difference r n u)^2 ≤ 1 := by
  have le := sq_le_sq.mpr ((bounded_error m h n u).trans (le_abs_self _))
  unfold stake
  rw [div_mul_eq_mul_div,div_le_iff₀ (by positivity)]
  have small : (1/2:ℝ)^n ≤ 1 := pow_le_one₀ (by norm_num) (by norm_num)
  exact (mul_le_of_le_one_left (sq_nonneg _) small).trans (by linarith)

#print axioms D0.Origin.Path.bounded_error
#print axioms D0.Origin.Path.square_step
#print axioms D0.Origin.Path.invested
#print axioms D0.Origin.Path.opened
end D0.Origin.Path
