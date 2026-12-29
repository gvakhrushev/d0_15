import D0.GRClosure.DeSitterBlackHoleHorizons

/-!
# Track 26A: 4D Reissner–Nordström–de Sitter (RNdS) Spacetime & Lukewarm Thermal Equilibrium

Extends `D0.GRClosure.DeSitterBlackHoleHorizons` (Kottler, `Q = 0`) and
`D0.GRClosure.EinsteinMaxwellCoupling` (`Λ = 0`) to the **4D Reissner–Nordström–de Sitter
(RNdS)** electrovacuum with cosmological constant `Λ`:
  `ds² = -f(r) dt² + f(r)⁻¹ dr² + r² (dθ² + sin²θ dφ²)`,
  `f(r) = 1 - 2M/r + Q²/r² - (Λ/3) r²`,
with all radial derivatives computed via Mathlib's `deriv`:

1. **Exact coupled 4D Einstein–Maxwell–Λ equations**:
   `G^t_t + Λ = T^t_t`, `G^r_r + Λ = T^r_r`, `G^θ_θ + Λ = T^θ_θ`,
   where `T^t_t = T^r_r = -Q²/r⁴` and `T^θ_θ = +Q²/r⁴` (`rnds_einstein_maxwell_lambda_eq`).
2. **Exact scalar curvature `R = 4 Λ`** (`rnds_scalarCurv_eq_four_lambda`):
   the electric charge `Q` drops out identically by 4D Maxwell tracelessness `T^μ_μ = 0`.
3. **Exact RNdS Kretschmann curvature scalar**:
   `K(r) = 48 M² / r⁶ - 96 M Q² / r⁷ + 56 Q⁴ / r⁸ + (8/3) Λ²`
   (`rnds_kretschmann_exact`), strictly positive whenever `M ≠ 0 ∨ Q ≠ 0 ∨ Λ ≠ 0`,
   and approaching the de Sitter curvature floor `(8/3) Λ²` as `r → ∞`
   (`rnds_asymptotically_dS`).
4. **Exact lukewarm RNdS thermal equilibrium** (`lukewarm_horizons_equal_temperature`):
   for `M > 0`, `H > 0`, `4 H M < 1`, setting `Q = M` and `Λ = 3 H²` yields exact
   black-hole and cosmological horizons `r_± = (1 ± √(1 - 4HM)) / (2H)` where
   `f(r_+) = f(r_-) = 0` and their surface gravities coincide identically:
   `κ(r_+) = κ(r_-) = H √(1 - 4HM)` (exact thermal equilibrium `T_h = T_c`).
5. **Two sharp negative controls**:
   - `rnds_nonzero_charge_violates_kottler`: `Q ≠ 0` breaks `G^t_t + Λ = 0`.
   - `rnds_nonzero_lambda_violates_rn`: `Λ ≠ 0` breaks `R = 0`.

Zero `sorry`, zero custom axioms.
-/

namespace D0.GRClosure.ReissnerNordstromDeSitterHorizons

open Filter Topology
open D0.GRClosure.InhomogeneousLorentzian

/-- 4D Reissner–Nordström–de Sitter (RNdS) lapse function
`f(r) = 1 - 2M/r + Q²/r² - (Λ/3) r²`. -/
noncomputable def rndsA (M Q lam r : ℝ) : ℝ :=
  1 - 2 * M / r + Q ^ 2 / r ^ 2 - (lam / 3) * r ^ 2

noncomputable def rndsB (M Q lam r : ℝ) : ℝ :=
  (rndsA M Q lam r)⁻¹

/-- Radial Maxwell stress-energy components (geometric units `κ = 1`). -/
noncomputable def maxwellTtt (Q r : ℝ) : ℝ := -(Q ^ 2) / r ^ 4
noncomputable def maxwellTth (Q r : ℝ) : ℝ := Q ^ 2 / r ^ 4

