import D0.Condensed.IncrementMetricPrecision
import D0.Condensed.IncrementMetricMissing
import D0.Condensed.IncrementMetricControls

/-!
# Metric readings from differences on a common carrier
-/

noncomputable section

namespace D0.Condensed.IncrementMetric

open MeasureKernel Filter Topology

variable {p B : ℝ} {T : LightProfinite.{0}} (u : Data p B T)

/-- The endpoint reading from the residual cell of the ten zero-mass towers.
No continuous value on the singleton at infinity is assumed. -/
theorem measure_limit (hp : 0 < p) (h1 : p ≤ 1) (t : T) (a b : Fin 4) :
    Tendsto (fun n => minkowski4 a b -
      (pack hp h1 (u.stream (sym4Index a b))).val.star n t) atTop (𝓝 (u.endpoint t a b)) := by
  simp_rw [← u.measure_read hp h1]
  exact u.tendsto_entry hp h1 t a b

end D0.Condensed.IncrementMetric
