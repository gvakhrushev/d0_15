import Application
import SmoothWitness

set_option autoImplicit false

namespace D0Audit.Scale.Readback

open D0.Bridge D0.Condensed

/-- Only the geometric function is transported from the audit witness. -/
theorem archived_curve (Λ : ℝ) : rgScale Λ = D0Audit.Repair.geometric Λ := by
  funext s
  unfold rgScale D0Audit.Repair.geometric
  rw [Real.rpow_def_of_pos Real.goldenRatio_pos, phi_eq]

/-- Inspect the field, including the actual beta function and the old scale. -/
theorem visible (Λ g₀ c : ℝ) (P : Prop) (hP : P) :
    (bundle Λ g₀ c P hP).rg.smoothBridgeConditional =
      ((∀ k : ℤ, discreteGoldenBeta (affineCoupling g₀ c) k =
        (geometricInput Λ g₀ c).beta (affineCoupling g₀ c k)) ∧
       (∀ n : ℕ, ContDiff ℝ n (rgScale Λ)) ∧
       ∀ k : ℤ, rgScale Λ k = (anchor Λ g₀ c).scale k) := rfl

/-- Two genuine, individually valid inputs. A proof for the second
cannot be reused on the first, despite an identical original readout. -/
theorem wrong_input :
    rgReadoutFromAnchors (anchor 1 3 1) = rgReadoutFromAnchors (anchor 2 3 1) ∧
    Step (rgScale 2) ∧ ¬ Fits (anchor 1 3 1) (rgScale 2) := by
  have h := reject_substitution 1 2 3 1 (by norm_num)
  refine ⟨h.1, h.2.2.2.1, ?_⟩
  intro ok
  have mismatch := ok.2 0
  change rgScale 2 ((0 : ℤ) : ℝ) = phiScale 1 0 at mismatch
  norm_num [scale_zero, phiScale] at mismatch

/-- Project both equalities from a concrete negative stage. -/
theorem negative_stage (P : Prop) (hP : P) :
    rgScale 1 (-2) = D0.phi ^ 2 ∧
    discreteGoldenBeta (affineCoupling 3 1) (-2) = (geometricInput 1 3 1).beta (1 : ℝ) := by
  have payload := (bundle 1 3 1 P hP).rg.smooth_bridge_conditional_ok
  rw [visible] at payload
  have value : rgScale 1 ((-2 : ℤ) : ℝ) = phiScale 1 (-2) := payload.2.2 (-2)
  constructor
  · norm_num [phiScale] at value
    exact value
  · exact payload.1 (-2)

/-- The derivative d = 0 contradicts inferring the smooth beta value
from the finite one at slope c = 1, even with the chosen scale. -/
theorem distinct_beta (P : Prop) (hP : P) :
    ∃ A : ℝ, ∀ k : ℤ,
      aliasedCoupling 3 1 A k = affineCoupling 3 1 k ∧
      HasDerivAt (aliasedCoupling 3 1 A) 0 (k : ℝ) ∧
      discreteGoldenBeta (aliasedCoupling 3 1 A) k ≠ smoothBetaFromDeriv 0 := by
  obtain ⟨A, _, facts⟩ := prescribed_coupling 1 3 1 0 P hP
  refine ⟨A, fun k => ?_⟩
  obtain ⟨_, value, finite, deriv⟩ := facts k
  exact ⟨value, deriv, by rw [finite]; exact smooth_beta_injective.ne one_ne_zero⟩

end D0Audit.Scale.Readback
