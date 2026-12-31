import RoundTest

/-!
From an actual accepted execution to the finite decision, without
a new choice law for the clock or for the next name. All conclusions
beyond the direct trial keep the arithmetic premise explicit.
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

variable (h : Scale p r k) (sharp : SharpPrices p r k)
include h sharp

theorem real_end_witness (fund : Funded y f) (i : ℕ) (pos : 0 < d) {b : ℕ}
    (lower : b < keptBill p r k y f i d) :
    ∃ᶠ n in atTop, b + askPrice fund (i+d) n < askPrice fund i (d+n) := by
  by_contra no
  have ok : coversLate fund i d b := (not_frequently.mp no).mono
    (fun _ le => le_of_not_gt le)
  exact lower.not_ge ((end_floor h sharp fund i pos b).mp
    ((late_iff_all h sharp fund pos b).mpr ok))

theorem announced_equivalence (fund : Funded (routeOf F) f) (rec : Record F)
    (V : VerificationContract P) (ready : supplies emit)
    (live : tests (account fund) () P emit work F c) (i : ℕ) :
    fitsHere p fund rec P emit work i ↔ reveals fund i (announced fund i) :=
  (passing_step h fund rec V ready live i).2.1.symm.trans (finite_instead h sharp fund i)

theorem observed_window (fund : Funded y f) (i d : ℕ) :
    (∀ j, i ≤ j → j < i+d → reveals fund j (announced fund j)) ↔
      PaidWindow p r k fund i d := by
  rw [← repeated_comparison h fund]
  simp only [finite_instead h sharp fund]

theorem almost_all_finite (fund : Funded y f)
    (V : VerificationContract P) (ready : supplies emit)
    (live : tests (account fund) () P emit work F c) (d : ℕ) :
    Tendsto (fun n : ℕ => tallyIf (fun i =>
      ¬ ∀ j, i ≤ j → j < i+d → reveals fund j (announced fund j)) n / n) atTop (𝓝 0) := by
  simp only [observed_window h sharp fund]
  exact actual_law h fund V ready live d

theorem observed_failure (fund : Funded (routeOf F) f) (split : Separation F fund d) :
    (∀ i ≥ d, ∀ n, servesRights (cut_bill fund d) i n) ∧
    (∀ M, ∃ i ≥ M, ¬ reveals (cut_bill fund d) i (announced (cut_bill fund d) i)) ∧
    (∀ i ≥ d, reveals (continues fund d) i (announced (continues fund d) i)) := by
  have ok := same_trials h fund split
  refine ⟨split.promises,fun M => ?_,fun i ge => (finite_instead h sharp _ i).mp (ok.works i ge)⟩
  obtain ⟨i,le,miss,_⟩ := ok.fails M
  exact ⟨i,le,fun hit => miss ((finite_instead h sharp _ i).mpr hit)⟩

#print axioms D0.Origin.Path.real_end_witness
#print axioms D0.Origin.Path.announced_equivalence
#print axioms D0.Origin.Path.observed_window
#print axioms D0.Origin.Path.almost_all_finite
#print axioms D0.Origin.Path.observed_failure
end D0.Origin.Path
