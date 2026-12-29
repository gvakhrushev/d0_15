import Mathlib.Data.Real.Basic
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Tactic.Ring

/-!
Finite part of PREPARATION_RU.md. The auxiliary state is allowed to be
correlated with the visible evidence. No probability model of unobserved
branches, independence of letters or preferred code is used.
-/

namespace D0.PaidPreparation

variable {X Y H : Type*} [Fintype H]

/-- Cauchy with a general upper bound on each summand squared. -/
theorem rare (s : Finset Y) (a b c : Y → ℝ)
    (hb : ∀ y, 0 ≤ b y) (hc : ∀ y, 0 ≤ c y) (h : ∀ y, a y ^ 2 ≤ b y * c y) :
    (∑ y ∈ s, a y) ^ 2 ≤ (∑ y ∈ s, b y) * (∑ y ∈ s, c y) :=
  Finset.sum_sq_le_sum_mul_sum_of_sq_le_mul s
    (fun y _ => hb y) (fun y _ => hc y) (fun y _ => h y)

/-- a is the distribution of the evidence after forgetting the side label. -/
theorem visible (a : Y → H → ℝ) (y : Y) :
    (∑ i, a y i) ^ 2 ≤ Fintype.card H * ∑ i, (a y i) ^ 2 := by
  simpa using rare Finset.univ (a y) (fun _ => 1) (fun i => a y i ^ 2)
    (fun _ => zero_le_one) (fun _ => sq_nonneg _) (by simp)

variable [Fintype X] [Fintype Y]

/-- Every required input can be recovered from the pair of records.
The forward operation can be random and can leave extra evidence. -/
theorem recoverable [DecidableEq X] (r : Y → H → X) (a : Y → H → ℝ)
    (q : X → ℝ) (ha : ∀ y i, 0 ≤ a y i)
    (recover : ∀ x, q x = ∑ y, ∑ i, if r y i = x then a y i else 0) :
    ∑ y, (∑ i, a y i)^2 ≤ Fintype.card H * ∑ x, (q x)^2 := by
  have part (y : Y) (i : H) : a y i ≤ q (r y i) := by
    rw [recover]
    have hn (v : Y) (j : H) : 0 ≤ if r v j = r y i then a v j else 0 := by
      split
      · exact ha v j
      · exact le_rfl
    refine le_trans ?_ (Finset.single_le_sum (f := fun v =>
      ∑ j, if r v j = r y i then a v j else 0)
      (fun v _ => Finset.sum_nonneg (fun j _ => hn v j)) (Finset.mem_univ y))
    simpa using Finset.single_le_sum (f := fun j => if r y j = r y i then a y j else 0)
      (fun j _ => hn y j) (Finset.mem_univ i)
  have fine : ∑ y, ∑ i, a y i ^ 2 ≤ ∑ x, q x ^ 2 := by
    calc
      _ ≤ ∑ y, ∑ i, a y i * q (r y i) := by
        apply Finset.sum_le_sum
        intro y _
        apply Finset.sum_le_sum
        intro i _
        rw [pow_two]
        exact mul_le_mul_of_nonneg_left (part y i) (ha y i)
      _ = ∑ x, (∑ y, ∑ i, if r y i = x then a y i else 0) * q x := by
        simp only [Finset.sum_mul]
        rw [Finset.sum_comm (s := (Finset.univ : Finset X))]
        apply Finset.sum_congr rfl
        intro y _
        rw [Finset.sum_comm (s := (Finset.univ : Finset X))]
        apply Finset.sum_congr rfl
        intro i _
        simp [ite_mul]
      _ = _ := by
        apply Finset.sum_congr rfl
        intro x _
        rw [← recover x, pow_two]
  calc
    _ ≤ ∑ y, (Fintype.card H : ℝ) * ∑ i, a y i ^ 2 := Finset.sum_le_sum (fun y _ => visible a y)
    _ ≤ _ := by
      rw [← Finset.mul_sum]
      exact mul_le_mul_of_nonneg_left fine (Nat.cast_nonneg _)

/-- Signed input coordinates sent through a stochastic rule never
increase their total absolute mass. Applied after conjugation only. -/
theorem signed_rule (w : X → ℝ) (k : X → Y → ℝ)
    (hk : ∀ x y, 0 ≤ k x y) (hs : ∀ x, ∑ y, k x y = 1) :
    ∑ y, |∑ x, w x * k x y| ≤ ∑ x, |w x| := by
  calc
    _ ≤ ∑ y, ∑ x, |w x * k x y| :=
      Finset.sum_le_sum (fun _ _ => Finset.abs_sum_le_sum_abs _ _)
    _ = _ := by
      rw [Finset.sum_comm]
      apply Finset.sum_congr rfl
      intro x _
      simp only [abs_mul, abs_of_nonneg (hk x _), ← Finset.mul_sum, hs, mul_one]

end D0.PaidPreparation
