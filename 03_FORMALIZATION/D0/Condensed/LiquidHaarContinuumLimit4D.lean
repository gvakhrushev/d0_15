import D0.Condensed.LiquidHaarContinuumLimit
import Mathlib.Tactic

/-!
# 4D Torus Condensed Liquid-to-Haar Continuum Limit (`[0, 1]^4`, Sharp `2 L / N` Bound)

Lifts `D0.Condensed.LiquidHaarContinuumLimit` from 1D `[0, 1]` to the full 4D spacetime
torus `[0, 1]^4` using iterated Mathlib `intervalIntegral` (no finite-dimensional truncation):

1. **4D Liquid `ℓ^p` Tensor Scaling (`0 < p ≤ 1`)**:
   For the 4D uniform probability measure `uniformMeasure4D N` on `(Fin N)^4` (`N^4` points),
   proves `lpMeasureWeight4D p N = N ^ (4 * (1 - p))`, equaling `1` identically at the
   Haar–Radon boundary `p = 1`.
2. **Exact 4D Telescoping Continuum Haar Bound (`uniformExpectation4D_haar_error_le`)**:
   For ANY 4D coordinatewise `L`-Lipschitz observable `F : ℝ → ℝ → ℝ → ℝ → ℝ`
   (Lipschitz constant `L ≥ 0` in each of the 4 spacetime coordinates `x₀, x₁, x₂, x₃`),
   proves directly by 4-stage coordinate telescoping over Mathlib's `intervalIntegral`:
   `|uniformExpectation4D F N - haarIntegral4D F| ≤ 2 * L / N`
   (`4 * (L / (2 N)) = 2 L / N`) for every `N ≥ 1`.
3. **4D Continuum Haar Convergence (`tendsto_uniformExpectation4D_haar`)**:
   `Tendsto (uniformExpectation4D F) atTop (nhds (haarIntegral4D F))`.
4. **Condensed `LightProfinite.{0}` `[EffectiveEpi]` 4D Continuum Haar Descent**:
   Any two-verifier-reproducible observable `g : C(S, ℝ)` tracking `uniformExpectation4D F N`
   within `δ` descends uniquely to `g_T : C(T, ℝ)` obeying
   `|g_T (π_cov s) - haarIntegral4D F| ≤ δ + 2 * L / N`.
-/

namespace D0.Condensed.LiquidHaarContinuumLimit4D

open Filter Topology MeasureTheory D0.Condensed.LiquidHaarContinuumLimit

/-! ## Part 1: 4D Liquid `ℓ^p` Tensor Weight Scaling -/

/-- 4D uniform `ℓ^p`-measure weight over the `N^4` grid `(Fin N)^4`. -/
noncomputable def lpMeasureWeight4D (p : ℝ) (N : ℕ) : ℝ :=
  ∑ _ : Fin N × Fin N × Fin N × Fin N, |((1 : ℝ) / ((N : ℝ) ^ 4))| ^ p

/-- **4D Liquid `ℓ^p` Scaling Theorem**: `lpMeasureWeight4D p N = N ^ (4 * (1 - p))`. -/
theorem lpMeasureWeight4D_eq {N : ℕ} (hN : 0 < N) (p : ℝ) :
    lpMeasureWeight4D p N = (N : ℝ) ^ (4 * (1 - p)) := by
  unfold lpMeasureWeight4D
  have hNpos : (0 : ℝ) < (N : ℝ) := Nat.cast_pos.mpr hN
  have hN4pos : (0 : ℝ) < (N : ℝ) ^ 4 := pow_pos hNpos 4
  rw [Finset.sum_const, Finset.card_univ, Fintype.card_prod, Fintype.card_prod,
    Fintype.card_prod, Fintype.card_fin, nsmul_eq_mul]
  rw [abs_of_pos (div_pos one_pos hN4pos), one_div, Real.inv_rpow (le_of_lt hN4pos)]
  have hcast : ((N * (N * (N * N)) : ℕ) : ℝ) = (N : ℝ) ^ 4 := by push_cast; ring
  rw [hcast]
  have hpow : ((N : ℝ) ^ 4) ^ p = (N : ℝ) ^ (4 * p) := by
    rw [← Real.rpow_natCast (N : ℝ) 4, ← Real.rpow_mul (le_of_lt hNpos)]
    norm_num
  rw [hpow, ← Real.rpow_natCast (N : ℝ) 4, ← div_eq_mul_inv, ← Real.rpow_sub hNpos]
  congr 1
  push_cast
  ring

