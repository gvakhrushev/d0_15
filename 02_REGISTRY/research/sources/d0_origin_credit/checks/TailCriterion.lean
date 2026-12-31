import TailRate

/-!
The ability to discover one extra tick on some arbitrarily late
order, the actual price representation of all old name frequencies,
and optimality under each sufficiently late single request are
equivalent, cut by cut. The first is a test on two executed lists.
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

theorem repeated_comparison (h : Scale p r k) (fund : Funded y f) (i d : ℕ) :
    (∀ j, i ≤ j → j < i+d → lateDifference fund j) ↔ PaidWindow p r k fund i d := by
  rw [paid_criterion h fund]
  simp only [actual_iff_revealed fund h]
  exact steps_stable i d

theorem passing_step (h : Scale p r k) (fund : Funded (routeOf F) f) (rec : Record F)
    (V : VerificationContract P) (ready : supplies emit)
    (live : tests (account fund) () P emit work F c) (i : ℕ) :
    (samePreparation fund (extra_fund fund i) i ∧
      tests (account (extra_fund fund i)) () P emit work F 1) ∧
    (lateDifference fund i ↔ fitsHere p fund rec P emit work i) ∧
    (lateDifference fund i ↔ ∀ᶠ n in atTop, endOptimal fund i 1 (oneAt fund i 1 n)) ∧
    (lateDifference fund i → servesRights fund i 1) := by
  exact ⟨⟨extra_past fund i,(extra_success h fund rec V ready live i).2⟩,
    (actual_iff_revealed fund h i).trans (fits_here_iff h fund rec V ready live i).symm,
    one_test fund h i,fun hit => keeps_interior h fund ((actual_iff_revealed fund h i).mp hit)⟩

theorem almost_every_comparison (h : Scale p r k) (fund : Funded y f)
    (V : VerificationContract P) (ready : supplies emit)
    (live : tests (account fund) () P emit work F c) (d : ℕ) :
    Tendsto (fun n : ℕ => tallyIf (fun i =>
      ¬ ∀ j, i ≤ j → j < i+d → lateDifference fund j) n / n) atTop (𝓝 0) := by
  simp only [repeated_comparison h fund]
  exact actual_law h fund V ready live d

#print axioms D0.Origin.Path.repeated_comparison
#print axioms D0.Origin.Path.passing_step
#print axioms D0.Origin.Path.almost_every_comparison
end D0.Origin.Path
