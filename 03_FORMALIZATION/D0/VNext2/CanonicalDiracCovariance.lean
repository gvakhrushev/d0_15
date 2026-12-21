import D0.VNext.CanonicalMartingaleDiracScale
import D0.Core.Phi
import Mathlib.Tactic

/-!
# D0-VNEXT2-SCENE-DIRAC-COVARIANCE-OWNER-001

Evaluate the ratio on scales satisfying InternallySourced. This leaves the link
between that assumption and a physical refinement open.
-/

namespace D0.VNext2.CanonicalDiracCovariance

open D0 D0.VNext.CanonicalMartingaleDiracScale

/-- The **covariance (scale) cocycle** of a scale law: `ω(N) = λ(N+1)/λ(N)`. -/
noncomputable def covarianceCocycle (lam : ℕ → ℝ) (N : ℕ) : ℝ := lam (N + 1) / lam N

/-- The cocycle equation unpacks the supplied ratio. -/
theorem cocycle_constant_phi (lam : ℕ → ℝ) (hsrc : InternallySourced lam) :
    ∀ N, covarianceCocycle lam N = phi := by
  intro N; exact hsrc N

/-- The canonical φ-ladder has constant covariance cocycle φ, for every base `λ_0 ≠ 0`. -/
theorem phiLadder_cocycle_constant (lam0 : ℝ) (h0 : lam0 ≠ 0) :
    ∀ N, covarianceCocycle (fun N => lam0 * phi ^ N) N = phi :=
  cocycle_constant_phi _ (phiLadder_internallySourced lam0 h0)

/-- **Base-independence.** Two canonical scales with different bases have the *same* covariance cocycle:
the residual scale freedom `λ_0` is invisible to the covariance datum. -/
theorem cocycle_base_independent (a b : ℝ) (ha : a ≠ 0) (hb : b ≠ 0) :
    ∀ N, covarianceCocycle (fun N => a * phi ^ N) N
       = covarianceCocycle (fun N => b * phi ^ N) N := by
  intro N
  rw [phiLadder_cocycle_constant a ha N, phiLadder_cocycle_constant b hb N]

/-- Conditional constancy and independence of the nonzero base. -/
theorem canonical_dirac_covariance_owner :
    (∀ lam : ℕ → ℝ, InternallySourced lam → ∀ N, covarianceCocycle lam N = phi)
    ∧ (∀ a b : ℝ, a ≠ 0 → b ≠ 0 → ∀ N,
        covarianceCocycle (fun N => a * phi ^ N) N
      = covarianceCocycle (fun N => b * phi ^ N) N) :=
  ⟨cocycle_constant_phi, cocycle_base_independent⟩

end D0.VNext2.CanonicalDiracCovariance
