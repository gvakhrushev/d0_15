import D0.GRClosure.InhomogeneousLorentzianBianchi
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic

/-!
# Track 25A. Radial Kottler identities and Schwarzschild normalizations

Research draft. With `A(r) = 1 - 2M/r - Λr²/3` and `B = A⁻¹`, substitute into
the radial expressions of `InhomogeneousLorentzianBianchi` at `r ≠ 0`, `A(r) ≠ 0`.
The three mixed Einstein expressions equal `-Λ`, their underlying Ricci trace
is `4Λ`, and the prescribed sum of squares is `48M²/r⁶ + 8Λ²/3`. The limit at
infinity concerns this sum alone. The calculation assumes the component
formulas and supplies no derivation from a metric or from D0 records.

At the Nariai parameters we evaluate `A` and its first two derivatives
directly, without using the inverse profile at its pole. This local test
does not construct a limiting spacetime or identify global horizons.
For `Λ = 0`, the first-law and Smarr identities use the chosen area,
entropy and temperature formulas. Their physical normalizations are inputs.
-/

namespace D0.GRClosure.DeSitterBlackHoleHorizons

open Filter Topology
open D0.GRClosure.InhomogeneousLorentzian

/-- Schwarzschild–de Sitter (Kottler) lapse function `f(r) = 1 - 2M/r - (Λ/3) r²`. -/
noncomputable def kottlerA (M lam r : ℝ) : ℝ := 1 - 2 * M / r - (lam / 3) * r ^ 2
noncomputable def kottlerB (M lam r : ℝ) : ℝ := (kottlerA M lam r)⁻¹

lemma hasDerivAt_kottlerA (M lam r : ℝ) (hr : r ≠ 0) :
    HasDerivAt (kottlerA M lam) (2 * M / r ^ 2 - 2 * lam / 3 * r) r := by
  have h1 : HasDerivAt (fun x : ℝ => 1 - 2 * M / x) (2 * M / r ^ 2) r :=
    hasDerivAt_schwA M r hr
  have h2 : HasDerivAt (fun x : ℝ => (lam / 3) * x ^ 2) ((lam / 3) * (2 * r)) r := by
    have hp : HasDerivAt (fun x : ℝ => x ^ 2) (2 * r) r := by
      simpa using hasDerivAt_pow 2 r
    exact hp.const_mul (lam / 3)
  have hsub := h1.fun_sub h2
  convert hsub using 1
  ring

lemma deriv_kottlerA_eq (M lam r : ℝ) (hr : r ≠ 0) :
    deriv (kottlerA M lam) r = 2 * M / r ^ 2 - 2 * lam / 3 * r :=
  (hasDerivAt_kottlerA M lam r hr).deriv

lemma deriv2_kottlerA_eq (M lam r : ℝ) (hr : r ≠ 0) :
    deriv (deriv (kottlerA M lam)) r = -4 * M / r ^ 3 - 2 * lam / 3 := by
  have hev : deriv (kottlerA M lam) =ᶠ[𝓝 r] fun x => 2 * M / x ^ 2 - 2 * lam / 3 * x := by
    filter_upwards [eventually_ne_nhds hr] with x hx
    exact deriv_kottlerA_eq M lam x hx
  rw [hev.deriv_eq]
  have hp : HasDerivAt (fun x : ℝ => x ^ 2) (2 * r) r := by
    simpa using hasDerivAt_pow 2 r
  have h1 : HasDerivAt (fun x : ℝ => 2 * M / x ^ 2) (2 * M * (-(2 * r) / (r ^ 2) ^ 2)) r := by
    simpa only [div_eq_mul_inv] using (hp.inv (pow_ne_zero 2 hr)).const_mul (2 * M)
  have h2 : HasDerivAt (fun x : ℝ => 2 * lam / 3 * x) (2 * lam / 3) r := by
    simpa using (hasDerivAt_id r).const_mul (2 * lam / 3)
  have hsub := h1.fun_sub h2
  convert hsub.deriv using 1
  field_simp [hr]; ring

