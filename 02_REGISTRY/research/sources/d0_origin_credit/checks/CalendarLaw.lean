import CalendarCheck

/-!
An exact boundary for the whole conclusion, on a class with arbitrarily
long internal periods. Its positive direction, Calendar.continuation,
uses neither the example word law nor the richness assumption.
-/
noncomputable section
namespace D0.Origin.Calendar
open D0.ScenePrice D0.Stationary D0.Far D0.Bias D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open MeasureTheory Filter
open D0.Meter

variable {Ω R : Type} {D E : ProspectiveDynamics} {x : Run D Ω} {y : Run E Ω}
  {p r k : ℝ} {N K w d : ℕ} {C : ℕ → Prop} {W F : ℕ → ℕ}
variable [MeasurableSpace Ω] [MeasurableSpace R] {μ : Measure Ω} {ν : Measure R}
  {draw : R → List Bool} {P : VerificationProtocol} {Y Z : Ω → Ω}
  {z : Zone} {H : HistoryBook μ z}
variable [IsProbabilityMeasure μ]

theorem runs (h : Scale p r k) (V : VerificationContract P) (thin : Supports H r)
    (bounded : ¬ scales C W) (pool : Scope.available h H Y) :
    ∃ x : Run device Ω, Nonempty (Instrument x H Y) ∧
      (∀ G : ℕ → ℕ, series x H P C W G) ∧ ¬ Scope.efficient x μ Y := by
  unfold scales at bounded
  push Not at bounded
  obtain ⟨m,limit⟩ := bounded
  obtain ⟨B,large,a,⟨one⟩⟩ := pool (6*m+1)
  refine ⟨Pulse.line a h 3,⟨one⟩,?_,?_⟩
  · intro G N mem t pos
    have yes := afford (chosen N (W N) G pos) pos
    have price : (N:ℝ) ≤ m*(1+(W N:ℝ)) := by exact_mod_cast limit N yes.2.2 mem
    have period : 6*(m:ℝ) ≤ B := by exact_mod_cast (show 6*m ≤ B by omega)
    have more : 3*(N:ℝ) ≤ B*(1/2+((W N+G t:ℕ):ℝ)) := by
      rw [Nat.cast_add]
      have time := mul_le_mul_of_nonneg_right period (show (0:ℝ) ≤ 1+W N by positivity)
      linarith [mul_nonneg (Nat.cast_nonneg (α:=ℝ) B) (Nat.cast_nonneg (α:=ℝ) (W N)),
        mul_nonneg (Nat.cast_nonneg (α:=ℝ) B) (Nat.cast_nonneg (α:=ℝ) (G t))]
    exact admissible h V thin (pulse a h (by omega) more le_rfl) pos yes.1
  · intro works
    obtain ⟨b,seen,saving,live⟩ := Pulse.discount h one.signal
    have eq := works 0 B b seen (ae_of_all _ fun y => by linarith [saving y]) (ae_of_all _ live)
    obtain ⟨y,e⟩ := eq.exists
    change b y = rate _ _ _ y at e
    linarith [saving y]

theorem boundary (h : Scale p r k) (V : VerificationContract P)
    (thin : Supports H r) (pool : Scope.available h H Y) (F : ℕ → ℕ) :
    scales C W ↔ ∀ x : Run device Ω, Instrument x H Y →
      series x H P C W F → conclusion x H Y k := by
  constructor
  · exact fun low _ one => force h V one low
  intro every
  by_contra high
  obtain ⟨x,⟨one⟩,live,contra⟩ := runs h V thin high pool
  exact contra (every x one (live F)).1

/-- Each instrument has its own physical counter. In the reverse
direction the same observed law may be recorded by two copies. -/
theorem both (h : Scale p r k) (V : VerificationContract P)
    (active : 0 < μ.real ((H.frame 0).atZone z))
    (thin : Supports H r) (pool : Scope.available h H Y) (F G : ℕ → ℕ) :
    scales C W ↔
      ∀ x y : Run device Ω, ∀ (one : Instrument x H Y) (two : Instrument y H Y),
        series x H P C W F → series y H P C W G →
        conclusion x H Y k ∧ conclusion y H Y k ∧
        (∀ᵐ a ∂μ, a ∈ (H.frame 0).atZone z → Sequence.history one two p r k a) ∧
        (∃ a, a ∈ (H.frame 0).atZone z ∧ Sequence.history one two p r k a) := by
  constructor
  · exact fun low _ _ one two l g => continuation h V one low l two low g active
  intro every
  by_contra high
  obtain ⟨x,⟨one⟩,live,contra⟩ := runs h V thin high pool
  exact contra (every x x one one (live F) (live G)).1.1

#print axioms D0.Origin.Calendar.runs
#print axioms D0.Origin.Calendar.boundary
#print axioms D0.Origin.Calendar.both
end D0.Origin.Calendar
