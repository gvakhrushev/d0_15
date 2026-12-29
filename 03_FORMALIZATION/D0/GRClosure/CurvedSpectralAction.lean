import D0.GRClosure.SeeleyDeWittCurvature

/-!
# Track 22B: Almost-Commutative Curved 4D Spectral Action on `S⁴_r × F₁₆`

Combines `D0.GRClosure.SeeleyDeWittCurvature` (round 4-sphere `S⁴_r` Dirac heat trace) with the
16-state internal CAR/Clifford fiber (`Fin 16`, finite self-adjoint Dirac eigenvalues `μ : Fin 16 → ℝ`):

  `D_tot² = D_{S⁴_r}² ⊗ I₁₆ + I_{S⁴_r} ⊗ D_F²`,
  `Z_{S⁴_r × F₁₆}(r, μ, t) = Z_{S⁴_r}(r, t) · ∑_{j : Fin 16} exp(-t μ_j²)`.

Proves constructively (zero `sorry`, zero custom axioms):
1. Exact fiber heat-trace normalization `fiberHeatTrace μ 0 = 16` and derivative
   `HasDerivAt (fiberHeatTrace μ) (-(fiberTraceSq μ)) 0` (`hasDerivAt_fiberHeatTrace_zero`).
2. Exact leading Seeley–DeWitt limit on `S⁴_r`: `(4π t)² Z_{S⁴_r}(r, t) → a₀(S⁴_r)` as `t → 0⁺`
   (`dirac_S4_seeley_dewitt_a0`).
3. **Exact Almost-Commutative Product Seeley–DeWitt `a₂` Theorem**
   (`product_S4_F16_seeley_dewitt_a2`):
     `((4π t)² Z_{S⁴_r × F₁₆}(r, μ, t) - a₀_tot(r)) / t → a₂_tot(r, μ)` as `t → 0⁺`,
   where:
     `a₀_tot(r) = 16 · a₀(S⁴_r) = 64 · Vol(S⁴_r)`,
     `a₂_tot(r, μ) = 16 · a₂(S⁴_r) - a₀(S⁴_r) · Tr(D_F²)`
                   `= -(16/3) R(S⁴_r) Vol(S⁴_r) - 4 Tr(D_F²) Vol(S⁴_r)`.
4. **Chamseddine–Connes Spectral Action Decomposition** (`spectralAction_decomposition`):
   separates the cutoff spectral action into exact cosmological (`Λ⁴ Vol`), Einstein–Hilbert
   (`Λ² R Vol`), and internal Higgs/mass (`Λ² Tr(D_F²) Vol`) sectors.
5. **Sharp Flat-Limit Separation / Negative Control** (`flat_limit_higgs_vs_gravity_separation`):
   - `a₂_tot(r, μ) / Vol(S⁴_r) = -64 / r² - 4 Tr(D_F²) → -4 Tr(D_F²)` as `r → ∞`.
   - For `D_F = 0` (pure gravity), the density vanishes (`→ 0`) in the flat limit `r → ∞`.
   - For `D_F ≠ 0` (`∃ j, μ j ≠ 0`), the flat-limit density is strictly negative (`-4 Tr(D_F²) < 0`),
     sharply separating gravitational curvature (`O(1/r²)`) from internal matter (`O(1)`).
-/

namespace D0.GRClosure.CurvedSpectralAction

open Filter Topology D0.GRClosure.SeeleyDeWittCurvature
open scoped BigOperators

/-! ## Part 1: 16-State Internal CAR/Clifford Fiber Heat Trace -/

/-- Heat trace of the squared finite 16-state internal Dirac operator `D_F²`
with real eigenvalues `μ : Fin 16 → ℝ`. -/
noncomputable def fiberHeatTrace (μ : Fin 16 → ℝ) (t : ℝ) : ℝ :=
  ∑ j : Fin 16, Real.exp (-t * (μ j) ^ 2)

/-- Internal spectral invariant `Tr₁₆(D_F²) = ∑_{j : Fin 16} μ_j² ≥ 0`. -/
def fiberTraceSq (μ : Fin 16 → ℝ) : ℝ :=
  ∑ j : Fin 16, (μ j) ^ 2

lemma fiberHeatTrace_zero (μ : Fin 16 → ℝ) : fiberHeatTrace μ 0 = 16 := by
  unfold fiberHeatTrace
  simp