lemma deriv_kottlerB_eq (M lam r : ℝ) (hr : r ≠ 0) (hf : kottlerA M lam r ≠ 0) :
    deriv (kottlerB M lam) r = -(2 * M / r ^ 2 - 2 * lam / 3 * r) / (kottlerA M lam r) ^ 2 := by
  have h : HasDerivAt (kottlerB M lam)
      (-(2 * M / r ^ 2 - 2 * lam / 3 * r) / (kottlerA M lam r) ^ 2) r :=
    (hasDerivAt_kottlerA M lam r hr).inv hf
  exact h.deriv

/-- All three prescribed mixed components equal `-Λ` off the singular denominators. -/
theorem kottler_einstein_lambda_eq_zero (M lam r : ℝ) (hr : r ≠ 0)
    (hf : kottlerA M lam r ≠ 0) :
    einsteinTT (kottlerA M lam) (kottlerB M lam) r + lam = 0 ∧
    einsteinRR (kottlerA M lam) (kottlerB M lam) r + lam = 0 ∧
    einsteinThTh (kottlerA M lam) (kottlerB M lam) r + lam = 0 := by
  have hB : kottlerB M lam r ≠ 0 := inv_ne_zero hf
  have hA1 := deriv_kottlerA_eq M lam r hr
  have hA2 := deriv2_kottlerA_eq M lam r hr
  have hB1 := deriv_kottlerB_eq M lam r hr hf
  have hrew : kottlerA M lam r = (3 * r - 6 * M - lam * r ^ 3) / (3 * r) := by
    unfold kottlerA; field_simp [hr]; ring
  set d := 3 * r - 6 * M - lam * r ^ 3 with hd_def
  have hd_ne : d ≠ 0 := by
    intro h; apply hf; rw [hrew, h, zero_div]
  refine ⟨?_, ?_, ?_⟩
  · rw [einsteinTT_eq _ _ r hr hf hB, hB1]
    unfold kottlerB; rw [hrew]; field_simp [hr, hd_ne]; rw [hd_def]; ring
  · rw [einsteinRR_eq _ _ r hr hf hB, hA1]
    unfold kottlerB; rw [hrew]; field_simp [hr, hd_ne]; rw [hd_def]; ring
  · rw [einsteinThTh_eq _ _ r hr hf hB, hA1, hA2, hB1]
    unfold kottlerB; rw [hrew]; field_simp [hr, hd_ne]; rw [hd_def]; ring

/-- The trace of the input Ricci components is `4Λ`. -/
theorem kottler_scalarCurv_eq_four_lambda (M lam r : ℝ) (hr : r ≠ 0)
    (hf : kottlerA M lam r ≠ 0) :
    scalarCurv (kottlerA M lam) (kottlerB M lam) r = 4 * lam := by
  obtain ⟨ht, hrr, hth⟩ := kottler_einstein_lambda_eq_zero M lam r hr hf
  simp only [einsteinTT, einsteinRR, einsteinThTh, einsteinTT_param, einsteinRR_param,
    einsteinThTh_param, scalarCurv] at ht hrr hth ⊢
  linarith

/-- Evaluation of the weighted sum of four squares on the Kottler profiles. -/
theorem kottler_kretschmann_exact (M lam r : ℝ) (hr : r ≠ 0)
    (hf : kottlerA M lam r ≠ 0) :
    kretschmann (kottlerA M lam) (kottlerB M lam) r = 48 * M ^ 2 / r ^ 6 + (8 / 3) * lam ^ 2 := by
  have hA1 := deriv_kottlerA_eq M lam r hr
  have hA2 := deriv2_kottlerA_eq M lam r hr
  have hB1 := deriv_kottlerB_eq M lam r hr hf
  have hrew : kottlerA M lam r = (3 * r - 6 * M - lam * r ^ 3) / (3 * r) := by
    unfold kottlerA; field_simp [hr]; ring
  set d := 3 * r - 6 * M - lam * r ^ 3 with hd_def
  have hd_ne : d ≠ 0 := by
    intro h; apply hf; rw [hrew, h, zero_div]
  unfold kretschmann kretSec1 kretSec2 kretSec3 kretSec4
  rw [hA1, hA2, hB1]
  unfold kottlerB; rw [hrew]
  field_simp [hr, hd_ne]
  rw [hd_def]
  ring

