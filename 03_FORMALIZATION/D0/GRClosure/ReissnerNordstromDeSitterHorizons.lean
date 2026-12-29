import D0.GRClosure.DeSitterBlackHoleHorizons
import D0.GRClosure.EinsteinMaxwellCoupling

/-!
# Track 26A. Charged radial profiles with Λ and equal absolute slopes at two roots

Research draft. For the prescribed Reissner–Nordström–de Sitter profile `A`
and `B = A⁻¹`, the three radial Einstein expressions plus `Λ` match the
specified source at `r ≠ 0`, `A(r) ≠ 0`. Its trace cancels in the calculation
of `R = 4Λ`. The asymptotic limit concerns only the given sum of squares.
The component formulas, source and normalization are inputs. Deriving the
components from a metric, constructing a Maxwell field with that stress and
realizing the profiles on D0 records remain separate steps.

For `Q = M` and `Λ = 3H²`, we test the two roots of `Hr² - r + M = 0`.
Only the square of the charge enters the profile. The two radii satisfy
`0 < r₋ < r₊` exactly for `M > 0`, `H > 0`, `4HM < 1`. At `4HM = 1` and
`H > 0`, the two formulas give one positive double root.
The comparison uses `|A′|/2` at the roots without evaluating the inverse
profile there. It does not classify all roots, identify global horizons
or derive a temperature law or thermal equilibrium.
-/

namespace D0.GRClosure.ReissnerNordstromDeSitterHorizons

open Filter Topology
open D0.GRClosure.InhomogeneousLorentzian D0.GRClosure.EinsteinMaxwell

/-- Prescribed radial profile with mass, charge and cosmological term. -/
noncomputable def rndsA (M Q lam r : ℝ) : ℝ :=
  1 - 2 * M / r + Q ^ 2 / r ^ 2 - (lam / 3) * r ^ 2

noncomputable def rndsB (M Q lam r : ℝ) : ℝ :=
  (rndsA M Q lam r)⁻¹

/-- Input time and radial source component. The angular component has opposite sign. -/
noncomputable def maxwellTtt (Q r : ℝ) : ℝ := -(Q ^ 2) / r ^ 4
noncomputable def maxwellTth (Q r : ℝ) : ℝ := Q ^ 2 / r ^ 4

lemma hasDerivAt_rndsA (M Q lam r : ℝ) (hr : r ≠ 0) :
    HasDerivAt (rndsA M Q lam)
      (2 * M / r ^ 2 - 2 * Q ^ 2 / r ^ 3 - 2 * lam / 3 * r) r := by
  have hp2 : HasDerivAt (fun x : ℝ => x ^ 2) (2 * r) r := by
    simpa using hasDerivAt_pow 2 r
  have hl : HasDerivAt (fun x : ℝ => (lam / 3) * x ^ 2) ((lam / 3) * (2 * r)) r :=
    hp2.const_mul (lam / 3)
  have h : HasDerivAt (rndsA M Q lam)
      (2 * M / r ^ 2 - 2 * Q ^ 2 / r ^ 3 - (lam / 3) * (2 * r)) r :=
    (hasDerivAt_rnA M Q r hr).fun_sub hl
  convert h using 1
  ring

lemma deriv_rndsA_eq (M Q lam r : ℝ) (hr : r ≠ 0) :
    deriv (rndsA M Q lam) r = 2 * M / r ^ 2 - 2 * Q ^ 2 / r ^ 3 - 2 * lam / 3 * r :=
  (hasDerivAt_rndsA M Q lam r hr).deriv

lemma deriv2_rndsA_eq (M Q lam r : ℝ) (hr : r ≠ 0) :
    deriv (deriv (rndsA M Q lam)) r =
      -4 * M / r ^ 3 + 6 * Q ^ 2 / r ^ 4 - 2 * lam / 3 := by
  have hev : deriv (rndsA M Q lam) =ᶠ[𝓝 r]
      fun x => 2 * M / x ^ 2 - 2 * Q ^ 2 / x ^ 3 - 2 * lam / 3 * x := by
    filter_upwards [eventually_ne_nhds hr] with x hx
    exact deriv_rndsA_eq M Q lam x hx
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
  have h3 : HasDerivAt (fun x : ℝ => 2 * lam / 3 * x) (2 * lam / 3) r := by
    simpa using (hasDerivAt_id r).const_mul (2 * lam / 3)
  have h := (h1.fun_sub h2).fun_sub h3
  convert h.deriv using 1
  field_simp [hr]
  ring

