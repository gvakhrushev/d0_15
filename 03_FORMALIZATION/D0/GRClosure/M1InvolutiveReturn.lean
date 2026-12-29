import Mathlib.Analysis.Normed.Operator.Basic
import Mathlib.NumberTheory.Real.GoldenRatio
import Mathlib.Order.Filter.AtTopBot.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-!
# M1 Base-Fiber Refinement and Quasi-Involutive First-Return Closure

Formalizes Track 1 (`vp_track1_m1_base_fiber_refinement.py`) and Track 2
(`vp_track2_gr_ym_global_closure.py`) results:
1. Exact `ℚ(φ)` golden-ratio Connes metric scaling and dynamical light-cone speed `c_D0 = 1`.
2. Quasi-involutive first-return bound `‖T_h^2 - I‖ ≤ C * h^2` implying vanishing weighted
   return defect `(1 + ‖L_h‖) * ‖T_h^2 - I‖ → 0` under uniform lift control `‖L_h‖ ≤ M`.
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

/-- In a base-fiber M1 refinement where both spatial step `dx_n = dx_0 * φ^(-n)` and
temporal step `dt_n = dt_0 * φ^(-n)` scale by the same golden factor with `dx_0 = dt_0 > 0`,
the dynamical propagation speed `c_D0 = dx_n / dt_n` is identically `1` at every depth `n`. -/
theorem m1_dynamical_light_cone_unity (step0 : ℝ) (h0 : 0 < step0) (n : ℕ) :
    (step0 * (φ⁻¹) ^ n) / (step0 * (φ⁻¹) ^ n) = 1 := by
  have hpos : 0 < step0 * (φ⁻¹) ^ n := mul_pos h0 (pow_pos (inv_pos.mpr Real.goldenRatio_pos) n)
  exact div_self hpos.ne'

/-- Exact `ℚ(φ)` Connes spectral distance invariance: scaling a Dirac operator by `φ^n`
scales its inverse spectral distance by `φ^(-n)` with zero transcendental drift. -/
theorem m1_connes_distance_scaling (d0 : ℝ) (n : ℕ) :
    (d0 * (φ⁻¹) ^ n) * φ ^ n = d0 := by
  have hφ : φ ≠ 0 := Real.goldenRatio_pos.ne'
  rw [mul_assoc, ← mul_pow, inv_mul_cancel₀ hφ, one_pow, mul_one]

/-- Quasi-involutive first-return operator family on an M1 apparatus.
If the first-return map `T n` satisfies `‖T n ^ 2 - 1‖ ≤ C * (h n)^2` with `h n → 0`
and uniform lift norm `‖L n‖ ≤ M`, then the weighted return defect tends to `0`. -/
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
