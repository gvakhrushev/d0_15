import D0.Spectral.PerronPhi3Carrier

/-!
# D0-ALPHA-LOG-CESARO-MEASURABILITY-NOGO-001

The unit-weight coefficient is less than one. This magnitude comparison
requires no transcendence premise. The general exclusion from ℚ(φ) in
`DeltaAlphaResidueBlocked` and the identification of a trace on a physical
operator are separate statements.
-/

namespace D0.Spectral.AlphaLogCesaroMeasurability

open D0 Filter Topology

theorem one_lt_phi : (1 : ℝ) < phi :=
  D0.Spectral.AlphaProfiniteSpectralTower.one_lt_phi

/-- The elementary inequality `log x ≥ 1 − 1/x` suffices at `x = φ > 3/2`. -/
theorem alpha_unit_coefficient_lt_one :
    (1 : ℝ) / (3 * Real.log phi) < 1 := by
  have hp : 0 < phi := one_pos.trans one_lt_phi
  have h : (1 : ℝ) / 3 < Real.log phi := by
    apply lt_of_lt_of_le _ (Real.one_sub_inv_le_log_of_pos hp)
    have hs : (2 : ℝ) < Real.sqrt 5 := by nlinarith [sqrt_five_sq, Real.sqrt_nonneg 5]
    have hφ : (3 : ℝ) / 2 < phi := by unfold phi; linarith
    have hi : (1 : ℝ) / phi < 2 / 3 := (div_lt_iff₀ hp).mpr (by linarith)
    rw [one_div] at hi
    linarith
  exact (div_lt_iff₀ (by linarith : 0 < 3 * Real.log phi)).mpr (by linarith)

/-- Comparison with this single rational target at level constant one. -/
theorem alpha_log_cesaro_ne_mu2 :
    (1 : ℝ) / (3 * Real.log phi) ≠ (12288 / 5 : ℝ) :=
  ne_of_lt (alpha_unit_coefficient_lt_one.trans (by norm_num))

open D0.Spectral.PerronPhi3Carrier in
/-- Apply the comparison to the actual sequence defined in `PerronPhi3Carrier`. -/
theorem unit_log_cesaro_not_tendsto_mu2 :
    ¬ Tendsto (logCesaroPhi3 1) atTop (𝓝 (12288 / 5 : ℝ)) := by
  intro h
  have e := tendsto_nhds_unique (logCesaroPhi3_tendsto 1) h
  rw [log_alpha_eq] at e
  exact alpha_log_cesaro_ne_mu2 e

end D0.Spectral.AlphaLogCesaroMeasurability
