import TailActual

/-!
For a single requested positive answer at the last cut the
optimal payment is a maximum of two independently quoted thresholds.
All sufficiently late answers characterize vanishing correction,
apart from the already minimal original price.
-/
noncomputable section
namespace D0.Origin.Path
open D0.ScenePrice D0.Stationary D0.Far D0.Bias D0.JointTest D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open D0.Meter D0.Shared Filter Serial
open scoped Classical Topology

variable {p r k : ℝ} {i j n l d t M N c : ℕ} {s u : Zone}
  {y : ℕ → Vertex} {f : ℕ → ℕ} {F : ∀ d, D0.Bias.Stream d ℕ}
  {P : VerificationProtocol} {R : Type} {emit : R → List Bool} {work : Expenses ℕ}

def oneEnd (n c : ℕ) (m b : ℕ) := m=n ∧ b=c

def terminalOffers (fund : Funded y f) (i d n b : ℕ) :=
  askPrice fund (i+d) n ≤ b

def oneAt (fund : Funded y f) (i d n : ℕ) :=
  oneEnd n (askPrice fund (i+d) n)

def oneQuote (fund : Funded y f) (i d n c : ℕ) :=
  max (askPrice fund i d) (askPrice fund i (d+n)-c)

variable (fund : Funded y f)
include fund

theorem one_end_price (i d n c : ℕ) :
    IsLeast {b | fitsEnd fund i d (oneEnd n c) b} (oneQuote fund i d n c) := by
  unfold oneQuote
  refine ⟨⟨le_max_left _ _,?_⟩,?_⟩
  · rintro m b ⟨rfl,rfl⟩
    omega
  intro a ok
  have can : fitsEnd fund i d (oneEnd n c) a := ok
  have before := can.1
  have after := can.2 n c ⟨rfl,rfl⟩
  omega

theorem accepts_one (i d n : ℕ) : honours fund i d (oneAt fund i d n) := by
  rintro m b ⟨rfl,rfl⟩
  exact le_rfl

theorem single_criterion (i n : ℕ) (pos : 0 < d) :
    endOptimal fund i d (oneAt fund i d n) ↔
      endPaid f i d = askPrice fund i d ∨
      closedBill fund (i+d) 0 n = closedBill fund i d n := by
  have opt := one_end_price fund i d n (askPrice fund (i+d) n)
  have same : endOptimal fund i d (oneAt fund i d n) ↔
      endPaid f i d = oneQuote fund i d n (askPrice fund (i+d) n) := by
    rw [terminal_law fund pos (accepts_one fund i d n)]
    exact ⟨fun yes => yes.unique opt,fun eq => eq.symm ▸ opt⟩
  rw [same,closedBill,zero_add,closedBill,oneQuote]
  have yes := actual_fits fund (accepts_one fund i d n)
  have l := yes.1
  have u := yes.2 n (askPrice fund (i+d) n) ⟨rfl,rfl⟩
  have paid : f i + endPaid f i d = f (i+d) :=
    Nat.add_sub_of_le (funded_mono fund (Nat.le_add_right i d))
  omega

theorem all_late (h : Scale p r k) (i : ℕ) (pos : 0 < d) :
    (∀ᶠ n in atTop, endOptimal fund i d (oneAt fund i d n)) ↔
    endPaid f i d = askPrice fund i d ∨ highMark p r k y f (i+d) = highMark p r k y f i := by
  simp_rw [single_criterion fund _ _ pos]
  rw [← law_at_cut h fund]
  unfold preservedLate
  by_cases eq : endPaid f i d = askPrice fund i d <;> simp [eq]

theorem late_minimum (i : ℕ) (pos : 0 < d) (late : preservedLate fund i d) :
    endOptimal fund i d (terminalOffers fund i d) := by
  obtain ⟨n,ok⟩ := late.exists
  have small := (single_criterion fund i n pos).mpr (Or.inr ok)
  have tight := (terminal_law fund pos (accepts_one fund i d n)).mp small
  have yes : honours fund i d (terminalOffers fund i d) := fun _ _ le => le
  apply (terminal_law fund pos yes).mpr
  refine ⟨actual_fits fund yes,?_⟩
  intro b ok
  have hit : fitsEnd fund i d (terminalOffers fund i d) b := ok
  apply tight.2
  refine ⟨hit.1,?_⟩
  rintro m c ⟨rfl,rfl⟩
  exact hit.2 _ _ le_rfl

#print axioms D0.Origin.Path.one_end_price
#print axioms D0.Origin.Path.accepts_one
#print axioms D0.Origin.Path.single_criterion
#print axioms D0.Origin.Path.all_late
#print axioms D0.Origin.Path.late_minimum
end D0.Origin.Path
