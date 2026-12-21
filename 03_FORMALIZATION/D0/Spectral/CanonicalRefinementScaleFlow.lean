import Mathlib.Tactic
import D0.Core.Phi

/-!
# D0-PERRON-SCALE-FLOW-OWNER-001

The defined Perron scale `Λ_N = φ^N` has constant step ratio `φ`.
Finite path counts start at `2,3,5` and have varying ratios. Book 02 §02.15
keeps the choice of grading and the physical interpretation separate.
-/

namespace D0.Spectral.CanonicalRefinementScaleFlow

open D0

theorem phi_pos : 0 < phi := by unfold phi; positivity

/-- The Perron refinement-count scale at level `N`. -/
noncomputable def Lambda (N : ℕ) : ℝ := phi ^ N

/-- The step ratio of `Lambda` is `φ`. -/
theorem scale_ratio_forced (N : ℕ) : Lambda (N + 1) / Lambda N = phi := by
  unfold Lambda
  rw [pow_succ, mul_comm, mul_div_assoc, div_self (pow_ne_zero N (ne_of_gt phi_pos)), mul_one]

/-- The step ratio is independent of the level `N` (a single canonical scale-flow rate `φ`). -/
theorem scale_ratio_constant (M N : ℕ) : Lambda (M + 1) / Lambda M = Lambda (N + 1) / Lambda N := by
  rw [scale_ratio_forced, scale_ratio_forced]

/-- The prescribed Perron scale has the same ratio at every level. -/
theorem perron_scale_flow_owner :
    (∀ N : ℕ, Lambda (N + 1) / Lambda N = phi)
      ∧ (∀ M N : ℕ, Lambda (M + 1) / Lambda M = Lambda (N + 1) / Lambda N) :=
  ⟨scale_ratio_forced, scale_ratio_constant⟩

end D0.Spectral.CanonicalRefinementScaleFlow
