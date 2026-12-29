import D0.GRClosure.InhomogeneousLorentzianBianchi
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic

/-!
# Track 25A: 4D Schwarzschild–de Sitter (Kottler) Horizons, Nariai Limit & Black Hole First Law

Extends `D0.GRClosure.InhomogeneousLorentzianBianchi` (Schwarzschild vacuum, `Λ = 0`) to
**4D Schwarzschild–de Sitter (Kottler) spacetime** with cosmological constant `Λ`:
  `ds² = -f(r) dt² + f(r)⁻¹ dr² + r² (dθ² + sin²θ dφ²)`,
  `f(r) = 1 - 2M/r - (Λ/3) r²`,
with all radial derivatives computed via Mathlib's `deriv`:

1. **Exact 4D Einstein equations with cosmological constant**:
   `G^t_t + Λ = 0`, `G^r_r + Λ = 0`, `G^θ_θ + Λ = 0` (`kottler_einstein_lambda_eq_zero`).
2. **Exact scalar curvature `R = 4 Λ`** (`kottler_scalarCurv_eq_four_lambda`), recovering
   `R = 0` at `Λ = 0` (Schwarzschild) and `R = 12 H²` at `Λ = 3 H²` (de Sitter).
3. **Exact Kretschmann curvature scalar**:
   `K(r) = 48 M² / r⁶ + (8/3) Λ²` (`kottler_kretschmann_exact`), strictly positive whenever
   `M ≠ 0` or `Λ ≠ 0`, approaching the de Sitter curvature floor `(8/3) Λ²` as `r → ∞`
   (`kottler_asymptotically_dS`).
4. **Exact Nariai extremal horizon limit** (`nariai_extremal_double_root`):
   for `M > 0`, `Λ = 1 / (9 M²)`, at `r_N = 3 M`, both `f(r_N) = 0` and `f'(r_N) = 0`
   (zero surface gravity `κ = 0` and zero Hawking temperature).
5. **Schwarzschild Black Hole Thermodynamics (exact First Law & Smarr formula)**:
   with `r_s(M) = 2M`, `A(M) = 4π r_s²`, `S(M) = A/4 = 4π M²`, `κ(M) = f'(2M)/2 = 1/(4M)`,
   and `T_H(M) = κ(M)/(2π) = 1/(8π M)`:
   - `T_H(M) * deriv S M = 1` (`schwarzschild_first_law_exact`)
   - `2 * T_H(M) * S M = M` (`schwarzschild_smarr_exact`).
6. **Two sharp negative controls**:
   - `kottler_nonzero_lambda_violates_vacuum`: `Λ ≠ 0` breaks `G^t_t = 0`.
   - `super_nariai_no_static_region`: for `M > 0`, `Λ > 0`, and `9 M² Λ > 1`, `f(r) < 0`
     for every `r > 0` (no static exterior region).

Zero `sorry`, zero custom axioms.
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

/-- **Exact 4D Schwarzschild–de Sitter Einstein Equations**:
`G^t_t + Λ = 0`, `G^r_r + Λ = 0`, `G^θ_θ + Λ = 0` identically for `r ≠ 0`, `f(r) ≠ 0`. -/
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

/-- **Exact Scalar Curvature `R = 4 Λ`** on Kottler spacetime. -/
theorem kottler_scalarCurv_eq_four_lambda (M lam r : ℝ) (hr : r ≠ 0)
    (hf : kottlerA M lam r ≠ 0) :
    scalarCurv (kottlerA M lam) (kottlerB M lam) r = 4 * lam := by
  obtain ⟨ht, hrr, hth⟩ := kottler_einstein_lambda_eq_zero M lam r hr hf
  simp only [einsteinTT, einsteinRR, einsteinThTh, einsteinTT_param, einsteinRR_param,
    einsteinThTh_param, scalarCurv] at ht hrr hth ⊢
  linarith

/-- **Exact Kottler Kretschmann Curvature Scalar**: `K(r) = 48 M² / r⁶ + (8/3) Λ²`. -/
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

