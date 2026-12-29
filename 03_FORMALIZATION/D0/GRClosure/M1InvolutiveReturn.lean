import Mathlib.Analysis.Normed.Operator.Basic
import Mathlib.NumberTheory.Real.GoldenRatio
import Mathlib.Order.Filter.AtTopBot.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-!
# Golden scaling and a return estimate

Research draft. The same step is prescribed twice in the ratio. The distance identity
cancels reciprocal scale factors. A quadratic bound on the return error
and a bounded lift imply decay of the weighted error.
-/

namespace D0.GRClosure

open Filter Topology
open scoped goldenRatio

/-- Exact golden scaling identity `φ⁻¹ + φ⁻² = 1` used in the M1 base-fiber refinement. -/
theorem golden_base_fiber_partition : φ⁻¹ + (φ⁻¹) ^ 2 = 1 := by
  have hφ : φ ≠ 0 := Real.goldenRatio_pos.ne'
  have hsq : φ ^ 2 = φ + 1 := Real.goldenRatio_sq
  calc
    φ⁻¹ + (φ⁻¹) ^ 2 = (φ + 1) / φ ^ 2 := by
      field_simp [hφ]
    _ = φ ^ 2 / φ ^ 2 := by rw [← hsq]
    _ = 1 := div_self (pow_ne_zero 2 hφ)

/-- The ratio of a positive prescribed step to itself is one. -/
theorem m1_dynamical_light_cone_unity (step0 : ℝ) (h0 : 0 < step0) (n : ℕ) :
    (step0 * (φ⁻¹) ^ n) / (step0 * (φ⁻¹) ^ n) = 1 := by
  have hpos : 0 < step0 * (φ⁻¹) ^ n := mul_pos h0 (pow_pos (inv_pos.mpr Real.goldenRatio_pos) n)
  exact div_self hpos.ne'

/-- A prescribed scale factor cancels its inverse. -/
theorem m1_connes_distance_scaling (d0 : ℝ) (n : ℕ) :
    (d0 * (φ⁻¹) ^ n) * φ ^ n = d0 := by
  have hφ : φ ≠ 0 := Real.goldenRatio_pos.ne'
  rw [mul_assoc, ← mul_pow, inv_mul_cancel₀ hφ, one_pow, mul_one]

/-- The weighted error decays under a quadratic return bound and bounded lift. -/
theorem quasi_involutive_return_closure
    {E : Type*} [NormedRing E] [NormOneClass E]
    (T : ℕ → E) (h liftNorm : ℕ → ℝ) (C M : ℝ)
    (hM : 0 ≤ M)
    (hLiftNonneg : ∀ n, 0 ≤ liftNorm n)
    (hLiftBound : ∀ n, liftNorm n ≤ M)
    (hReturn : ∀ n, ‖T n ^ 2 - 1‖ ≤ C * (h n) ^ 2)
    (hMesh : Tendsto h atTop (𝓝 0)) :
    Tendsto (fun n => (1 + liftNorm n) * ‖T n ^ 2 - 1‖) atTop (𝓝 0) := by
  have hsq : Tendsto (fun n => (1 + M) * (C * (h n) ^ 2)) atTop (𝓝 0) := by
    have h2 : Tendsto (fun n => (h n) ^ 2) atTop (𝓝 0) := by
      simpa using hMesh.pow 2
    simpa only [mul_zero] using (h2.const_mul C).const_mul (1 + M)
  refine squeeze_zero (fun n => mul_nonneg (by linarith [hLiftNonneg n]) (norm_nonneg _))
    (fun n => ?_) hsq
  calc
    (1 + liftNorm n) * ‖T n ^ 2 - 1‖
        ≤ (1 + M) * ‖T n ^ 2 - 1‖ :=
          mul_le_mul_of_nonneg_right (by linarith [hLiftBound n]) (norm_nonneg _)
    _ ≤ (1 + M) * (C * (h n) ^ 2) :=
          mul_le_mul_of_nonneg_left (hReturn n) (by linarith)

end D0.GRClosure
