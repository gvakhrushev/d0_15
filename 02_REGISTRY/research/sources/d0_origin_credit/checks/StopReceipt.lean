import StopBefore

/-!
A horizon selected from the current answers before execution, and
its comparison against the archive. A correct line is allowed to find
the extra payment. Its correctness cannot force the histories to agree.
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

def announced (fund : Funded y f) (i : ℕ) := Nat.find (pick_once fund i)

variable (fund : Funded y f)
include fund

theorem known_before (i : ℕ) {y' g} (other : Funded y' g)
    (same : ∀ m, (account fund).quote i m () = (account other).quote i m ()) :
    announced fund i = announced other i := by
  have e (n : ℕ) : exposes fund i n ↔ exposes other i n := by
    simp only [exposes,same]
  apply le_antisymm
  · exact Nat.find_min' (pick_once fund i) ((e _).mpr (Nat.find_spec (pick_once other i)))
  exact Nat.find_min' (pick_once other i) ((e _).mp (Nat.find_spec (pick_once fund i)))

theorem announced_tight : attains fund (announced fund) :=
  fun i => read_debit fund (Nat.find_spec (pick_once fund i))

theorem witness_execution (d n : ℕ) :
    ∃ e : ProspectiveExecution device, e.initial = (account fund).here d () ∧
      e.goal = smallRequest fund (announced fund) d (d+n) ∧
      e.chosen = (account (cut_bill fund d)).prefixAt d n () := by
  refine ⟨⟨(account fund).here d (),smallRequest fund (announced fund) d (d+n),
    (account (cut_bill fund d)).prefixAt d n (),?_,
    covers_small fund (keeps_every fund d n) _,?_⟩,rfl,rfl,rfl⟩
  · rw [at_start fund d]
    exact ((account (cut_bill fund d)).observed d n ()).1
  intro w _ hit
  have lo := compare_finite fund d n (announced_tight fund) w hit
  rw [at_start fund d]
  rwa [at_start fund d] at lo

theorem real_move (i : ℕ) :
    (account fund).step i () = [(y (i+1),(account fund).spent i ())] := by
  change [(y (i+1),f (i+1)-f i)] = _
  rw [← paid_nat fund i,Nat.add_sub_cancel_left]

theorem compared (i : ℕ) (line : archive.Line) (cat : archive.Catalogue) (tag : Bool) :
    let b := account fund
    let a := account (cut_bill fund i)
    archive.compare line cat (archive.record (tag,b.step i ())) (archive.record (tag,a.step i ())) =
      true ↔ ¬ servesRights fund i 1 := by
  have tight := Nat.find_spec (pick_once fund i)
  have b := public_clock fund i _ tight
  rw [read_debit fund tight] at b
  dsimp only
  rw [checks.correct,real_move,real_move,cut_paid,trim,if_neg (lt_irrefl i),b]
  simp only [archive,decide_eq_true_eq,ne_eq,Prod.mk.injEq,List.cons.injEq,true_and,and_true,
    Nat.add_right_cancel_iff]
  exact not_congr eq_comm

theorem comparison_law (d : ℕ) (line : archive.Line) (cat : archive.Catalogue) (tag : Bool) :
    (∀ i ≥ d, archive.compare line cat
      (archive.record (tag,(account fund).step i ()))
      (archive.record (tag,(account (cut_bill fund i)).step i ())) = false) ↔
    ∀ i ≥ d, ∀ n, servesRights fund i n := by
  rw [all_promises]
  refine forall_congr' fun i => forall_congr' fun _ => ?_
  have eq := compared fund i line cat tag
  dsimp only at eq
  rw [← Bool.not_eq_true,eq,not_not,retained_iff]
  exact ⟨fun ok => ok i le_rfl (by omega),fun h j le late => by rwa [show j=i by omega]⟩

#print axioms D0.Origin.Path.known_before
#print axioms D0.Origin.Path.announced_tight
#print axioms D0.Origin.Path.witness_execution
#print axioms D0.Origin.Path.real_move
#print axioms D0.Origin.Path.compared
#print axioms D0.Origin.Path.comparison_law
end D0.Origin.Path
