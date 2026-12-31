import PathOptimal

/-!
A successful verification can use a private state of any type, an
offered certificate, and adaptive queries to arbitrary finite portions
of the retained order. Only a successful branch has to terminate.
The anchor of a transcript may lie before the order being compared.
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


/-- Queries are relative to the anchor. The initial state can include
a proposed rival and a claimed date. The checker must validate its
claims on the accessible record. -/
inductive Question (S : Type) where
  | done
  | ask (offset length : ℕ) (resume : Item length → S)

/-- The finite positive part of an arbitrary computation. Rejection
and nontermination require no certificate. -/
inductive Accepts (F : ∀ d : ℕ, D0.Bias.Stream d ℕ) (i : ℕ)
    {S : Type} (run : S → Question S) : S → Prop where
  | stop {a} (endAt : run a = .done) : Accepts F i run a
  | more {a b q next} (ask : run a = .ask b q next)
    (tail : Accepts F i run (next (item F q (i+b)))) : Accepts F i run a

theorem shrink (rec : Record F) (le : q ≤ d) (eq : item F d i = item F d j) :
    item F q i = item F q j := by
  let a := item F q j
  refine (related rec i _ _ le a.1 a.2).mp ?_
  change OneReader.head a.1 q d (item F d i).1 (item F d i).2 = some a.2
  rw [eq]
  exact (related rec j _ _ le a.1 a.2).mpr rfl

theorem query (rec : Record F) (le : q+b ≤ d) (eq : item F d i = item F d j) :
    item F q (i+b) = item F q (j+b) := by
  have drop (b : ℕ) (i j : ℕ) (eq : item F (q+b) i = item F (q+b) j) :
      item F q (i+b) = item F q (j+b) := by
    induction b generalizing i j with
    | zero => exact eq
    | succ b ih =>
      rw [← Nat.add_assoc] at eq
      have tail := congrArg (strip (q+b)) eq
      rw [rec.next,rec.next] at tail
      rw [show i+(b+1)=i+1+b by omega,show j+(b+1)=j+1+b by omega]
      exact ih _ _ tail
  exact drop b i j (shrink rec le eq)

theorem stable (rec : Record F) {S : Type} {run : S → Question S} {a : S}
    (yes : Accepts F i run a) : ∃ q, ∀ j, item F q j = item F q i → Accepts F j run a := by
  induction yes with
  | stop endAt => exact ⟨0,fun _ _ => .stop endAt⟩
  | @more a b q next ask _ ih =>
    obtain ⟨l,go⟩ := ih
    refine ⟨max l (q+b),fun j hit => .more ask ?_⟩
    rw [query rec (le_max_right _ _) hit]
    exact go j (shrink rec (le_max_left _ _) hit)

/-- This tests the price of an actual admissible replacement. A
successful replay may use a different list at another occurrence. -/
def attested (x : Run D Ω) (v : Ω) (F : ∀ d : ℕ, D0.Bias.Stream d ℕ) (i d : ℕ) :=
  ∀ w, D.executable (x.here i v) w →
    x.goal (x.here i v) d (D.run (x.here i v) w) →
    D.totalPrice (x.here i v) w < x.priceAt v i d →
    ∃ (t j : ℕ) (S : Type) (run : S → Question S) (a : S), t+j=i ∧
      Accepts F j run a ∧ ∀ l, Accepts F l run a → cheaper x v (t+l) d

theorem readable_discount (rec : Record F) (evidence : attested x v F i d) :
    readable x v F i d := by
  rintro ⟨_,⟨w,go,win,rfl⟩,less⟩
  obtain ⟨t,j,S,run,a,start,yes,right⟩ := evidence w go win less
  obtain ⟨q,same⟩ := stable rec yes
  exact ⟨q,j,t,start,fun l hit => right l (same _ hit)⟩

#print axioms D0.Origin.Path.shrink
#print axioms D0.Origin.Path.query
#print axioms D0.Origin.Path.stable
#print axioms D0.Origin.Path.readable_discount
end D0.Origin.Path
