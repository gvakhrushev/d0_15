import Reset
import BlindLaw

/-!
The source comparison forces a visible loss of the fresh five-step
offer at a positive density of cuts. The device is still solvent.
This is an inherited obligation, not a failure to continue.
-/
noncomputable section
namespace D0.Origin.MeterLaw
open D0.ScenePrice D0.Meter D0.Stationary D0.Far D0.Bias
open D0.Foundation.VerifiabilityNecessity MeasureTheory Filter

variable {Ω : Type} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
  {P : VerificationProtocol} {s : Run device Ω} {p r k : ℝ} {Y : Ω → Ω}

def lost (s : Run device Ω) (a : Ω) (i n : ℕ) :=
  ∑ j ∈ Finset.range n, if 31 < later (s.here (i+j) a) 5 then (1:ℕ) else 0

omit [IsProbabilityMeasure μ] [MeasurableSpace Ω] in
theorem count (s : Run device Ω) (a : Ω) (i n : ℕ) :
    n ≤ lost s a i n + times s a i n := by
  have each (q : Tape) : 1 ≤ (if 31 < later q 5 then (1:ℕ) else 0) + high q := by
    have six := floor q 6
    rw [(prices _).2.2] at six
    have eq := two_values q
    split <;> omega
  unfold lost times
  rw [← Finset.sum_add_distrib]
  simpa using (Finset.sum_le_sum (s:=Finset.range n) fun j _ => each (s.here (i+j) a))

omit [IsProbabilityMeasure μ] in
theorem within_three (h : Scale p r k) (v : Signal s Y μ) {a : Ω}
    (clock : Work.Clock s k Y a) (values : measured s a) (i : ℕ) :
    ∃ j, i < j ∧ j ≤ i+3 ∧ 31 < later (s.here j a) 5 := by
  by_contra! cheap
  have pays (t : ℕ) (start : i ≤ t) (stop : t < i+3) : 7 ≤ s.spent t a := by
    have more := floor (s.here t a) 6
    rw [(prices _).2.2,← values] at more
    have next := cheap (t+1) (by omega) (by omega)
    omega
  have cap := Competition.charged h v clock i 3
  rw [show 3=2+1 by rfl,s.chain,D0.Bias.first,show 2=1+1 by rfl,
    s.chain,D0.Bias.first,D0.Bias.first] at cap
  have high (t : ℕ) (start : i ≤ t) (stop : t < i+3) : (7:ℝ) ≤ s.spent t a :=
    by exact_mod_cast pays t start stop
  norm_num at cap
  linarith [high i le_rfl (by omega),high (i+1) (by omega) (by omega),
    high (i+2) (by omega) (by omega),(D0.Far.bounds h).2]

theorem visible (h : Scale p r k) (V : VerificationContract P)
    (v : Signal s Y μ) (probes : Probes s μ P r k Y) :
    ∀ᵐ a ∂μ, (∀ i, ∃ j, i < j ∧ j ≤ i+3 ∧ 31 < later (s.here j a) 5) ∧
      ∀ i n, 0 < i → (7-k)*n ≤ (lost s a i n:ℝ)+38/11 := by
  filter_upwards [observed_six h V v probes,v.all h V probes,recover h V v probes]
    with a paid clock band
  refine ⟨within_three h v clock paid,fun i n pos => ?_⟩
  have low : (n:ℝ) ≤ lost s a i n + (times s a i n:ℝ) := by exact_mod_cast count s a i n
  linarith [abs_le.mp (band.2 i n pos)]

#print axioms D0.Origin.MeterLaw.count
#print axioms D0.Origin.MeterLaw.within_three
#print axioms D0.Origin.MeterLaw.visible
end D0.Origin.MeterLaw
