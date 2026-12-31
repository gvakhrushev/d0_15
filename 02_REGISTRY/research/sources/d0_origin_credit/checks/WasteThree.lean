import WasteChoice

/-!
One and the same start, with three distinct cumulative bills. The
two successive gaps are unbounded from every cut. The first refund
keeps every list. The second can lose a positive promised response.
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

variable (base : Funded y (joint s))
include base

theorem base_bound (K d n : ℕ) :
    joint s d + (account (internal_bill base K)).quote d n () ≤ joint s (d+n) := by
  obtain ⟨t,le,eq⟩ := inherited_charge (internal_bill base K) d n
  change joint s d + K*occasions s d + _ =
      joint s t + K*occasions s t + joint (y t).1 (d-t+n) at eq
  have old : joint s t + joint (y t).1 (d+n-t) ≤ joint s (d+n) :=
    base.old (d+n) t (by omega)
  rw [show d+n-t=d-t+n by omega] at old
  have hi := Nat.mul_le_mul_left K ((events s).grows le)
  omega

theorem between_tariffs (i : ℕ) :
    let fee := reduced (internal_bill base 4) i
    fromPrices s 1 (i+1) ≤ fromPrices s 1 i + fee ∧
      fromPrices s 3 i + fee ≤ fromPrices s 3 (i+1) := by
  dsimp only
  have cap := limits (internal_bill base 4) i
  have levels := two_levels (internal_bill base 4) i
  have active := internal_step base 4 i
  dsimp only at levels active
  change joint s (i+1) + 1*occasions s (i+1) ≤ joint s i + 1*occasions s i + _ ∧
    joint s i + 3*occasions s i + _ ≤ joint s (i+1) + 3*occasions s (i+1)
  unfold reduced
  omega

theorem paid_between (d n : ℕ) :
    let a := account (cut_bill (internal_bill base 4) d)
    fromPrices s 1 (d+n) ≤ fromPrices s 1 d + a.priceAt () d n ∧
      fromPrices s 3 d + a.priceAt () d n ≤ fromPrices s 3 (d+n) := by
  let fund := internal_bill base 4
  let h := cumulative (trim fund d)
  have aux (j : ℕ) (le : d ≤ j) :
      fromPrices s 1 j + h d ≤ fromPrices s 1 d + h j ∧
      fromPrices s 3 d + h j ≤ fromPrices s 3 j + h d := by
    induction j,le using Nat.le_induction with
    | base => exact ⟨le_rfl,le_rfl⟩
    | succ j le ih =>
      have go : h (j+1) = h j + reduced (internal_bill base 4) j := by
        change h j + trim fund d j = _
        rw [trim,if_neg le.not_gt]
      obtain ⟨a,b⟩ := between_tariffs base j
      rw [go]
      omega
  have both := aux (d+n) (by omega)
  dsimp only
  rw [amount]
  constructor
  · rw [← add_sub_assoc,le_sub_iff_add_le]
    exact_mod_cast both.1
  rw [← add_sub_assoc,sub_le_iff_le_add]
  exact_mod_cast both.2

theorem two_gaps (d n : ℕ) :
    let b := internal_bill base 4
    let a := account (cut_bill b d)
    let r := account (continues b d)
    let gain := (occasions s (d+n) - occasions s d:ℕ)
    r.priceAt () d n + gain ≤ a.priceAt () d n ∧
      a.priceAt () d n + gain ≤ (account b).priceAt () d n := by
  let b := internal_bill base 4
  have first : (account (continues b d)).priceAt () d n = ((account b).quote d n ():ℝ) := by
    rw [amount,bill_at,← past _ _ _ _ le_rfl]
  have pure : (joint s d:ℝ) + ((account b).quote d n ():ℝ) ≤ joint s (d+n) :=
    by exact_mod_cast base_bound base 4 d n
  obtain ⟨a,c⟩ := paid_between base d n
  dsimp only
  rw [first,amount (internal_bill base 4),Nat.cast_sub ((events s).grows (Nat.le_add_right d n))]
  have h (K j : ℕ) : (fromPrices s K j:ℝ) = joint s j + (K:ℝ)*occasions s j := by
    rw [fromPrices]; push_cast; rfl
  simp only [h,Nat.cast_ofNat,Nat.cast_one] at a c ⊢
  constructor <;> linarith

#print axioms D0.Origin.Path.base_bound
#print axioms D0.Origin.Path.between_tariffs
#print axioms D0.Origin.Path.paid_between
#print axioms D0.Origin.Path.two_gaps
end D0.Origin.Path
