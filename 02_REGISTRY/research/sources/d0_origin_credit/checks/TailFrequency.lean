import TailObserved

/-!
Treat the prefix at a given cut as data from the actual named
history. Extract one complete set of dates that works for every
common administrative end.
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

open D0.Bias.EdgeBill

def fitsHere (p : ℝ) (fund : Funded (routeOf F) f) (rec : Record F)
    (P : VerificationProtocol) (emit : R → List Bool) (work : Expenses ℕ) (i : ℕ) :=
  ∀ {s : Zone} {a : Orders i s} {e : Orders 1 (arriving i s a)},
    item F i 0 = ⟨s,a⟩ → item F (i+1) 0 = ⟨s,D0.Bias.attach i s a e⟩ →
    ∀ m, representsActual p fund rec P emit work a e m

theorem steps_stable (i d : ℕ) :
    (∀ j, i ≤ j → j < i+d → stableSpan p r k y f j 1) ↔ stableSpan p r k y f i d := by
  refine ⟨?_,fun ok j lo hi => inside_span ok lo hi⟩
  induction d with
  | zero => exact fun _ => rfl
  | succ d ih =>
    intro all
    exact (all (i+d) (by omega) (by omega)).trans (ih (fun j lo hi => all j lo (by omega)))

variable (h : Scale p r k) (fund : Funded (routeOf F) f) (rec : Record F)
  (V : VerificationContract P) (ready : supplies emit) (live : tests (account fund) () P emit work F c)
include h fund rec V ready live

theorem fits_here_iff (i : ℕ) :
    fitsHere p fund rec P emit work i ↔ stableSpan p r k (routeOf F) f i 1 := by
  constructor
  · intro yes
    obtain ⟨s,a,e,read,word,_⟩ := named_transition (p:=p) (r:=r) (k:=k) rec i
    exact (fits_iff h fund rec V ready live read word 0).mp (yes read word 0)
  exact fun ok _ _ _ read word m => (fits_iff h fund rec V ready live read word m).mpr ok

theorem frequency_window (i d : ℕ) :
    (∀ j, i ≤ j → j < i+d → fitsHere p fund rec P emit work j) ↔
      PaidWindow p r k fund i d := by
  rw [paid_criterion h fund]
  simp only [fits_here_iff h fund rec V ready live]
  exact steps_stable i d

theorem law_from_tape (d : ℕ) :
    Tendsto (fun n : ℕ => tallyIf (fun i =>
      ¬ ∀ j, i ≤ j → j < i+d → fitsHere p fund rec P emit work j) n / n) atTop (𝓝 0) := by
  simp only [frequency_window h fund rec V ready live]
  exact actual_law h fund V ready live d

#print axioms D0.Origin.Path.steps_stable
#print axioms D0.Origin.Path.fits_here_iff
#print axioms D0.Origin.Path.frequency_window
#print axioms D0.Origin.Path.law_from_tape
end D0.Origin.Path
