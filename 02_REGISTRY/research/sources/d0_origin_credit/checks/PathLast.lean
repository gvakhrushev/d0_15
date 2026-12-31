import PathMeasure

/-!
A local operational test for the exact choice law. Reduce the money
for each old question by one tick, with no change of the fixed opening
allowance. The quantifier ranges over all realizations of the ticket.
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

def lastTick (y : ℕ → Vertex) (f : ℕ → ℕ) (i : ℕ) (a : ℝ) :=
  ∃ j ≤ i, ∀ T : Ticket (Orders (i+1-j) (y j).1 ⊕ Orders (i+1-j) (y j).1),
    T.covers (D0.Shared.question (pairOf y j) (i+1-j)) →
    (f i:ℝ)+a+1 < (f j:ℝ)+T.work

theorem binds (fund : Funded y f) (i : ℕ) :
    lastTick y f i ((account fund).priceAt () i 1) ↔
      f (i+1) = dueAt y f i (i+1) := by
  rw [amount,future fund]
  constructor
  · rintro ⟨j,early,needed⟩
    obtain ⟨T,cap,ok⟩ := (D0.Shared.packing (pairOf y j) (i+1-j)
      (D0.Shared.fee (pairOf y j) (i+1-j)+2)).mpr (D0.Shared.covers _ _)
    have large : f (i+1)+1 < f j+T.work := by
      have hi := needed T ok
      rw [show (f i:ℝ)+(f (i+1)- (f i:ℝ)) = f (i+1) by ring] at hi
      exact_mod_cast hi
    have posted := D0.Shared.posted f (pairOf y) i early 1
    rw [show i-j+1=i+1-j by omega] at posted
    have eq := never_more fund i (i+1)
    rw [future fund] at eq
    omega
  intro eq
  obtain ⟨j,early,bind⟩ := D0.Shared.tight f (pairOf y) i 1
  rw [show i-j+1=i+1-j by omega] at bind
  refine ⟨j,early,fun T ok => ?_⟩
  have cap := (D0.Shared.packing (pairOf y j) (i+1-j) T.work).mp ⟨T,le_rfl,ok⟩
  have no := D0.Shared.shortage (show 0 < i+1-j by omega) (pairOf y j)
  have minimal : D0.Shared.fee (pairOf y j) (i+1-j)+2 ≤ T.work := by
    by_contra too
    exact no.not_ge (cap.trans (Nat.fib_mono (by omega)))
  have need : f (i+1)+1 < f j+T.work := by omega
  have actual : (f (i+1):ℝ)+1 < f j+(T.work:ℝ) := by exact_mod_cast need
  linarith

theorem needed_iff (fund : Funded y f) (i : ℕ) :
    (∀ j ≥ i, lastTick y f j ((account fund).priceAt () j 1)) ↔
    ∀ j ≥ i, ∀ n, (account fund).HasRun () j n := by
  rw [← whole fund]
  simp only [binds fund,policy fund]

theorem read_and_remove (fund : Funded y f) (h : Scale p r k) (V : VerificationContract P)
    (ready : supplies emit) (settings : Settings A t u w N L) (i : ℕ) :
    (∀ j ≥ i, ∃ a : ℝ, measured (account fund) () P emit A t u N L w j a ∧ lastTick y f j a) ↔
      ∀ j, f j = dueAt y f i j := by
  simp only [observe h V ready (retained fund) settings,exists_eq_left,needed_iff fund,
    ← whole fund,one_step fund]

theorem dispensable (fund : Funded y f) (i : ℕ) :
    ¬ lastTick y f i ((account fund).priceAt () i 1) ↔ cheaper (account fund) () i 1 := by
  rw [binds fund,← policy fund]
  constructor
  · intro no
    by_contra only
    exact no ⟨(account fund).actual (exact_of_none only),rfl,rfl,rfl⟩
  rintro ⟨a,ok,lt⟩ chosen
  exact lt.not_ge ((correct_price chosen).le.trans (least ok))

#print axioms D0.Origin.Path.binds
#print axioms D0.Origin.Path.needed_iff
#print axioms D0.Origin.Path.read_and_remove
#print axioms D0.Origin.Path.dispensable
end D0.Origin.Path
