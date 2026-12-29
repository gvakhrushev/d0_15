import D0.Bridge.SICalibrationClosure
import D0.Dynamics.TraceHeatCapacityGravity
import Mathlib.Tactic

/- Quantify over the actual input types. No use of CoreProducesSIConstants or
   of either theorem identifying saturation with boundary encoding. -/
namespace D0Audit
open D0.Bridge D0.Dynamics
noncomputable section

def calibration (a b : ℝ) (z : ℝ × ℝ × ℝ) : ExternalSICalibration where
  H0 := z.1
  GN := z.2.1
  Lambda := z.2.2
  c0 := a
  c2 := b
  units_declared := True

def numbers (v : SIMacroscopicPhysics) : ℝ × ℝ × ℝ := (v.H0,v.GN,v.Lambda)

theorem free_SI (c : DimensionlessCoreTraces) (a b : ℝ) (z : ℝ × ℝ × ℝ) :
    ∃ v : ExternalSICalibration, v.units_declared ∧ v.c0 = a ∧ v.c2 = b ∧
      calibratedAction c v = a * c.a0 + b * c.a2 ∧ numbers (derive_physical_observables c v) = z :=
  ⟨calibration a b z, trivial, rfl, rfl, rfl, rfl⟩

theorem no_SI_predictor (c : DimensionlessCoreTraces) (a b : ℝ)
    (f : DimensionlessCoreTraces → ℝ → ℝ × ℝ × ℝ) :
    ¬(∀ v : ExternalSICalibration, v.units_declared → v.c0 = a → v.c2 = b →
        0 < v.H0 → 0 < v.GN → 0 < v.Lambda →
        f c (calibratedAction c v) = numbers (derive_physical_observables c v)) := by
  intro h
  have h1 : f c (a*c.a0 + b*c.a2) = (1,1,1) :=
    h (calibration a b (1,1,1)) trivial rfl rfl zero_lt_one zero_lt_one zero_lt_one
  have h2 : f c (a*c.a0 + b*c.a2) = (2,2,2) :=
    h (calibration a b (2,2,2)) trivial rfl rfl (by change (0:ℝ) < 2; norm_num)
      (by change (0:ℝ) < 2; norm_num) (by change (0:ℝ) < 2; norm_num)
  have := h1.symm.trans h2
  norm_num at this

theorem saturation_without_horizon {G : D0.Gravity.FiniteArchiveGraph}
    (R : TraceHeatCapacityRegion G) :
    ∃ S : TraceHeatCapacityRegion G, S.region = R.region ∧ S.scale = R.scale ∧
        BoundaryCapacityForRegion S = BoundaryCapacityForRegion R ∧
        SaturatedRegion S ∧ RequiresBoundaryEncoding S ∧ ¬ HorizonRegion S := by
  let m := max (BoundaryCapacityForRegion R) 0 + 1
  have he : 0 ≤ m := add_nonneg (le_max_right _ _) zero_le_one
  have h : BoundaryCapacityForRegion R < m :=
    lt_of_le_of_lt (le_max_left _ _) (lt_add_one _)
  let S : TraceHeatCapacityRegion G := { R with localHeatContent := m, heat_nonnegative := he }
  exact ⟨S, rfl, rfl, rfl, h.le, h.le, ne_of_gt h⟩

#print axioms free_SI
#print axioms no_SI_predictor
#print axioms saturation_without_horizon
end
end D0Audit