theorem lpMeasureWeight4D_one {N : ℕ} (hN : 0 < N) :
    lpMeasureWeight4D 1 N = 1 := by
  rw [lpMeasureWeight4D_eq hN 1]
  simp

/-! ## Part 2: 4D Iterated Haar Integral & Uniform Grid Expectation -/

/-- Exact 4D Lebesgue–Haar integral over `[0, 1]^4`. -/
noncomputable def haarIntegral4D (F : ℝ → ℝ → ℝ → ℝ → ℝ) : ℝ :=
  ∫ x₀ in (0 : ℝ)..1, ∫ x₁ in (0 : ℝ)..1, ∫ x₂ in (0 : ℝ)..1, ∫ x₃ in (0 : ℝ)..1,
    F x₀ x₁ x₂ x₃

/-- Discrete 4D uniform grid expectation on `N^4` points of `[0, 1]^4`. -/
noncomputable def uniformExpectation4D (F : ℝ → ℝ → ℝ → ℝ → ℝ) (N : ℕ) : ℝ :=
  uniformExpectation (fun x₀ =>
    uniformExpectation (fun x₁ =>
      uniformExpectation (fun x₂ =>
        uniformExpectation (fun x₃ => F x₀ x₁ x₂ x₃) N) N) N) N

/-- Coordinatewise `L`-Lipschitz predicate on 4D observables `F : ℝ → ℝ → ℝ → ℝ → ℝ`. -/
structure CoordLipschitz4D (F : ℝ → ℝ → ℝ → ℝ → ℝ) (L : ℝ) : Prop where
  hL : 0 ≤ L
  lip0 : ∀ x₀ y₀ x₁ x₂ x₃, |F x₀ x₁ x₂ x₃ - F y₀ x₁ x₂ x₃| ≤ L * |x₀ - y₀|
  lip1 : ∀ x₀ x₁ y₁ x₂ x₃, |F x₀ x₁ x₂ x₃ - F x₀ y₁ x₂ x₃| ≤ L * |x₁ - y₁|
  lip2 : ∀ x₀ x₁ x₂ y₂ x₃, |F x₀ x₁ x₂ x₃ - F x₀ x₁ y₂ x₃| ≤ L * |x₂ - y₂|
  lip3 : ∀ x₀ x₁ x₂ x₃ y₃, |F x₀ x₁ x₂ x₃ - F x₀ x₁ x₂ y₃| ≤ L * |x₃ - y₃|

/-- `uniformExpectation` preserves pointwise bounds: `|f - g| ≤ ε ⟹ |E_N f - E_N g| ≤ ε`. -/
lemma abs_uniformExpectation_sub_le {f g : ℝ → ℝ} {ε : ℝ} {N : ℕ} (hN : 0 < N)
    (hfg : ∀ x, |f x - g x| ≤ ε) :
    |uniformExpectation f N - uniformExpectation g N| ≤ ε := by
  unfold uniformExpectation
  have hNpos : (0 : ℝ) < (N : ℝ) := Nat.cast_pos.mpr hN
  have hNr : (N : ℝ) ≠ 0 := ne_of_gt hNpos
  rw [← mul_sub, abs_mul, abs_of_pos (div_pos one_pos hNpos), ← Finset.sum_sub_distrib]
  calc (1 / (N : ℝ)) * |∑ k ∈ Finset.range N, (f ((k : ℝ) / (N : ℝ)) - g ((k : ℝ) / (N : ℝ)))|
      ≤ (1 / (N : ℝ)) * ∑ k ∈ Finset.range N, |f ((k : ℝ) / (N : ℝ)) - g ((k : ℝ) / (N : ℝ))| := by
        gcongr
        exact Finset.abs_sum_le_sum_abs _ _
    _ ≤ (1 / (N : ℝ)) * ∑ _ ∈ Finset.range N, ε := by
        gcongr with k _
        exact hfg _
    _ = ε := by simp; field_simp [hNr]

/-- `uniformExpectation` preserves `L`-Lipschitz continuity in an external parameter. -/
lemma uniformExpectation_lipschitz_param {G : ℝ → ℝ → ℝ} {L : ℝ} {N : ℕ} (hN : 0 < N)
    (hlip : ∀ a b t, |G a t - G b t| ≤ L * |a - b|) :
    ∀ a b, |uniformExpectation (G a) N - uniformExpectation (G b) N| ≤ L * |a - b| :=
  fun a b => abs_uniformExpectation_sub_le hN (fun t => hlip a b t)

