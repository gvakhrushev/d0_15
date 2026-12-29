import D0.GRClosure.TypedBridgeInterfaces
set_option autoImplicit false
/-
Each equality checks the exact proposition after a projection, by definitional reduction.
No inference from the English name of a field is made here.
-/
namespace Audit21Types
open D0.GRClosure D0.GRClosure.SeeleyDeWittCurvature Filter Topology
open scoped Matrix.Norms.Frobenius

theorem namedSignature (h : TypedCurvedHeatTrace) :
    h.toLegacy.lorentzSignature = (a2S4 h.radius ≠ 0) := rfl

theorem through_consumer (r : ℝ) (hr : 0 < r) :
    a2S4 r ≠ 0 :=
  (D0.Bridge.smooth_metric_bridge_conditional coframe4D_typedCovariance.toLegacy
    (curved4D_typedHeatTrace r hr).toLegacy).2.2.2.2

theorem namedMetric (h : TypedConnesSpectralTriple) :
    h.toLegacy.metricEqualsSpectrum =
      (∀ (da : Fin 4 → ℂ) (M : ℝ),
        (∀ μ : Fin 4, ‖da μ‖ ≤ M) → ‖diracCommSymbol da‖ ≤ M * ∑ μ : Fin 4, ‖diracGamma μ‖) :=
  rfl

theorem namedSmooth (h : TypedLatremolierePropinquity) :
    h.toLegacy.ghpCauchyConvergesToSmooth =
      Tendsto (fun L : ℕ => (D0.Condensed.curvedStageBridge h.bundle L).length)
        atTop (𝓝 0) := rfl

theorem namedDixmier (h : TypedDixmierBoundary) :
    h.toLegacy.dixmierResidueRecoversFockMultiplicity =
      (∀ m : ℕ, (6 * (((1 : ℚ) / 5) / (2 : ℚ) ^ m)) *
        ((2 : ℚ) ^ 4 * (2 : ℚ) ^ (7 + m)) = 12288 / 5 ∧ (1 ≤ m → 7 + m ≠ 7)) := rfl

theorem namedSpin (h : TypedLorentzSpinCover) :
    h.toLegacy.spinCoverIntegrates =
      (∀ (A : Matrix (Fin 2) (Fin 2) ℂ), A.det = 1 →
        ((∀ v : Fin 4 → ℝ, sl2cAct A (hermVec v) = hermVec v) ↔ (A = 1 ∨ A = -1))) := rfl

theorem no_legacy_map :
    ¬ Nonempty (TypedGoldenRGFlow → D0.Bridge.SmoothInterpolationAssumptions) := by
  rintro ⟨f⟩
  exact legacy_rg_stub_uninhabited.false (f golden_typedRGFlow)

#print axioms namedSignature
#print axioms through_consumer
#print axioms namedMetric
#print axioms namedSmooth
#print axioms namedDixmier
#print axioms namedSpin
#print axioms no_legacy_map
#print axioms all_seven_classA_typed_interfaces_closed
end Audit21Types
