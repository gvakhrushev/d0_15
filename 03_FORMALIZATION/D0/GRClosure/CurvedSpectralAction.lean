import D0.GRClosure.SeeleyDeWittCurvature

/-!
# Track 22B. A product of a prescribed heat series and a finite sum

Research draft. Take the sphere series, volume and curvature formulas from
`D0.GRClosure.SeeleyDeWittCurvature` and sixteen real parameters `μ`.
The product formula is a definition. At fixed `r > 0` the right derivative
of the normalized product at zero gives `16 a₂ - a₀ ∑ μⱼ²` after extending
the leading value to `16 a₀`. The separate large-radius limit fixes `μ`.

The cutoff expression retains two terms by definition. Its decomposition
is algebraic. A self-adjoint product operator, a remainder estimate for
a full spectral action, a Higgs field and physical input from a D0 record
are outside this calculation.
-/

namespace D0.GRClosure.CurvedSpectralAction

open Filter Topology D0.GRClosure.SeeleyDeWittCurvature
open scoped BigOperators

/-! ## A finite exponential sum -/

/-- Sum of sixteen exponentials with prescribed parameters. -/
noncomputable def fiberHeatTrace (μ : Fin 16 → ℝ) (t : ℝ) : ℝ :=
  ∑ j : Fin 16, Real.exp (-t * (μ j) ^ 2)

/-- Sum of squared parameters. -/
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

/-! ## First two coefficients of the product -/

/-- The product is the model input. -/
noncomputable def productHeatTraceS4F16 (r : ℝ) (μ : Fin 16 → ℝ) (t : ℝ) : ℝ :=
  diracHeatTraceS4 r t * fiberHeatTrace μ t

/-- Leading coefficient for the normalized product. -/
noncomputable def a0Product (r : ℝ) : ℝ := 16 * a0S4 r

/-- First-order coefficient for the normalized product. -/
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

/-- At positive fixed radius, the difference quotient of the scaled product
tends to `16 a₂ - a₀ ∑ μⱼ²` as `t → 0⁺`. -/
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

/-! ## A two-term expression and a separate limit in radius -/

/-- Polynomial in `Λ` with supplied coefficients `f₄, f₂`. -/
noncomputable def spectralActionCutoff (r : ℝ) (μ : Fin 16 → ℝ) (Λ f₄ f₂ : ℝ) : ℝ :=
  f₄ * Λ ^ 4 * a0Product r + f₂ * Λ ^ 2 * a2Product r μ

/-- Expand the two coefficients into volume, curvature and finite-sum terms. -/
theorem spectralAction_decomposition (r : ℝ) (μ : Fin 16 → ℝ) (Λ f₄ f₂ : ℝ) :
    spectralActionCutoff r μ Λ f₄ f₂ =
      (64 * f₄ * Λ ^ 4) * volumeS4 r -
      ((16 / 3 : ℝ) * f₂ * Λ ^ 2) * scalarCurvatureS4 r * volumeS4 r -
      (4 * f₂ * Λ ^ 2 * fiberTraceSq μ) * volumeS4 r := by
  unfold spectralActionCutoff
  rw [a0Product_eq_vol r, a2Product_eq_curvature_and_mass r μ]
  ring

/-- The coefficient per volume is `-64/r² - 4 ∑ μⱼ²` for `r > 0`. At fixed
`μ` the limit is zero for the zero vector and negative for any nonzero entry.
Physical interpretation of this sum requires additional data. -/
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
