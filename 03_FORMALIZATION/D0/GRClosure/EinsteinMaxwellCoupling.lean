import D0.GRClosure.InhomogeneousLorentzianBianchi

/-!
# Track 23A. A charged radial profile and three prescribed stress components

Research draft. Substitute the Reissner–Nordström profiles in the radial
expressions from `InhomogeneousLorentzianBianchi`. The input source consists
of three scalar functions, one for each distinct diagonal component. The
comparison uses the same `Q` and the same normalization on both sides.

For `r ≠ 0` and `rnA M Q r ≠ 0` the three expressions match the given source
and the scalar trace vanishes. The limit at infinity concerns the prescribed
Kretschmann sum. The trace and radial conservation calculations alone leave
the common source scale free. The coupling test fixes a multiplier for the
particular nonzero component already matched here.

Constructing a Maxwell field, proving its field equations, deriving the stress
from it and realizing the profiles on D0 records remain separate steps.
-/

namespace D0.GRClosure.EinsteinMaxwell

open Filter Topology D0.GRClosure.InhomogeneousLorentzian

/-! ## Radial profiles and derivatives -/

/-- Reissner–Nordström metric function `f(r) = 1 - 2M/r + Q²/r²`. -/
noncomputable def rnA (M Q r : ℝ) : ℝ := 1 - 2 * M / r + Q ^ 2 / r ^ 2

/-- Radial metric function `B(r) = f(r)⁻¹`. -/
noncomputable def rnB (M Q r : ℝ) : ℝ := (rnA M Q r)⁻¹

lemma rnA_Q_zero (M r : ℝ) : rnA M 0 r = schwA M r := by
  unfold rnA schwA; ring

lemma rnB_Q_zero (M r : ℝ) : rnB M 0 r = schwB M r := by
  unfold rnB schwB rnA; simp

lemma hasDerivAt_rnA (M Q r : ℝ) (hr : r ≠ 0) :
    HasDerivAt (rnA M Q) (2 * M / r ^ 2 - 2 * Q ^ 2 / r ^ 3) r := by
  have h1 := hasDerivAt_schwA M r hr
  have hp : HasDerivAt (fun x : ℝ => x ^ 2) (2 * r) r := by
    simpa using hasDerivAt_pow 2 r
  have h2 : HasDerivAt (fun x : ℝ => Q ^ 2 / x ^ 2) (Q ^ 2 * (-(2 * r) / (r ^ 2) ^ 2)) r := by
    simpa only [div_eq_mul_inv] using (hp.inv (pow_ne_zero 2 hr)).const_mul (Q ^ 2)
  have hsum : HasDerivAt (rnA M Q) (2 * M / r ^ 2 + Q ^ 2 * (-(2 * r) / (r ^ 2) ^ 2)) r :=
    h1.fun_add h2
  convert hsum using 1
  field_simp [hr]
  ring

lemma deriv_rnA_eq (M Q r : ℝ) (hr : r ≠ 0) :
    deriv (rnA M Q) r = 2 * M / r ^ 2 - 2 * Q ^ 2 / r ^ 3 :=
  (hasDerivAt_rnA M Q r hr).deriv

lemma deriv2_rnA_eq (M Q r : ℝ) (hr : r ≠ 0) :
    deriv (deriv (rnA M Q)) r = -4 * M / r ^ 3 + 6 * Q ^ 2 / r ^ 4 := by
  have hev : deriv (rnA M Q) =ᶠ[𝓝 r] fun x => 2 * M / x ^ 2 - 2 * Q ^ 2 / x ^ 3 := by
    filter_upwards [eventually_ne_nhds hr] with x hx
    exact deriv_rnA_eq M Q x hx
  rw [hev.deriv_eq]
  have hp2 : HasDerivAt (fun x : ℝ => x ^ 2) (2 * r) r := by
    simpa using hasDerivAt_pow 2 r
  have hp3 : HasDerivAt (fun x : ℝ => x ^ 3) (3 * r ^ 2) r := by
    simpa using hasDerivAt_pow 3 r
  have h1 : HasDerivAt (fun x : ℝ => 2 * M / x ^ 2) (2 * M * (-(2 * r) / (r ^ 2) ^ 2)) r := by
    simpa only [div_eq_mul_inv] using (hp2.inv (pow_ne_zero 2 hr)).const_mul (2 * M)
  have h2 : HasDerivAt (fun x : ℝ => 2 * Q ^ 2 / x ^ 3)
      (2 * Q ^ 2 * (-(3 * r ^ 2) / (r ^ 3) ^ 2)) r := by
    simpa only [div_eq_mul_inv] using (hp3.inv (pow_ne_zero 3 hr)).const_mul (2 * Q ^ 2)
  have hsub := h1.fun_sub h2
  have h' : HasDerivAt (fun x : ℝ => 2 * M / x ^ 2 - 2 * Q ^ 2 / x ^ 3)
      (-4 * M / r ^ 3 + 6 * Q ^ 2 / r ^ 4) r := by
    convert hsub using 1
    field_simp [hr]
    ring
  exact h'.deriv