/-- `intervalIntegral` over `[0, 1]` preserves `L`-Lipschitz continuity in an external parameter. -/
lemma integral_lipschitz_param {G : ℝ → ℝ → ℝ} {L : ℝ}
    (hcont : ∀ a, Continuous (G a))
    (hlip : ∀ a b t, |G a t - G b t| ≤ L * |a - b|) :
    ∀ a b, |(∫ t in (0 : ℝ)..1, G a t) - (∫ t in (0 : ℝ)..1, G b t)| ≤ L * |a - b| := by
  intro a b
  rw [← intervalIntegral.integral_sub ((hcont a).intervalIntegrable 0 1)
    ((hcont b).intervalIntegrable 0 1)]
  have h1 := intervalIntegral.abs_integral_le_integral_abs (μ := volume) (zero_le_one : (0 : ℝ) ≤ 1)
    (f := fun t => G a t - G b t)
  have h2 : ∫ t in (0 : ℝ)..1, |G a t - G b t| ≤ ∫ _ in (0 : ℝ)..1, (L * |a - b|) := by
    refine intervalIntegral.integral_mono_on (zero_le_one : (0 : ℝ) ≤ 1)
      (((hcont a).sub (hcont b)).abs.intervalIntegrable 0 1)
      (continuous_const.intervalIntegrable 0 1)
      (fun t _ => hlip a b t)
  have h3 : ∫ _ in (0 : ℝ)..1, (L * |a - b|) = L * |a - b| := by
    rw [intervalIntegral.integral_const, smul_eq_mul]; ring
  linarith

/-- `intervalIntegral` over `[0, 1]` preserves pointwise bounds `|f - g| ≤ ε`. -/
lemma abs_integral_sub_le {f g : ℝ → ℝ} {ε : ℝ}
    (hf : Continuous f) (hg : Continuous g) (hfg : ∀ t, |f t - g t| ≤ ε) :
    |(∫ t in (0 : ℝ)..1, f t) - (∫ t in (0 : ℝ)..1, g t)| ≤ ε := by
  rw [← intervalIntegral.integral_sub (hf.intervalIntegrable 0 1) (hg.intervalIntegrable 0 1)]
  have h1 := intervalIntegral.abs_integral_le_integral_abs (μ := volume) (zero_le_one : (0 : ℝ) ≤ 1)
    (f := fun t => f t - g t)
  have h2 : ∫ t in (0 : ℝ)..1, |f t - g t| ≤ ∫ _ in (0 : ℝ)..1, ε :=
    intervalIntegral.integral_mono_on (zero_le_one : (0 : ℝ) ≤ 1)
      ((hf.sub hg).abs.intervalIntegrable 0 1)
      (continuous_const.intervalIntegrable 0 1)
      (fun t _ => hfg t)
  have h3 : ∫ _ in (0 : ℝ)..1, ε = ε := by
    rw [intervalIntegral.integral_const, smul_eq_mul]; ring
  linarith

/-- **4D Sharp `2 L / N` Riemann–Haar Continuum Limit Theorem on `[0, 1]^4`**:
    For every coordinatewise `L`-Lipschitz 4D observable `F` and every `N ≥ 1`:
    `|uniformExpectation4D F N - haarIntegral4D F| ≤ 2 * L / N`. -/
