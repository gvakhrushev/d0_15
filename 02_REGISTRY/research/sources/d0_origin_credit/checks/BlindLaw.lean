import BlindMonitor
import ActualLaw

/-!
Pass from one blind source to the original prices, every observed
history and its calibrated transition law. The same distribution
of raw old text may be used at all scales.
-/
noncomputable section
namespace D0.Origin.Blind
open D0.ScenePrice D0.Bias D0.Stationary D0.Far
open D0.Foundation.EndogenousActionQuantum D0.Foundation.VerifiabilityNecessity
open D0.Origin.OneReader MeasureTheory Filter

variable {Ω R : Type} [MeasurableSpace Ω] [MeasurableSpace R]
  {μ : Measure Ω} {ν : Measure R} [IsProbabilityMeasure ν] {draw : R → List Bool}
  {z : Zone} {H : HistoryBook μ z} {p r k : ℝ} {d L : ℕ}
  {P : VerificationProtocol} {D E : ProspectiveDynamics}
  {x : Run D Ω} {y : Run E Ω} {Y Z : Ω → Ω}

def test (x : Run D Ω) (H : HistoryBook μ z) (P : VerificationProtocol)
    (ν : Measure R) (draw : R → List Bool) (d L : ℕ) :=
  let a := (H.frame d).send L
  ∃ t, fits_all d z L t ∧ samples a t μ ν draw ∧
    ∃ (slots : Ω → ℕ → ℝ) (q : Port a), q.sound t slots μ ν draw P ∧
      ∀ᵐ u ∂μ, ∀ i : ℕ, x.priceAt u 0 (d*steps L*(i+2)) ≤
        slots u i + ((price Zone.a (d*steps L):ℝ)-2)

def series (x : Run D Ω) (H : HistoryBook μ z) (P : VerificationProtocol)
    (ν : Measure R) (draw : R → List Bool) :=
  ∀ n : ℕ, ∃ d L, n < d ∧ n < L ∧ test x H P ν draw d L

theorem convert (V : VerificationContract P) (ok : test x H P ν draw d L) : OneReader.trial x H P d L := by
  obtain ⟨t,full,ready,slots,q,proof,cut⟩ := ok
  obtain ⟨w,eq⟩ := recover V ready proof (fun s u => ⟨_,(full s).2.1 u⟩)
  exact ⟨t,full,w,by rw [eq]; exact cut⟩

theorem programme (V : VerificationContract P) (ok : series x H P ν draw) : program x H P := by
  intro n
  obtain ⟨d,L,hd,hi,yes⟩ := ok n
  exact ⟨d,L,hd,hi,convert V yes⟩

theorem equivalence (V : VerificationContract P) (ready : support ν draw) :
    series x H P ν draw ↔ program x H P := by
  refine ⟨programme V,fun ok n => ?_⟩
  obtain ⟨d,L,hd,hi,t,full,trial,cut⟩ := ok n
  have known : ∀ s, Knows (t s) := fun s u => ⟨_,(full s).2.1 u⟩
  exact ⟨d,L,hd,hi,t,full,supply _ ready known,trial.slots,_,
    monitor_ok _ _ _ ν draw V known (Shipping.conflict _ V trial),cut⟩

/- A second programme can be omitted if each of its charged
prefixes fits in the first. No identity of the two action types is needed. -/
omit [IsProbabilityMeasure ν] in
theorem second (ok : series x H P ν draw)
    (fits : ∀ᵐ a ∂μ, ∀ n, y.priceAt a 0 n ≤ x.priceAt a 0 n) : series y H P ν draw := by
  intro n
  obtain ⟨d,L,hd,hi,t,full,ready,slots,q,sound,cut⟩ := ok n
  refine ⟨d,L,hd,hi,t,full,ready,slots,q,sound,?_⟩
  filter_upwards [fits,cut] with a use available
  exact fun i => (use _).trans (available i)

variable [IsProbabilityMeasure μ]

theorem single (h : Scale p r k) (V : VerificationContract P) (one : Instrument x H Y)
    (ok : test x H P ν draw d L) (hd : 0 < d) (hi : 0 < L) :
    Integrable (starting x) μ ∧ k ≤ (∫ y, starting x y ∂μ) ∧
    (d*steps L:ℕ) * ((∫ y, starting x y ∂μ) - k) +
      L * μ.real (OneReader.reduced (H.frame d) z L) ≤ 79/10 :=
  allowance h V one.signal (one.time d) hd hi (convert V ok)

theorem continuation (h : Scale p r k) (V : VerificationContract P) (one : Instrument x H Y)
    (ok : series x H P ν draw) (two : Instrument y H Z)
    (other : series y H P ν draw ∨ ∀ᵐ a ∂μ, ∀ n, y.priceAt a 0 n ≤ x.priceAt a 0 n)
    (active : 0 < μ.real ((H.frame 0).atZone z)) :
    (∀ i d, (∫ a, Competition.rate x i d a ∂μ) = k*d ∧
      IsLeast (Competition.achievableMeans x μ Y i d) (∫ a, Competition.rate x i d a ∂μ)) ∧
    (∀ i d, (∫ a, Competition.rate y i d a ∂μ) = k*d ∧
      IsLeast (Competition.achievableMeans y μ Z i d) (∫ a, Competition.rate y i d a ∂μ)) ∧
    (∀ᵐ a ∂μ, a ∈ (H.frame 0).atZone z → Sequence.history one two p r k a) ∧
    (∃ a, a ∈ (H.frame 0).atZone z ∧ Sequence.history one two p r k a) := by
  have first := programme V ok
  have tail := programme V (other.elim id (second ok))
  have otherClock := probes h two tail
  exact ⟨Competition.best h V one.signal (probes h one first),
    Competition.best h V two.signal otherClock,
    Sequence.continuation h V one (.inr first) two otherClock active⟩

#print axioms D0.Origin.Blind.convert
#print axioms D0.Origin.Blind.programme
#print axioms D0.Origin.Blind.equivalence
#print axioms D0.Origin.Blind.second
#print axioms D0.Origin.Blind.single
#print axioms D0.Origin.Blind.continuation
end D0.Origin.Blind
