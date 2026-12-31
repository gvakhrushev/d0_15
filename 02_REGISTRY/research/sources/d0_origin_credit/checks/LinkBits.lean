import LinkLaw

/-!
At most three adaptive yes/no questions suffice. No numerical quote,
clock reading or search over prices is required by the observer.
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

private def cap : ℕ := 325*10^35

private theorem entry28 (s : Zone) : ∀ n, 0 < n → entries (n+28) s ≤ cap*entries n s := by
  intro n
  induction n using Nat.strong_induction_on with
  | h n ih =>
    intro pos
    by_cases small : n ≤ 3
    · interval_cases n <;> cases s <;> decide +kernel
    obtain ⟨n,rfl⟩ := Nat.exists_eq_add_of_le' (show 3 ≤ n by omega)
    have u := ih n (by omega) (by omega)
    have v := ih (n+1) (by omega) (by omega)
    rw [show n+3+28 = n+28+3 by omega,step_three n s,step_three (n+28) s]
    rw [show n+1+28 = n+28+1 by omega] at v
    rw [show cap*(359*entries (n+1) s+2574*entries n s) =
        359*(cap*entries (n+1) s) + 2574*(cap*entries n s) by ring]
    omega

private theorem fib28 : ∀ j, 15 ≤ j → cap^2*Nat.fib j ≤ Nat.fib (j+359) := by
  intro j le
  obtain ⟨i,rfl⟩ := Nat.exists_eq_add_of_le le
  clear le
  induction i using Nat.twoStepInduction with
  | zero => decide +kernel
  | one => decide +kernel
  | more i b c =>
    rw [← add_assoc] at c
    rw [← add_assoc,show 15+i+2+359=15+i+359+2 by omega,
      Nat.fib_add_two,Nat.fib_add_two (n:=15+i+359),Nat.mul_add]
    rw [show 15+i+1+359 = 15+i+359+1 by omega] at c
    exact add_le_add b c

theorem fee_cap (s : Zone) (n : ℕ) : joint s (n+28) ≤ joint s n + 359 := by
  rcases Nat.eq_zero_or_pos n with rfl|pos
  · apply D0.Shared.at_most
    simp only [D0.Shared.empty,Nat.zero_add]
    cases s <;> decide +kernel
  have grow := Nat.pow_le_pow_left (entry28 s n pos) 2
  rw [mul_pow] at grow
  have old : (entries n s)^2 ≤ Nat.fib (joint s n+3) := by
    rw [pow_two]; exact covers (s,s) n
  have enough := fib28 (joint s n+3) (by have h : 12 ≤ joint s n := twelve pos _; omega)
  have use := grow.trans ((Nat.mul_le_mul_left _ old).trans enough)
  rw [show joint s n+3+359 = joint s n+359+3 by omega,pow_two] at use
  exact D0.Shared.at_most use

def checkSurplus (x : Run D Ω) (v : Ω) (i : ℕ) : Prop :=
  if admits x v i 1 12 ∧ ¬ admits x v i 28 358 then admits x v (i+1) 27 346
  else admits x v (i+1) 27 345

variable (fund : Funded y f)
include fund

theorem two_levels (i : ℕ) :
    let a := account fund
    (a.quote i 1 () = 12 ∧ a.quote i 28 () = 358) ∨
    (a.quote i 1 () = 12 ∧ a.quote i 28 () = 359) ∨
    (a.quote i 1 () = 13 ∧ a.quote i 28 () = 359) := by
  obtain ⟨t,le,eq⟩ := inherited_charge fund i 28
  have bound := fee_cap (y t).1 (i-t)
  have old : f t+joint (y t).1 (i-t) ≤ f i := fund.old i t le
  have lo := inherited_bound fund (le_refl i) 1
  rw [Nat.sub_self,zero_add] at lo
  have minFee : 12 ≤ joint (y i).1 1 := twelve (by decide) _
  have gap := (from_27 fund i).1
  dsimp only
  omega

theorem three_reads (i : ℕ) :
    checkSurplus (account fund) () i ↔ ¬ (account fund).HasRun () i 1 := by
  rw [← (fixed_test fund i).2.1]
  unfold checkSurplus
  simp only [budget]
  have levels := two_levels fund i
  dsimp only at levels
  split <;> omega

#print axioms D0.Origin.Path.fee_cap
#print axioms D0.Origin.Path.two_levels
#print axioms D0.Origin.Path.three_reads
end D0.Origin.Path
