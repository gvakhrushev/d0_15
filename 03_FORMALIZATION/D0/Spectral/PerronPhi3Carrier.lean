import D0.Spectral.AlphaProfiniteTowerNoGo
import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Analysis.SpecificLimits.Basic

/-!
# Critical growth and normalization in the weighted sum

The level weight `α^N` is real. In particular, `α = φ³` is not an integer.
The geometric sum `count` is a real-valued proxy. Applying these limits
to a list of singular values requires a counting theorem for an operator.

For a supplied level constant `c` the logarithmic average tends to
`c / log α`. The converse identifies the exact input needed for a given
target. Deriving that input independently is the outstanding question.
-/

namespace D0.Spectral.PerronPhi3Carrier

open D0 D0.Spectral.AlphaProfiniteSpectralTower D0.Spectral.AlphaProfiniteTowerNoGo
open Filter Topology Finset

/-- The Perron growth ratio `α = φ³`. -/
noncomputable def alpha : ℝ := phi ^ 3

theorem alpha_gt_one : 1 < alpha := by
  unfold alpha; exact one_lt_pow₀ one_lt_phi (by norm_num)

theorem alpha_pos : 0 < alpha := lt_trans one_pos alpha_gt_one

theorem log_alpha_pos : 0 < Real.log alpha := Real.log_pos alpha_gt_one

theorem log_alpha_eq : Real.log alpha = 3 * Real.log phi := by
  unfold alpha; rw [Real.log_pow]; norm_num

/-- Cumulative real weight through level K. -/
noncomputable def count (K : ℕ) : ℝ := ∑ N ∈ range (K + 1), alpha ^ N

/-- With the specified weighting each level contributes c. -/
noncomputable def partialSum (c : ℝ) (K : ℕ) : ℝ := c * ((K : ℝ) + 1)

/-- The level sum identity: `α^N · (c·α^{-N}) = c`. -/
theorem level_sum (c : ℝ) (N : ℕ) : alpha ^ N * (c * (alpha ^ N)⁻¹) = c := by
  have h : alpha ^ N ≠ 0 := pow_ne_zero _ (ne_of_gt alpha_pos)
  field_simp

/-- The partial sums diverge to infinity for positive c. -/
theorem partialSum_unbounded {c : ℝ} (hc : 0 < c) :
    Tendsto (partialSum c) atTop atTop := by
  unfold partialSum
  apply Tendsto.const_mul_atTop hc
  exact tendsto_atTop_add_const_right atTop 1 tendsto_natCast_atTop_atTop

theorem count_nonneg (K : ℕ) : 0 ≤ count K :=
  sum_nonneg fun _ _ => pow_nonneg alpha_pos.le _

/-- Lower bound: the top term alone gives `α^K ≤ M_K`. -/
theorem count_ge (K : ℕ) : alpha ^ K ≤ count K := by
  unfold count
  exact single_le_sum (fun i _ => pow_nonneg alpha_pos.le i) (mem_range.mpr (Nat.lt_succ_self K))

/-- Geometric closed form `M_K = (α^{K+1} − 1)/(α − 1)`. -/
theorem count_eq (K : ℕ) : count K = (alpha ^ (K + 1) - 1) / (alpha - 1) := by
  unfold count
  exact geom_sum_eq (ne_of_gt alpha_gt_one) (K + 1)

/-- Upper bound: `M_K ≤ α^{K+1}/(α − 1)`. -/
theorem count_le (K : ℕ) : count K ≤ alpha ^ (K + 1) / (alpha - 1) := by
  rw [count_eq]
  have h : 0 < alpha - 1 := by linarith [alpha_gt_one]
  apply div_le_div_of_nonneg_right _ h.le
  linarith

/-- The upper-bound constant `C₀ = 1/(α−1) + 1 ≥ 1`. -/
noncomputable def C0 : ℝ := 1 / (alpha - 1) + 1

theorem C0_ge_one : 1 ≤ C0 := by
  unfold C0
  have h : 0 < alpha - 1 := by linarith [alpha_gt_one]
  have : 0 ≤ 1 / (alpha - 1) := by positivity
  linarith

theorem C0_pos : 0 < C0 := lt_of_lt_of_le one_pos C0_ge_one

/-- `α^K ≤ 1 + M_K`. -/
theorem one_add_count_ge (K : ℕ) : alpha ^ K ≤ 1 + count K := by
  linarith [count_ge K]

