import Mechanical
import Direct

/-!
End-to-end implication on the stated message service. Inputs specify
no transition probabilities, entropy bound, optimal action or upper
clock bound. Execution of old tests and the accounting convention
remain physical premises. No claim of scientific acceptance.
-/
noncomputable section
namespace D0.Bias
open D0.ScenePrice D0.Stationary D0.Far D0.Foundation.EndogenousActionQuantum
open D0.Foundation.VerifiabilityNecessity MeasureTheory Filter

variable {Ω : Type} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
  {D E : ProspectiveDynamics} {x : Run D Ω} {y : Run E Ω}
  {Y Z : Ω → Ω} {P : VerificationProtocol}
  {z : Zone} {H : HistoryBook μ z} {p r k : ℝ}

theorem dictionary {d L : ℕ} {u v : Orders d z}
    (same : arriving d z u = arriving d z v) (hd : 0 < d) (hi : 0 < L) :
    ∃ t, Tables z u v L t := by
  obtain ⟨_,_,h⟩ := roots
  exact exists_tables h same hd hi

variable (h : Scale p r k) (V : VerificationContract P)
  (first : Instrument x H Y) (second : Instrument y H Z)
  (tests : Program x H P) (other : Sample y H P)
include h V first tests

theorem distribution (d : ℕ) (u : Orders d z) :
    μ.real ((H.frame d).named z u) =
      weight r d z u * μ.real ((H.frame d).atZone z) :=
  H.law h V (exchanges h first.signal.tests tests) d u

theorem information (d : ℕ) (active : 0 < μ.real ((H.frame d).atZone z)) :
    (∑ u, observed (H.frame d) μ z u) = 1 ∧
    (∑ u, observed (H.frame d) μ z u * (k*d+potential p r z (arriving d z u))) =
      -(∑ u, observed (H.frame d) μ z u * Real.logb p (observed (H.frame d) μ z u)) :=
  gain h active (distribution h V first tests d)

include second other

/-- Full price in the actual-list convention. Applies at every
confirmed path, including all horizons of the order before interruption. -/
theorem book (d : ℕ) (u : Orders d z) (active : 0 < μ.real ((H.frame d).atZone z)) :
    0 < μ.real ((H.frame d).named z u) ∧
    ∀ᵐ a ∂μ, a ∈ (H.frame d).named z u →
      first.identify d (x.here 0 a) (x.prefixAt 0 d a) = ⟨z,u⟩ ∧
      second.identify d (y.here 0 a) (y.prefixAt 0 d a) = ⟨z,u⟩ ∧
      Report p (H.frame d) μ z u (raw x a 0 d) (raw y a 0 d) :=
  paid h V (first.link h (sample tests) d) (second.link h other d) active
    (distribution h V first tests d u)

/-- True offers for the remaining work. Also exhibit the optimizing
unchanged action lists in every sufficiently late window of 17. -/
theorem with_offers (qx : Quotes x μ) (qy : Quotes y μ)
    (d : ℕ) (u : Orders d z) (active : 0 < μ.real ((H.frame d).atZone z)) :
    0 < μ.real ((H.frame d).named z u) ∧
    ∀ᵐ a ∂μ, a ∈ (H.frame d).named z u →
      Report p (H.frame d) μ z u (x.charge a 0 d) (y.charge a 0 d) ∧
      ∀ i j, ∀ᶠ n in atTop, ∃ l : ℕ, l ≤ 16 ∧
        x.HasRun a i (n+l) ∧ y.HasRun a j (n+l) :=
  offered_prices h V (first.link h (sample tests) d) (second.link h other d)
    active (distribution h V first tests d u) qx qy

#print axioms dictionary
#print axioms distribution
#print axioms information
#print axioms book
#print axioms with_offers
end D0.Bias
