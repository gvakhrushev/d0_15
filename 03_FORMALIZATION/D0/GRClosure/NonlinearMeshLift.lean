import Mathlib.Analysis.Normed.Operator.Basic
import Mathlib.Order.Filter.AtTopBot.Basic
import Mathlib.Analysis.SpecificLimits.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-!
# Three estimates used in mesh calculations

Research draft. A right inverse controls the source norm. A scalar smallness inequality
gives decay of geometric powers. A periodic difference sum telescopes.
An iteration satisfying that estimate requires its own proof.
-/

namespace D0.GRClosure

open Filter Topology

/-- Curved-mesh right-inverse operator recovery: if `A ∘ R = id_W` as continuous linear
maps, then any bounded linear functional `source : W →L[ℝ] ℝ` is controlled by its
pullback `source ∘ A` times `‖R‖`. -/
theorem curved_mesh_right_inverse_recovery
    {V W : Type*}
    [NormedAddCommGroup V] [NormedSpace ℝ V]
    [NormedAddCommGroup W] [NormedSpace ℝ W]
    (A : V →L[ℝ] W) (R : W →L[ℝ] V) (source : W →L[ℝ] ℝ)
    (hRight : Function.RightInverse R A) :
    ‖source‖ ≤ ‖source.comp A‖ * ‖R‖ := by
  have hcomp : (source.comp A).comp R = source :=
    ContinuousLinearMap.ext fun w => congrArg source (hRight w)
  calc
    ‖source‖ = ‖(source.comp A).comp R‖ := congrArg norm hcomp.symm
    _ ≤ ‖source.comp A‖ * ‖R‖ := (source.comp A).opNorm_comp_le R

/-- Newton–Kantorovich quadratic contraction criterion:
if `α = M * L * η` satisfies `0 ≤ α < 1/2`, then `q = 2 * α` satisfies `0 ≤ q < 1`
and the quadratic-rate error bound `η * q^k` converges to `0` as `k → ∞`. -/
theorem kantorovich_contraction_limit
    (M L η : ℝ) (hM : 0 ≤ M) (hL : 0 ≤ L) (hη : 0 ≤ η)
    (hAlpha : M * L * η < 1 / 2) :
    let q := 2 * (M * L * η)
    0 ≤ q ∧ q < 1 ∧ Tendsto (fun k : ℕ => η * q ^ k) atTop (𝓝 0) := by
  intro q
  have hq0 : 0 ≤ q := by
    dsimp [q]
    positivity
  have hq1 : q < 1 := by
    dsimp [q]
    linarith
  refine ⟨hq0, hq1, ?_⟩
  have hpow : Tendsto (fun k : ℕ => q ^ k) atTop (𝓝 0) :=
    tendsto_pow_atTop_nhds_zero_of_lt_one hq0 hq1
  simpa only [mul_zero] using hpow.const_mul η

/-- Discrete forward-difference telescoping identity on `Fin n`:
`∑ k ∈ range n, (f (k + 1) - f k) = f n - f 0`, underlying the exact periodic
forward-difference `H⁻¹` Bianchi cancellation (`f n = f 0 ⇒ sum = 0`). -/
theorem forward_diff_periodic_bianchi (f : ℕ → ℝ) (n : ℕ) (hPer : f n = f 0) :
    (∑ k ∈ Finset.range n, (f (k + 1) - f k)) = 0 := by
  rw [Finset.sum_range_sub f n, hPer, sub_self]

end D0.GRClosure