lemma hasDerivAt_rndsA (M Q lam r : ℝ) (hr : r ≠ 0) :
    HasDerivAt (rndsA M Q lam)
      (2 * M / r ^ 2 - 2 * Q ^ 2 / r ^ 3 - 2 * lam / 3 * r) r := by
  have h1 : HasDerivAt (fun x : ℝ => 1 - 2 * M / x) (2 * M / r ^ 2) r :=
    hasDerivAt_schwA M r hr
  have hp2 : HasDerivAt (fun x : ℝ => x ^ 2) (2 * r) r := by
    simpa using hasDerivAt_pow 2 r
  have hq : HasDerivAt (fun x : ℝ => Q ^ 2 / x ^ 2) (Q ^ 2 * (-(2 * r) / (r ^ 2) ^ 2)) r := by
    simpa only [div_eq_mul_inv] using (hp2.inv (pow_ne_zero 2 hr)).const_mul (Q ^ 2)
  have hl : HasDerivAt (fun x : ℝ => (lam / 3) * x ^ 2) ((lam / 3) * (2 * r)) r :=
    hp2.const_mul (lam / 3)
  have h := (h1.fun_add hq).fun_sub hl
  convert h using 1
  field_simp [hr]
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

/-- **Exact Coupled 4D Einstein–Maxwell–Λ Equations on RNdS**:
`G^t_t + Λ = -Q²/r⁴`, `G^r_r + Λ = -Q²/r⁴`, `G^θ_θ + Λ = +Q²/r⁴`. -/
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

/-- **Exact Scalar Curvature `R = 4 Λ`**: electric charge `Q` vanishes identically
from the Ricci scalar by 4D Maxwell tracelessness `T^μ_μ = 0`. -/
theorem rnds_scalarCurv_eq_four_lambda (M Q lam r : ℝ) (hr : r ≠ 0)
    (hf : rndsA M Q lam r ≠ 0) :
    scalarCurv (rndsA M Q lam) (rndsB M Q lam) r = 4 * lam := by
  obtain ⟨ht, hrr, hth⟩ := rnds_einstein_maxwell_lambda_eq M Q lam r hr hf
  simp only [einsteinTT, einsteinRR, einsteinThTh, einsteinTT_param, einsteinRR_param,
    einsteinThTh_param, scalarCurv, maxwellTtt, maxwellTth] at ht hrr hth ⊢
  have hcancel : -(Q ^ 2) / r ^ 4 + -(Q ^ 2) / r ^ 4 + 2 * (Q ^ 2 / r ^ 4) = 0 := by ring
  linarith

/-- **Exact RNdS Kretschmann Curvature Scalar**:
`K(r) = 48 M² / r⁶ - 96 M Q² / r⁷ + 56 Q⁴ / r⁸ + (8/3) Λ²`. -/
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

/-- The RNdS Kretschmann scalar is strictly positive whenever any of `M, Q, Λ` is nonzero. -/
theorem rnds_strictly_curved (M Q lam r : ℝ) (hr : 0 < r)
    (hf : rndsA M Q lam r ≠ 0) (h : M ≠ 0 ∨ Q ≠ 0 ∨ lam ≠ 0) :
    0 < kretschmann (rndsA M Q lam) (rndsB M Q lam) r := by
  rw [rnds_kretschmann_exact M Q lam r (ne_of_gt hr) hf]
  have hsum :
      48 * M ^ 2 / r ^ 6 - 96 * M * Q ^ 2 / r ^ 7 + 56 * Q ^ 4 / r ^ 8 =
      (48 * (M * r - Q ^ 2) ^ 2 + 8 * Q ^ 4) / r ^ 8 := by
    field_simp [ne_of_gt hr]; ring
  rw [hsum]
  rcases h with hM | hQ | hlam
  · have hpos : 0 < (48 * (M * r - Q ^ 2) ^ 2 + 8 * Q ^ 4) / r ^ 8 := by
      have hnum : 0 < 48 * (M * r - Q ^ 2) ^ 2 + 8 * Q ^ 4 := by
        by_cases hQ0 : Q = 0
        · subst hQ0
          have hMr : 0 < (M * r) ^ 2 := sq_pos_of_ne_zero (mul_ne_zero hM (ne_of_gt hr))
          nlinarith
        · have hQ4 : 0 < Q ^ 4 := by
            have hQ2 : 0 < Q ^ 2 := sq_pos_of_ne_zero hQ0
            nlinarith
          nlinarith [sq_nonneg (M * r - Q ^ 2)]
      positivity
    have hlam_nn : 0 ≤ (8 / 3 : ℝ) * lam ^ 2 := by positivity
    linarith
  · have hpos : 0 < (48 * (M * r - Q ^ 2) ^ 2 + 8 * Q ^ 4) / r ^ 8 := by
      have hQ4 : 0 < Q ^ 4 := by
        have hQ2 : 0 < Q ^ 2 := sq_pos_of_ne_zero hQ
        nlinarith
      positivity
    have hlam_nn : 0 ≤ (8 / 3 : ℝ) * lam ^ 2 := by positivity
    linarith
  · have hnn : 0 ≤ (48 * (M * r - Q ^ 2) ^ 2 + 8 * Q ^ 4) / r ^ 8 := by positivity
    have hpos : 0 < (8 / 3 : ℝ) * lam ^ 2 := by
      have : 0 < lam ^ 2 := sq_pos_of_ne_zero hlam
      positivity
    linarith

