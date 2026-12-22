import D0.Extensions.X5.Base
import D0.Spectral.AlphaAnalyticFormalismBoundary

/-!
# D0-X5-ALPHA-BOUNDARY-001

This name reuses the unit-weight comparison. A physical residue still
requires an operator, a specified trace and an independent normalization.
-/

namespace D0.Extensions.X5.Alpha

open D0.Spectral

/-- Alpha consumes NO D0-X5 contract slot (empty dependency = present-core-relative, separate line). -/
theorem alpha_no_x5_dependency : D0.Extensions.X5.presentCoreDeps = ([] : D0.Extensions.X5.Dependencies) := rfl

theorem alpha_outside_x5 :
    (1 : ℝ) / (3 * Real.log D0.phi) ≠ (12288 / 5 : ℝ) :=
  D0.Spectral.AlphaAnalyticFormalismBoundary.alpha_candidate_class_scoped

end D0.Extensions.X5.Alpha
