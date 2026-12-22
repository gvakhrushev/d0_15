import D0.Extensions.RepresentationReadoutExtension
import D0.Extensions.SceneHistoryRefinementExtension
import D0.Extensions.ArchiveCoordinateExtension
import D0.Extensions.LeptonSelectorExtension
import D0.Extensions.AlphaResidueExtension
import D0.Extensions.ExtensionMinimality

/-!
# D0-POSTCORE-EXTENSION-BOUNDARY-001

The five comparisons and the recorded edge count are combined here.
The unit-weight bound is elementary. Constructing the requested analytic
residue or classifying all completions would need separate evidence.
-/

namespace D0.Verification.PostCoreExtensionBoundary

open D0 D0.Spectral

theorem postcore_extension_boundary :
    (D0.Extensions.RepresentationReadoutExtension.ncCount 2 1 ≠
        D0.Extensions.RepresentationReadoutExtension.ncCount 3 0) ∧
      (phi ^ 3 < (D0.Extensions.SceneHistoryRefinementExtension.minSuccessor : ℝ)) ∧
      (phi - 1 ≠ 1) ∧
      ((1 / 4 : ℚ) ≠ 1 / 3) ∧
      ((1 : ℝ) / (3 * Real.log phi) ≠ (12288 / 5 : ℝ)) ∧
      (D0.Extensions.ExtensionMinimality.edgeCount = 2) :=
  ⟨D0.Extensions.RepresentationReadoutExtension.nc_divergent,
    D0.Extensions.SceneHistoryRefinementExtension.path_perron_above_phi3,
    D0.Extensions.ArchiveCoordinateExtension.coordinate_cocycle_divergent,
    D0.Extensions.LeptonSelectorExtension.orbit_exponents_distinct,
    D0.Extensions.AlphaResidueExtension.alpha_residue_external_passport,
    D0.Extensions.ExtensionMinimality.two_exponent_edges⟩

end D0.Verification.PostCoreExtensionBoundary
