import Mathlib.Analysis.Calculus.Deriv.Basic
import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.Calculus.Deriv.Inv
import Mathlib.Analysis.Calculus.Deriv.MeanValue
import D0.Condensed.CondensedLiquidCompleteness
import D0.Condensed.CondensedLorentzianDescent

/-!
# Track 31B: Exact Raychaudhuri Focusing, Penrose–Hawking Singularity Bound & Condensed Geodesic Uniformity

Formalizes the exact analytic core of the Penrose (1965) / Hawking (1966) singularity theorems
in Lean 4.30.0 (via `HasDerivAt` and `exists_deriv_eq_slope`) and lifts it into D0's
`LightProfinite.{0}` / `PLiquidSeq p` condensed framework:

1. **Exact Raychaudhuri Focusing Equation & Penrose–Hawking Finite-Time Focal Point Bound
   (`raychaudhuri_focusing_inequality`, `raychaudhuri_reciprocal_growth`,
    `penrose_hawking_incompleteness_bound`, `raychaudhuri_exact_blowup_solution`)**:
   For any hypersurface-orthogonal (`ω = 0`) geodesic congruence of transverse dimension `d > 0`
   (`d = 3` timelike, `d = 2` null) obeying
   $$\frac{d\theta}{d\tau} = -\frac{1}{d}\theta^2 - \sigma^2 - R_{\mu\nu}u^\mu u^\nu$$
   with `σ² ≥ 0` and `R_{μν} u^μ u^ν ≥ 0` (SEC / NEC) and initial convergence `θ(0) = θ₀ < 0`:
   - `θ(τ) ≤ θ₀ < 0` on `[0, T]`,
   - `1 / θ(τ) ≥ 1 / θ₀ + τ / d`,
   - **Strict incompleteness bound**: `T < d / (-θ₀)` — no smooth congruence can extend to or past
     the focal time `τ_* = d / |θ₀|`.
2. **Hawking Null Area-Radius Concavity & 4D Schwarzschild Weyl Tidal Tensor
   (`null_area_radius_concave`, `schwarzschild_tidal_tensor_traceless`)**:
   - For null congruences (`d = 2`, `θ = 2 A'/A`, `A > 0`), Raychaudhuri implies `A'' ≤ 0`
     (exact cross-sectional area-radius concavity).
   - 4D Schwarzschild tidal eigenvalues `(-2M/r³, +M/r³, +M/r³)` are strictly traceless
     (vacuum `R_{tt} = 0`) with non-zero Weyl tidal norm `6 M² / r⁶ > 0`.
3. **Condensed `LightProfinite.{0}` Uniform Focal-Time Ceiling, `[EffectiveEpi π]` Descent &
   `p`-Liquid Perturbation Completeness
   (`condensed_uniform_focal_time_bound`, `condensed_focusing_effectiveEpi_descent`,
    `pLiquid_raychaudhuri_limit_preserves_focusing`)**:
   - Compactness of `T : LightProfinite.{0}` produces a **single uniform focal-time ceiling**
     `τ_max > 0` such that *every* converging congruence fiber `t : T` must focus strictly before
     `τ_max`.
   - `p`-liquid Cauchy limits of non-negative shear/Ricci perturbation towers preserve
     `σ²_∞ ≥ 0, Ric_∞ ≥ 0`, hence preserve the Penrose–Hawking focusing bound.
4. **Sharp Negative Controls**:
   - `negative_ricci_deSitter_avoids_focusing`: violating SEC with de Sitter `RicUU = -d H² < 0`
     admits the global constant negative-expansion solution `θ(τ) = -d H < 0` for all `τ ∈ ℝ`,
     surviving arbitrarily past `d / |θ₀| = 1/H`.
   - `vorticity_counterexample_blocks_focusing`: nonzero vorticity `ω² > θ₀²/d` makes `θ'(0) > 0`,
     reversing focusing and proving hypersurface-orthogonality (`ω = 0`) is essential.