/-- `1 + M_K ≤ C₀·α^{K+1}`. -/
theorem one_add_count_le (K : ℕ) : 1 + count K ≤ C0 * alpha ^ (K + 1) := by
  have hpow : 1 ≤ alpha ^ (K + 1) := one_le_pow₀ alpha_gt_one.le
  have hc := count_le K
  unfold C0
  have h : 0 < alpha - 1 := by linarith [alpha_gt_one]
  have : alpha ^ (K + 1) / (alpha - 1) = 1 / (alpha - 1) * alpha ^ (K + 1) := by ring
  nlinarith [this, hc, hpow]

theorem one_add_count_pos (K : ℕ) : 0 < 1 + count K := by linarith [count_nonneg K]

/-- Log lower bound: `K·log α ≤ log(1 + M_K)`. -/
theorem log_lower (K : ℕ) : (K : ℝ) * Real.log alpha ≤ Real.log (1 + count K) := by
  have := Real.log_le_log (pow_pos alpha_pos K) (one_add_count_ge K)
  rwa [Real.log_pow] at this

/-- Log upper bound: `log(1 + M_K) ≤ (K+1)·log α + log C₀`. -/
theorem log_upper (K : ℕ) :
    Real.log (1 + count K) ≤ ((K : ℝ) + 1) * Real.log alpha + Real.log C0 := by
  have h := Real.log_le_log (one_add_count_pos K) (one_add_count_le K)
  rw [Real.log_mul (ne_of_gt C0_pos) (pow_ne_zero _ (ne_of_gt alpha_pos)), Real.log_pow] at h
  push_cast at h
  linarith

/-- The normalised log-count `log(1 + M_K)/(K+1)`. -/
noncomputable def normLog (K : ℕ) : ℝ := Real.log (1 + count K) / ((K : ℝ) + 1)

theorem normLog_pos (K : ℕ) : 0 < normLog K := by
  unfold normLog
  apply div_pos _ (by positivity)
  have := log_lower K
  rcases Nat.eq_zero_or_pos K with h | h
  · subst h
    have : count 0 = 1 := by simp [count]
    rw [this]; exact Real.log_pos (by norm_num)
  · have hK : (0 : ℝ) < K := Nat.cast_pos.mpr h
    exact lt_of_lt_of_le (mul_pos hK log_alpha_pos) this

/-- `K/(K+1) → 1`. -/
private lemma tendsto_ratio : Tendsto (fun K : ℕ => (K : ℝ) / ((K : ℝ) + 1)) atTop (𝓝 1) := by
  have h : (fun K : ℕ => (K : ℝ) / ((K : ℝ) + 1)) = fun K : ℕ => 1 - 1 / ((K : ℝ) + 1) := by
    funext K; field_simp; ring
  rw [h]
  have := tendsto_one_div_add_atTop_nhds_zero_nat (𝕜 := ℝ)
  simpa using (tendsto_const_nhds (x := (1 : ℝ))).sub this

/-- **`log(1 + M_K)/(K+1) → log α`** (squeeze between the two log bounds). -/
theorem normLog_tendsto : Tendsto normLog atTop (𝓝 (Real.log alpha)) := by
  have hlow : Tendsto (fun K : ℕ => (K : ℝ) / ((K : ℝ) + 1) * Real.log alpha) atTop
      (𝓝 (Real.log alpha)) := by
    simpa using tendsto_ratio.mul_const (Real.log alpha)
  have hup : Tendsto (fun K : ℕ => Real.log alpha + Real.log C0 * (1 / ((K : ℝ) + 1))) atTop
      (𝓝 (Real.log alpha)) := by
    have := (tendsto_one_div_add_atTop_nhds_zero_nat (𝕜 := ℝ)).const_mul (Real.log C0)
    simpa using (tendsto_const_nhds (x := Real.log alpha)).add this
  refine tendsto_of_tendsto_of_tendsto_of_le_of_le hlow hup ?_ ?_
  · intro K
    show (K : ℝ) / ((K : ℝ) + 1) * Real.log alpha ≤ normLog K
    unfold normLog
    have hK : (0 : ℝ) < (K : ℝ) + 1 := by positivity
    rw [div_mul_eq_mul_div, div_le_div_iff_of_pos_right hK]
    exact log_lower K
  · intro K
    show normLog K ≤ Real.log alpha + Real.log C0 * (1 / ((K : ℝ) + 1))
    unfold normLog
    have hK : (0 : ℝ) < (K : ℝ) + 1 := by positivity
    rw [div_le_iff₀ hK]
    have := log_upper K
    have e : (Real.log alpha + Real.log C0 * (1 / ((K : ℝ) + 1))) * ((K : ℝ) + 1)
        = ((K : ℝ) + 1) * Real.log alpha + Real.log C0 := by field_simp
    linarith

/-- The log-Cesàro ratio of the φ³ carrier at level `K`. -/
noncomputable def logCesaroPhi3 (c : ℝ) (K : ℕ) : ℝ := partialSum c K / Real.log (1 + count K)