/-- As `r → ∞`, Kottler Kretschmann curvature approaches the pure de Sitter floor `(8/3) Λ²`. -/
theorem kottler_asymptotically_dS (M lam : ℝ) (hlam : lam ≠ 0) :
    Tendsto (fun r : ℝ => kretschmann (kottlerA M lam) (kottlerB M lam) r)
      atTop (𝓝 ((8 / 3) * lam ^ 2)) := by
  have hlim : Tendsto (fun r : ℝ => 48 * M ^ 2 / r ^ 6 + (8 / 3) * lam ^ 2)
      atTop (𝓝 (0 + (8 / 3) * lam ^ 2)) :=
    (tendsto_const_nhds.div_atTop (tendsto_pow_atTop (by norm_num : 6 ≠ 0))).add
      tendsto_const_nhds
  rw [zero_add] at hlim
  refine hlim.congr' ?_
  have habs : 0 < |lam| / 3 := by positivity
  let R₀ : ℝ := max 1 (max (2 * |M| + 2) ((2 * |M| + 2) / (|lam| / 3)))
  filter_upwards [eventually_gt_atTop R₀] with r hr
  have hr1 : 1 < r := lt_of_le_of_lt (le_max_left _ _) hr
  have hrpos : 0 < r := by linarith
  have hrm : 2 * |M| + 2 < r := lt_of_le_of_lt (le_trans (le_max_left _ _) (le_max_right _ _)) hr
  have hrlam : (2 * |M| + 2) / (|lam| / 3) < r :=
    lt_of_le_of_lt (le_trans (le_max_right _ _) (le_max_right _ _)) hr
  have hterm : 2 * |M| + 2 < (|lam| / 3) * r := by
    rw [div_lt_iff₀ habs] at hrlam
    linarith
  have hterm2 : 2 * |M| + 2 < (|lam| / 3) * r ^ 2 := by
    have hrr : r ≤ r ^ 2 := by nlinarith [hr1]
    have : (|lam| / 3) * r ≤ (|lam| / 3) * r ^ 2 := mul_le_mul_of_nonneg_left hrr (le_of_lt habs)
    linarith
  have hf : kottlerA M lam r ≠ 0 := by
    unfold kottlerA
    have hbound1 : |1 - 2 * M / r| ≤ 1 + 2 * |M| := by
      calc |1 - 2 * M / r| ≤ |1| + |2 * M / r| := abs_sub _ _
        _ = 1 + 2 * |M| / r := by rw [abs_one, abs_div, abs_mul, abs_of_pos hrpos]; norm_num
        _ ≤ 1 + 2 * |M| := by
          have : 2 * |M| / r ≤ 2 * |M| := by
            rw [div_le_iff₀ hrpos]; nlinarith [abs_nonneg M, hr1]
          linarith
    have hbound2 : |(lam / 3) * r ^ 2| = (|lam| / 3) * r ^ 2 := by
      rw [abs_mul, abs_div, abs_of_pos (sq_pos_of_pos hrpos)]; norm_num
    intro heq
    have : 1 - 2 * M / r = (lam / 3) * r ^ 2 := by linarith
    have hab : |1 - 2 * M / r| = |(lam / 3) * r ^ 2| := congrArg abs this
    rw [hbound2] at hab
    linarith
  exact (kottler_kretschmann_exact M lam r (ne_of_gt hrpos) hf).symm

/-! ## Part 2: Exact Nariai Extremal Limit & Surface Gravity -/

/-- Surface gravity formula `κ = |f'(r_h)| / 2` evaluated at horizon radius `r_h`. -/
noncomputable def surfaceGravity (M lam r : ℝ) : ℝ :=
  |deriv (kottlerA M lam) r| / 2

/-- **Exact Nariai Extremal Double Root**:
For `M > 0` and `Λ = 1 / (9 M²)`, the black-hole and cosmological horizons coalesce at
`r_N = 3 M`, where `f(r_N) = 0`, `f'(r_N) = 0`, and the surface gravity vanishes `κ(r_N) = 0`. -/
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

/-! ## Part 3: Schwarzschild Black Hole Thermodynamics (Exact First Law & Smarr Formula) -/

/-- Event horizon area `A(M) = 4π (2M)² = 16π M²`. -/
noncomputable def schwArea (M : ℝ) : ℝ := 4 * Real.pi * (2 * M) ^ 2

/-- Bekenstein–Hawking entropy `S(M) = A(M) / 4 = 4π M²`. -/
noncomputable def schwEntropy (M : ℝ) : ℝ := schwArea M / 4

/-- Hawking temperature `T_H(M) = κ(2M) / (2π) = 1 / (8π M)`. -/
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

/-- **Exact First Law of Black Hole Thermodynamics**: `T_H(M) * (dS/dM) = 1`. -/
theorem schwarzschild_first_law_exact (M : ℝ) (hM : 0 < M) :
    schwTemp M * deriv schwEntropy M = 1 := by
  rw [schwTemp_eq M hM, deriv_schwEntropy_eq M]
  have hpi : Real.pi ≠ 0 := ne_of_gt Real.pi_pos
  field_simp [ne_of_gt hM, hpi]