lemma fiberTraceSq_nonneg (μ : Fin 16 → ℝ) : 0 ≤ fiberTraceSq μ :=
  Finset.sum_nonneg (fun _ _ => sq_nonneg _)

lemma fiberTraceSq_pos_of_ne_zero (μ : Fin 16 → ℝ) (j₀ : Fin 16) (hj : μ j₀ ≠ 0) :
    0 < fiberTraceSq μ := by
  unfold fiberTraceSq
  have hle : (μ j₀) ^ 2 ≤ ∑ j : Fin 16, (μ j) ^ 2 :=
    Finset.single_le_sum (fun j _ => sq_nonneg (μ j)) (Finset.mem_univ j₀)
  exact lt_of_lt_of_le (sq_pos_of_ne_zero hj) hle

lemma hasDerivAt_fiberHeatTrace_zero (μ : Fin 16 → ℝ) :
    HasDerivAt (fiberHeatTrace μ) (-(fiberTraceSq μ)) 0 := by
  unfold fiberHeatTrace fiberTraceSq
  have hterm : ∀ j ∈ (Finset.univ : Finset (Fin 16)),
      HasDerivAt (fun t : ℝ => Real.exp (-t * (μ j) ^ 2)) (-((μ j) ^ 2)) 0 := by
    intro j _
    have hlin : HasDerivAt (fun t : ℝ => -t * (μ j) ^ 2) (-(1 * (μ j) ^ 2)) 0 := by
      have h := (hasDerivAt_id (0 : ℝ)).neg.mul_const ((μ j) ^ 2)
      convert h using 1; ring
    have hexp := hlin.exp
    convert hexp using 1
    simp
  have hsum := HasDerivAt.fun_sum hterm
  convert hsum using 1
  simp [Finset.sum_neg_distrib]

lemma fiberHeatTrace_tendsto_zero (μ : Fin 16 → ℝ) :
    Tendsto (fiberHeatTrace μ) (𝓝[>] 0) (𝓝 16) := by
  have hcont : ContinuousAt (fiberHeatTrace μ) 0 :=
    (hasDerivAt_fiberHeatTrace_zero μ).continuousAt
  rw [← fiberHeatTrace_zero μ]
  exact hcont.tendsto.mono_left nhdsWithin_le_nhds

lemma fiberHeatTrace_slope_tendsto_zero (μ : Fin 16 → ℝ) :
    Tendsto (fun t : ℝ => (fiberHeatTrace μ t - 16) / t) (𝓝[>] 0) (𝓝 (-(fiberTraceSq μ))) := by
  have hd := (hasDerivAt_fiberHeatTrace_zero μ).tendsto_slope_zero_right
  rw [fiberHeatTrace_zero μ] at hd
  refine hd.congr' ?_
  filter_upwards [self_mem_nhdsWithin] with t ht
  simp only [smul_eq_mul, zero_add]
  ring

/-! ## Part 2: Exact Product Heat Trace & Seeley–DeWitt `a₀`, `a₂` on `S⁴_r × F₁₆` -/

/-- Exact factorized heat trace on the almost-commutative curved product `S⁴_r × F₁₆`. -/
noncomputable def productHeatTraceS4F16 (r : ℝ) (μ : Fin 16 → ℝ) (t : ℝ) : ℝ :=
  diracHeatTraceS4 r t * fiberHeatTrace μ t

/-- Leading Seeley–DeWitt coefficient `a₀(S⁴_r × F₁₆) = 16 · a₀(S⁴_r) = 64 · Vol(S⁴_r)`. -/
noncomputable def a0Product (r : ℝ) : ℝ := 16 * a0S4 r

/-- Subleading Seeley–DeWitt coefficient combining Einstein–Hilbert curvature and internal mass:
`a₂(S⁴_r × F₁₆) = 16 · a₂(S⁴_r) - a₀(S⁴_r) · Tr₁₆(D_F²)`. -/
noncomputable def a2Product (r : ℝ) (μ : Fin 16 → ℝ) : ℝ :=
  16 * a2S4 r - a0S4 r * fiberTraceSq μ

lemma a0Product_eq_vol (r : ℝ) : a0Product r = 64 * volumeS4 r := by
  unfold a0Product a0S4; ring

