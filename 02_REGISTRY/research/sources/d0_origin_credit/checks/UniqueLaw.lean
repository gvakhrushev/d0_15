import Forecast

/-!
Strict entropy test of the price prediction, including zero trial
probabilities. The observed law is identified through the independent
replacement trials. No minimization postulate is used to select it.
-/
noncomputable section
namespace D0.Origin.Forecast
open D0.ScenePrice D0.Meter D0.Foundation.EndogenousActionQuantum
open D0.Foundation.VerifiabilityNecessity D0.Bias D0.Stationary D0.Far
open D0.Bias.EdgeBill
open MeasureTheory Filter
open scoped Topology

variable {p r k : ℝ} {A : Type} [Fintype A]

def probability (w : A → ℝ) := (∀ e, 0 ≤ w e) ∧ (∑ e, w e) = 1
def entropy (p : ℝ) (w : A → ℝ) := -(∑ e, w e * Real.logb p (w e))
def expected (w c : A → ℝ) := ∑ e, w e * c e

/-- Tangency in the original base. The omitted outcome x=0 has
strictly positive excess over the supporting line. -/
theorem tangent {x y : ℝ} (hp : 1 < p) (hx : 0 ≤ x) (hy : 0 < y) (ne : x ≠ y) :
    (x-y)/Real.log p < x*(-Real.logb p y) + x*Real.logb p x := by
  have log := Real.log_pos hp
  unfold Real.logb
  rw [← neg_div,mul_div_assoc',mul_div_assoc',← add_div]
  apply (div_lt_div_iff_of_pos_right log).mpr
  rcases hx.eq_or_lt with h|h
  · subst x; simpa using hy
  have a := Real.log_lt_sub_one_of_pos (div_pos hy h)
    (by intro e; exact ne ((div_eq_one_iff_eq h.ne').mp e).symm)
  rw [Real.log_div hy.ne' h.ne'] at a
  have b := mul_lt_mul_of_pos_left a h
  rw [mul_sub,mul_sub,mul_div_cancel₀ _ h.ne'] at b
  linarith

theorem strict {w q c : A → ℝ} (hp : 1 < p) (positive : ∀ e, 0 < q e)
    (total : (∑ e, q e) = 1) (prices : ∀ e, c e = -Real.logb p (q e))
    (law : probability w) (other : w ≠ q) : entropy p w < expected w c := by
  have per (e) (ne : w e ≠ q e) :
      (w e-q e)/Real.log p < w e*c e + w e*Real.logb p (w e) := by
    rw [prices]; exact tangent hp (law.1 _) (positive _) ne
  have nonneg (e) : (w e-q e)/Real.log p ≤ w e*c e + w e*Real.logb p (w e) := by
    by_cases eq : w e = q e
    · rw [eq,prices]; simp
    · exact (per e eq).le
  obtain ⟨e,ne⟩ := Function.ne_iff.mp other
  have sum := Finset.sum_lt_sum (s:=Finset.univ) (fun i _ => nonneg i)
    ⟨e,Finset.mem_univ _,per e ne⟩
  rw [← Finset.sum_div,Finset.sum_sub_distrib,law.2,total,sub_self,zero_div,
    Finset.sum_add_distrib] at sum
  unfold entropy expected
  linarith

/-- Prices alone normalize a candidate and distinguish it from every
other distribution on the *same* named outcomes. -/
theorem predicted_law (h : Scale p r k) (z : Zone) :
    let Q := weight r 1 z
    let J := stepPrice p r k z
    probability Q ∧ (∀ e, Q e = p ^ (-J e)) ∧
    (∀ w, probability w → entropy p w ≤ expected w J ∧
      (entropy p w = expected w J ↔ w = Q)) := by
  have hp : 1 < p := by linarith [h.lo]
  have code (e : Orders 1 z) : stepPrice p r k z e = -Real.logb p (weight r 1 z e) := by
    rw [points h,stepPrice,Nat.cast_one,mul_one]
  refine ⟨⟨fun e => (weight_pos h _ _ e).le,weight_sum h _ _⟩,?_,?_⟩
  · intro e
    rw [code,neg_neg]
    exact (Real.rpow_logb (by linarith : 0 < p) hp.ne' (weight_pos h _ _ _)).symm
  intro w law
  by_cases eq : w = weight r 1 z
  · have ok : entropy p w = expected w (stepPrice p r k z) := by
      rw [eq,entropy,expected,← Finset.sum_neg_distrib]
      exact Finset.sum_congr rfl fun e _ => by rw [code,mul_neg]
    exact ⟨ok.le,iff_of_true ok eq⟩
  · have lt := strict hp (weight_pos h _ _) (weight_sum h _ _) code law eq
    exact ⟨lt.le,iff_of_false lt.ne eq⟩

variable {Ω : Type} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
  {s t : Run device Ω} {P : VerificationProtocol} {Y Z : Ω → Ω} {z : Zone}
  {H : HistoryBook μ z} {d : ℕ}

/-- Apply the independent old-history law only after computing the
prediction from meter probes. The score limit and equality criterion
are both on the full retained prefix. -/
theorem actual_law (h : Scale p r k) (V : VerificationContract P)
    (one : Instrument s H Y) (test : Trials s H P)
    (active : 0 < μ.real ((H.frame d).atZone z))
    (two : Instrument t H Z) (other : Probes t μ P r k Z) (u : Orders d z) :
    let Q := nextMass H u
    let J := stepPrice p r k (arriving d z u)
    0 < H.value d u ∧ probability Q ∧ (∀ e, Q e = p ^ (-J e)) ∧
    (∀ w, probability w → entropy p w ≤ expected w J ∧
      (entropy p w = expected w J ↔ w = Q)) ∧
    (∀ᵐ a ∂μ, ∀ T ≥ d+1, (∀ e, Tendsto (step s t a u e T) atTop (𝓝 (J e))) ∧
      ∀ w, Tendsto (fun N => ∑ e, w e * step s t a u e T N) atTop (𝓝 (expected w J))) := by
  have ref : nextMass H u = weight r 1 (arriving d z u) :=
    funext fun e => (Trials.conditional h V one test u e active).2
  have live : 0 < H.value d u := (D0.Bias.measured h active
    (Trials.law h V one test d u)).1
  have exam := predicted_law h (arriving d z u)
  dsimp only
  rw [ref]
  refine ⟨live,exam.1,exam.2.1,exam.2.2,?_⟩
  filter_upwards [from_meters h V one.signal (Trials.probes h one test)
    two.signal other] with a f
  intro T time
  exact ⟨fun e => f z d u e T time,fun w =>
    tendsto_finsetSum _ fun e _ => (f z d u e T time).const_mul (w e)⟩

#print axioms D0.Origin.Forecast.tangent
#print axioms D0.Origin.Forecast.strict
#print axioms D0.Origin.Forecast.predicted_law
#print axioms D0.Origin.Forecast.actual_law
end D0.Origin.Forecast
