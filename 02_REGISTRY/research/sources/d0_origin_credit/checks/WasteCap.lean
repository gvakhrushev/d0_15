import LinkLaw

/-!
An integer upper bound on the cost of every further query. Only one
pair of opening ticks appears. No asymptotic or measured constants.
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

private theorem split_mass (t : Zone) (m : ℕ) (pos : 0 < m) (l : ℕ) (hl : 0 < l) :
    ∀ s : Zone, 43*entries (l+m) s ≤ 50*(entries l s*entries m t) := by
  induction l with
  | zero => omega
  | succ i ih =>
    intro s
    by_cases same : i=0 ∧ m=1
    · obtain ⟨rfl,rfl⟩ := same
      cases t <;> cases s <;> decide +kernel
    have prev (u : Zone) : 43*entries (i+m) u ≤ 50*(entries i u*entries m t) := by
      rcases Nat.eq_zero_or_pos i with rfl|early
      · have h := comparable u t m (by omega)
        rw [zero_add,show entries 0 u = 1 by cases u <;> rfl,one_mul]
        exact h
      exact ih early u
    have a := prev .a
    have b := prev .b
    have c := prev .c
    rw [Nat.succ_add]
    cases s <;> simp only [next_a,next_b,next_c,add_mul,mul_assoc] <;> omega

private theorem fib35 (j : ℕ) (le : 2 ≤ j) :
    3*Nat.fib (j+3) ≤ 5*Nat.fib (j+2) := by
  obtain ⟨i,rfl⟩ := Nat.exists_eq_add_of_le le
  clear le
  induction i using Nat.twoStepInduction with
  | zero => decide
  | one => decide
  | more i a b =>
    have step (n : ℕ) : Nat.fib (2+(i+2)+n) =
        Nat.fib (2+i+n) + Nat.fib (2+(i+1)+n) := by
      rw [show 2+(i+2)+n=2+i+n+2 by omega,Nat.fib_add_two,
        show 2+(i+1)+n=2+i+n+1 by omega]
    rw [step 3,step 2,Nat.mul_add,Nat.mul_add]
    exact add_le_add a b

private theorem cover_product {x y : ℕ} (a : 2 ≤ x) (b : 2 ≤ y) :
    2500*(Nat.fib (x+3)*Nat.fib (y+3)) ≤ 1849*Nat.fib (x+y+5) := by
  have h := Nat.mul_le_mul (fib35 x a) (fib35 y b)
  rw [mul_mul_mul_comm 3 _ 3,mul_mul_mul_comm 5 _ 5] at h
  rw [show x+y+5 = x+2+(y+2)+1 by omega,Nat.fib_add (x+2) (y+2)]
  rw [show x+2+1=x+3 by omega,show y+2+1=y+3 by omega]
  omega

theorem two_more (s t : Zone) {l : ℕ} (hl : 0 < l) (n : ℕ) :
    joint s (l+n) ≤ joint s l + joint t n + 2 := by
  rcases Nat.eq_zero_or_pos n with rfl|pos
  · simp [D0.Shared.joint]
  have len := Nat.pow_le_pow_left (split_mass t n pos l hl s) 2
  simp only [mul_pow] at len
  have upper (v : Zone) (m : ℕ) : (entries m v)^2 ≤ Nat.fib (joint v m+3) := by
    rw [pow_two]; exact covers (v,v) m
  have hi := Nat.mul_le_mul (upper s l) (upper t n)
  have cap := cover_product (x:=joint s l) (y:=joint t n)
    (le_trans (by decide) (twelve hl _)) (le_trans (by decide) (twelve pos _))
  apply D0.Shared.at_most
  change entries (l+n) s * entries (l+n) s ≤ Nat.fib (joint s l + joint t n + 5)
  rw [← pow_two]
  omega

theorem room_for_two (fund : Funded y f) (i n : ℕ) (u : Zone) :
    (account fund).quote i (n+1) () ≤ (account fund).quote i 1 () + joint u n + 2 := by
  obtain ⟨t,le,eq⟩ := inherited_charge fund i (n+1)
  rw [show i-t+(n+1) = i-t+1+n by omega] at eq
  have old := inherited_bound fund le 1
  have cap := two_more (y t).1 u (show 0 < i-t+1 by omega) n
  omega

#print axioms D0.Origin.Path.two_more
#print axioms D0.Origin.Path.room_for_two
end D0.Origin.Path
