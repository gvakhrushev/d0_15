import TailBreak

/-!
Confront the proposed all-dates inference with the old M1-admissible
archive and the same tested history. Even after taking every saving
compatible with interior rights the all-dates inference is false.
Using the ordinary minimum instead makes every such comparison pass.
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

open D0.Foundation.M1ClassAdmissibility

theorem cut_prepared (fund : Funded (routeOf F) f) (d : ℕ) :
    samePreparation fund (cut_bill fund d) d := by
  refine ⟨fun j le => preserved fund _ (fun t lo => (keeps_past fund d t (lo.trans le)).symm),?_⟩
  intro j le
  change [advance (routeOf F) f j] = [advance _ (cumulative (trim fund d)) j]
  rw [advance,advance,keeps_past fund d _ le,keeps_past fund d _ le.le]

structure Alternatives (p r k : ℝ) (fund : Funded (routeOf F) f) (d : ℕ) : Prop where
  previous : Separation F fund d
  heard : samePreparation fund (cut_bill fund d) d ∧ samePreparation fund (continues fund d) d
  rate : Tendsto (fun n : ℕ => highMark p r k (routeOf F) (cumulative (trim fund d)) (d+n)/(n:ℝ))
    atTop (𝓝 0)
  beyond : Tendsto (fun n => highMark p r k (routeOf F) (cumulative (trim fund d)) (d+n) -
    highMark p r k (routeOf F) (cumulative (trim fund d)) d) atTop atTop
  inside : ∀ᶠ n in atTop, ∀ ask, honours (cut_bill fund d) d n ask →
    ¬ endOptimal (cut_bill fund d) d n ask
  fails : ∀ M, ∃ i ≥ M, ¬ lateDifference (cut_bill fund d) i ∧ ¬ lateDifference fund i
  works : ∀ i ≥ d, lateDifference (continues fund d) i

theorem same_trials (h : Scale p r k) (fund : Funded (routeOf F) f)
    (split : Separation F fund d) : Alternatives p r k fund d := by
  have gap := protected_gap fund split
  have all := split.cut.2 (Expenses.flat ℕ 0)
  refine ⟨split,⟨cut_prepared fund d,identical_past fund d⟩,
    mark_rate h _ checks (extends_all Serial.internal.1) all d,
    unbounded_change h _ gap,no_terminal_task _ gap,?_,?_⟩
  · intro M
    obtain ⟨j,late,bad⟩ := infinitely_many_misses h _ gap M
    refine ⟨j,late,bad,fun yes => bad ?_⟩
    have keep := (menu_readings _ _).mp (cut_menu fund d)
    apply Frequently.mono yes
    intro n hit
    rw [reveals_iff] at hit ⊢
    unfold askPrice at hit ⊢
    rwa [← keep]
  intro j le
  apply (actual_iff_revealed _ h j).mpr
  exact flat_after h _ j (fun i later => split.plain i (le.trans later)) 1

theorem actual_boundary (h : Scale p r k) :
    VerificationContract archive ∧
    (∀ l, M1ClassAdmissible (verificationCatalogueSystem archive) l) ∧ supplies spell ∧
    ∃ F : ∀ d, D0.Bias.Stream d ℕ, Record F ∧ aligned F ∧
      ∃ f, ∃ fund : Funded (routeOf F) f, testedOn (account fund) F ∧
        ∀ d, Alternatives p r k fund d := by
  obtain ⟨v,ok,ready,F,rec,al,s,base,live,_,_,_,_,split⟩ := three_histories
  exact ⟨v,ok,ready,F,rec,al,_,internal_bill base 4,live,fun d => same_trials h _ (split d)⟩

#print axioms D0.Origin.Path.cut_prepared
#print axioms D0.Origin.Path.same_trials
#print axioms D0.Origin.Path.actual_boundary
end D0.Origin.Path
