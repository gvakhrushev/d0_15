import ExactMove
import UniqueLaw

/-!
Discharge the original prospective interface with only the three
observable tests at every cut. The task can be fixed before a run.
Disagreement with it is not declared a failure of the physical world.
-/
noncomputable section
namespace D0.Origin.MeterLaw
open D0.ScenePrice D0.Meter D0.Foundation.EndogenousActionQuantum
open D0.Foundation.VerifiabilityNecessity D0.Bias D0.Stationary D0.Far
open MeasureTheory Filter

/-- Public schedule and terminal test. Only positive answers
specified in the task are compulsory for a rival. -/
def schedule (i d : ℕ) (R : ℕ → Query → Prop) (q : Tape) :=
  i+d ≤ q.depth ∧ ∀ j, i < j → j ≤ i+d → ∀ h, R j h → ask (cut q j) h

def answers (q : Tape) (j : ℕ) (h : Query) := ask (cut q j) h

theorem selected {q : Tape} {w : List Move} {d : ℕ} {R : ℕ → Query → Prop}
    (ok : device.executable q w) (short : bounded w)
    (endAt : q.depth+d = (finish q w).depth)
    (right : ∀ j, q.depth < j → j ≤ q.depth+d → ∀ h, R j h ↔ answers (finish q w) j h) :
    ∃ E : ProspectiveExecution device, E.initial = q ∧ E.goal = schedule q.depth d R ∧
      E.chosen = w := by
  refine ⟨⟨q,_,w,ok,⟨endAt.le,fun j lo hi h => (right j lo hi h).mp⟩,?_⟩,rfl,rfl,rfl⟩
  intro v allowed goal
  by_contra! cheaper
  have yes : schedule q.depth d R (finish q v) := goal
  obtain ⟨j,lo,hi,h,can,no⟩ := change ok allowed short (endAt.ge.trans yes.1) cheaper
  rw [← endAt] at hi
  exact no (yes.2 j lo hi h ((right j lo hi h).mpr can))

variable {Ω : Type} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
  {s t : Run device Ω} {p r k : ℝ} {Y Z : Ω → Ω} {P : VerificationProtocol}

/-- Simultaneous optimality for preserved answers at every prefix,
with a refutation test which does not mention a chosen schedule. -/
theorem minimum (h : Scale p r k) (V : VerificationContract P)
    (v : Signal s Y μ) (probes : Probes s μ P r k Y) :
    ∀ᵐ a ∂μ, ∀ i d : ℕ, let q : Tape := s.here i a
                       let e : Tape := s.here (i+d) a
                       let w : List Move := s.prefixAt i d a
                       (∀ u, device.executable q u → q.depth+d ≤ (finish q u).depth →
                         device.totalPrice q u < device.totalPrice q w →
                         ∃ j, q.depth < j ∧ j ≤ q.depth+d ∧ ∃ f,
                           answers e j f ∧ ¬ answers (finish q u) j f) ∧
                       (∀ R, (∀ j, q.depth < j → j ≤ q.depth+d → ∀ f, R j f ↔ answers e j f) →
                          ∃ E : ProspectiveExecution device, E.initial = q ∧
                            E.goal = schedule q.depth d R ∧ E.chosen = w) := by
  filter_upwards [v.all h V probes] with a clock
  intro i d q e w
  obtain ⟨cap,last⟩ := actual_prefix v.tests (Work.seven h v clock) i d
  have arrived : finish q w = e := (s.observed i d a).2.1
  have endAt : q.depth+d = (finish q w).depth := by rw [arrived]; exact last
  have go : device.executable q w := (s.observed i d a).1
  constructor
  · intro u alt done cheap
    obtain ⟨j,lo,hi,f,yes,no⟩ := change go alt cap (endAt.ge.trans done) cheap
    rw [arrived] at yes
    exact ⟨j,lo,hi.trans endAt.ge,f,yes,no⟩
  · intro R given
    exact selected go cap endAt (by rw [arrived]; exact given)

/-- Both unmodified devices in the same charged experiment. The
observation weights are proved in Forecast.actual_law, with precisely
the same input data. The operational part needs no word distribution. -/
theorem pair {z : Zone} {H : HistoryBook μ z}
    (h : Scale p r k) (V : VerificationContract P)
    (one : Instrument s H Y) (test : Trials s H P)
    (two : Instrument t H Z) (other : Probes t μ P r k Z) :
    ∀ᵐ a ∂μ, ∀ i d : ℕ, ∀ u ∈ ({s,t} : Set (Run device Ω)),
      ∃ E : ProspectiveExecution device, E.initial = u.here i a ∧
        E.goal = schedule (u.here i a).depth d (answers (u.here (i+d) a)) ∧
        E.chosen = u.prefixAt i d a := by
  filter_upwards [minimum h V one.signal (Trials.probes h one test),
    minimum h V two.signal other] with a b c
  intro i d u either
  rcases either with rfl|other'
  · exact (b i d).2 _ (fun _ _ _ _ => Iff.rfl)
  · obtain rfl : u = t := other'
    exact (c i d).2 _ (fun _ _ _ _ => Iff.rfl)

#print axioms D0.Origin.MeterLaw.selected
#print axioms D0.Origin.MeterLaw.minimum
#print axioms D0.Origin.MeterLaw.pair
end D0.Origin.MeterLaw
