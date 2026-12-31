import LinkReadout
import LinkDelay
import PathSlip

/-!
Two legal histories with the same names. The first fifteen moves are
identical. Allow one extra tick on move sixteen, followed by the cheapest
continuation at every horizon from the altered state.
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

def advanceOne (n : ℕ) : ℕ := joint .a n + if n ≤ 15 then 0 else 1

theorem advance_ok (base : Funded y (joint .a)) : Funded y advanceOne := by
  refine ⟨base.edge,by simp [advanceOne,D0.Shared.joint],?_⟩
  intro j t le
  have old := base.old j t le
  unfold advanceOne
  split_ifs <;> omega

theorem quoted_equal (a : Funded y f) (b : Funded y g) (i : ℕ)
    (same : ∀ j ≤ i, f j = g j) (n : ℕ) :
    (account a).quote i n () = (account b).quote i n () := by
  have eq : ∀ t, (account a).possible i n () t ↔ (account b).possible i n () t := by
    intro t
    unfold Run.possible
    rw [preserved a b same]
    rfl
  apply le_antisymm
  · exact (budget (x:=account a) (v:=()) (i:=i) (n:=n)).mp
      ⟨_,le_rfl,(eq _).mpr ((account b).quoted _ _ _)⟩
  exact (budget (x:=account b) (v:=()) (i:=i) (n:=n)).mp
    ⟨_,le_rfl,(eq _).mp ((account a).quoted _ _ _)⟩

def through15 (f : ℕ → ℕ) := ∀ j ≤ 15, f j = joint .a j

theorem clean15 (f : ℕ → ℕ) (stage : through15 f) (base : Funded y (joint .a))
    (first : (y 0).1 = .a) (a : Funded y f) (n : ℕ) :
    joint .a 15 + (account a).quote 15 n () = joint .a (15+n) := by
  rw [quoted_equal a base _ stage]
  have exactA := (policy base 15 n).mp (exact_at base 15 n (by rw [first]))
  rw [quote_nat base,← exactA]

theorem first_failure (a : Funded y f) (base : Funded y (joint .a)) (first : (y 0).1 = .a)
    (stage : through15 f) (pay : f 16 = joint .a 16+1) :
    ¬ (account a).HasRun () 15 1 := by
  have old := clean15 f stage base first a 1
  have fee := quote_nat a 15 1
  rw [stage _ le_rfl] at fee
  rw [policy]
  norm_num only at fee old ⊢
  omega

theorem delay (a : Funded y f) (base : Funded y (joint .a)) (first : (y 0).1 = .a)
    (stage : through15 f) {n : ℕ} (early : n < look (y 16).1) :
    combines (account a) () 15 n ∧ (account a).quote 16 n () = joint (y 16).1 n := by
  have fees := clean15 f stage base first a (n+1)
  rw [show 15+(n+1)=16+n by omega,hidden_before _ _ early] at fees
  have cost := clean15 f stage base first a 1
  change _ = joint .a 16 at cost
  have eq : (account a).quote 15 (n+1) () = (account a).quote 15 1 () + joint (y 16).1 n :=
    by omega
  have spent := paid_nat a 15
  have low := quote_nat a 15 1
  have ok := never_more a 15 16
  have update := bill_update a 15 n
  dsimp only at update
  norm_num only at spent low update
  exact ⟨(combines_at a 15 n).mpr (Or.inr eq.le),by omega⟩

theorem common_lists (a : Funded y f) (base : Funded y (joint .a)) (first : (y 0).1 = .a)
    (stage : through15 f) (w : List Move) (early : w.length < look (y 16).1) :
    sameList ((account a).here 16 ()) ((account base).here 16 ()) w := by
  apply all_lists a base _ _ w early
  intro n le
  exact (delay a base first stage le).2.trans
    (delay base base first (fun _ _ => rfl) le).2.symm

#print axioms D0.Origin.Path.advance_ok
#print axioms D0.Origin.Path.quoted_equal
#print axioms D0.Origin.Path.clean15
#print axioms D0.Origin.Path.first_failure
#print axioms D0.Origin.Path.delay
#print axioms D0.Origin.Path.common_lists
end D0.Origin.Path
