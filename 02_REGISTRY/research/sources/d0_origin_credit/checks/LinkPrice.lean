import PathPolicy

/-!
A uniform strict gain when 27 more names are required after a nonempty
order. Integer bounds only. The prepared units remain inside the same fee.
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

private theorem growth (s : Zone) :
    ∀ n, 4 ≤ n → (143*10^34)*entries n s ≤ entries (27+n) s ∧
      entries (27+n) s ≤ (15*10^35)*entries n s := by
  apply D0.Shared.propagate
  · cases s <;> decide +kernel
  · cases s <;> decide +kernel
  · cases s <;> decide +kernel
  intro j a b
  rw [← add_assoc] at b
  rw [← add_assoc,step_three j s,step_three (27+j) s]
  rw [Nat.mul_add,Nat.mul_add (15*10^35)]
  constructor <;> omega

private theorem ratio (j : ℕ) (le : 12 ≤ j) :
    Nat.fib (j+346+2) ≤ (143*10^34)^2*Nat.fib (j+2) ∧
      (15*10^35)^2*Nat.fib (j+3) ≤ Nat.fib (j+347+3) := by
  obtain ⟨j,rfl⟩ := Nat.exists_eq_add_of_le le
  clear le
  induction j using Nat.twoStepInduction with
  | zero => decide +kernel
  | one => decide +kernel
  | more i a b =>
    have two (n : ℕ) : Nat.fib (12+(i+2)+n) =
        Nat.fib (12+i+n) + Nat.fib (12+(i+1)+n) := by
      rw [show 12+(i+2)+n=12+i+n+2 by omega, Nat.fib_add_two,
        show 12+(i+1)+n=12+i+n+1 by omega]
    simp only [add_assoc (12+i) 346,add_assoc (12+i) 347,
      add_assoc (12+(i+1)) 346,add_assoc (12+(i+1)) 347,
      add_assoc (12+(i+2)) 346,add_assoc (12+(i+2)) 347,two,Nat.mul_add] at a b ⊢
    exact ⟨add_le_add a.1 b.1,add_le_add a.2 b.2⟩

theorem price_test (s : Zone) (i j : ℕ)
    (h : Nat.fib (j+2) < (entries i s)^2 ∧ (entries i s)^2 ≤ Nat.fib (j+3)) :
    joint s i = j := by
  simp only [pow_two] at h
  exact le_antisymm (at_most h.2) (from_shortage h.1)

theorem twenty_seven (s : Zone) : joint s 27 = 345 := by
  apply price_test
  cases s <;> decide +kernel

theorem premium (s : Zone) (n : ℕ) (pos : 0 < n) :
    joint s n + 346 ≤ joint s (n+27) ∧ joint s (n+27) ≤ joint s n + 347 := by
  by_cases small : n ≤ 3
  · have c : ∀ v ∈ ({1,2,3} : Finset ℕ), ∀ t : Zone,
        Nat.fib ((if v=1 then 12 else if v=2 then 25 else
          (match t with | .c => 37 | _ => 38))+2) < (entries v t)^2 ∧
        (entries v t)^2 ≤ Nat.fib ((if v=1 then 12 else if v=2 then 25 else
          (match t with | .c => 37 | _ => 38))+3) := by
      simp only [Finset.mem_insert,Finset.mem_singleton]
      rintro v (rfl|rfl|rfl) t <;> cases t <;> decide +kernel
    have e := price_test _ _ _ (c n (by simp; omega) s)
    rw [e]
    refine ⟨from_shortage ?_,at_most ?_⟩ <;>
      interval_cases n <;> cases s <;> decide +kernel
  have g := growth s n (by omega)
  rw [add_comm 27] at g
  have r := ratio _ (twelve pos (s,s))
  have q := Nat.pow_le_pow_left g.1 2
  have h := Nat.pow_le_pow_left g.2 2
  rw [mul_pow] at q h
  have u : Nat.fib (joint s n + 2) < (entries n s)^2 := by
    rw [pow_two]
    exact D0.Shared.shortage pos (s,s)
  have v : (entries n s)^2 ≤ Nat.fib (joint s n + 3) := by
    rw [pow_two]
    exact covers (s,s) n
  have lo := lt_of_le_of_lt r.1 ((Nat.mul_lt_mul_of_pos_left u
    (show 0 < (143*10^34)^2 by decide)).trans_le q)
  have hi := h.trans ((Nat.mul_le_mul_left _ v).trans r.2)
  rw [pow_two] at lo hi
  exact ⟨from_shortage lo,at_most hi⟩

#print axioms D0.Origin.Path.price_test
#print axioms D0.Origin.Path.twenty_seven
#print axioms D0.Origin.Path.premium
end D0.Origin.Path