lemma a2Product_eq_curvature_and_mass (r : ℝ) (μ : Fin 16 → ℝ) :
    a2Product r μ =
      -(16 / 3 : ℝ) * scalarCurvatureS4 r * volumeS4 r - 4 * fiberTraceSq μ * volumeS4 r := by
  unfold a2Product a2S4 a0S4
  ring

/-- Corollary of `dirac_S4_seeley_dewitt_a2`: `(4π t)² Z_{S⁴_r}(r, t) → a₀(S⁴_r)` as `t → 0⁺`. -/
theorem dirac_S4_seeley_dewitt_a0 (r : ℝ) (hr : 0 < r) :
    Tendsto (fun t : ℝ => (4 * Real.pi * t) ^ 2 * diracHeatTraceS4 r t)
      (𝓝[>] 0) (𝓝 (a0S4 r)) := by
  have ha2 := dirac_S4_seeley_dewitt_a2 r hr
  have ht0 : Tendsto (fun t : ℝ => t) (𝓝[>] 0) (𝓝 0) :=
    tendsto_nhdsWithin_of_tendsto_nhds tendsto_id
  have hmul : Tendsto
      (fun t : ℝ => (((4 * Real.pi * t) ^ 2 * diracHeatTraceS4 r t - a0S4 r) / t) * t)
      (𝓝[>] 0) (𝓝 (a2S4 r * 0)) := ha2.mul ht0
  have hadd := hmul.add (tendsto_const_nhds (x := a0S4 r))
  simp only [mul_zero, zero_add] at hadd
  refine hadd.congr' ?_
  filter_upwards [self_mem_nhdsWithin] with t ht
  have htne : t ≠ 0 := ne_of_gt ht
  field_simp [htne]
  ring

/-- **Exact Almost-Commutative Curved Seeley–DeWitt `a₂` Theorem (Track 22B)**:
For every radius `r > 0` and every finite 16-state internal Dirac spectrum `μ : Fin 16 → ℝ`,
`((4π t)² Z_{S⁴_r × F₁₆}(r, μ, t) - a₀(S⁴_r × F₁₆)) / t → 16 a₂(S⁴_r) - a₀(S⁴_r) Tr(D_F²)`
as `t → 0⁺`. -/
theorem product_S4_F16_seeley_dewitt_a2 (r : ℝ) (hr : 0 < r) (μ : Fin 16 → ℝ) :
    Tendsto (fun t : ℝ =>
        ((4 * Real.pi * t) ^ 2 * productHeatTraceS4F16 r μ t - a0Product r) / t)
      (𝓝[>] 0) (𝓝 (a2Product r μ)) := by
  have h1 := (dirac_S4_seeley_dewitt_a2 r hr).mul (fiberHeatTrace_tendsto_zero μ)
  have h2 := (fiberHeatTrace_slope_tendsto_zero μ).const_mul (a0S4 r)
  have hsum := h1.add h2
  have hlim_eq : a2S4 r * 16 + a0S4 r * (-(fiberTraceSq μ)) = a2Product r μ := by
    unfold a2Product; ring
  rw [hlim_eq] at hsum
  refine hsum.congr' ?_
  filter_upwards [self_mem_nhdsWithin] with t ht
  have htne : t ≠ 0 := ne_of_gt ht
  unfold productHeatTraceS4F16 a0Product
  field_simp [htne]
  ring

/-! ## Part 3: Chamseddine–Connes Spectral Action & Sharp Flat-Limit Separation -/

/-- Truncated Chamseddine–Connes spectral action on `S⁴_r × F₁₆` with cutoff scale `Λ`
and test-function moments `f₄, f₂`. -/
noncomputable def spectralActionCutoff (r : ℝ) (μ : Fin 16 → ℝ) (Λ f₄ f₂ : ℝ) : ℝ :=
  f₄ * Λ ^ 4 * a0Product r + f₂ * Λ ^ 2 * a2Product r μ

/-- Exact decomposition into cosmological (`Λ⁴ Vol`), Einstein–Hilbert (`Λ² R Vol`),
and internal Higgs/mass (`Λ² Tr(D_F²) Vol`) terms. -/
theorem spectralAction_decomposition (r : ℝ) (μ : Fin 16 → ℝ) (Λ f₄ f₂ : ℝ) :
    spectralActionCutoff r μ Λ f₄ f₂ =
      (64 * f₄ * Λ ^ 4) * volumeS4 r -
      ((16 / 3 : ℝ) * f₂ * Λ ^ 2) * scalarCurvatureS4 r * volumeS4 r -
      (4 * f₂ * Λ ^ 2 * fiberTraceSq μ) * volumeS4 r := by
  unfold spectralActionCutoff
  rw [a0Product_eq_vol r, a2Product_eq_curvature_and_mass r μ]
  ring