/-- As `r → ∞`, RNdS Kretschmann curvature approaches the de Sitter floor `(8/3) Λ²`. -/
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
  have habs : 0 < |lam| / 3 := by positivity
  let C : ℝ := 1 + 2 * |M| + Q ^ 2
  let R₀ : ℝ := max 1 ((C + 1) / (|lam| / 3))
  filter_upwards [eventually_gt_atTop R₀] with r hr
  have hr1 : 1 < r := lt_of_le_of_lt (le_max_left _ _) hr
  have hrpos : 0 < r := by linarith
  have hrc : (C + 1) / (|lam| / 3) < r := lt_of_le_of_lt (le_max_right _ _) hr
  have hterm : C + 1 < (|lam| / 3) * r := by
    rw [div_lt_iff₀ habs] at hrc; linarith
  have hterm2 : C + 1 < (|lam| / 3) * r ^ 2 := by
    have hrr : r ≤ r ^ 2 := by nlinarith [hr1]
    have : (|lam| / 3) * r ≤ (|lam| / 3) * r ^ 2 := mul_le_mul_of_nonneg_left hrr (le_of_lt habs)
    linarith
  have hf : rndsA M Q lam r ≠ 0 := by
    unfold rndsA
    have hb1 : |1 - 2 * M / r| ≤ 1 + 2 * |M| := by
      calc |1 - 2 * M / r| ≤ |1| + |2 * M / r| := abs_sub _ _
        _ = 1 + 2 * |M| / r := by rw [abs_one, abs_div, abs_mul, abs_of_pos hrpos]; norm_num
        _ ≤ 1 + 2 * |M| := by
          have : 2 * |M| / r ≤ 2 * |M| := by
            rw [div_le_iff₀ hrpos]; nlinarith [abs_nonneg M, hr1]
          linarith
    have hb2 : |Q ^ 2 / r ^ 2| ≤ Q ^ 2 := by
      rw [abs_of_nonneg (by positivity)]
      rw [div_le_iff₀ (sq_pos_of_pos hrpos)]
      have h1r2 : 1 ≤ r ^ 2 := by nlinarith [hr1]
      nlinarith [sq_nonneg Q, h1r2]
    have hb12 : |1 - 2 * M / r + Q ^ 2 / r ^ 2| ≤ C := by
      calc |1 - 2 * M / r + Q ^ 2 / r ^ 2|
          ≤ |1 - 2 * M / r| + |Q ^ 2 / r ^ 2| := abs_add_le _ _
        _ ≤ 1 + 2 * |M| + Q ^ 2 := add_le_add hb1 hb2
    have hlam_abs : |(lam / 3) * r ^ 2| = (|lam| / 3) * r ^ 2 := by
      rw [abs_mul, abs_div, abs_of_pos (sq_pos_of_pos hrpos)]; norm_num
    intro heq
    have : 1 - 2 * M / r + Q ^ 2 / r ^ 2 = (lam / 3) * r ^ 2 := by linarith
    have hab := congrArg abs this
    rw [hlam_abs] at hab
    linarith
  exact (rnds_kretschmann_exact M Q lam r (ne_of_gt hrpos) hf).symm

/-! ## Part 2: Exact Lukewarm RNdS Thermal Equilibrium -/

