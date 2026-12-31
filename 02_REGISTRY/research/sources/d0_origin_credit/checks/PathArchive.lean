import PathPreserve
import PathGenerate

/-!
Independent comparison, with the issuing line and the entire paid
list still distinguishable. The observable totals can differ. The
catalogue variable does not participate in their computation.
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

abbrev LedgerEntry := Bool × List Move

def archive : VerificationProtocol where
  State := LedgerEntry
  Record := LedgerEntry
  Line := Bool
  Catalogue := ℕ
  record := id
  compare := fun _ _ x y => decide (x ≠ y)

theorem checks : VerificationContract archive := by
  refine ⟨⟨⟨(true,[]),(false,[]),?_⟩⟩,inferInstanceAs (Nontrivial Bool),⟨(0:ℕ)⟩,?_⟩
  · intro eq
    exact (by decide : true ≠ false) (congrArg (fun x : LedgerEntry => x.1) eq)
  intros; rfl

theorem independent_lines : ∀ l, M1ClassAdmissible (verificationCatalogueSystem archive) l :=
  m1_as_verifiability_necessity checks

theorem origin_saved (line line' : Bool) (moves other : List Move) :
    archive.record (line,moves) = archive.record (line',other) ↔
      line = line' ∧ moves = other := by simp [archive]

theorem replay_saving (ok : improves b₀ a₀ F U) (start : U i = 0) (n : ℕ) :
    makes b₀ () i n (a₀.priceAt () i n) ∧
    b₀.priceAt () i n = a₀.priceAt () i n + (U (i+n):ℝ) := by
  obtain ⟨go,_,_,_,_,cost,past,_⟩ := ok
  constructor
  · unfold makes
    rw [go,past i start]
    exact paid a₀ () i n
  simpa only [start,Nat.sub_zero] using cost i n

theorem separates (V : VerificationContract P) (l : P.Line) (c : P.Catalogue)
    (a b : P.State) (ne : a ≠ b) : P.compare l c (P.record a) (P.record b) = true := by
  rw [V.correct,decide_eq_true ne]

theorem distinguishes (ok : improves b₀ a₀ F U) (start : U i = 0) (less : 0 < U (i+n)) :
    ¬ b₀.HasRun () i n ∧
    ∀ line cat tag, archive.compare line cat
      (archive.record (tag,b₀.prefixAt i n ())) (archive.record (tag,a₀.prefixAt i n ())) = true := by
  obtain ⟨can,fee⟩ := replay_saving ok start n
  have gap : a₀.priceAt () i n < b₀.priceAt () i n := by
    rw [fee]
    exact lt_add_of_pos_right _ (by positivity)
  constructor
  · intro optimal
    rw [correct_price optimal] at gap
    exact gap.not_ge (least can)
  intro line cat tag
  apply separates checks
  intro eq
  have same := congrArg (fun x : LedgerEntry => x.2) eq
  change b₀.prefixAt i n () = a₀.prefixAt i n () at same
  unfold Run.priceAt at gap
  rw [ok.2.2.2.2.2.2.1 i start,same] at gap
  exact lt_irrefl _ gap

#print axioms D0.Origin.Path.checks
#print axioms D0.Origin.Path.independent_lines
#print axioms D0.Origin.Path.origin_saved
#print axioms D0.Origin.Path.replay_saving
#print axioms D0.Origin.Path.separates
#print axioms D0.Origin.Path.distinguishes
end D0.Origin.Path