theorem logCesaroPhi3_eq (c : ℝ) (K : ℕ) : logCesaroPhi3 c K = c / normLog K := by
  unfold logCesaroPhi3 partialSum normLog
  have hK : ((K : ℝ) + 1) ≠ 0 := by positivity
  field_simp

/-- **CRITICAL LINE.** The φ³ carrier's log-Cesàro ratio converges to `c / log α = c/(3 log φ)`. -/
theorem logCesaroPhi3_tendsto (c : ℝ) :
    Tendsto (logCesaroPhi3 c) atTop (𝓝 (c / Real.log alpha)) := by
  have h : logCesaroPhi3 c = fun K => c / normLog K := funext (logCesaroPhi3_eq c)
  rw [h]
  exact tendsto_const_nhds.div normLog_tendsto (ne_of_gt log_alpha_pos)

/-- The modeled coefficient is nonzero for nonzero level constant. -/
theorem dixmier_coefficient_ne_zero {c : ℝ} (hc : c ≠ 0) : c / Real.log alpha ≠ 0 :=
  div_ne_zero hc (ne_of_gt log_alpha_pos)

/-- **Structural criticality only.**  The φ³ growth law forces the critical
log-Cesàro coefficient to be `c / log α`; it is nonzero whenever the independently
supplied level constant `c` is nonzero.  No `μ₂` appears in this theorem. -/
theorem perron_phi3_structural_criticality (c : ℝ) :
    Tendsto (logCesaroPhi3 c) atTop (𝓝 (c / Real.log alpha)) ∧
    (c ≠ 0 → c / Real.log alpha ≠ 0) := by
  exact ⟨logCesaroPhi3_tendsto c, fun hc => dixmier_coefficient_ne_zero hc⟩

/-- A prescribed limit fixes the required level constant. -/
theorem logCesaroPhi3_tendsto_iff (c y : ℝ) :
    Tendsto (logCesaroPhi3 c) atTop (𝓝 y) ↔ c = y * Real.log alpha := by
  have h := logCesaroPhi3_tendsto c
  rw [← div_eq_iff (ne_of_gt log_alpha_pos)]
  exact ⟨fun hy => tendsto_nhds_unique h hy, fun e => e ▸ h⟩

/-- The level constant that normalises the carrier onto `μ₂`: `c₂ = 3·μ₂·log φ = μ₂·log α`. -/
noncomputable def c2 : ℝ := mu2 * Real.log alpha

/-- **μ₂-normalised carrier:** with `c = c₂` the log-Cesàro limit is exactly `μ₂ = 12288/5`. -/
theorem logCesaroPhi3_c2_tendsto_mu2 : Tendsto (logCesaroPhi3 c2) atTop (𝓝 mu2) :=
  (logCesaroPhi3_tendsto_iff c2 mu2).2 rfl

/-- **Calibration boundary.**  The exact `μ₂` limit follows because the defining
constant `c2` already contains `μ₂`.  This records a valid normalization identity,
not an internal derivation of `μ₂` or of the level constant. -/
theorem perron_phi3_calibration_is_normalized :
    c2 = mu2 * Real.log alpha ∧
    Tendsto (logCesaroPhi3 c2) atTop (𝓝 mu2) := by
  exact ⟨rfl, logCesaroPhi3_c2_tendsto_mu2⟩

/-- The summable model and the calibrated critical model have distinct limits. -/
theorem carrier_vs_present_core :
    Tendsto logCesaro atTop (𝓝 0) ∧ Tendsto (logCesaroPhi3 c2) atTop (𝓝 mu2) ∧ mu2 ≠ 0 :=
  ⟨log_cesaro_tendsto_zero, logCesaroPhi3_c2_tendsto_mu2, mu2_ne_zero⟩

/-- Weighted growth and calibration in the stated model. -/
theorem perron_phi3_carrier_owner :
    (∀ c, 0 < c → Tendsto (partialSum c) atTop atTop)
      ∧ Tendsto normLog atTop (𝓝 (3 * Real.log phi))
      ∧ (∀ c, Tendsto (logCesaroPhi3 c) atTop (𝓝 (c / (3 * Real.log phi))))
      ∧ Tendsto (logCesaroPhi3 c2) atTop (𝓝 mu2) := by
  refine ⟨fun c hc => partialSum_unbounded hc, ?_, ?_, logCesaroPhi3_c2_tendsto_mu2⟩
  · rw [← log_alpha_eq]; exact normLog_tendsto
  · intro c; rw [← log_alpha_eq]; exact logCesaroPhi3_tendsto c

end D0.Spectral.PerronPhi3Carrier
