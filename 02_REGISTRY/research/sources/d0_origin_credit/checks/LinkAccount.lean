import LinkBudget

/-!
Update the quotes at the old full state, preserving every past cut.
The same formula measures how much an unqualified joint report can fail by.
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
variable (fund : Funded y f)
include fund

theorem total_paid (i n : ℕ) :
    f i + (account fund).quote i n () = D0.Shared.total f (pairOf y) i n :=
  (quote_nat fund _ _).trans (future fund i n)

theorem inherited_charge (i n : ℕ) :
    ∃ t ≤ i, f i + (account fund).quote i n () =
      f t + joint (y t).1 (i-t+n) := by
  rw [total_paid]
  exact tight _ _ _ _

theorem inherited_bound {i t : ℕ} (le : t ≤ i) (n : ℕ) :
    f t + joint (y t).1 (i-t+n) ≤ f i + (account fund).quote i n () := by
  rw [total_paid]
  exact posted f (pairOf y) i le n

theorem bill_update (i n : ℕ) :
    let a := account fund
    a.spent i () + a.quote (i+1) n () =
      max (a.quote i (n+1) ()) (a.spent i () + joint (y (i+1)).1 n) := by
  intro a
  have spent : f i + a.spent i () = f (i+1) := paid_nat fund i
  apply le_antisymm
  · obtain ⟨t,le,eq⟩ := inherited_charge fund (i+1) n
    change f (i+1) + a.quote (i+1) n () = _ at eq
    by_cases old : t ≤ i
    · have prior := inherited_bound fund old (n+1)
      rw [show i-t+(n+1) = i+1-t+n by omega] at prior
      change _ ≤ f i + a.quote i (n+1) () at prior
      omega
    have last : t=i+1 := by omega
    rw [last,Nat.sub_self,zero_add] at eq
    omega
  apply max_le (a.join i n ())
  have last := inherited_bound fund (le_refl (i+1)) n
  rw [Nat.sub_self,zero_add] at last
  exact Nat.add_le_add_left (Nat.le_of_add_le_add_left last) _

theorem premium_at (i n : ℕ)
    (test : ∀ (s : Zone) l, 0 < l →
      joint s l + joint (y (i+1)).1 n < joint s (l+n)) :
    (account fund).quote i 1 () + joint (y (i+1)).1 n < (account fund).quote i (n+1) () := by
  obtain ⟨t,le,eq⟩ := inherited_charge fund i 1
  have lower := inherited_bound fund le (n+1)
  rw [show i-t+(n+1) = i-t+1+n by omega] at lower
  have diff := test (y t).1 (i-t+1) (by omega)
  omega

theorem from_27 (i : ℕ) :
    let a := account fund
    a.quote i 1 () + 346 ≤ a.quote i 28 () ∧ a.quote i 28 () ≤ a.quote i 1 () + 347 := by
  dsimp only
  constructor
  · have lower := premium_at fund i 27 (fun s l pos => by
      rw [twenty_seven]; exact (premium s l pos).1)
    rw [twenty_seven] at lower
    exact lower
  obtain ⟨t,le,eq⟩ := inherited_charge fund i 28
  rw [show i-t+28 = i-t+1+27 by omega] at eq
  have old := inherited_bound fund le 1
  have up := (premium (y t).1 (i-t+1) (by omega)).2
  omega

theorem missing_joint (i n : ℕ) :
    let a := account fund
    a.quote i (n+1) () - (a.quote i 1 () + a.quote (i+1) n ()) =
      min (a.spent i () - a.quote i 1 ())
        (a.quote i (n+1) () - (a.quote i 1 () + joint (y (i+1)).1 n)) := by
  dsimp only
  have update := bill_update fund i n
  dsimp only at update
  omega

#print axioms D0.Origin.Path.total_paid
#print axioms D0.Origin.Path.inherited_charge
#print axioms D0.Origin.Path.inherited_bound
#print axioms D0.Origin.Path.bill_update
#print axioms D0.Origin.Path.premium_at
#print axioms D0.Origin.Path.from_27
#print axioms D0.Origin.Path.missing_joint
end D0.Origin.Path
