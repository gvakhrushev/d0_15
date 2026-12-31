import LinkPrice

/-!
A shorter test is possible when the public destination is known.
The same argument will also show why shorter tests can miss a tick.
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

open Serial
variable {R : Type} {emit : R → List Bool} {A : Stream d ℕ} {work : Expenses ℕ}

variable {F : ∀ d : ℕ, D0.Bias.Stream d ℕ} {s : Zone} {g q : ℕ}

open D0.Meter
variable {y : ℕ → Vertex} {f g : ℕ → ℕ}
open D0.Foundation.M1ClassAdmissibility
variable {b₀ a₀ : Run device Unit} {H U : ℕ → ℕ}
variable {S : Type} {σ : ℕ → S} {a l t₀ : ℕ}
open D0.Shared

def look : Zone → ℕ
  | .a => 27
  | .b => 4
  | .c => 3

private theorem entry_low (s : Zone) (m a : ℕ)
    (base : ∀ n, 0 < n → n ≤ 3 → a*entries n s ≤ entries (n+m) s) :
    ∀ n, 0 < n → a*entries n s ≤ entries (n+m) s := by
  intro n
  induction n using Nat.strong_induction_on with
  | h n ih =>
    intro pos
    by_cases small : n ≤ 3
    · exact base n pos small
    obtain ⟨n,rfl⟩ := Nat.exists_eq_add_of_le' (show 3 ≤ n by omega)
    have u := ih n (by omega) (by omega)
    have v := ih (n+1) (by omega) (by omega)
    rw [show n+3+m = n+m+3 by omega,step_three n s,step_three (n+m) s]
    rw [show n+1+m = n+m+1 by omega] at v
    calc
      _ = 359*(a*entries (n+1) s) + 2574*(a*entries n s) := by ring
      _ ≤ _ := by omega

private theorem fib_low (m a : ℕ)
    (u : Nat.fib (14+m) ≤ a^2*Nat.fib 14)
    (v : Nat.fib (15+m) ≤ a^2*Nat.fib 15) :
    ∀ j, 14 ≤ j → Nat.fib (j+m) ≤ a^2*Nat.fib j := by
  intro j le
  obtain ⟨i,rfl⟩ := Nat.exists_eq_add_of_le le
  clear le
  induction i using Nat.twoStepInduction with
  | zero => exact u
  | one => exact v
  | more i b c =>
    rw [← add_assoc] at c
    rw [← add_assoc,show 14+i+2+m=14+i+m+2 by omega,
      Nat.fib_add_two,Nat.fib_add_two (n:=14+i),Nat.mul_add]
    rw [show 14+i+1+m = 14+i+m+1 by omega] at c
    exact add_le_add b c

private theorem strict_low (s : Zone) (m a b : ℕ)
    (base : ∀ n, 0 < n → n ≤ 3 → a*entries n s ≤ entries (n+m) s)
    (u : Nat.fib (14+b) ≤ a^2*Nat.fib 14)
    (v : Nat.fib (15+b) ≤ a^2*Nat.fib 15) (pos : 0 < a) {n : ℕ} (hn : 0 < n) :
    joint s n + b ≤ joint s (n+m) := by
  have hi := Nat.pow_le_pow_left (entry_low s m a base n hn) 2
  rw [mul_pow] at hi
  have lo := fib_low b a u v (joint s n+2)
    (by have h : 12 ≤ joint s n := twelve hn _; omega)
  have q : Nat.fib (joint s n + 2) < (entries n s)^2 := by
    rw [pow_two]; exact D0.Shared.shortage hn _
  have h := lt_of_le_of_lt lo ((Nat.mul_lt_mul_of_pos_left q (pow_pos pos 2)).trans_le hi)
  rw [show joint s n+2+b = joint s n+b+2 by omega,pow_two] at h
  exact from_shortage h

theorem destination (s u : Zone) (n : ℕ) (hn : 0 < n) :
    joint s n + joint u (look u) < joint s (n+look u) := by
  cases u with
  | a =>
    rw [look,twenty_seven]
    exact (premium s n hn).1
  | b =>
    rw [look,price_test .b 4 50 (by decide +kernel)]
    apply strict_low s 4 220000 51 _ (by decide +kernel) (by decide +kernel) (by decide) hn
    intro i lo hi
    interval_cases i <;> cases s <;> decide +kernel
  | c =>
    rw [look,price_test .c 3 37 (by decide +kernel)]
    apply strict_low s 3 10000 38 _ (by decide +kernel) (by decide +kernel) (by decide) hn
    intro i lo hi
    interval_cases i <;> cases s <;> decide +kernel

#print axioms D0.Origin.Path.destination
end D0.Origin.Path