lemma deriv_rnB_eq (M Q r : ℝ) (hr : r ≠ 0) (hf : rnA M Q r ≠ 0) :
    deriv (rnB M Q) r = -(2 * M / r ^ 2 - 2 * Q ^ 2 / r ^ 3) / (rnA M Q r) ^ 2 :=
  ((hasDerivAt_rnA M Q r hr).inv hf).deriv

/-! ## Trace and a radial divergence -/

/-- Input stress components proportional to `Q²/r⁴`, with signs `-, -, +`. -/
noncomputable def maxwellT_tt (Q r : ℝ) : ℝ := -(Q ^ 2 / r ^ 4)
noncomputable def maxwellT_rr (Q r : ℝ) : ℝ := -(Q ^ 2 / r ^ 4)
noncomputable def maxwellT_thth (Q r : ℝ) : ℝ := Q ^ 2 / r ^ 4

/-- The angular component occurs twice in the four-dimensional trace. -/
theorem maxwell_traceless_D4 (Q r : ℝ) :
    maxwellT_tt Q r + maxwellT_rr Q r + 2 * maxwellT_thth Q r = 0 := by
  unfold maxwellT_tt maxwellT_rr maxwellT_thth
  ring

/-- At nonzero radius the radial combination vanishes. The factor involving
`deriv A` multiplies zero since the time and radial components coincide. -/
theorem maxwell_radial_covDiv_zero (A : ℝ → ℝ) (Q r : ℝ) (hr : r ≠ 0) :
    deriv (maxwellT_rr Q) r +
      (deriv A r / (2 * A r)) * (maxwellT_rr Q r - maxwellT_tt Q r) +
      (2 / r) * (maxwellT_rr Q r - maxwellT_thth Q r) = 0 := by
  have hp4 : HasDerivAt (fun x : ℝ => x ^ 4) (4 * r ^ 3) r := by
    simpa using hasDerivAt_pow 4 r
  have hT : HasDerivAt (maxwellT_rr Q) (-(Q ^ 2 * (-(4 * r ^ 3) / (r ^ 4) ^ 2))) r := by
    unfold maxwellT_rr
    have h := ((hp4.inv (pow_ne_zero 4 hr)).const_mul (Q ^ 2)).neg
    exact h
  have hd : deriv (maxwellT_rr Q) r = 4 * Q ^ 2 / r ^ 5 := by
    rw [hT.deriv]
    field_simp [hr]
  rw [hd]
  unfold maxwellT_rr maxwellT_tt maxwellT_thth
  field_simp [hr]
  ring

/-! ## Component comparison and sum of squares -/

/-- Away from both zero denominators the charged profiles give the three
prescribed mixed components in the radial model of Track 22. -/
theorem reissner_nordstrom_einstein_maxwell (M Q r : ℝ) (hr : r ≠ 0) (hf : rnA M Q r ≠ 0) :
    einsteinTT (rnA M Q) (rnB M Q) r = maxwellT_tt Q r ∧
    einsteinRR (rnA M Q) (rnB M Q) r = maxwellT_rr Q r ∧
    einsteinThTh (rnA M Q) (rnB M Q) r = maxwellT_thth Q r := by
  have hB : rnB M Q r ≠ 0 := inv_ne_zero hf
  have hA1 := deriv_rnA_eq M Q r hr
  have hA2 := deriv2_rnA_eq M Q r hr
  have hB1 := deriv_rnB_eq M Q r hr hf
  refine ⟨?_, ?_, ?_⟩
  · rw [einsteinTT_eq _ _ r hr hf hB, hB1]
    unfold rnB maxwellT_tt
    field_simp [hr, hf]
    unfold rnA
    field_simp [hr]; ring
  · rw [einsteinRR_eq _ _ r hr hf hB, hA1]
    unfold rnB maxwellT_rr
    field_simp [hr, hf]
    unfold rnA
    field_simp [hr]; ring
  · rw [einsteinThTh_eq _ _ r hr hf hB, hA1, hA2, hB1]
    unfold rnB maxwellT_thth
    field_simp [hr, hf]
    unfold rnA
    field_simp [hr]; ring

