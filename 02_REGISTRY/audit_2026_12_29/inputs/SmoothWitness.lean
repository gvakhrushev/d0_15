import D0.Bridge.InterpretationSpine
import Mathlib.Analysis.SpecialFunctions.ExpDeriv

set_option autoImplicit false

/- Regression witness. Compile against the isolated type correction only.
   Proves existence of one smooth interpolant to the geometric samples.
   No physical identification, derivative selection or SI calibration. -/
namespace D0Audit.Repair
open D0.Bridge
noncomputable section

set_option pp.explicit true in
#check @D0.Bridge.BridgeAssumption.SmoothInterpolationAssumptions.scale

def geometric (Λ s : ℝ) : ℝ := Λ * Real.exp (Real.log D0.phi * (-s))

theorem smooth_geometric (Λ : ℝ) (n : ℕ) : ContDiff ℝ n (geometric Λ) := by
  unfold geometric
  fun_prop

theorem sampled (Λ : ℝ) (k : ℤ) : geometric Λ k = phiScale Λ k := by
  have hp : 0 < D0.phi := by unfold D0.phi; positivity
  unfold geometric phiScale
  rw [← Real.rpow_intCast, Int.cast_neg, Real.rpow_def_of_pos hp]

def concrete (Λ : ℝ) : SmoothInterpolationAssumptions where
  Coupling := ℝ
  scale := phiScale Λ
  beta := fun x => -Real.log D0.phi * x
  interpolation_exists := ∃ f : ℝ → ℝ, (∀ n : ℕ, ContDiff ℝ n f) ∧
    ∀ k : ℤ, f k = phiScale Λ k
  interpolation_valid := ⟨geometric Λ, smooth_geometric Λ, sampled Λ⟩

theorem repaired_nonempty : Nonempty SmoothInterpolationAssumptions :=
  ⟨concrete 1⟩

theorem geometric_from_corrected_bridge (Λ : ℝ) :
    ∃ f : ℝ → ℝ, (∀ n : ℕ, ContDiff ℝ n f) ∧ ∀ k : ℤ, f k = phiScale Λ k :=
  phi_rg_bridge_conditional (concrete Λ)

theorem corrected_package (core : DimensionlessCoreTraces)
    (si : ExternalSICalibration) (Λ : ℝ) (P : Prop) (h : P) :
    interpretationSpineCoherenceContract
      {core := core, package := interpretationPackageFromAnchors (concrete Λ) P h,
       siCalibration := si} :=
  interpretation_package_from_existing_anchors_coherent core si (concrete Λ) P h

-- Still no link in the type itself after the type-only repair.
theorem arbitrary_interpolation (C : Type) (s : ℤ → ℝ) (b : C → C) :
    ∃ H : SmoothInterpolationAssumptions, H.Coupling = C ∧ H.scale = s ∧
        HEq H.beta b ∧ H.interpolation_exists :=
  ⟨⟨C, s, b, True, trivial⟩, rfl, rfl, HEq.rfl, trivial⟩

#print axioms repaired_nonempty
#print axioms geometric_from_corrected_bridge
#print axioms corrected_package
#print axioms arbitrary_interpolation
end
end D0Audit.Repair
