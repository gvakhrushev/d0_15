import StopProof
import WasteInfo

/-!
A check on the actual retained ledger. At every stage the verifier
tests one new price and six integer comparisons per old cut. Either a
failure at a finite horizon or a finite uniform certificate is reached.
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

def shiftOK (y : ℕ → Vertex) (f : ℕ → ℕ) (u : Zone) (i b n : ℕ) :=
  ∀ t ≤ i, upperReceipt (y t).1 u (i-t+1) (f i+b-f t) n

theorem later_bound {l j n m : ℕ} {s u : Zone} (yes : upperReceipt s u l j n)
    (le : n ≤ m) : upperReceipt s u l j m := by
  exact ⟨fun a _ => upper_safe yes a,fun i _ q _ =>
    large_table yes.2 _ _ (le.trans (Nat.le_add_right m i)) (le.trans (Nat.le_add_right m q))⟩

variable (fund : Funded y f)
include fund

theorem cap_by_futures (i b : ℕ) :
    saturation fund i ≤ b ↔
      ∀ n, (account fund).quote i (n+1) () ≤ b+joint (y (i+1)).1 n := by
  constructor
  · exact fun le n => (saturated fund i n).trans (Nat.add_le_add_right le _)
  intro h
  obtain ⟨n,eq⟩ := reaches fund i
  exact Nat.le_of_add_le_add_right (eq.symm.trans_le (h n))

theorem cap_by_starts (u : Zone) (i b : ℕ) :
    (∀ n, (account fund).quote i (n+1) () ≤ b+joint u n) ↔ ∀ t ≤ i,
      capped (y t).1 u (i-t+1) (f i+b-f t) := by
  constructor
  · intro yes t le n
    have bound := inherited_bound fund le (n+1)
    rw [show i-t+(n+1)=i-t+1+n by omega] at bound
    specialize yes n
    omega
  intro yes n
  obtain ⟨t,le,hit⟩ := inherited_charge fund i (n+1)
  rw [show i-t+(n+1)=i-t+1+n by omega] at hit
  have paid := fund.old i t le
  specialize yes t le n
  omega

theorem finite_test (u : Zone) (i b : ℕ) :
    (∀ n, (account fund).quote i (n+1) () ≤ b+joint u n) ↔ ∃ n, shiftOK y f u i b n := by
  rw [cap_by_starts]
  constructor
  · intro yes
    have each (t : ℕ) (le : t ≤ i) :=
      (decidable_bound _ _ _ _ (show 0 < i-t+1 by omega)).mp (yes t le)
    suffices all : ∀ j ≤ i, ∃ n, ∀ t ≤ j,
        upperReceipt (y t).1 u (i-t+1) (f i+b-f t) n from all i le_rfl
    intro j le
    induction j with
    | zero =>
      obtain ⟨n,ok⟩ := each 0 le
      exact ⟨n,fun t lt => by rw [Nat.eq_zero_of_le_zero lt]; exact ok⟩
    | succ j ih =>
      obtain ⟨n,old⟩ := ih (by omega)
      obtain ⟨m,last⟩ := each _ le
      refine ⟨max n m,fun t low => ?_⟩
      rcases low.eq_or_lt with rfl|earlier
      · exact later_bound last (le_max_right _ _)
      exact later_bound (old t (by omega)) (le_max_left _ _)
  rintro ⟨n,yes⟩ t le
  exact upper_safe (yes t le)

theorem decision (u : Zone) (i b : ℕ) :
    ∃ n, shiftOK y f u i b n ∨ b+joint u n < (account fund).quote i (n+1) () := by
  by_cases ok : ∀ n, (account fund).quote i (n+1) () ≤ b+joint u n
  · obtain ⟨n,hi⟩ := (finite_test fund u i b).mp ok
    exact ⟨n,Or.inl hi⟩
  push Not at ok
  obtain ⟨n,high⟩ := ok
  exact ⟨n,Or.inr high⟩

theorem certify_debit (i b : ℕ) :
    reduced fund i = b ↔
      (∃ n, (account fund).quote i (n+1) () = b + (account fund).quote (i+1) n ()) ∧
      ((account fund).spent i () ≤ b ∨ ∃ n, shiftOK y f (y (i+1)).1 i b n) := by
  rw [← finite_test fund (y (i+1)).1 i b,← cap_by_futures fund i b]
  constructor
  · intro eq
    rw [← eq]
    exact ⟨price_witness fund i,by unfold reduced; omega⟩
  rintro ⟨⟨n,eq⟩,hi⟩
  have low := (enough fund i).2.2 n
  have upper : reduced fund i ≤ b := by unfold reduced; omega
  omega

#print axioms D0.Origin.Path.later_bound
#print axioms D0.Origin.Path.cap_by_futures
#print axioms D0.Origin.Path.cap_by_starts
#print axioms D0.Origin.Path.finite_test
#print axioms D0.Origin.Path.decision
#print axioms D0.Origin.Path.certify_debit
end D0.Origin.Path