/-- The trace of the three component identities gives zero scalar curvature. -/
theorem reissner_nordstrom_scalarCurv_zero (M Q r : ℝ) (hr : r ≠ 0) (hf : rnA M Q r ≠ 0) :
    scalarCurv (rnA M Q) (rnB M Q) r = 0 := by
  obtain ⟨h1, h2, h3⟩ := reissner_nordstrom_einstein_maxwell M Q r hr hf
  have htr : einsteinTT (rnA M Q) (rnB M Q) r + einsteinRR (rnA M Q) (rnB M Q) r +
      2 * einsteinThTh (rnA M Q) (rnB M Q) r = -(scalarCurv (rnA M Q) (rnB M Q) r) := by
    unfold einsteinTT einsteinRR einsteinThTh einsteinTT_param einsteinRR_param einsteinThTh_param
      scalarCurv
    ring
  rw [h1, h2, h3, maxwell_traceless_D4] at htr
  linarith

/-- Evaluation of the prescribed Kretschmann expression. -/
theorem reissner_nordstrom_kretschmann_exact (M Q r : ℝ) (hr : r ≠ 0) (hf : rnA M Q r ≠ 0) :
    kretschmann (rnA M Q) (rnB M Q) r =
      (48 * M ^ 2 * r ^ 2 - 96 * M * Q ^ 2 * r + 56 * Q ^ 4) / r ^ 8 := by
  have hA1 := deriv_rnA_eq M Q r hr
  have hA2 := deriv2_rnA_eq M Q r hr
  have hB1 := deriv_rnB_eq M Q r hr hf
  unfold kretschmann kretSec1 kretSec2 kretSec3 kretSec4
  rw [hA1, hA2, hB1]
  unfold rnB
  field_simp [hr, hf]
  unfold rnA
  field_simp [hr]; ring

/-- At positive radius the sum is positive when either parameter is nonzero. -/
theorem reissner_nordstrom_strictly_curved (M Q r : ℝ) (hr : 0 < r) (hf : rnA M Q r ≠ 0)
    (hne : M ≠ 0 ∨ Q ≠ 0) :
    0 < kretschmann (rnA M Q) (rnB M Q) r := by
  rw [reissner_nordstrom_kretschmann_exact M Q r (ne_of_gt hr) hf]
  have hnum : 48 * M ^ 2 * r ^ 2 - 96 * M * Q ^ 2 * r + 56 * Q ^ 4 =
      48 * (M * r - Q ^ 2) ^ 2 + 8 * Q ^ 4 := by ring
  rw [hnum]
  apply div_pos _ (pow_pos hr 8)
  rcases hne with hM | hQ
  · by_cases hQ0 : Q = 0
    · subst hQ0
      have hMr : M * r ≠ 0 := mul_ne_zero hM (ne_of_gt hr)
      have : 0 < (M * r) ^ 2 := sq_pos_of_ne_zero hMr
      nlinarith
    · have : 0 < Q ^ 4 := by positivity
      nlinarith [sq_nonneg (M * r - Q ^ 2)]
  · have : 0 < Q ^ 4 := by positivity
    nlinarith [sq_nonneg (M * r - Q ^ 2)]

