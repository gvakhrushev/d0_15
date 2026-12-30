import BoundedClock

/-!
An observed order is recoverable from the same initial state and
the action list actually used in both D0 runs. Keep two accounting
conventions separate: the remaining paid execution (66), and the
least offered residual (which needs an extra stability check).
-/
noncomputable section
namespace D0.Bias
open D0.ScenePrice D0.Stationary D0.Far D0.Foundation.EndogenousActionQuantum
open D0.Foundation.VerifiabilityNecessity MeasureTheory Filter
open scoped Topology

variable {Ω : Type} {D : ProspectiveDynamics} {p r k : ℝ} {d : ℕ}
  {Y : Ω → Ω} {s : Run D Ω} {b : Stream d Ω} {z : Zone} {u : Orders d z}
  [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
  {P : VerificationProtocol}

abbrev Item (d : ℕ) := (t : Zone) × Orders d t

structure Link (s : Run D Ω) (b : Stream d Ω) (μ : Measure Ω) (P : VerificationProtocol)
    (r k : ℝ) (Y : Ω → Ω) where
  signal : Signal s Y μ
  calibration : Probes s μ P r k Y
  identify : D.State → List D.Action → Item d
  issued : ∀ y, identify (s.here 0 y) (s.prefixAt 0 d y) = ⟨b.loc y,b.run y⟩

def raw (s : Run D Ω) (y : Ω) (i d n : ℕ) :=
  s.priceAt y i d + s.priceAt y (i+d) n - s.priceAt y i n

structure Quotes (s : Run D Ω) (μ : Measure Ω) : Prop where
  measured : ∀ i n, Measurable (fun y => (s.quote i n y:ℝ))
  stable : ∀ i n, (∫ y, (s.quote (i+1) n y:ℝ) ∂μ) = ∫ y, (s.quote i n y:ℝ) ∂μ

namespace Link

variable (a : Link s b μ P r k Y) (h : Scale p r k) (V : VerificationContract P)

include a h V

theorem high :
    ∀ᵐ y ∂μ, ∀ i n, s.priceAt y i n ≤ k*n + 2 := by
  filter_upwards [a.signal.all h V a.calibration] with y hy
  intro i n
  rw [hy]
  linarith [(a.signal.band h (Y^[i+n] y)).2,(a.signal.band h (Y^[i] y)).1]

theorem actual :
    ∀ᵐ y ∂μ, ∀ i g, Tendsto (mean (raw s y i g)) atTop (𝓝 (k*g)) := by
  filter_upwards [a.high h V] with y hy
  intro i g
  exact boundary (d:=g) (paid:=s.priceAt y i g) (R:=s.priceAt y (i+g))
    (paid_floor s h a.signal.tests y i) (hy i)
    (Eventually.of_forall fun n => (s.chain y i g n).symm)

theorem reviewed (qs : Quotes s μ) : Run.Evidence s μ k 2 := by
  have high := a.high h V
  have i : Integrable (starting s) μ := by
    apply Integrable.of_bound a.signal.obs.aestronglyMeasurable (k+2)
    filter_upwards [high] with y hy
    rw [Real.norm_eq_abs,abs_of_nonneg (Nat.cast_nonneg _)]
    simpa only [first, starting, Nat.cast_one,mul_one] using hy 0 1
  refine ⟨s.receipt_floor h a.signal.tests,?_,?_,?_,qs.stable,2,?_⟩
  · intro t
    simp only [a.signal.sync]
    exact ((a.signal.stable.iterate t).integrable_comp i.1).mpr i
  · intro j n
    apply Integrable.of_bound (qs.measured j n).aestronglyMeasurable (k*n+2)
    filter_upwards [high] with y hy
    rw [Real.norm_eq_abs,abs_of_nonneg (Nat.cast_nonneg _)]
    exact (s.covers y j n).trans (hy j n)
  · intro t j
    simp only [a.signal.sync,shift (a.signal.stable.iterate _) i]
  · intro n
    filter_upwards [high] with y hy
    exact hy 0 n

#print axioms high
#print axioms actual
#print axioms reviewed

end Link
end D0.Bias