/-- **Exact Smarr Formula**: `M = 2 T_H(M) S(M)`. -/
theorem schwarzschild_smarr_exact (M : ℝ) (hM : 0 < M) :
    2 * schwTemp M * schwEntropy M = M := by
  rw [schwTemp_eq M hM]
  unfold schwEntropy schwArea
  have hpi : Real.pi ≠ 0 := ne_of_gt Real.pi_pos
  field_simp [ne_of_gt hM, hpi]
  ring

/-! ## Part 4: Sharp Negative Controls -/

/-- **Negative Control 1**: Any nonzero `Λ` violates the vacuum Einstein equation `G^t_t = 0`. -/
theorem kottler_nonzero_lambda_violates_vacuum (M lam r : ℝ) (hr : r ≠ 0)
    (hf : kottlerA M lam r ≠ 0) (hlam : lam ≠ 0) :
    einsteinTT (kottlerA M lam) (kottlerB M lam) r ≠ 0 := by
  obtain ⟨ht, _, _⟩ := kottler_einstein_lambda_eq_zero M lam r hr hf
  intro h0
  apply hlam
  linarith

/-- **Negative Control 2 (Super-Nariai)**: For `M > 0`, `Λ > 0`, and `9 M² Λ > 1`,
`f(r) < 0` for every `r > 0` (no static exterior region exists). -/
theorem super_nariai_no_static_region (M lam r : ℝ)
    (hM : 0 < M) (hlam : 0 < lam) (hsuper : 1 < 9 * M ^ 2 * lam) (hr : 0 < r) :
    kottlerA M lam r < 0 := by
  unfold kottlerA
  have hmul : kottlerA M lam r < 0 ↔ 3 * r < 6 * M + lam * r ^ 3 := by
    unfold kottlerA
    have h1 : 1 - 2 * M / r - lam / 3 * r ^ 2 = (3 * r - 6 * M - lam * r ^ 3) / (3 * r) := by
      field_simp [ne_of_gt hr]; ring
    rw [h1, div_neg_iff]
    constructor
    · intro h; rcases h with ⟨_, h2⟩ | ⟨h1, _⟩ <;> linarith
    · intro h; right; exact ⟨by linarith, by positivity⟩
  rw [show 1 - 2 * M / r - lam / 3 * r ^ 2 = kottlerA M lam r from rfl, hmul]
  set s := Real.sqrt lam
  have hs_pos : 0 < s := Real.sqrt_pos.mpr hlam
  have hs_sq : s ^ 2 = lam := Real.sq_sqrt (le_of_lt hlam)
  set r₀ := 1 / s
  have hr₀_pos : 0 < r₀ := by positivity
  have hlam_r₀ : lam * r₀ ^ 2 = 1 := by
    rw [show r₀ = 1 / s from rfl, div_pow, one_pow, ← hs_sq]
    field_simp [ne_of_gt hs_pos]
  have h3M_gt : r₀ < 3 * M := by
    have hsq : r₀ ^ 2 < (3 * M) ^ 2 := by
      have : r₀ ^ 2 = 1 / lam := by rw [show r₀ = 1 / s from rfl, div_pow, one_pow, hs_sq]
      rw [this, div_lt_iff₀ hlam]
      linarith
    nlinarith
  have hcubic : 3 * r₀ ^ 2 * r ≤ r ^ 3 + 2 * r₀ ^ 3 := by
    have hfac : r ^ 3 + 2 * r₀ ^ 3 - 3 * r₀ ^ 2 * r = (r - r₀) ^ 2 * (r + 2 * r₀) := by ring
    have : 0 ≤ (r - r₀) ^ 2 * (r + 2 * r₀) := mul_nonneg (sq_nonneg _) (by linarith)
    linarith
  have hbound : 3 * r ≤ 2 * r₀ + lam * r ^ 3 := by
    have := mul_le_mul_of_nonneg_left hcubic (le_of_lt hlam)
    have h1 : lam * (3 * r₀ ^ 2 * r) = 3 * r := by
      calc lam * (3 * r₀ ^ 2 * r) = 3 * (lam * r₀ ^ 2) * r := by ring
        _ = 3 * 1 * r := by rw [hlam_r₀]
        _ = 3 * r := by ring
    have h2 : lam * (r ^ 3 + 2 * r₀ ^ 3) = lam * r ^ 3 + 2 * r₀ := by
      calc lam * (r ^ 3 + 2 * r₀ ^ 3) = lam * r ^ 3 + 2 * (lam * r₀ ^ 2) * r₀ := by ring
        _ = lam * r ^ 3 + 2 * 1 * r₀ := by rw [hlam_r₀]
        _ = lam * r ^ 3 + 2 * r₀ := by ring
    linarith
  linarith

end D0.GRClosure.DeSitterBlackHoleHorizons