theorem uniformExpectation4D_haar_error_le {F : ℝ → ℝ → ℝ → ℝ → ℝ} {L : ℝ}
    (hF : CoordLipschitz4D F L) {N : ℕ} (hN : 0 < N) :
    |uniformExpectation4D F N - haarIntegral4D F| ≤ 2 * L / (N : ℝ) := by
  -- Define the 3 intermediate hybrid stages (replacing coordinates 3, 2, 1, 0 with Haar integrals)
  let I3 : ℝ → ℝ → ℝ → ℝ := fun x₀ x₁ x₂ => ∫ x₃ in (0 : ℝ)..1, F x₀ x₁ x₂ x₃
  let I2 : ℝ → ℝ → ℝ := fun x₀ x₁ => ∫ x₂ in (0 : ℝ)..1, I3 x₀ x₁ x₂
  let I1 : ℝ → ℝ := fun x₀ => ∫ x₁ in (0 : ℝ)..1, I2 x₀ x₁
  -- Continuity & Lipschitz regularity propagated through each integral
  have hcont3 : ∀ x₀ x₁ x₂, Continuous (fun x₃ => F x₀ x₁ x₂ x₃) :=
    fun x₀ x₁ x₂ => continuous_of_lipschitz_bound hF.hL (fun a b => hF.lip3 x₀ x₁ x₂ a b)
  have hI3_lip2 : ∀ x₀ x₁ a b, |I3 x₀ x₁ a - I3 x₀ x₁ b| ≤ L * |a - b| :=
    fun x₀ x₁ => integral_lipschitz_param (hcont3 x₀ x₁) (fun a b t => hF.lip2 x₀ x₁ a b t)
  have hI3_lip1 : ∀ x₀ a b x₂, |I3 x₀ a x₂ - I3 x₀ b x₂| ≤ L * |a - b| :=
    fun x₀ a b x₂ => integral_lipschitz_param (fun y => hcont3 x₀ y x₂) (fun a' b' t => hF.lip1 x₀ a' b' x₂ t) a b
  have hI3_lip0 : ∀ a b x₁ x₂, |I3 a x₁ x₂ - I3 b x₁ x₂| ≤ L * |a - b| :=
    fun a b x₁ x₂ => integral_lipschitz_param (fun y => hcont3 y x₁ x₂) (fun a' b' t => hF.lip0 a' b' x₁ x₂ t) a b
  have hcont2 : ∀ x₀ x₁, Continuous (fun x₂ => I3 x₀ x₁ x₂) :=
    fun x₀ x₁ => continuous_of_lipschitz_bound hF.hL (hI3_lip2 x₀ x₁)
  have hI2_lip1 : ∀ x₀ a b, |I2 x₀ a - I2 x₀ b| ≤ L * |a - b| :=
    fun x₀ => integral_lipschitz_param (hcont2 x₀) (fun a b t => hI3_lip1 x₀ a b t)
  have hI2_lip0 : ∀ a b x₁, |I2 a x₁ - I2 b x₁| ≤ L * |a - b| :=
    fun a b x₁ => integral_lipschitz_param (fun y => hcont2 y x₁) (fun a' b' t => hI3_lip0 a' b' x₁ t) a b
  have hcont1 : ∀ x₀, Continuous (fun x₁ => I2 x₀ x₁) :=
    fun x₀ => continuous_of_lipschitz_bound hF.hL (hI2_lip1 x₀)
  have hI1_lip0 : ∀ a b, |I1 a - I1 b| ≤ L * |a - b| :=
    integral_lipschitz_param hcont1 (fun a b t => hI2_lip0 a b t)
  -- The 4 telescoping steps, each bounded by L / (2 * N)
  let S3 : ℝ := uniformExpectation (fun x₀ => uniformExpectation (fun x₁ => uniformExpectation (fun x₂ => I3 x₀ x₁ x₂) N) N) N
  let S2 : ℝ := uniformExpectation (fun x₀ => uniformExpectation (fun x₁ => I2 x₀ x₁) N) N
  let S1 : ℝ := uniformExpectation I1 N
  have step3 : |uniformExpectation4D F N - S3| ≤ L / (2 * (N : ℝ)) := by
    refine abs_uniformExpectation_sub_le hN fun x₀ => ?_
    refine abs_uniformExpectation_sub_le hN fun x₁ => ?_
    refine abs_uniformExpectation_sub_le hN fun x₂ => ?_
    exact uniformExpectation_haar_error_le hF.hL (fun a b => hF.lip3 x₀ x₁ x₂ a b) hN
  have step2 : |S3 - S2| ≤ L / (2 * (N : ℝ)) := by
    refine abs_uniformExpectation_sub_le hN fun x₀ => ?_
    refine abs_uniformExpectation_sub_le hN fun x₁ => ?_
    exact uniformExpectation_haar_error_le hF.hL (hI3_lip2 x₀ x₁) hN
  have step1 : |S2 - S1| ≤ L / (2 * (N : ℝ)) := by
    refine abs_uniformExpectation_sub_le hN fun x₀ => ?_
    exact uniformExpectation_haar_error_le hF.hL (hI2_lip1 x₀) hN
  have step0 : |S1 - haarIntegral4D F| ≤ L / (2 * (N : ℝ)) :=
    uniformExpectation_haar_error_le hF.hL hI1_lip0 hN
  have htri : |uniformExpectation4D F N - haarIntegral4D F| ≤
      |uniformExpectation4D F N - S3| + |S3 - S2| + |S2 - S1| + |S1 - haarIntegral4D F| := by
    have h1 := abs_add_le (uniformExpectation4D F N - S3) (S3 - haarIntegral4D F)
    have h2 := abs_add_le (S3 - S2) (S2 - haarIntegral4D F)
    have h3 := abs_add_le (S2 - S1) (S1 - haarIntegral4D F)
    have he1 : (uniformExpectation4D F N - S3) + (S3 - haarIntegral4D F) =
        uniformExpectation4D F N - haarIntegral4D F := by ring
    have he2 : (S3 - S2) + (S2 - haarIntegral4D F) = S3 - haarIntegral4D F := by ring
    have he3 : (S2 - S1) + (S1 - haarIntegral4D F) = S2 - haarIntegral4D F := by ring
    rw [he1] at h1; rw [he2] at h2; rw [he3] at h3
    linarith
  have hsum4 : L / (2 * (N : ℝ)) + L / (2 * (N : ℝ)) + L / (2 * (N : ℝ)) + L / (2 * (N : ℝ)) =
      2 * L / (N : ℝ) := by ring
  linarith