lemma deriv_rndsB_eq (M Q lam r : ℝ) (hr : r ≠ 0) (hf : rndsA M Q lam r ≠ 0) :
    deriv (rndsB M Q lam) r =
      -(2 * M / r ^ 2 - 2 * Q ^ 2 / r ^ 3 - 2 * lam / 3 * r) / (rndsA M Q lam r) ^ 2 := by
  exact ((hasDerivAt_rndsA M Q lam r hr).inv hf).deriv

/-- The three prescribed components plus Λ yield the source signs `-, -, +`. -/
theorem rnds_einstein_maxwell_lambda_eq (M Q lam r : ℝ) (hr : r ≠ 0)
    (hf : rndsA M Q lam r ≠ 0) :
    einsteinTT (rndsA M Q lam) (rndsB M Q lam) r + lam = maxwellTtt Q r ∧
    einsteinRR (rndsA M Q lam) (rndsB M Q lam) r + lam = maxwellTtt Q r ∧
    einsteinThTh (rndsA M Q lam) (rndsB M Q lam) r + lam = maxwellTth Q r := by
  have hB : rndsB M Q lam r ≠ 0 := inv_ne_zero hf
  have hA1 := deriv_rndsA_eq M Q lam r hr
  have hA2 := deriv2_rndsA_eq M Q lam r hr
  have hB1 := deriv_rndsB_eq M Q lam r hr hf
  have hrew : rndsA M Q lam r = (3 * r ^ 2 - 6 * M * r + 3 * Q ^ 2 - lam * r ^ 4) / (3 * r ^ 2) := by
    unfold rndsA; field_simp [hr]; ring
  set d := 3 * r ^ 2 - 6 * M * r + 3 * Q ^ 2 - lam * r ^ 4 with hd_def
  have hd_ne : d ≠ 0 := by
    intro h; apply hf; rw [hrew, h, zero_div]
  refine ⟨?_, ?_, ?_⟩
  · rw [einsteinTT_eq _ _ r hr hf hB, hB1]
    unfold rndsB maxwellTtt; rw [hrew]; field_simp [hr, hd_ne]; rw [hd_def]; ring
  · rw [einsteinRR_eq _ _ r hr hf hB, hA1]
    unfold rndsB maxwellTtt; rw [hrew]; field_simp [hr, hd_ne]; rw [hd_def]; ring
  · rw [einsteinThTh_eq _ _ r hr hf hB, hA1, hA2, hB1]
    unfold rndsB maxwellTth; rw [hrew]; field_simp [hr, hd_ne]; rw [hd_def]; ring

/-- The charge terms cancel in the trace, counting the angular pair twice. -/
theorem rnds_scalarCurv_eq_four_lambda (M Q lam r : ℝ) (hr : r ≠ 0)
    (hf : rndsA M Q lam r ≠ 0) :
    scalarCurv (rndsA M Q lam) (rndsB M Q lam) r = 4 * lam := by
  obtain ⟨ht, hrr, hth⟩ := rnds_einstein_maxwell_lambda_eq M Q lam r hr hf
  simp only [einsteinTT, einsteinRR, einsteinThTh, einsteinTT_param, einsteinRR_param,
    einsteinThTh_param, scalarCurv, maxwellTtt, maxwellTth] at ht hrr hth ⊢
  have hcancel := maxwell_traceless_D4 Q r
  simp only [maxwellT_tt, maxwellT_rr, maxwellT_thth, neg_div] at hcancel ht hrr
  linarith

/-- Weighted sum of the four prescribed squares off the singular denominators. -/
theorem rnds_kretschmann_exact (M Q lam r : ℝ) (hr : r ≠ 0)
    (hf : rndsA M Q lam r ≠ 0) :
    kretschmann (rndsA M Q lam) (rndsB M Q lam) r =
      48 * M ^ 2 / r ^ 6 - 96 * M * Q ^ 2 / r ^ 7 + 56 * Q ^ 4 / r ^ 8 +
      (8 / 3) * lam ^ 2 := by
  have hA1 := deriv_rndsA_eq M Q lam r hr
  have hA2 := deriv2_rndsA_eq M Q lam r hr
  have hB1 := deriv_rndsB_eq M Q lam r hr hf
  have hrew : rndsA M Q lam r = (3 * r ^ 2 - 6 * M * r + 3 * Q ^ 2 - lam * r ^ 4) / (3 * r ^ 2) := by
    unfold rndsA; field_simp [hr]; ring
  set d := 3 * r ^ 2 - 6 * M * r + 3 * Q ^ 2 - lam * r ^ 4 with hd_def
  have hd_ne : d ≠ 0 := by
    intro h; apply hf; rw [hrew, h, zero_div]
  unfold kretschmann kretSec1 kretSec2 kretSec3 kretSec4
  rw [hA1, hA2, hB1]
  unfold rndsB; rw [hrew]
  field_simp [hr, hd_ne]
  rw [hd_def]
  ring