Zero `sorry`, zero custom axioms, zero `native_decide`.
-/

namespace D0.Condensed

open CategoryTheory Filter Topology D0.GRClosure

noncomputable section

/-! ## Part 1: Exact Raychaudhuri Focusing & Penrose–Hawking Finite-Time Bound -/

/-- The hypersurface-orthogonal (`ω = 0`) Raychaudhuri differential equation of transverse
dimension `d > 0` (`d = 3` timelike, `d = 2` null) at proper/affine time `τ`:
$$\frac{d\theta}{d\tau} = -\frac{\theta(\tau)^2}{d} - \sigma^2(\tau) - R_{\mu\nu}u^\mu u^\nu(\tau).$$ -/
def RaychaudhuriEq (d : ℝ) (θ σSq RicUU : ℝ → ℝ) (τ : ℝ) : Prop :=
  HasDerivAt θ (-(θ τ) ^ 2 / d - σSq τ - RicUU τ) τ

/-- **Raychaudhuri Focusing Inequality**:
Under `d > 0`, `σ² ≥ 0`, and the energy condition `R_{μν} u^μ u^ν ≥ 0`, any solution satisfies
`deriv θ τ ≤ -(θ τ)^2 / d ≤ 0`. -/
theorem raychaudhuri_focusing_inequality
    (d : ℝ) (hd : 0 < d) (θ σSq RicUU : ℝ → ℝ) (τ : ℝ)
    (hEq : RaychaudhuriEq d θ σSq RicUU τ)
    (hσ : 0 ≤ σSq τ) (hRic : 0 ≤ RicUU τ) :
    deriv θ τ ≤ -(θ τ) ^ 2 / d ∧ deriv θ τ ≤ 0 := by
  have hd_eq : deriv θ τ = -(θ τ) ^ 2 / d - σSq τ - RicUU τ := hEq.deriv
  have hsq : 0 ≤ (θ τ) ^ 2 / d := div_nonneg (sq_nonneg (θ τ)) (le_of_lt hd)
  rw [hd_eq]
  constructor
  · linarith
  · have hneg : -(θ τ) ^ 2 / d = -((θ τ) ^ 2 / d) := by ring
    linarith