/-- **4D Torus Continuum Haar Convergence Theorem**:
    `uniformExpectation4D F N → haarIntegral4D F` as `N → ∞`. -/
theorem tendsto_uniformExpectation4D_haar {F : ℝ → ℝ → ℝ → ℝ → ℝ} {L : ℝ}
    (hF : CoordLipschitz4D F L) :
    Tendsto (uniformExpectation4D F) atTop (nhds (haarIntegral4D F)) := by
  rw [Metric.tendsto_atTop]
  intro ε hε
  obtain ⟨M, hM⟩ := exists_nat_gt (2 * L / ε)
  refine ⟨max M 1, fun N hN => ?_⟩
  have hN1 : 0 < N := lt_of_lt_of_le Nat.zero_lt_one (le_trans (le_max_right M 1) hN)
  have hNM : (M : ℝ) ≤ (N : ℝ) := by exact_mod_cast le_trans (le_max_left M 1) hN
  rw [Real.dist_eq]
  have herr := uniformExpectation4D_haar_error_le hF hN1
  have hlt : 2 * L / (N : ℝ) < ε := by
    have hNpos : (0 : ℝ) < (N : ℝ) := Nat.cast_pos.mpr hN1
    rw [div_lt_iff₀ hNpos]
    have h1 : 2 * L / ε < (N : ℝ) := lt_of_lt_of_le hM hNM
    have h2 := (div_lt_iff₀ hε).mp h1
    linarith
  exact lt_of_le_of_lt herr hlt

/-- **Condensed `LightProfinite.{0}` `[EffectiveEpi]` 4D Continuum Haar Descent**:
    Two-verifier-reproducible 4D observables descend uniquely across any `LightProfinite`
    effective epimorphism with the exact `δ + 2 * L / N` continuum 4D Haar bound. -/
theorem condensed_haar4D_continuum_descent
    {S T : LightProfinite.{0}} (π_cov : S ⟶ T) [CategoryTheory.EffectiveEpi π_cov]
    {F : ℝ → ℝ → ℝ → ℝ → ℝ} {L δ : ℝ} (hF : CoordLipschitz4D F L)
    {N : ℕ} (hN : 0 < N)
    (g : C(S, ℝ))
    (hinv : ∀ s₁ s₂ : S, π_cov s₁ = π_cov s₂ → g s₁ = g s₂)
    (happrox : ∀ s : S, |g s - uniformExpectation4D F N| ≤ δ) :
    ∃! g_T : C(T, ℝ),
      (∀ s : S, g_T (π_cov s) = g s) ∧
      (∀ s : S, |g_T (π_cov s) - haarIntegral4D F| ≤ δ + 2 * L / (N : ℝ)) := by
  rcases (D0.Condensed.two_verifier_reproducibility_iff_descent π_cov g).mp hinv with
    ⟨g_T, hpull, huniq⟩
  refine ⟨g_T, ⟨hpull, fun s => ?_⟩, fun g_T' ⟨hpull', _⟩ => huniq g_T' hpull'⟩
  rw [hpull s]
  have htri : |g s - haarIntegral4D F| ≤
      |g s - uniformExpectation4D F N| + |uniformExpectation4D F N - haarIntegral4D F| := by
    calc |g s - haarIntegral4D F|
        = |(g s - uniformExpectation4D F N) + (uniformExpectation4D F N - haarIntegral4D F)| := by
            ring_nf
      _ ≤ |g s - uniformExpectation4D F N| + |uniformExpectation4D F N - haarIntegral4D F| :=
            abs_add_le _ _
  linarith [happrox s, uniformExpectation4D_haar_error_le hF hN]

end D0.Condensed.LiquidHaarContinuumLimit4D
