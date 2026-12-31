import SerialLaw

/-!
An adaptive covering of one observed path. The last confirmed block may
pass the target. We use the price floor on its tail exactly once.
-/
noncomputable section
namespace D0.Origin.Path
open D0.ScenePrice D0.Stationary D0.Far D0.Bias D0.JointTest D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open Filter
open scoped Classical Topology

variable {R C : ℝ} {i n M : ℕ} {X : ℕ → ℝ}

/-- Follow confirmations until the first crossing, with no bound on
the number of earlier restarts. -/
theorem cross (go : ∀ i < n, ∃ m : ℕ, 0 < m ∧ m ≤ M ∧ X (i+m) ≤ X i) :
    ∃ j, n ≤ j ∧ j ≤ n+M ∧ X j ≤ X 0 := by
  have reach (k i : ℕ) (hi : i ≤ n+M) (budget : n ≤ i+k) :
      ∃ j, n ≤ j ∧ j ≤ n+M ∧ X j ≤ X i := by
    induction k generalizing i with
    | zero => exact ⟨i,by omega,hi,le_rfl⟩
    | succ k ih =>
      by_cases done : n ≤ i
      · exact ⟨i,done,hi,le_rfl⟩
      obtain ⟨m,pos,bnd,less⟩ := go i (by omega)
      obtain ⟨j,a,b,c⟩ := ih (i+m) (by omega) (by omega)
      exact ⟨j,a,b,c.trans less⟩
  exact reach n 0 (Nat.zero_le _) (by omega)

/-- The lower bound on unobserved remainders prevents artificial
savings obtained from a date far beyond the target. -/
theorem cover (hC : 0 ≤ C) (tail : ∀ i j, i ≤ j → X i ≤ X j + R)
    (go : ∀ i < n, ∃ m : ℕ, 0 < m ∧ m ≤ M ∧ X (i+m) ≤ X i + C*m) :
    X n ≤ X 0 + C*((n:ℝ)+M) + R := by
  have step (i) (hi : i < n) :
      ∃ m : ℕ, 0 < m ∧ m ≤ M ∧ X (i+m)-C*(i+m:ℕ) ≤ X i-C*i := by
    obtain ⟨m,pos,bnd,less⟩ := go i hi
    refine ⟨m,pos,bnd,?_⟩
    push_cast
    linarith
  obtain ⟨j,low,high,pay⟩ := cross (X:=fun i => X i-C*i) step
  have bound : (j:ℝ) ≤ (n:ℝ)+M := by exact_mod_cast high
  rw [Nat.cast_zero,mul_zero,sub_zero] at pay
  linarith [tail n j low,mul_le_mul_of_nonneg_left bound hC]

#print axioms D0.Origin.Path.cross
#print axioms D0.Origin.Path.cover
end D0.Origin.Path
