import D0.Geometry.FibonacciBratteliRefinement
import D0.Spectral.CanonicalRefinementScaleFlow
import D0.Spectral.AlphaPresentCoreMaximalityNoGo

/-! D0-FINAL-RESEARCH-TO-CLOSURE-MAP-001 uses only the Fibonacci identity,
the defined scale sequence and a geometric sum for three growth rates.
The assumptions of a physical scaling argument must still be verified. -/

namespace D0.Verification.FinalResearchClosureBoundary

open D0

theorem final_research_closure_boundary :
    (D0.Geometry.FibonacciBratteliRefinement.Mphi ^ 2
        = D0.Geometry.FibonacciBratteliRefinement.Mphi + 1)
      ∧ (∀ N : ℕ, D0.Spectral.CanonicalRefinementScaleFlow.Lambda (N + 1)
          / D0.Spectral.CanonicalRefinementScaleFlow.Lambda N = phi)
      ∧ (∀ a : ℕ, a ≤ 2 →
          Summable (fun M : ℕ => (D0.Spectral.AlphaPresentCoreMaximalityNoGo.rate a) ^ M)) := by
  refine ⟨D0.Geometry.FibonacciBratteliRefinement.perron_eigenvalue_golden,
          D0.Spectral.CanonicalRefinementScaleFlow.scale_ratio_forced, ?_⟩
  exact D0.Spectral.AlphaPresentCoreMaximalityNoGo.alpha_present_core_maximality_nogo.1

end D0.Verification.FinalResearchClosureBoundary