/-- **Sharp Flat-Limit Separation / Negative Control**:
1. For all `r > 0`, `a₂(S⁴_r × F₁₆) / Vol(S⁴_r) = -64 / r² - 4 Tr₁₆(D_F²)`.
2. As `r → ∞` (flat limit), the density converges to `-4 Tr₁₆(D_F²)`.
3. For `D_F = 0`, the flat-limit density is `0` (pure Einstein–Hilbert gravity vanishes).
4. For `D_F ≠ 0` (`μ j₀ ≠ 0`), the flat-limit density is strictly negative (`-4 Tr₁₆(D_F²) < 0`),
   sharply distinguishing curvature (`O(1/r²)`) from internal matter (`O(1)`). -/
theorem flat_limit_higgs_vs_gravity_separation (μ : Fin 16 → ℝ) :
    (∀ r : ℝ, 0 < r → a2Product r μ / volumeS4 r = -64 / r ^ 2 - 4 * fiberTraceSq μ) ∧
    Tendsto (fun r : ℝ => a2Product r μ / volumeS4 r) atTop (𝓝 (-4 * fiberTraceSq μ)) ∧
    Tendsto (fun r : ℝ => a2Product r (fun _ => 0) / volumeS4 r) atTop (𝓝 0) ∧
    (∀ j₀ : Fin 16, μ j₀ ≠ 0 → -4 * fiberTraceSq μ < 0) := by
  have heq : ∀ r : ℝ, 0 < r → a2Product r μ / volumeS4 r = -64 / r ^ 2 - 4 * fiberTraceSq μ := by
    intro r hr
    have hvol : volumeS4 r ≠ 0 := by
      unfold volumeS4
      have hpi : Real.pi ≠ 0 := ne_of_gt Real.pi_pos
      positivity
    rw [a2Product_eq_curvature_and_mass r μ]
    unfold scalarCurvatureS4
    field_simp [ne_of_gt hr, hvol]
    ring
  have hlim : Tendsto (fun r : ℝ => a2Product r μ / volumeS4 r) atTop (𝓝 (-4 * fiberTraceSq μ)) := by
    have h1 : Tendsto (fun r : ℝ => (-64 : ℝ) / r ^ 2 - 4 * fiberTraceSq μ)
        atTop (𝓝 (0 - 4 * fiberTraceSq μ)) :=
      (tendsto_const_nhds.div_atTop (tendsto_pow_atTop (by norm_num : 2 ≠ 0))).sub
        tendsto_const_nhds
    simp only [zero_sub, ← neg_mul] at h1
    refine h1.congr' ?_
    filter_upwards [eventually_gt_atTop (0 : ℝ)] with r hr
    exact (heq r hr).symm
  have hlim0 : Tendsto (fun r : ℝ => a2Product r (fun _ => 0) / volumeS4 r) atTop (𝓝 0) := by
    have h0 : fiberTraceSq (fun _ => 0) = 0 := by unfold fiberTraceSq; simp
    have h1 : Tendsto (fun r : ℝ => (-64 : ℝ) / r ^ 2) atTop (𝓝 0) :=
      tendsto_const_nhds.div_atTop (tendsto_pow_atTop (by norm_num : 2 ≠ 0))
    refine h1.congr' ?_
    filter_upwards [eventually_gt_atTop (0 : ℝ)] with r hr
    have hvol : volumeS4 r ≠ 0 := by
      unfold volumeS4; have hpi : Real.pi ≠ 0 := ne_of_gt Real.pi_pos; positivity
    rw [a2Product_eq_curvature_and_mass r (fun _ => 0), h0]
    unfold scalarCurvatureS4
    field_simp [ne_of_gt hr, hvol]
    ring
  refine ⟨heq, hlim, hlim0, ?_⟩
  intro j₀ hj
  have hpos := fiberTraceSq_pos_of_ne_zero μ j₀ hj
  linarith

end D0.GRClosure.CurvedSpectralAction
