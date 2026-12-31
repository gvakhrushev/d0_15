import PriceGap

/-!
Finite, observable tolerance at fixed remaining horizon m. Only three
endpoint tariffs appear. No stationarity, convergence or uniformity
requirement is put on the rivals.
-/
noncomputable section
namespace D0.Origin.Competition
open D0.ScenePrice D0.Bias D0.Bias.EdgeBill D0.Stationary D0.Far
open D0.Foundation.EndogenousActionQuantum D0.Foundation.VerifiabilityNecessity
open MeasureTheory Filter
open scoped Topology

variable {Ω : Type} {D E : ProspectiveDynamics} {p r k : ℝ} {Y Z : Ω → Ω}
  {s : Run D Ω} {t : Run E Ω} {x : Ω} {i d m N : ℕ} {z u : Zone}

def error (p r k : ℝ) (z u : Zone) (m N : ℕ) :=
  |offset z u m N - (potential p r z u - k)|

def radius (p r k : ℝ) (z : Zone) (m N : ℕ) :=
  max (error p r k z .a m N) (max (error p r k z .b m N) (error p r k z .c m N))
    + (32/11)/(N:ℝ)

theorem vanishes (h : Scale p r k) (z : Zone) (m : ℕ) :
    Tendsto (radius p r k z m) atTop (𝓝 0) := by
  have limit (u : Zone) : Tendsto (error p r k z u m) atTop (𝓝 0) := by
    simpa [error] using ((offset_limit h z u m).sub_const (potential p r z u - k)).abs
  simpa [radius] using ((limit .a).max ((limit .b).max (limit .c))).add
    (tendsto_const_div_atTop_nhds_zero_nat (32/11:ℝ))

theorem covers (p r k : ℝ) (z u : Zone) (m N : ℕ) :
    |offset z u m N - (potential p r z u - k)| + (32/11)/(N:ℝ) ≤ radius p r k z m N := by
  unfold radius
  refine add_le_add_left ?_ _
  cases u
  · exact le_max_left _ _
  · exact le_max_of_le_right (le_max_left _ _)
  · exact le_max_of_le_right (le_max_right _ _)

theorem floor_rate (h : Scale p r k) (v : s.Replay) (other : t.Replay)
    {a b : ℝ} (one : makes s x i N a) (two : makes t x i N b) (pos : 0 < N) :
    2*k ≤ (a+b)/(N:ℝ) + (32/11)/(N:ℝ) := by
  rw [← add_div,le_div_iff₀ (by positivity : (0:ℝ)<N)]
  linarith [floor h v pos one,floor h other pos two]

theorem cheaper (h : Scale p r k) (v : s.Replay) (other : t.Replay)
    {a b : ℝ} (one : makes s x i N a) (two : makes t x i N b) (pos : 0 < N)
    (z u : Zone) (m : ℕ) :
    k + potential p r z u ≤ bill z u m N a b + radius p r k z m N := by
  unfold bill
  have le := covers p r k z u m N
  linarith [floor_rate h v other one two pos,neg_le_abs (offset z u m N - (potential p r z u - k))]

variable [MeasurableSpace Ω] {μ : Measure Ω}

theorem within (h : Scale p r k) (v : Signal s Y μ) (clock : Work.Clock s k Y x)
    (other : Signal t Z μ) (next : Work.Clock t k Z x) (o z u : Zone) (d m : ℕ) (pos : 0 < N) :
    panel s t x o z u d m N ≤ k + potential p r z u + radius p r k z m N := by
  rw [account]
  have upper : (s.priceAt x (d+1) N + t.priceAt x (d+1) N)/(N:ℝ) ≤ 2*k+(32/11)/(N:ℝ) := by
    rw [div_le_iff₀ (by positivity : (0:ℝ)<N),add_mul,div_mul_cancel₀ _ (by positivity)]
    linarith [charged h v clock (d+1) N,charged h other next (d+1) N]
  unfold bill
  linarith [covers p r k z u m N,le_abs_self (offset z u m N - (potential p r z u - k))]

#print axioms D0.Origin.Competition.vanishes
#print axioms D0.Origin.Competition.covers
#print axioms D0.Origin.Competition.floor_rate
#print axioms D0.Origin.Competition.cheaper
#print axioms D0.Origin.Competition.within
end D0.Origin.Competition