theorem kottler_strictly_curved (M lam r : ℝ) (hr : 0 < r)
    (hf : kottlerA M lam r ≠ 0) (h : M ≠ 0 ∨ lam ≠ 0) :
    0 < kretschmann (kottlerA M lam) (kottlerB M lam) r := by
  rw [kottler_kretschmann_exact M lam r (ne_of_gt hr) hf]
  rcases h with hM | hlam
  · have h1 : 0 < 48 * M ^ 2 / r ^ 6 := by
      have : 0 < M ^ 2 := sq_pos_of_ne_zero hM
      positivity
    have h2 : 0 ≤ (8 / 3 : ℝ) * lam ^ 2 := by positivity
    linarith
  · have h1 : 0 ≤ 48 * M ^ 2 / r ^ 6 := by positivity
    have h2 : 0 < (8 / 3 : ℝ) * lam ^ 2 := by
      have : 0 < lam ^ 2 := sq_pos_of_ne_zero hlam
      positivity
    linarith

/-- Limit of the sum of squares for either sign of nonzero `Λ`. -/
theorem kottler_asymptotically_dS (M lam : ℝ) (hlam : lam ≠ 0) :
    Tendsto (fun r : ℝ => kretschmann (kottlerA M lam) (kottlerB M lam) r)
      atTop (𝓝 ((8 / 3) * lam ^ 2)) := by
  have hlim : Tendsto (fun r : ℝ => 48 * M ^ 2 / r ^ 6 + (8 / 3) * lam ^ 2)
      atTop (𝓝 (0 + (8 / 3) * lam ^ 2)) :=
    (tendsto_const_nhds.div_atTop (tendsto_pow_atTop (by norm_num : 6 ≠ 0))).add
      tendsto_const_nhds
  rw [zero_add] at hlim
  refine hlim.congr' ?_
  -- After dividing A by r², the leading term gives a nonzero limit.
  have hscale : Tendsto (fun r : ℝ => 1 / r ^ 2 - 2 * M / r ^ 3 - lam / 3)
      atTop (𝓝 (0 - 0 - lam / 3)) :=
    ((tendsto_const_nhds.div_atTop (tendsto_pow_atTop (by norm_num : 2 ≠ 0))).sub
      (tendsto_const_nhds.div_atTop (tendsto_pow_atTop (by norm_num : 3 ≠ 0)))).sub
      tendsto_const_nhds
  have hl : 0 - 0 - lam / 3 ≠ 0 := by
    simpa using div_ne_zero hlam (by norm_num : (3 : ℝ) ≠ 0)
  filter_upwards [eventually_gt_atTop (0 : ℝ), hscale.eventually (eventually_ne_nhds hl)]
    with r hr hne
  have hf : kottlerA M lam r ≠ 0 := by
    have hdiv : 1 / r ^ 2 - 2 * M / r ^ 3 - lam / 3 = kottlerA M lam r / r ^ 2 := by
      unfold kottlerA
      field_simp [hr.ne']
    intro heq
    apply hne
    rw [hdiv, heq, zero_div]
  exact (kottler_kretschmann_exact M lam r hr.ne' hf).symm

/-- The same limit holds for every `Λ`, including the Schwarzschild case. -/
theorem kottler_kretschmann_tendsto (M lam : ℝ) :
    Tendsto (fun r : ℝ => kretschmann (kottlerA M lam) (kottlerB M lam) r)
      atTop (𝓝 ((8 / 3) * lam ^ 2)) := by
  by_cases hlam : lam = 0
  · subst lam
    have hA : kottlerA M 0 = schwA M := by ext r; simp [kottlerA, schwA]
    have hB : kottlerB M 0 = schwB M := by ext r; simp [kottlerB, hA, schwB, schwA]
    simpa [hA, hB] using schwarzschild_asymptotically_flat M
  · exact kottler_asymptotically_dS M lam hlam

/-! ## Local root test at the Nariai parameters -/

/-- Chosen normalization `κ = |A′(r)| / 2`. The definition does not require a root. -/
noncomputable def surfaceGravity (M lam r : ℝ) : ℝ :=
  |deriv (kottlerA M lam) r| / 2

/-- The profile and its first derivative vanish at `3M`, hence the chosen `κ` is zero. -/
theorem nariai_extremal_double_root (M : ℝ) (hM : 0 < M) :
    let lam := 1 / (9 * M ^ 2)
    let rN := 3 * M
    kottlerA M lam rN = 0 ∧
    deriv (kottlerA M lam) rN = 0 ∧
    surfaceGravity M lam rN = 0 := by
  dsimp only
  have hMne : M ≠ 0 := ne_of_gt hM
  have hrN : 3 * M ≠ 0 := by positivity
  have hf : kottlerA M (1 / (9 * M ^ 2)) (3 * M) = 0 := by
    unfold kottlerA; field_simp [hMne]; ring
  have hd : deriv (kottlerA M (1 / (9 * M ^ 2))) (3 * M) = 0 := by
    rw [deriv_kottlerA_eq M _ _ hrN]; field_simp [hMne]; ring
  refine ⟨hf, hd, ?_⟩
  unfold surfaceGravity; rw [hd]; norm_num

/-- The second derivative at the same point is strictly negative.
Together with the preceding zeros this gives the local double-root test. -/
theorem nariai_second_deriv_neg (M : ℝ) (hM : M ≠ 0) :
    let lam := 1 / (9 * M ^ 2)
    let rN := 3 * M
    deriv (deriv (kottlerA M lam)) rN = -(2 / (9 * M ^ 2)) ∧
    deriv (deriv (kottlerA M lam)) rN < 0 := by
  dsimp only
  rw [deriv2_kottlerA_eq M _ _ (mul_ne_zero (by norm_num) hM)]
  have h : -4 * M / (3 * M) ^ 3 - 2 * (1 / (9 * M ^ 2)) / 3 = -(2 / (9 * M ^ 2)) := by
    field_simp [hM]
    ring
  rw [h]
  exact ⟨rfl, neg_neg_of_pos (by positivity)⟩

/-! ## Schwarzschild area, entropy and temperature conventions -/

/-- Area formula evaluated at the prescribed radius `2M`. -/
noncomputable def schwArea (M : ℝ) : ℝ := 4 * Real.pi * (2 * M) ^ 2

/-- Adopt the entropy convention `S = A/4`. -/
noncomputable def schwEntropy (M : ℝ) : ℝ := schwArea M / 4

/-- Adopt the temperature convention `T = κ/(2π)` at `r = 2M`. -/
noncomputable def schwTemp (M : ℝ) : ℝ := surfaceGravity M 0 (2 * M) / (2 * Real.pi)

lemma schwTemp_eq (M : ℝ) (hM : 0 < M) :
    schwTemp M = 1 / (8 * Real.pi * M) := by
  have h2M : 2 * M ≠ 0 := by positivity
  have hpi : 0 < Real.pi := Real.pi_pos
  unfold schwTemp surfaceGravity
  rw [deriv_kottlerA_eq M 0 (2 * M) h2M]
  have hpos : 0 < 2 * M / (2 * M) ^ 2 := by positivity
  have hsimp : 2 * M / (2 * M) ^ 2 - 2 * 0 / 3 * (2 * M) = 2 * M / (2 * M) ^ 2 := by ring
  rw [hsimp, abs_of_pos hpos]
  field_simp [ne_of_gt hM, ne_of_gt hpi]
  ring

lemma deriv_schwEntropy_eq (M : ℝ) :
    deriv schwEntropy M = 8 * Real.pi * M := by
  have heq : schwEntropy = fun x : ℝ => 4 * Real.pi * x ^ 2 := by
    ext x; unfold schwEntropy schwArea; ring
  rw [heq]
  have h : HasDerivAt (fun x : ℝ => 4 * Real.pi * x ^ 2) (4 * Real.pi * (2 * M)) M := by
    have hp : HasDerivAt (fun x : ℝ => x ^ 2) (2 * M) M := by
      simpa using hasDerivAt_pow 2 M
    exact hp.const_mul (4 * Real.pi)
  convert h.deriv using 1
  ring

/-- First-law identity `T(M) S′(M) = 1` for the prescribed functions. -/
theorem schwarzschild_first_law_exact (M : ℝ) (hM : 0 < M) :
    schwTemp M * deriv schwEntropy M = 1 := by
  rw [schwTemp_eq M hM, deriv_schwEntropy_eq M]
  have hpi : Real.pi ≠ 0 := ne_of_gt Real.pi_pos
  field_simp [ne_of_gt hM, hpi]

/-- Smarr identity `2 T(M) S(M) = M` with the same normalizations. -/
theorem schwarzschild_smarr_exact (M : ℝ) (hM : 0 < M) :
    2 * schwTemp M * schwEntropy M = M := by
  rw [schwTemp_eq M hM]
  unfold schwEntropy schwArea
  have hpi : Real.pi ≠ 0 := ne_of_gt Real.pi_pos
  field_simp [ne_of_gt hM, hpi]
  ring

/-! ## Nonzero component and sign of the profile -/

/-- A nonzero `Λ` prevents the time component alone from vanishing. -/
theorem kottler_nonzero_lambda_violates_vacuum (M lam r : ℝ) (hr : r ≠ 0)
    (hf : kottlerA M lam r ≠ 0) (hlam : lam ≠ 0) :
    einsteinTT (kottlerA M lam) (kottlerB M lam) r ≠ 0 := by
  obtain ⟨ht, _, _⟩ := kottler_einstein_lambda_eq_zero M lam r hr hf
  intro h0
  apply hlam
  linarith

/-- Above the threshold the profile is negative for every positive radius.
The sign of `Λ` needs no separate hypothesis. -/
theorem kottler_negative_of_supercritical (M lam r : ℝ)
    (hM : 0 < M) (hsuper : 1 < 9 * M ^ 2 * lam) (hr : 0 < r) :
    kottlerA M lam r < 0 := by
  have hfac : 27 * M ^ 2 * r * kottlerA M lam r =
      -((r - 3 * M) ^ 2 * (r + 6 * M) + (9 * M ^ 2 * lam - 1) * r ^ 3) := by
    unfold kottlerA
    field_simp [hr.ne']
    ring
  have hgap : 0 < 9 * M ^ 2 * lam - 1 := sub_pos.mpr hsuper
  apply neg_of_mul_neg_right (a := 27 * M ^ 2 * r) _ (by positivity)
  rw [hfac]
  exact neg_neg_of_pos (by positivity)

/-- Original positive-`Λ` specialization of the sign test. -/
theorem super_nariai_no_static_region (M lam r : ℝ)
    (hM : 0 < M) (hlam : 0 < lam) (hsuper : 1 < 9 * M ^ 2 * lam) (hr : 0 < r) :
    kottlerA M lam r < 0 := by
  -- Keep the original named argument for callers of the positive-Λ version.
  let _ := hlam
  exact kottler_negative_of_supercritical M lam r hM hsuper hr

end D0.GRClosure.DeSitterBlackHoleHorizons
