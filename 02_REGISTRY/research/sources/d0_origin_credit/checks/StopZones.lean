import StopBill

/-!
The fresh prices have a fixed weak order and differ by at most one
tick. Hence a single probe can expose the largest useful advance
for all possible destinations of the next move simultaneously.
-/
noncomputable section
namespace D0.Origin.Path
open D0.ScenePrice D0.Stationary D0.Far Filter
open scoped Classical Topology

variable {p r k x y : ℝ} {s t : Zone} {l j n b : ℕ}

open D0.Shared

private theorem order_counts (n : ℕ) :
    entries n .c ≤ entries n .b ∧ entries n .b ≤ entries n .a := by
  by_cases short : n < 2
  · interval_cases n <;> decide +kernel
  suffices ∀ n, 2 ≤ n → entries n .c ≤ entries n .b ∧ entries n .b ≤ entries n .a
    from this n (by omega)
  apply D0.ScenePrice.three
  · decide +kernel
  · decide +kernel
  · decide +kernel
  intro n _ old next
  rw [step_three,step_three n .b,step_three n .a]
  omega

theorem tiers (n : ℕ) : joint .c n ≤ joint .b n ∧ joint .b n ≤ joint .a n := by
  have monotone (s t : Zone) (le : entries n s ≤ entries n t) : joint s n ≤ joint t n :=
    D0.Shared.at_most ((Nat.mul_le_mul le le).trans (D0.Shared.covers (t,t) n))
  exact ⟨monotone _ _ (order_counts n).1,monotone _ _ (order_counts n).2⟩

theorem one_apart (s t : Zone) (n : ℕ) : joint s n ≤ joint t n + 1 := by
  by_cases early : n < 2
  · interval_cases n
    · simp [D0.Shared.joint]
    rw [price_test s 1 12 (by cases s <;> decide +kernel),
      price_test t 1 12 (by cases t <;> decide +kernel)]
    decide
  have mass := Nat.pow_le_pow_left (comparable s t n (by omega)) 2
  simp only [mul_pow] at mass
  have upper : (entries n t)^2 ≤ Nat.fib (joint t n+3) := by
    rw [pow_two]; exact covers (t,t) n
  have bigger (j : ℕ) : 3*Nat.fib (j+3) ≤ 2*Nat.fib (j+1+3) := by
    have b : Nat.fib (j+3) ≤ 2*Nat.fib (j+2) := by
      have low := Nat.fib_mono (show j+1 ≤ j+2 by omega)
      rw [show j+3=j+1+2 by omega,Nat.fib_add_two (n:=j+1),show j+1+1=j+2 by omega]
      omega
    rw [show j+1+3=j+2+2 by omega,Nat.fib_add_two (n:=j+2),show j+2+1=j+3 by omega]
    omega
  have more := bigger (joint t n)
  apply D0.Shared.at_most
  change entries n s * entries n s ≤ Nat.fib (joint t n+1+3)
  rw [← pow_two]
  omega

#print axioms D0.Origin.Path.tiers
#print axioms D0.Origin.Path.one_apart
end D0.Origin.Path