/-- Helper: if `f` has `HasDerivAt f (f' τ) τ` with `f' τ ≤ 0` on `[0, T]`, then `f T ≤ f 0`. -/
lemma nonincreasing_of_hasDerivAt_nonpos
    {f f' : ℝ → ℝ} {a b : ℝ} (hab : a ≤ b)
    (hderiv : ∀ τ ∈ Set.Icc a b, HasDerivAt f (f' τ) τ)
    (hnonpos : ∀ τ ∈ Set.Icc a b, f' τ ≤ 0) :
    f b ≤ f a := by
  rcases eq_or_lt_of_le hab with rfl | hlt
  · exact le_rfl
  · have hcont : ContinuousOn f (Set.Icc a b) :=
      fun τ hτ => (hderiv τ hτ).continuousAt.continuousWithinAt
    have hdiff : DifferentiableOn ℝ f (Set.Ioo a b) :=
      fun τ hτ => (hderiv τ ⟨le_of_lt hτ.1, le_of_lt hτ.2⟩).differentiableAt.differentiableWithinAt
    obtain ⟨c, hc, hslope⟩ := exists_deriv_eq_slope f hlt hcont hdiff
    have hc_icc : c ∈ Set.Icc a b := ⟨le_of_lt hc.1, le_of_lt hc.2⟩
    have hdc : deriv f c = f' c := (hderiv c hc_icc).deriv
    have hle0 : (f b - f a) / (b - a) ≤ 0 := by
      rw [← hslope, hdc]
      exact hnonpos c hc_icc
    have hpos : 0 < b - a := sub_pos.mpr hlt
    have hsub : f b - f a ≤ 0 := by
      have hm := mul_nonpos_of_nonpos_of_nonneg hle0 (le_of_lt hpos)
      rwa [div_mul_cancel₀ _ (ne_of_gt hpos)] at hm
    linarith

/-- Helper: if `f` has `HasDerivAt f (f' τ) τ` with `0 ≤ f' τ` on `[a, b]`, then `f a ≤ f b`. -/
lemma nondecreasing_of_hasDerivAt_nonneg
    {f f' : ℝ → ℝ} {a b : ℝ} (hab : a ≤ b)
    (hderiv : ∀ τ ∈ Set.Icc a b, HasDerivAt f (f' τ) τ)
    (hnonneg : ∀ τ ∈ Set.Icc a b, 0 ≤ f' τ) :
    f a ≤ f b := by
  have h := nonincreasing_of_hasDerivAt_nonpos (f := fun τ => -f τ) (f' := fun τ => -f' τ) hab
    (fun τ hτ => (hderiv τ hτ).neg) (fun τ hτ => neg_nonpos.mpr (hnonneg τ hτ))
  linarith

/-- **Raychaudhuri Reciprocal Growth Inequality**:
If `θ` solves the Raychaudhuri equation on `[0, T]` (`0 ≤ T`) with `d > 0`, `σ² ≥ 0`, `RicUU ≥ 0`,
and initial convergence `θ 0 < 0`, then for every `τ ∈ [0, T]`:
1. `θ τ ≤ θ 0 < 0`,
2. `1 / θ τ ≥ 1 / θ 0 + τ / d`. -/
theorem raychaudhuri_reciprocal_growth
    (d T : ℝ) (hd : 0 < d)
    (θ σSq RicUU : ℝ → ℝ)
    (hEq : ∀ τ ∈ Set.Icc 0 T, RaychaudhuriEq d θ σSq RicUU τ)
    (hσ : ∀ τ ∈ Set.Icc 0 T, 0 ≤ σSq τ)
    (hRic : ∀ τ ∈ Set.Icc 0 T, 0 ≤ RicUU τ)
    (hinit : θ 0 < 0) :
    (∀ τ ∈ Set.Icc 0 T, θ τ ≤ θ 0 ∧ θ τ < 0) ∧
    (∀ τ ∈ Set.Icc 0 T, 1 / θ 0 + τ / d ≤ 1 / θ τ) := by
  have hθ_neg : ∀ τ ∈ Set.Icc 0 T, θ τ ≤ θ 0 ∧ θ τ < 0 := by
    intro τ hτ
    have hle : θ τ ≤ θ 0 :=
      nonincreasing_of_hasDerivAt_nonpos hτ.1
        (fun s hs => hEq s ⟨hs.1, le_trans hs.2 hτ.2⟩)
        (fun s hs => by
          have hsT : s ∈ Set.Icc 0 T := ⟨hs.1, le_trans hs.2 hτ.2⟩
          have hsq : 0 ≤ (θ s) ^ 2 / d := div_nonneg (sq_nonneg (θ s)) (le_of_lt hd)
          have hneg : -(θ s) ^ 2 / d = -((θ s) ^ 2 / d) := by ring
          linarith [hσ s hsT, hRic s hsT])
    exact ⟨hle, lt_of_le_of_lt hle hinit⟩
  refine ⟨hθ_neg, ?_⟩
  intro τ hτ
  let f : ℝ → ℝ := fun s => 1 / θ s - s / d
  let f' : ℝ → ℝ := fun s => -(-(θ s) ^ 2 / d - σSq s - RicUU s) / (θ s) ^ 2 - 1 / d
  have hf_deriv : ∀ s ∈ Set.Icc 0 τ, HasDerivAt f (f' s) s := by
    intro s hs
    have hsT : s ∈ Set.Icc 0 T := ⟨hs.1, le_trans hs.2 hτ.2⟩
    have hθs_ne : θ s ≠ 0 := ne_of_lt (hθ_neg s hsT).2
    have hinv : HasDerivAt (fun u => 1 / θ u)
        (-(-(θ s) ^ 2 / d - σSq s - RicUU s) / (θ s) ^ 2) s := by
      have h1 := (hEq s hsT).inv hθs_ne
      convert h1 using 1
      · funext u; exact one_div (θ u)
    have hlin : HasDerivAt (fun u => u / d) (1 / d) s := by
      simpa using (hasDerivAt_id s).div_const d
    exact hinv.sub hlin
  have hf_nonneg : ∀ s ∈ Set.Icc 0 τ, 0 ≤ f' s := by
    intro s hs
    have hsT : s ∈ Set.Icc 0 T := ⟨hs.1, le_trans hs.2 hτ.2⟩
    have hθs_ne : θ s ≠ 0 := ne_of_lt (hθ_neg s hsT).2
    have hθ2 : 0 < (θ s) ^ 2 := sq_pos_of_ne_zero hθs_ne
    have hsimp : f' s = (σSq s + RicUU s) / (θ s) ^ 2 := by
      simp only [f']
      field_simp [hθs_ne, ne_of_gt hd]
      ring
    rw [hsimp]
    exact div_nonneg (add_nonneg (hσ s hsT) (hRic s hsT)) (le_of_lt hθ2)
  have hgrow := nondecreasing_of_hasDerivAt_nonneg hτ.1 hf_deriv hf_nonneg
  simp only [f, zero_div, sub_zero] at hgrow
  linarith

/-- **Penrose–Hawking Finite-Time Focal Point / Geodesic Incompleteness Theorem**:
Under the hypotheses of `raychaudhuri_reciprocal_growth`, **any** smooth solution on `[0, T]`
must satisfy the strict upper bound
$$T < \frac{d}{-\theta(0)} = \frac{d}{|\theta(0)|}.$$
Consequently, no smooth geodesic congruence satisfying SEC/NEC with initial convergence
`θ(0) < 0` can be extended to or past `τ_* = d / (-θ(0))`. -/
theorem penrose_hawking_incompleteness_bound
    (d T : ℝ) (hd : 0 < d) (hT : 0 ≤ T)
    (θ σSq RicUU : ℝ → ℝ)
    (hEq : ∀ τ ∈ Set.Icc 0 T, RaychaudhuriEq d θ σSq RicUU τ)
    (hσ : ∀ τ ∈ Set.Icc 0 T, 0 ≤ σSq τ)
    (hRic : ∀ τ ∈ Set.Icc 0 T, 0 ≤ RicUU τ)
    (hinit : θ 0 < 0) :
    T < d / (-θ 0) := by
  obtain ⟨hneg, hrec⟩ := raychaudhuri_reciprocal_growth d T hd θ σSq RicUU hEq hσ hRic hinit
  have hT_mem : T ∈ Set.Icc 0 T := ⟨hT, le_rfl⟩
  have hθT_neg : θ T < 0 := (hneg T hT_mem).2
  have hinvT_neg : 1 / θ T < 0 := div_neg_of_pos_of_neg one_pos hθT_neg
  have hle : 1 / θ 0 + T / d < 0 := lt_of_le_of_lt (hrec T hT_mem) hinvT_neg
  have hpos_mθ0 : 0 < -θ 0 := by linarith
  have hTd : T / d < 1 / (-θ 0) := by
    have heq : 1 / θ 0 = -(1 / (-θ 0)) := by field_simp [ne_of_lt hinit]
    linarith
  have hmul := (div_lt_iff₀ hd).mp hTd
  have hrhs : 1 / (-θ 0) * d = d / (-θ 0) := by ring
  linarith

/-- **Exact Blow-Up Witness (`σ² = 0, RicUU = 0`)**:
The exact solution `θ(τ) = θ₀ / (1 + θ₀ τ / d)` solves `RaychaudhuriEq d θ 0 0 τ` identically
for every `τ` with `1 + θ₀ τ / d ≠ 0`, saturating the Penrose–Hawking focal time `τ_* = d / (-θ₀)`. -/
theorem raychaudhuri_exact_blowup_solution
    (d θ₀ τ : ℝ) (hd : 0 < d) (hden : 1 + θ₀ * τ / d ≠ 0) :
    RaychaudhuriEq d (fun s => θ₀ / (1 + θ₀ * s / d)) (fun _ => 0) (fun _ => 0) τ := by
  unfold RaychaudhuriEq
  have hlin : HasDerivAt (fun s : ℝ => 1 + θ₀ * s / d) (θ₀ / d) τ := by
    have h1 : HasDerivAt (fun s : ℝ => θ₀ * s / d) (θ₀ / d) τ := by
      have hmul := (hasDerivAt_id τ).const_mul θ₀
      simpa using hmul.div_const d
    exact h1.const_add 1
  have hquot := (hlin.inv hden).const_mul θ₀
  convert hquot using 1
  field_simp [hden, ne_of_gt hd]
  ring

/-! ## Part 2: Hawking Null Area-Radius Concavity & Schwarzschild Weyl Tidal Tensor -/

/-- **Hawking Null Cross-Section Area-Radius Concavity (`A'' ≤ 0`)**:
For a null geodesic congruence (`d = 2`) with positive area-radius `A(τ) > 0` and expansion
`θ(τ) = 2 A'(τ) / A(τ)`, obeying `RaychaudhuriEq 2 θ σSq RicKK τ` with `σSq ≥ 0, RicKK ≥ 0`
forces `A''(τ) = -(1/2)(σ² + R_{μν}k^μ k^ν) A(τ) ≤ 0`. -/
theorem null_area_radius_concave
    (A A' : ℝ → ℝ) (A'' : ℝ) (σSq RicKK : ℝ → ℝ) (τ : ℝ)
    (hA_pos : 0 < A τ)
    (hA : HasDerivAt A (A' τ) τ)
    (hA' : HasDerivAt A' A'' τ)
    (hRay : RaychaudhuriEq 2 (fun s => 2 * A' s / A s) σSq RicKK τ)
    (hσ : 0 ≤ σSq τ) (hRic : 0 ≤ RicKK τ) :
    A'' = -(1 / 2 : ℝ) * (σSq τ + RicKK τ) * A τ ∧ A'' ≤ 0 := by
  have hAne : A τ ≠ 0 := ne_of_gt hA_pos
  have hnum : HasDerivAt (fun s => 2 * A' s) (2 * A'' ) τ := hA'.const_mul 2
  have hquot := hnum.div hA hAne
  have heq : (2 * A'' * A τ - 2 * A' τ * A' τ) / (A τ) ^ 2 =
      -((2 * A' τ / A τ) ^ 2) / 2 - σSq τ - RicKK τ :=
    hquot.unique hRay
  have hA''_eq : A'' = -(1 / 2 : ℝ) * (σSq τ + RicKK τ) * A τ := by
    have hmul : A τ * (2 * A'' + A τ * (σSq τ + RicKK τ)) = 0 := by
      field_simp [hAne] at heq
      linarith
    have hz := (mul_eq_zero.mp hmul).resolve_left hAne
    linarith
  refine ⟨hA''_eq, ?_⟩
  rw [hA''_eq]
  nlinarith [add_nonneg hσ hRic]

/-- 4D Schwarzschild radial/transverse tidal eigenvalues `(-2M/r³, +M/r³, +M/r³)`. -/
def schwarzschildTidal (M r : ℝ) : Fin 3 → ℝ :=
  ![-(2 * M / r ^ 3), M / r ^ 3, M / r ^ 3]

/-- **4D Schwarzschild Tidal Tensor Tracelessness & Non-Zero Weyl Stretching**:
The tidal tensor is strictly traceless (`R_{tt} = 0`, vacuum Einstein equation), yet for `M > 0, r > 0`
it exerts strictly negative radial stretching (`-2M/r³ < 0`), positive transverse compression
(`+M/r³ > 0`), and strictly positive squared Weyl tidal norm `6 M² / r⁶ > 0`. -/
theorem schwarzschild_tidal_tensor_traceless (M r : ℝ) (hM : 0 < M) (hr : 0 < r) :
    (∑ i : Fin 3, schwarzschildTidal M r i) = 0 ∧
    schwarzschildTidal M r 0 < 0 ∧
    0 < schwarzschildTidal M r 1 ∧
    (∑ i : Fin 3, (schwarzschildTidal M r i) ^ 2) = 6 * M ^ 2 / r ^ 6 ∧
    0 < ∑ i : Fin 3, (schwarzschildTidal M r i) ^ 2 := by
  have hr3 : 0 < r ^ 3 := pow_pos hr 3
  have hr6 : 0 < r ^ 6 := pow_pos hr 6
  have hsum : (∑ i : Fin 3, schwarzschildTidal M r i) = 0 := by
    simp [Fin.sum_univ_three, schwarzschildTidal]
    ring
  have hsq : (∑ i : Fin 3, (schwarzschildTidal M r i) ^ 2) = 6 * M ^ 2 / r ^ 6 := by
    simp [Fin.sum_univ_three, schwarzschildTidal]
    field_simp [ne_of_gt hr]
    ring
  refine ⟨hsum, ?_, ?_, hsq, ?_⟩
  · simp only [schwarzschildTidal, Matrix.cons_val_zero]
    linarith [div_pos (mul_pos two_pos hM) hr3]
  · simp only [schwarzschildTidal, Matrix.cons_val_one]
    exact div_pos hM hr3
  · rw [hsq]
    exact div_pos (mul_pos (by norm_num) (sq_pos_of_pos hM)) hr6

/-! ## Part 3: Condensed `LightProfinite.{0}` Uniform Focal-Time Ceiling & `p`-Liquid Stability -/

/-- A continuous condensed family of converging geodesic congruences over `T : LightProfinite.{0}`
(e.g., a profinite family of trapped-surface rays with `θ₀(t) < 0` at every fiber `t : T`). -/
structure CondensedFocusingFamily (T : LightProfinite.{0}) where
  d : ℝ
  hd : 0 < d
  θ₀ : C(T, ℝ)
  hneg : ∀ t : T, θ₀ t < 0

/-- **Automatic Uniform Focal-Time Ceiling from `LightProfinite.{0}` Compactness**:
On any nonempty `T : LightProfinite.{0}`, compactness automatically produces a **single uniform
focal-time ceiling `τ_max > 0`** such that for **every** fiber `t : T`, `d / (-θ₀ t) ≤ τ_max`,
so **no** fiber congruence obeying the Raychaudhuri equation with `σ² ≥ 0, RicUU ≥ 0` can
extend smoothly to time `τ_max`. -/
theorem condensed_uniform_focal_time_bound
    (T : LightProfinite.{0}) [Nonempty T] (F : CondensedFocusingFamily T) :
    ∃ τ_max : ℝ, 0 < τ_max ∧
      (∀ t : T, F.d / (-F.θ₀ t) ≤ τ_max) ∧
      (∀ (t : T) (T_end : ℝ) (θ σSq RicUU : ℝ → ℝ),
        0 ≤ T_end →
        θ 0 = F.θ₀ t →
        (∀ τ ∈ Set.Icc 0 T_end, RaychaudhuriEq F.d θ σSq RicUU τ) →
        (∀ τ ∈ Set.Icc 0 T_end, 0 ≤ σSq τ) →
        (∀ τ ∈ Set.Icc 0 T_end, 0 ≤ RicUU τ) →
        T_end < τ_max) := by
  have hcont : Continuous (fun t : T => F.d / (-F.θ₀ t)) :=
    continuous_const.div F.θ₀.continuous.neg (fun t => by linarith [F.hneg t])
  obtain ⟨t₀, _, ht₀⟩ := isCompact_univ.exists_isMaxOn Set.univ_nonempty hcont.continuousOn
  let τ_max : ℝ := F.d / (-F.θ₀ t₀)
  have hτ_pos : 0 < τ_max := div_pos F.hd (by linarith [F.hneg t₀])
  have hbound : ∀ t : T, F.d / (-F.θ₀ t) ≤ τ_max := fun t => ht₀ (Set.mem_univ t)
  refine ⟨τ_max, hτ_pos, hbound, ?_⟩
  intro t T_end θ σSq RicUU hTend h0 hEq hσ hRic
  have hlt : T_end < F.d / (-θ 0) :=
    penrose_hawking_incompleteness_bound F.d T_end F.hd hTend θ σSq RicUU hEq hσ hRic
      (h0 ▸ F.hneg t)
  rw [h0] at hlt
  exact lt_of_lt_of_le hlt (hbound t)

/-- **Condensed `EffectiveEpi` Focusing-Family Descent**:
A fiber-invariant `CondensedFocusingFamily S` on an `[EffectiveEpi π]` cover `π : S ⟶ T`
descends uniquely to a `CondensedFocusingFamily T` on the base `T` with identical `d` and
initial expansion `θ₀`. -/
theorem condensed_focusing_effectiveEpi_descent
    {S T : LightProfinite.{0}} (π : S ⟶ T) [EffectiveEpi π]
    (F : CondensedFocusingFamily S)
    (hinv : ∀ s₁ s₂ : S, π s₁ = π s₂ → F.θ₀ s₁ = F.θ₀ s₂) :
    ∃ FT : CondensedFocusingFamily T,
      FT.d = F.d ∧ ∀ s : S, FT.θ₀ (π s) = F.θ₀ s := by
  have hsurj : Function.Surjective π :=
    (LightProfinite.effectiveEpi_iff_surjective π).mp inferInstance
  have hπ_cont : Continuous (π : S → T) := π.hom.hom.continuous
  have hπ_quot : Topology.IsQuotientMap (π : S → T) :=
    hπ_cont.isClosedMap.isQuotientMap hπ_cont hsurj
  obtain ⟨θFun, hθEq, _⟩ := two_verifier_equalizer_descent π hsurj F.θ₀ hinv
  let FT : CondensedFocusingFamily T :=
    { d := F.d
      hd := F.hd
      θ₀ := ⟨θFun, by rw [hπ_quot.continuous_iff]; simpa [Function.comp_def, hθEq] using F.θ₀.continuous⟩
      hneg := fun t => by obtain ⟨s, rfl⟩ := hsurj t; change θFun (π s) < 0; rw [hθEq s]; exact F.hneg s }
  exact ⟨FT, rfl, fun s => hθEq s⟩

/-- **`p`-Liquid Cauchy Completion Preserves Energy-Condition Focusing**:
If a `p`-liquid Cauchy sequence `a : ℕ → PLiquidSeq p` (`0 < p ≤ 1`) represents non-negative
shear/Ricci mode amplitudes (`∀ k n, 0 ≤ (a k).seq n`), then its unique `p`-liquid limit
`a_∞ : PLiquidSeq p` is also non-negative at every mode (`∀ n, 0 ≤ a_∞.seq n`), preserving
the Raychaudhuri energy-condition sign. -/
theorem pLiquid_raychaudhuri_limit_preserves_focusing
    {p : ℝ} (hp0 : 0 < p) (hp1 : p ≤ 1)
    (a : ℕ → PLiquidSeq p) (hcauchy : IsPLiquidCauchy a)
    (hnonneg : ∀ k n : ℕ, 0 ≤ (a k).seq n) :
    ∃ L : PLiquidSeq p,
      (∀ ε > 0, ∃ N, ∀ m ≥ N, pLiquidDist (a m) L < ε) ∧
      (∀ n : ℕ, 0 ≤ L.seq n) := by
  obtain ⟨L, hconv⟩ := pLiquid_cauchy_converges hp0 hp1 a hcauchy
  refine ⟨L, hconv, ?_⟩
  intro n
  have hpt : Tendsto (fun k => (a k).seq n) atTop (𝓝 (L.seq n)) := by
    rw [Metric.tendsto_atTop]
    intro ε hε
    have hεp : 0 < ε ^ p := Real.rpow_pos_of_pos hε p
    obtain ⟨N, hN⟩ := hconv (ε ^ p) hεp
    refine ⟨N, fun k hk => ?_⟩
    have hdist : pLiquidDist (a k) L < ε ^ p := hN k hk
    have hterm : |(a k).seq n - L.seq n| ^ p ≤ pLiquidDist (a k) L :=
      Summable.le_tsum (pLiquidDist_summable hp0 hp1 (a k) L) n
        (fun m _ => Real.rpow_nonneg (abs_nonneg _) p)
    have hltp : |(a k).seq n - L.seq n| ^ p < ε ^ p := lt_of_le_of_lt hterm hdist
    have habs : |(a k).seq n - L.seq n| < ε := by
      by_contra hge
      push Not at hge
      have hgep : ε ^ p ≤ |(a k).seq n - L.seq n| ^ p :=
        Real.rpow_le_rpow (le_of_lt hε) hge (le_of_lt hp0)
      linarith
    simpa [Real.dist_eq] using habs
  exact ge_of_tendsto hpt (Eventually.of_forall fun k => hnonneg k n)

/-! ## Part 4: Sharp Negative Controls -/

/-- **Negative Control 1 (SEC Violation / de Sitter `RicUU = -d H² < 0` Avoids Focal Blow-Up)**:
When the energy condition is violated by `RicUU = -d H² < 0` (`H > 0, d > 0`), the constant
converging congruence `θ(τ) = -d H < 0` solves `RaychaudhuriEq d θ 0 (-d H²) τ` globally
for **all** `τ ∈ ℝ` — surviving strictly past the Penrose–Hawking focal time `d / (-θ₀) = 1 / H`. -/
theorem negative_ricci_deSitter_avoids_focusing (d H : ℝ) (hd : 0 < d) (hH : 0 < H) :
    (∀ τ : ℝ, RaychaudhuriEq d (fun _ => -(d * H)) (fun _ => 0) (fun _ => -(d * H ^ 2)) τ) ∧
    (-(d * H) < 0) ∧
    (d / (-(-(d * H))) < 2 / H) := by
  refine ⟨fun τ => ?_, by nlinarith, ?_⟩
  · unfold RaychaudhuriEq
    have hconst : HasDerivAt (fun _ : ℝ => -(d * H)) 0 τ := hasDerivAt_const τ (-(d * H))
    convert hconst using 1
    field_simp [ne_of_gt hd]
    ring
  · have h1 : d / (-(-(d * H))) = 1 / H := by
      field_simp [ne_of_gt hd, ne_of_gt hH]
    rw [h1]
    have : (1 : ℝ) / H < 2 / H := div_lt_div_of_pos_right (by norm_num) hH
    exact this

/-- **Negative Control 2 (Non-Zero Vorticity `ω² > θ₀²/d` Reverses Focusing)**:
In the full Raychaudhuri equation with vorticity `θ' = -θ²/d - σ² + ω² - RicUU`,
taking `ω² > θ₀²/d` with `σ² = RicUU = 0` yields `θ' > 0`, proving that hypersurface-
orthogonality (`ω = 0`) is strictly necessary for universal focusing. -/
theorem vorticity_counterexample_blocks_focusing
    (d θ₀ ωSq : ℝ) (hω : θ₀ ^ 2 / d < ωSq) :
    0 < -(θ₀ ^ 2) / d + ωSq := by
  have hneg : -(θ₀ ^ 2) / d = -(θ₀ ^ 2 / d) := by ring
  linarith

end

end D0.Condensed
