import D0.Spectral.AlphaLogCesaroMeasurability

/-!
# D0-ALPHA-ANALYTIC-FORMALISM-BOUNDARY-001

This name reuses the unit-weight comparison. A physical residue still
requires an operator, a specified trace and an independent normalization.
-/

namespace D0.Spectral.AlphaAnalyticFormalismBoundary

open D0 D0.Spectral

theorem alpha_candidate_class_scoped :
    (1 : ℝ) / (3 * Real.log phi) ≠ (12288 / 5 : ℝ) :=
  D0.Spectral.AlphaLogCesaroMeasurability.alpha_log_cesaro_ne_mu2

end D0.Spectral.AlphaAnalyticFormalismBoundary
