import Sampler
import Mathlib.MeasureTheory.Measure.Real

/-!
Actual retained decisions with a common source of randomness. Unlike a
list of lower bounds fitted to probabilities, a stopped trial makes the
same declaration on every compatible input for that very draw. At a fixed
stage the machine sees a finite integer record and a finite random symbol.
-/
set_option autoImplicit false
noncomputable section
open MeasureTheory Topology Filter Set
namespace D0Audit.Splitter.Device
variable {I H Ω : Type} [Fintype I] [MeasurableSpace Ω] {D : Device I H}
  {μ : Measure Ω} [IsProbabilityMeasure μ] {s : H} {t p : ℝ}

/-- Neither the law of the symbols nor the decision tables see an execution
identifier. No independence between successive symbols is presumed. -/
structure Protocol (D : Device I H) (μ : Measure Ω) where
  size : ℕ → ℕ
  draw : ∀ n, Ω → Fin (size n)
  decideAt : ∀ n, (I → ℤ × ℤ) → Fin (size n) → Option I
  result : H → Ω → I
  event : ∀ w i, MeasurableSet {ω | result w ω = i}
  law : ∀ w i, D.out w i = μ.real {ω | result w ω = i}
  keep : ∀ w n ω i, decideAt n (record n (D.amp w)) (draw n ω) = some i →
    result w ω = i
  persists : ∀ w n ω i, decideAt n (record n (D.amp w)) (draw n ω) = some i →
    decideAt (n+1) (record (n+1) (D.amp w)) (draw (n+1) ω) = some i
  measurable : ∀ w n, MeasurableSet {ω | decideAt n (record n (D.amp w)) (draw n ω) ≠ none}

namespace Protocol
variable (P : D.Protocol μ)

def stopped (s : H) (n : ℕ) : Set Ω :=
  {ω | P.decideAt n (record n (D.amp s)) (P.draw n ω) ≠ none}

/-- Termination at the specified stop, with arbitrarily long trials allowed. -/
def Finishes (s : H) : Prop := μ (⋃ n, P.stopped s n) = 1

omit [IsProbabilityMeasure μ] in
theorem increasing (s : H) : Monotone (P.stopped s) := by
  apply monotone_nat_of_le_succ
  intro n ω hw
  obtain ⟨i, hi⟩ := Option.ne_none_iff_exists'.mp hw
  exact Option.ne_none_iff_exists'.mpr ⟨i, P.persists s n ω i hi⟩

omit [IsProbabilityMeasure μ] in
theorem same_trial {w : H} {n : ℕ} (eq : record n (D.amp w) = record n (D.amp s))
    {ω : Ω} (done : ω ∈ P.stopped s n) : P.result w ω = P.result s ω := by
  obtain ⟨i, hi⟩ := Option.ne_none_iff_exists'.mp done
  exact (P.keep w n ω i (by rwa [eq])).trans (P.keep s n ω i hi).symm

theorem lower_yes {w : H} {n : ℕ} (eq : record n (D.amp w) = record n (D.amp s)) (i : I) :
    μ.real (P.stopped s n ∩ {ω | P.result s ω = i}) ≤ D.out w i := by
  rw [P.law]
  refine measureReal_mono ?_ (measure_ne_top μ _)
  exact fun _ h => (P.same_trial eq h.1).trans h.2

theorem lower_no {w : H} {n : ℕ} (eq : record n (D.amp w) = record n (D.amp s)) (i : I) :
    μ.real (P.stopped s n \ {ω | P.result s ω = i}) ≤ 1 - D.out w i := by
  rw [P.law, ← probReal_univ (μ := μ), ← measureReal_compl (P.event _ _)]
  refine measureReal_mono ?_ (measure_ne_top μ _)
  exact fun _ h he => h.2 ((P.same_trial eq h.1).symm.trans he)

theorem reads (done : P.Finishes s) (inside : ∀ j, IntegralPair (D.amp s j)) :
    D.Reads s := by
  intro i
  refine ⟨fun n => μ.real (P.stopped s n ∩ {ω | P.result s ω = i}),
    fun n => μ.real (P.stopped s n \ {ω | P.result s ω = i}), ?_, ?_⟩
  · simp_rw [fun n => measureReal_inter_add_diff (P.event s i) (measure_ne_top μ (P.stopped s n))]
    have lim := (ENNReal.tendsto_toReal (measure_ne_top μ _)).comp
      (tendsto_measure_iUnion_atTop (μ := μ) (P.increasing s))
    unfold Finishes at done
    rw [done, ENNReal.toReal_one] at lim
    exact lim
  intro n
  obtain ⟨ρ, pos, fixed⟩ := same_record inside n
  exact ⟨ρ, pos, fun w near =>
    ⟨P.lower_yes (fixed _ near) i, P.lower_no (fixed _ near) i⟩⟩

variable [DecidableEq I]

/-- Forward direction using only two instances of almost sure termination.
The arbitrary tested input need not carry a terminal record of this kind. -/
theorem square (r : D.Routing t p) (G : D.Golden t p)
    (start : P.Finishes r.start) (mid : P.Finishes r.tie)
    (yes : D.out r.start r.a = 1) (order : D.out r.tie r.a ≤ D.out r.tie r.b)
    (w : H) (i : I) : D.out w i = ‖D.amp w i‖ ^ 2 :=
  r.universal G (P.reads start (r.made_start.integral G.root G.square))
    (P.reads mid (r.made_tie.integral G.root G.square)) yes order w i

end Protocol
end D0Audit.Splitter.Device