/-- **Exact Lukewarm RNdS Horizon Equality (`T_h = T_c`)**:
For `M > 0`, `H > 0`, `4 H M < 1`, setting `Q = M` and `Λ = 3 H²` produces two positive
horizons `r_± = (1 ± √(1 - 4HM)) / (2H)` where `f(r_+) = f(r_-) = 0` and their surface
gravities are identically equal: `|f'(r_+)| / 2 = |f'(r_-)| / 2 = H √(1 - 4HM)`. -/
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
  set Δ := Real.sqrt (1 - 4 * H * M) with hΔ_def
  have hdisc_pos : 0 < 1 - 4 * H * M := by linarith
  have hΔ_pos : 0 < Δ := Real.sqrt_pos.mpr hdisc_pos
  have hΔ_sq : Δ ^ 2 = 1 - 4 * H * M := Real.sq_sqrt (le_of_lt hdisc_pos)
  have hΔ_lt1 : Δ < 1 := by nlinarith
  set rMinus := (1 - Δ) / (2 * H) with hrM_def
  set rPlus := (1 + Δ) / (2 * H) with hrP_def
  have hrM_pos : 0 < rMinus := by positivity
  have hrP_pos : 0 < rPlus := by positivity
  have hrM_lt_rP : rMinus < rPlus := by
    rw [hrM_def, hrP_def]
    exact div_lt_div_of_pos_right (by linarith) (by positivity)
  have hquadM : H * rMinus ^ 2 - rMinus + M = 0 := by
    rw [hrM_def]; field_simp [ne_of_gt hH]
    nlinarith [hΔ_sq]
  have hquadP : H * rPlus ^ 2 - rPlus + M = 0 := by
    rw [hrP_def]; field_simp [ne_of_gt hH]
    nlinarith [hΔ_sq]
  have hfac : ∀ r : ℝ, r ≠ 0 →
      rndsA M M (3 * H ^ 2) r =
        -(H * r ^ 2 - r + M) * (H * r ^ 2 + r - M) / r ^ 2 := by
    intro r hr; unfold rndsA; field_simp [hr]; ring
  have hfM : rndsA M M (3 * H ^ 2) rMinus = 0 := by
    rw [hfac rMinus (ne_of_gt hrM_pos), hquadM]; ring
  have hfP : rndsA M M (3 * H ^ 2) rPlus = 0 := by
    rw [hfac rPlus (ne_of_gt hrP_pos), hquadP]; ring
  have hM_eq_M : ∀ r : ℝ, r ≠ 0 → H * r ^ 2 - r + M = 0 →
      deriv (rndsA M M (3 * H ^ 2)) r = 2 * (1 - 2 * H * r) * H := by
    intro r hr hq
    rw [deriv_rndsA_eq M M (3 * H ^ 2) r hr]
    have hMval : M = r - H * r ^ 2 := by linarith
    rw [hMval]
    field_simp [hr]
    ring
  have hdM : deriv (rndsA M M (3 * H ^ 2)) rMinus = 2 * H * Δ := by
    rw [hM_eq_M rMinus (ne_of_gt hrM_pos) hquadM, hrM_def]
    field_simp [ne_of_gt hH]; ring
  have hdP : deriv (rndsA M M (3 * H ^ 2)) rPlus = -(2 * H * Δ) := by
    rw [hM_eq_M rPlus (ne_of_gt hrP_pos) hquadP, hrP_def]
    field_simp [ne_of_gt hH]; ring
  refine ⟨hrM_pos, hrM_lt_rP, hfM, hfP, ?_, ?_⟩
  · rw [hdM, abs_of_pos (by positivity)]; ring
  · rw [hdP, abs_neg, abs_of_pos (by positivity)]; ring

/-! ## Part 3: Sharp Negative Controls -/

/-- **Negative Control 1**: Any nonzero electric charge `Q` violates the pure Kottler equation
`G^t_t + Λ = 0`. -/
theorem rnds_nonzero_charge_violates_kottler (M Q lam r : ℝ) (hr : r ≠ 0)
    (hf : rndsA M Q lam r ≠ 0) (hQ : Q ≠ 0) :
    einsteinTT (rndsA M Q lam) (rndsB M Q lam) r + lam ≠ 0 := by
  obtain ⟨ht, _, _⟩ := rnds_einstein_maxwell_lambda_eq M Q lam r hr hf
  rw [ht]; unfold maxwellTtt
  have hQ2 : 0 < Q ^ 2 := sq_pos_of_ne_zero hQ
  have hr4 : 0 < r ^ 4 := by positivity
  exact ne_of_lt (div_neg_of_neg_of_pos (by linarith) hr4)

/-- **Negative Control 2**: Any nonzero `Λ` violates the Reissner–Nordström traceless curvature
condition `R = 0`. -/
theorem rnds_nonzero_lambda_violates_rn (M Q lam r : ℝ) (hr : r ≠ 0)
    (hf : rndsA M Q lam r ≠ 0) (hlam : lam ≠ 0) :
    scalarCurv (rndsA M Q lam) (rndsB M Q lam) r ≠ 0 := by
  rw [rnds_scalarCurv_eq_four_lambda M Q lam r hr hf]
  intro h; apply hlam; linarith

end D0.GRClosure.ReissnerNordstromDeSitterHorizons
