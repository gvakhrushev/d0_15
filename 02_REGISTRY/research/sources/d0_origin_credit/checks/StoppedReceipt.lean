import FiniteAccount

/-!
At any stopping date compare the same two receipts. An inspection
may even choose its date and precision after seeing the history.
At each end the credit is the unique exact release on the old test.
-/
noncomputable section
namespace D0.Origin.Sequence
open D0.ScenePrice D0.Bias D0.Bias.EdgeBill D0.Stationary D0.Far
open D0.Foundation.EndogenousActionQuantum D0.Foundation.VerifiabilityNecessity
open MeasureTheory Filter
open scoped Topology

variable {Ω : Type} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
  {P : VerificationProtocol} {p r k : ℝ} {s : Zone} {d : ℕ} {H : HistoryBook μ s}
  {D E : ProspectiveDynamics} {x : Run D Ω} {y : Run E Ω} {Y Z : Ω → Ω} {c : Process s}

def windfall (H : HistoryBook μ s) (x : Run D Ω) (y : Run E Ω) (c : Process s) (b : ℝ)
    (u : Orders d s) :=
  {a | a ∈ (H.frame d).named s u ∧ ∃ j ≥ d, ∃ w, a ∈ (H.frame j).named s w ∧
    ∃ T ≥ j, ∃ n > 0,
      b ≤ atom x y a s (arriving j s w) j T n - atom x y a s (arriving d s u) d T n -
          (c j w - c d u) ∨
      b ≤ invoice x y a s (arriving j s w) j T n - invoice x y a s (arriving d s u) d T n -
          (c j w - c d u)}

variable (h : Scale p r k) (V : VerificationContract P) (one : Instrument x H Y)
  (tests : Trials x H P) (two : Instrument y H Z)
  (other : Probes y μ P r k Z)

include h V one tests two

theorem receipts (active : 0 < μ.real ((H.frame 0).atZone s))
    (d : ℕ) (u : Orders d s) (T : ℕ) (time : d ≤ T) :
    ∃! i, SameRun.Quoted one two u T i ∧
      ∀ a n, invoice x y a s (arriving d s u) d T n =
        cost (raw x a 0) (raw y a 0) s (arriving d s u) T d n - mean (fun j => (i j:ℝ)) n ∧
        atom x y a s (arriving d s u) d T n =
          raw x a 0 d n + raw y a 0 d n + moved s (arriving d s u) T n - (i n:ℝ) := by
  have here : 0 < μ.real ((H.frame d).atZone s) := by
    rw [OneReader.same_start H d 0]
    exact active
  obtain ⟨i,ok,only⟩ := SameRun.unique h V one tests here two u T time
  have eq := SameRun.amount h V one tests here two u time ok
  refine ⟨i,⟨ok,fun a n => ?_⟩,fun _ e => only _ e.1⟩
  have point : (i n:ℝ) = saved s (arriving d s u) T d n := congrFun eq n
  rw [eq,point]
  exact ⟨rfl,rfl⟩

include other

theorem finite_race (allowed : pays p c) (b : ℝ) (u : Orders d s) :
    p^b * μ.real (windfall H x y c (b+6) u) ≤ H.value d u := by
  have sub : windfall H x y c (b+6) u ≤ᵐ[μ] profit H p r k c b d u := by
    filter_upwards [one.signal.all h V (Trials.probes h one tests),two.signal.all h V other]
      with a cl cr
    rintro ⟨start,j,lo,w,seen,T,hi,n,pos,win⟩
    refine ⟨start,j,lo,w,seen,?_⟩
    rcases win with single | panel
    · have ok := abs_le.mp (six_ticks h one.signal cl two.signal cr lo hi u w pos)
      linarith
    · have ok := abs_le.mp (uniform h one.signal cl two.signal cr lo hi u w pos)
      linarith
  have size := ENNReal.toReal_mono (measure_ne_top μ _) (measure_mono_ae sub)
  have hp : 0 < p := by linarith [h.lo]
  exact (mul_le_mul_of_nonneg_left size (Real.rpow_pos_of_pos hp b).le).trans
    (stops h (Trials.fair h V one tests) allowed b d u)

theorem finite_reader (allowed : live c) (b : ℝ) (u : Orders d s) :
    p^b * μ.real (windfall H x y c (b+6) u) ≤ H.value d u :=
  finite_race h V one tests two other (capacity h allowed) b u

#print axioms D0.Origin.Sequence.receipts
#print axioms D0.Origin.Sequence.finite_race
#print axioms D0.Origin.Sequence.finite_reader
end D0.Origin.Sequence
