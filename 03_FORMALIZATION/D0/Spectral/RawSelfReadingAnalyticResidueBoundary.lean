import D0.Spectral.AlphaAnalyticFormalismBoundary

/-!
# D0-RAW-ALPHA-ANALYTIC-RESIDUE-BOUNDARY-001

This name reuses the unit-weight comparison. A physical residue still
requires an operator, a specified trace and an independent normalization.
-/

namespace D0.Spectral.RawSelfReadingAnalyticResidueBoundary

open D0.Spectral

theorem raw_alpha_terminal_A3 :
    (1 : ℝ) / (3 * Real.log D0.phi) ≠ (12288 / 5 : ℝ) :=
  D0.Spectral.AlphaAnalyticFormalismBoundary.alpha_candidate_class_scoped

end D0.Spectral.RawSelfReadingAnalyticResidueBoundary
