import Linked

/-!
The three price limits, the probability of a named confirmed record,
and the conditional mean on one common observation space. For offers
with stable means we obtain the original D0 optimization conclusion too.
-/
noncomputable section
namespace D0.Bias
open D0.ScenePrice D0.Stationary D0.Far D0.Foundation.EndogenousActionQuantum
open D0.Foundation.VerifiabilityNecessity MeasureTheory Filter
open scoped Topology

variable {Ω : Type} {D D' : ProspectiveDynamics} {p r k : ℝ} {d : ℕ}
  {Y Y' : Ω → Ω} {s : Run D Ω} {t : Run D' Ω} {b : Stream d Ω} {z : Zone}
  {u : Orders d z} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
  {P : VerificationProtocol}

def observed (b : Stream d Ω) (μ : Measure Ω) (z : Zone) (u : Orders d z) :=
  μ.real (b.named z u) / μ.real (b.atZone z)

/-- Output to be proved, using the integer costs of the single old address. -/
def Report (p : ℝ) (b : Stream d Ω) (μ : Measure Ω) (z : Zone) (u : Orders d z)
    (l g : ℕ → ℝ) : Prop :=
  ∀ T ≥ d,
    let x := arriving d z u
    let J := -Real.logb p (observed b μ z u)
    let total := fun N => mean l N + mean g N + mean (moved z x T) N
    Tendsto total atTop (𝓝 (2*J)) ∧
    Tendsto (mean (saved z x T d)) atTop (𝓝 J) ∧
    Tendsto (fun N => total N - mean (saved z x T d) N) atTop (𝓝 J)

omit [IsProbabilityMeasure μ] in
theorem measured (h : Scale p r k)
    (active : 0 < μ.real (b.atZone z))
    (law : μ.real (b.named z u) = weight r d z u * μ.real (b.atZone z)) :
    0 < μ.real (b.named z u) ∧ -Real.logb p (observed b μ z u) =
      k*d+potential p r z (arriving d z u) := by
  unfold observed
  rw [law,mul_div_cancel_right₀ _ active.ne']
  exact ⟨mul_pos (weight_pos h _ _ _) active,points h _ _ _⟩

variable (h : Scale p r k) (V : VerificationContract P)
  (left : Link s b μ P r k Y) (right : Link t b μ P r k Y')
  (active : 0 < μ.real (b.atZone z))
  (mass : μ.real (b.named z u) = weight r d z u * μ.real (b.atZone z))
include h V left right active mass

/-- Paid execution at all later deadlines, not a price query. -/
theorem paid :
    0 < μ.real (b.named z u) ∧
    ∀ᵐ y ∂μ, y ∈ b.named z u →
      left.identify (s.here 0 y) (s.prefixAt 0 d y) = ⟨z,u⟩ ∧
      right.identify (t.here 0 y) (t.prefixAt 0 d y) = ⟨z,u⟩ ∧
      Report p b μ z u (raw s y 0 d) (raw t y 0 d) := by
  obtain ⟨ok,law⟩ := measured h active mass
  refine ⟨ok,?_⟩
  filter_upwards [left.actual h V,right.actual h V] with y a c
  intro mem
  refine ⟨(left.issued y).trans mem,(right.issued y).trans mem,?_⟩
  intro T stop
  let x := arriving d z u
  let J := k*d + potential p r z x
  have sum := ((a 0 d).add (c 0 d)).add (full_move h z x T)
  rw [show k*d + k*d + 2*potential p r z x = 2*J by unfold J; ring] at sum
  have info : Tendsto (mean (saved z x T d)) atTop (𝓝 J) := one_answer h z x stop
  have net := sum.sub info
  rw [show 2*J-J=J by ring] at net
  rw [law]
  exact ⟨sum,info,net⟩

/-- The alternative rule of charging the true least offers. Its extra
readings concern availability, not optimality of actual lists. -/
theorem offered_prices (qs : Quotes s μ) (qt : Quotes t μ) :
    0 < μ.real (b.named z u) ∧
    ∀ᵐ y ∂μ, y ∈ b.named z u →
      Report p b μ z u (s.charge y 0 d) (t.charge y 0 d) ∧
      ∀ i j, ∀ᶠ n in atTop, ∃ l : ℕ, l ≤ 16 ∧
        s.HasRun y i (n+l) ∧ t.HasRun y j (n+l) := by
  obtain ⟨ok,law⟩ := measured h active mass
  have l := left.reviewed h V qs
  have g := right.reviewed h V qt
  refine ⟨ok,?_⟩
  filter_upwards [Run.book03 h s t l g,
    s.synchronized t h l left.signal.tests g right.signal.tests] with y prices synced
  intro _
  refine ⟨?_,synced⟩
  intro T stop
  rw [law]
  exact prices 0 d T stop z (arriving d z u)

omit left right mass V [IsProbabilityMeasure μ] in
theorem gain
    (program : ∀ v : Orders d z, μ.real (b.named z v) = weight r d z v * μ.real (b.atZone z)) :
    (∑ v, observed b μ z v) = 1 ∧
    (∑ v, observed b μ z v * (k*d+potential p r z (arriving d z v))) =
      -(∑ v, observed b μ z v * Real.logb p (observed b μ z v)) := by
  constructor
  · have e (v : Orders d z) : observed b μ z v = weight r d z v := by
      rw [observed,program v,mul_div_cancel_right₀ _ active.ne']
    simp only [e,weight_sum h]
  · rw [← Finset.sum_neg_distrib]
    refine Finset.sum_congr rfl ?_
    intro v _
    have l : -Real.logb p (observed b μ z v) =
        k*d+potential p r z (arriving d z v) := (measured h active (program v)).2
    rw [← l,mul_neg]

#print axioms paid
#print axioms offered_prices
#print axioms gain
end D0.Bias