/-- Positivity criterion away from the two zero denominators. -/
theorem rnds_kretschmann_pos_iff (M Q lam r : ℝ) (hr : r ≠ 0) (hf : rndsA M Q lam r ≠ 0) :
    0 < kretschmann (rndsA M Q lam) (rndsB M Q lam) r ↔ M ≠ 0 ∨ Q ≠ 0 ∨ lam ≠ 0 := by
  rw [rnds_kretschmann_exact M Q lam r hr hf]
  have hsum :
      48 * M ^ 2 / r ^ 6 - 96 * M * Q ^ 2 / r ^ 7 + 56 * Q ^ 4 / r ^ 8 =
      (48 * (M * r - Q ^ 2) ^ 2 + 8 * Q ^ 4) / r ^ 8 := by
    field_simp [hr]
    ring
  rw [hsum]
  constructor
  · contrapose!
    rintro ⟨rfl, rfl, rfl⟩
    norm_num
  · intro h
    by_cases hQ : Q = 0
    · subst Q
      simp at h ⊢
      rcases h with hM | hlam <;> positivity
    · positivity

/-- The positive radius case. -/
theorem rnds_strictly_curved (M Q lam r : ℝ) (hr : 0 < r)
    (hf : rndsA M Q lam r ≠ 0) (h : M ≠ 0 ∨ Q ≠ 0 ∨ lam ≠ 0) :
    0 < kretschmann (rndsA M Q lam) (rndsB M Q lam) r := by
  exact (rnds_kretschmann_pos_iff M Q lam r hr.ne' hf).mpr h

/-- Limit of the sum of squares for either sign of nonzero `Λ`. -/
theorem rnds_asymptotically_dS (M Q lam : ℝ) (hlam : lam ≠ 0) :
    Tendsto (fun r : ℝ => kretschmann (rndsA M Q lam) (rndsB M Q lam) r)
      atTop (𝓝 ((8 / 3) * lam ^ 2)) := by
  have hlim : Tendsto
      (fun r : ℝ =>
        48 * M ^ 2 / r ^ 6 - 96 * M * Q ^ 2 / r ^ 7 + 56 * Q ^ 4 / r ^ 8 +
        (8 / 3) * lam ^ 2)
      atTop (𝓝 (0 - 0 + 0 + (8 / 3) * lam ^ 2)) :=
    (((tendsto_const_nhds.div_atTop (tendsto_pow_atTop (by norm_num : 6 ≠ 0))).sub
      (tendsto_const_nhds.div_atTop (tendsto_pow_atTop (by norm_num : 7 ≠ 0)))).add
      (tendsto_const_nhds.div_atTop (tendsto_pow_atTop (by norm_num : 8 ≠ 0)))).add
      tendsto_const_nhds
  simp only [sub_zero, zero_add] at hlim
  refine hlim.congr' ?_
  have hscale : Tendsto (fun r : ℝ => 1 / r ^ 2 - 2 * M / r ^ 3 + Q ^ 2 / r ^ 4 - lam / 3)
      atTop (𝓝 (0 - 0 + 0 - lam / 3)) :=
    (((tendsto_const_nhds.div_atTop (tendsto_pow_atTop (by norm_num : 2 ≠ 0))).sub
      (tendsto_const_nhds.div_atTop (tendsto_pow_atTop (by norm_num : 3 ≠ 0)))).add
      (tendsto_const_nhds.div_atTop (tendsto_pow_atTop (by norm_num : 4 ≠ 0)))).sub
      tendsto_const_nhds
  have hl : 0 - 0 + 0 - lam / 3 ≠ 0 := by
    simpa using div_ne_zero hlam (by norm_num : (3 : ℝ) ≠ 0)
  filter_upwards [eventually_gt_atTop (0 : ℝ), hscale.eventually (eventually_ne_nhds hl)]
    with r hr hne
  have hf : rndsA M Q lam r ≠ 0 := by
    have hdiv : 1 / r ^ 2 - 2 * M / r ^ 3 + Q ^ 2 / r ^ 4 - lam / 3 =
        rndsA M Q lam r / r ^ 2 := by
      unfold rndsA
      field_simp [hr.ne']
    intro heq
    apply hne
    rw [hdiv, heq, zero_div]
  exact (rnds_kretschmann_exact M Q lam r hr.ne' hf).symm

/-- The zero-`Λ` case follows from the earlier charged profile. -/
theorem rnds_kretschmann_tendsto (M Q lam : ℝ) :
    Tendsto (fun r : ℝ => kretschmann (rndsA M Q lam) (rndsB M Q lam) r)
      atTop (𝓝 ((8 / 3) * lam ^ 2)) := by
  by_cases hlam : lam = 0
  · subst lam
    have hA : rndsA M Q 0 = rnA M Q := by ext r; simp [rndsA, rnA]
    have hB : rndsB M Q 0 = rnB M Q := by ext r; simp [rndsB, hA, rnB]
    simpa [hA, hB] using reissner_nordstrom_asymptotically_flat M Q
  · exact rnds_asymptotically_dS M Q lam hlam

/-! ## The quadratic factor for the selected pair of radii -/

/-- The three restrictions are necessary and sufficient for the displayed
radii to be positive and strictly ordered, including Lean's totalized division. -/
theorem lukewarm_radii_order_iff (M H : ℝ) :
    let Δ := Real.sqrt (1 - 4 * H * M)
    let rMinus := (1 - Δ) / (2 * H)
    let rPlus := (1 + Δ) / (2 * H)
    0 < rMinus ∧ rMinus < rPlus ↔ 0 < M ∧ 0 < H ∧ 4 * H * M < 1 := by
  dsimp only
  set Δ := Real.sqrt (1 - 4 * H * M)
  have hnn : 0 ≤ Δ := Real.sqrt_nonneg _
  constructor
  · rintro ⟨hm, hlt⟩
    have hden : 0 < 2 * H :=
      (div_pos_iff_of_pos_left (by positivity : 0 < 1 + Δ)).mp (hm.trans hlt)
    have hH : 0 < H := by linarith
    have hΔ : 0 < Δ := by linarith [(div_lt_div_iff_of_pos_right hden).mp hlt]
    have hdisc : 0 < 1 - 4 * H * M := Real.sqrt_pos.mp hΔ
    have hsmall : Δ < 1 := sub_pos.mp ((div_pos_iff_of_pos_right hden).mp hm)
    have hsq : Δ ^ 2 = 1 - 4 * H * M := Real.sq_sqrt hdisc.le
    have hprod : 0 < 4 * H * M := by nlinarith
    exact ⟨pos_of_mul_pos_right hprod (by positivity), hH, by linarith⟩
  · rintro ⟨hM, hH, hsub⟩
    have hdisc := sub_pos.mpr hsub
    have hΔ : 0 < Δ := Real.sqrt_pos.mpr hdisc
    have hsq : Δ ^ 2 = 1 - 4 * H * M := Real.sq_sqrt hdisc.le
    have hsmall : Δ < 1 := by nlinarith [mul_pos hH hM]
    exact ⟨div_pos (sub_pos.mpr hsmall) (by positivity),
      div_lt_div_of_pos_right (by linarith) (by positivity)⟩

private lemma lukewarm_root (M H r : ℝ) (hr : r ≠ 0) (hq : H * r ^ 2 - r + M = 0) :
    rndsA M M (3 * H ^ 2) r = 0 ∧
    deriv (rndsA M M (3 * H ^ 2)) r = 2 * (1 - 2 * H * r) * H := by
  have hM : M = r - H * r ^ 2 := by linarith
  rw [deriv_rndsA_eq M M _ _ hr, hM]
  unfold rndsA
  constructor <;> field_simp [hr] <;> ring

/-- Both selected roots have the same value of `|A′|/2` for `Q = M`, `Λ = 3H²`. -/
theorem lukewarm_horizons_equal_temperature (M H : ℝ)
    (hM : 0 < M) (hH : 0 < H) (hsub : 4 * H * M < 1) :
    let lam := 3 * H ^ 2
    let Δ := Real.sqrt (1 - 4 * H * M)
    let rMinus := (1 - Δ) / (2 * H)
    let rPlus := (1 + Δ) / (2 * H)
    0 < rMinus ∧ rMinus < rPlus ∧
    rndsA M M lam rMinus = 0 ∧
    rndsA M M lam rPlus = 0 ∧
    |deriv (rndsA M M lam) rMinus| / 2 = H * Δ ∧
    |deriv (rndsA M M lam) rPlus| / 2 = H * Δ := by
  dsimp only
  have hpair := (lukewarm_radii_order_iff M H).mpr ⟨hM, hH, hsub⟩
  set Δ := Real.sqrt (1 - 4 * H * M)
  have hΔ_pos : 0 < Δ := Real.sqrt_pos.mpr (sub_pos.mpr hsub)
  have hΔ_sq : Δ ^ 2 = 1 - 4 * H * M := Real.sq_sqrt (sub_nonneg.mpr hsub.le)
  set rMinus := (1 - Δ) / (2 * H) with hrM_def
  set rPlus := (1 + Δ) / (2 * H) with hrP_def
  obtain ⟨hrM_pos, hrM_lt_rP⟩ := hpair
  have hrP_pos := hrM_pos.trans hrM_lt_rP
  have hquadM : H * rMinus ^ 2 - rMinus + M = 0 := by
    rw [hrM_def]; field_simp [ne_of_gt hH]
    nlinarith [hΔ_sq]
  have hquadP : H * rPlus ^ 2 - rPlus + M = 0 := by
    rw [hrP_def]; field_simp [ne_of_gt hH]
    nlinarith [hΔ_sq]
  obtain ⟨hfM, hderM⟩ := lukewarm_root M H rMinus hrM_pos.ne' hquadM
  obtain ⟨hfP, hderP⟩ := lukewarm_root M H rPlus hrP_pos.ne' hquadP
  have hdM : deriv (rndsA M M (3 * H ^ 2)) rMinus = 2 * H * Δ := by
    rw [hderM, hrM_def]
    field_simp [ne_of_gt hH]; ring
  have hdP : deriv (rndsA M M (3 * H ^ 2)) rPlus = -(2 * H * Δ) := by
    rw [hderP, hrP_def]
    field_simp [ne_of_gt hH]; ring
  refine ⟨hrM_pos, hrM_lt_rP, hfM, hfP, ?_, ?_⟩
  · rw [hdM, abs_of_pos (by positivity)]; ring
  · rw [hdP, abs_neg, abs_of_pos (by positivity)]; ring

/-- At the threshold the radii coincide. The profile and first derivative
vanish there, while the second derivative is `-4H²`. -/
theorem lukewarm_threshold_double_root (M H : ℝ) (hH : 0 < H) (heq : 4 * H * M = 1) :
    let Δ := Real.sqrt (1 - 4 * H * M)
    let r := 1 / (2 * H)
    0 < r ∧ (1 - Δ) / (2 * H) = r ∧ (1 + Δ) / (2 * H) = r ∧
    rndsA M M (3 * H ^ 2) r = 0 ∧
    deriv (rndsA M M (3 * H ^ 2)) r = 0 ∧
    deriv (deriv (rndsA M M (3 * H ^ 2))) r = -(4 * H ^ 2) := by
  dsimp only
  have hM : M = 1 / (4 * H) := (eq_div_iff (by positivity)).mpr (by linarith)
  have hr : 1 / (2 * H) ≠ 0 := by positivity
  have hq : H * (1 / (2 * H)) ^ 2 - 1 / (2 * H) + M = 0 := by
    rw [hM]
    field_simp
    ring
  obtain ⟨hf, hd⟩ := lukewarm_root M H _ hr hq
  refine ⟨by positivity, by simp [heq], by simp [heq], hf, ?_, ?_⟩
  · rw [hd]
    field_simp
    ring
  · rw [deriv2_rndsA_eq _ _ _ _ hr, hM]
    field_simp
    ring

/-! ## Detecting nonzero parameters -/

/-- Nonzero charge rules out the uncharged time component. -/
theorem rnds_nonzero_charge_violates_kottler (M Q lam r : ℝ) (hr : r ≠ 0)
    (hf : rndsA M Q lam r ≠ 0) (hQ : Q ≠ 0) :
    einsteinTT (rndsA M Q lam) (rndsB M Q lam) r + lam ≠ 0 := by
  obtain ⟨ht, _, _⟩ := rnds_einstein_maxwell_lambda_eq M Q lam r hr hf
  rw [ht]; unfold maxwellTtt
  have hQ2 : 0 < Q ^ 2 := sq_pos_of_ne_zero hQ
  have hr4 : 0 < r ^ 4 := by positivity
  exact ne_of_lt (div_neg_of_neg_of_pos (by linarith) hr4)

/-- Nonzero `Λ` rules out zero trace of the Ricci components. -/
theorem rnds_nonzero_lambda_violates_rn (M Q lam r : ℝ) (hr : r ≠ 0)
    (hf : rndsA M Q lam r ≠ 0) (hlam : lam ≠ 0) :
    scalarCurv (rndsA M Q lam) (rndsB M Q lam) r ≠ 0 := by
  rw [rnds_scalarCurv_eq_four_lambda M Q lam r hr hf]
  intro h; apply hlam; linarith

end D0.GRClosure.ReissnerNordstromDeSitterHorizons