/-- The scalar expression tends to zero at infinity. Metric falloff requires a separate check. -/
theorem reissner_nordstrom_asymptotically_flat (M Q : ℝ) :
    Tendsto (fun r : ℝ => kretschmann (rnA M Q) (rnB M Q) r) atTop (𝓝 0) := by
  have h1 : Tendsto (fun r : ℝ => 48 * M ^ 2 / r ^ 6) atTop (𝓝 0) :=
    tendsto_const_nhds.div_atTop (tendsto_pow_atTop (by norm_num : 6 ≠ 0))
  have h2 : Tendsto (fun r : ℝ => 96 * M * Q ^ 2 / r ^ 7) atTop (𝓝 0) :=
    tendsto_const_nhds.div_atTop (tendsto_pow_atTop (by norm_num : 7 ≠ 0))
  have h3 : Tendsto (fun r : ℝ => 56 * Q ^ 4 / r ^ 8) atTop (𝓝 0) :=
    tendsto_const_nhds.div_atTop (tendsto_pow_atTop (by norm_num : 8 ≠ 0))
  have hlim : Tendsto (fun r : ℝ =>
      48 * M ^ 2 / r ^ 6 - 96 * M * Q ^ 2 / r ^ 7 + 56 * Q ^ 4 / r ^ 8) atTop (𝓝 0) := by
    simpa using (h1.sub h2).add h3
  refine hlim.congr' ?_
  filter_upwards [eventually_gt_atTop (max 1 (2 * |M| + Q ^ 2 + 1))] with r hr
  have hr1 : 1 < r := lt_of_le_of_lt (le_max_left _ _) hr
  have hrpos : 0 < r := lt_trans zero_lt_one hr1
  have hrne : r ≠ 0 := ne_of_gt hrpos
  have hdom : 2 * |M| + Q ^ 2 + 1 < r := lt_of_le_of_lt (le_max_right _ _) hr
  have hf : rnA M Q r ≠ 0 := by
    unfold rnA
    have hrew : 1 - 2 * M / r + Q ^ 2 / r ^ 2 = (r ^ 2 - 2 * M * r + Q ^ 2) / r ^ 2 := by
      field_simp [hrne]
    rw [hrew]
    apply div_ne_zero _ (pow_ne_zero 2 hrne)
    have hMle : M ≤ |M| := le_abs_self M
    have hpos : 0 < r ^ 2 - 2 * M * r + Q ^ 2 := by
      nlinarith [sq_nonneg Q]
    exact ne_of_gt hpos
  rw [reissner_nordstrom_kretschmann_exact M Q r hrne hf]
  field_simp [hrne]

/-! ## What a nonzero time component can detect -/

/-- With `Q ≠ 0` the time component is negative on this domain. -/
theorem charged_rn_violates_vacuum (M Q r : ℝ) (hr : r ≠ 0) (hQ : Q ≠ 0) (hf : rnA M Q r ≠ 0) :
    einsteinTT (rnA M Q) (rnB M Q) r < 0 := by
  obtain ⟨htt, _, _⟩ := reissner_nordstrom_einstein_maxwell M Q r hr hf
  rw [htt]
  unfold maxwellT_tt
  have hQ2 : 0 < Q ^ 2 := sq_pos_of_ne_zero hQ
  have hr4 : 0 < r ^ 4 := by positivity
  have hpos : 0 < Q ^ 2 / r ^ 4 := div_pos hQ2 hr4
  linarith

/-- For the chosen source scale at nonzero charge, the time component
detects a further scalar multiplier. The source normalization is an input. -/
theorem reissner_nordstrom_unique_coupling (M Q r κ : ℝ) (hr : r ≠ 0) (hQ : Q ≠ 0)
    (hf : rnA M Q r ≠ 0) :
    einsteinTT (rnA M Q) (rnB M Q) r = κ * maxwellT_tt Q r ↔ κ = 1 := by
  obtain ⟨htt, _, _⟩ := reissner_nordstrom_einstein_maxwell M Q r hr hf
  rw [htt]
  have hTne : maxwellT_tt Q r ≠ 0 := by
    unfold maxwellT_tt
    have hQ2 : 0 < Q ^ 2 := sq_pos_of_ne_zero hQ
    have hr4 : 0 < r ^ 4 := by positivity
    exact ne_of_lt (by linarith [div_pos hQ2 hr4])
  constructor
  · intro h
    have h0 : (κ - 1) * maxwellT_tt Q r = 0 := by linarith
    rcases mul_eq_zero.mp h0 with h1 | h2
    · linarith
    · exact absurd h2 hTne
  · intro h
    subst h
    ring

end D0.GRClosure.EinsteinMaxwell
