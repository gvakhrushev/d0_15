import PricesOnly

/-!
Prices before probabilities. The two measured meter histories need
no assumed distribution of next names in this calculation. Actual
frequency and the two exact credit tables are matched separately.
-/
noncomputable section
namespace D0.Origin.Forecast
open D0.ScenePrice D0.Meter D0.Foundation.EndogenousActionQuantum
open D0.Foundation.VerifiabilityNecessity D0.Bias D0.Stationary D0.Far
open D0.Bias.EdgeBill D0.Origin.MeterLaw
open MeasureTheory Filter
open scoped Topology

variable {Ω : Type} {p r k : ℝ} {d : ℕ} {z : Zone}

def total (s t : Run device Ω) (a : Ω) (z u : Zone) (T d N : ℕ) :=
  cost (source s a) (source t a) z u T d N

def net (s t : Run device Ω) (a : Ω) (z u : Zone) (T d N : ℕ) :=
  total s t a z u T d N - mean (D0.Far.saved z u T d) N

def step (s t : Run device Ω) (a : Ω) (u : Orders d z)
    (e : Orders 1 (arriving d z u)) (T N : ℕ) :=
  net s t a z (arriving 1 (arriving d z u) e) T (d+1) N -
    net s t a z (arriving d z u) T d N

def settled (s : Run device Ω) (k : ℝ) (a : Ω) :=
  ∀ d, Tendsto (mean (source s a d)) atTop (𝓝 (k*d))

variable {s t : Run device Ω} {a : Ω}

/-- Computation of the proposed physical score uses no observed word
frequency or entropy equality as input. -/
theorem amounts (h : Scale p r k) (first : settled s k a) (second : settled t k a)
    (z u : Zone) {T d : ℕ} (time : d ≤ T) :
    let J := k*d + potential p r z u
    Tendsto (total s t a z u T d) atTop (𝓝 (2*J)) ∧
    Tendsto (mean (D0.Far.saved z u T d)) atTop (𝓝 J) ∧
    Tendsto (net s t a z u T d) atTop (𝓝 J) := by
  have c := ((first d).add (second d)).add (full_move h z u T)
  have i := one_answer h z u time
  have n := c.sub i
  have e : k*d+k*d+2*potential p r z u=2*(k*d+potential p r z u) := by ring
  rw [e] at c n
  rw [show ∀ j : ℝ, 2*j-j=j from fun j => by ring] at n
  exact ⟨c,i,n⟩

theorem predicted (h : Scale p r k) (first : settled s k a) (second : settled t k a)
    (u : Orders d z) (e : Orders 1 (arriving d z u)) {T : ℕ} (time : d+1 ≤ T) :
    Tendsto (step s t a u e T) atTop (𝓝 (stepPrice p r k (arriving d z u) e)) := by
  have before := (amounts h first second z (arriving d z u) (by omega : d ≤ T)).2.2
  have after := (amounts h first second z (arriving 1 (arriving d z u) e) time).2.2
  have both := after.sub before
  have eq : k*↑(d+1:ℕ)+potential p r z (arriving 1 (arriving d z u) e) -
      (k*d+potential p r z (arriving d z u)) = stepPrice p r k (arriving d z u) e := by
    unfold stepPrice potential
    push_cast
    ring
  rw [eq] at both
  exact both

variable [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
  {P : VerificationProtocol} {Y Z : Ω → Ω} {H : HistoryBook μ z}

theorem measured (h : Scale p r k) (V : VerificationContract P)
    (v : Signal s Y μ) (tests : Probes s μ P r k Y) :
    ∀ᵐ a ∂μ, source s a = raw s a 0 ∧ settled s k a := by
  filter_upwards [recover h V v tests,v.all h V tests] with x e clock
  refine ⟨e.1,fun d => ?_⟩
  rw [e.1]
  have top (n : ℕ) : s.priceAt x 0 n ≤ k*n+2 := by
    rw [clock]; linarith [(v.band h (Y^[0+n] x)).2,(v.band h (Y^[0] x)).1]
  exact D0.Far.boundary (d:=d) (paid:=s.priceAt x 0 d) (R:=s.priceAt x (0+d))
    (paid_floor s h v.tests x 0) top (Eventually.of_forall fun n => (s.chain x 0 d n).symm)

theorem from_meters (h : Scale p r k) (V : VerificationContract P)
    (one : Signal s Y μ) (oneTest : Probes s μ P r k Y)
    (two : Signal t Z μ) (twoTest : Probes t μ P r k Z) :
    ∀ᵐ a ∂μ, ∀ z : Zone, ∀ d : ℕ, ∀ u : Orders d z, ∀ e : Orders 1 (arriving d z u),
      ∀ T ≥ d+1, Tendsto (step s t a u e T) atTop
        (𝓝 (stepPrice p r k (arriving d z u) e)) := by
  filter_upwards [measured h V one oneTest,measured h V two twoTest] with x l g
  exact fun _ _ u e _ time => predicted h l.2 g.2 u e time

/-- The full old table, including refusals. Equality holds for every
finite N, prior to taking any mean limit. -/
theorem same_account (h : Scale p r k) (V : VerificationContract P)
    (one : Instrument s H Y) (test : Trials s H P)
    (active : 0 < μ.real ((H.frame d).atZone z))
    (two : Instrument t H Z) (other : Probes t μ P r k Z)
    (u : Orders d z) (e : Orders 1 (arriving d z u)) {T : ℕ} (time : d+1 ≤ T) :
    ∃ i j, SameRun.Quoted one two u T i ∧
      SameRun.Quoted one two (D0.Bias.attach d z u e) T j ∧
      ∀ᵐ a ∂μ, ∀ N,
        step s t a u e T N =
          (cost (raw s a 0) (raw t a 0) z (arriving 1 (arriving d z u) e) T (d+1) N -
           cost (raw s a 0) (raw t a 0) z (arriving d z u) T d N) -
          SameRun.increment i j N := by
  have act : 0 < μ.real ((H.frame (d+1)).atZone z) := by rw [H.same]; exact active
  obtain ⟨i,b⟩ := (SameRun.unique h V one test active two u T (by omega)).exists
  obtain ⟨j,c⟩ := (SameRun.unique h V one test act two (D0.Bias.attach d z u e) T time).exists
  have old := SameRun.amount h V one test active two u (by omega : d ≤ T) b
  have new := SameRun.amount h V one test act two _ time c
  rw [D0.Bias.complete] at new
  refine ⟨i,j,b,c,?_⟩
  filter_upwards [recover h V one.signal (Trials.probes h one test),
    recover h V two.signal other] with x l g
  intro N
  unfold step net total SameRun.increment
  rw [old,new,l.1,g.1]
  ring

#print axioms D0.Origin.Forecast.amounts
#print axioms D0.Origin.Forecast.predicted
#print axioms D0.Origin.Forecast.measured
#print axioms D0.Origin.Forecast.from_meters
#print axioms D0.Origin.Forecast.same_account
end D0.Origin.Forecast
