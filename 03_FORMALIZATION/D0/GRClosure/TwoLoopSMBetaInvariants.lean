import D0.GRClosure.HiggsQuarticStabilityRG

/-!
# Track 27B: Top Yukawa Pendleton–Ross Quasi-Fixed Point, QCD Asymptotic Freedom & Two-Loop SM Check

Extends `D0.GRClosure.HiggsQuarticStabilityRG` with:

1. **Exact one-loop Standard Model top Yukawa beta function**:
   `β_{y_t}(y_t, g₃) = (y_t / (16 π²)) (9/2 · y_t² - 8 g₃²)`:
   - exact **Pendleton–Ross IR quasi-fixed-point ratio** `y_t² / g₃² = 16 / 9`
     (`top_yukawa_pendleton_ross_exact`).
   - exact sign dichotomy: for `y_t > 0, g₃ > 0`, `β_{y_t} < 0 ↔ 9 y_t² < 16 g₃²`
     (`top_yukawa_beta_sign_dichotomy`).
2. **Exact one-loop pure-QCD asymptotic freedom solution (`b₃ = -7`)**:
   `g₃²(t) = g₃₀² / (1 + (7 g₃₀² / (8 π²)) t)` (`t = ln(μ / μ₀)`):
   - satisfies the exact ODE `d(g₃²)/dt = -(7 / (8 π²)) (g₃²)²` via Mathlib `deriv`
     (`qcd_asymptotic_freedom_ode_exact`).
   - strictly positive for all `t ≥ 0` (`qcd_asymptotic_freedom_pos`) and decays to `0` as `t → +∞`
     (`qcd_asymptotic_freedom_tendsto_zero`).
3. **Two-loop Standard Model pure-QCD beta function** (`b₃ = -7`, `B₃₃ = -26`):
   `β^{(2)}_{g₃}(g₃) = -7 g₃³ / (16 π²) - 26 g₃⁵ / (16 π²)²`.
4. **Two sharp negative controls**:
   - `sm_qcd_no_banks_zaks_fp`: for all `g₃ > 0`, `β^{(2)}_{g₃}(g₃) < 0`
     (no perturbative Banks–Zaks IR fixed point in 6-flavor SM QCD).
   - `wrong_sign_b3_gives_landau_pole`: flipping `b₃ = -7` to `+7` creates a finite-scale
     UV Landau pole at `t_* = 8 π² / (7 g₃₀²)`.

Zero `sorry`, zero custom axioms.
-/

namespace D0.GRClosure.TwoLoopSMBetaInvariants

open Filter Topology

/-- One-loop SM top Yukawa beta function (top–QCD subsector):
`β_{y_t}(y_t, g₃) = (y_t / (16 π²)) (9/2 · y_t² - 8 g₃²)`. -/
noncomputable def betaTopYukawa (yt g3 : ℝ) : ℝ :=
  (yt / (16 * Real.pi ^ 2)) * ((9 / 2 : ℝ) * yt ^ 2 - 8 * g3 ^ 2)

/-- **Exact Pendleton–Ross Quasi-Fixed-Point Ratio**: `y_t² = (16/9) g₃² ⟹ β_{y_t} = 0`. -/
theorem top_yukawa_pendleton_ross_exact (yt g3 : ℝ) (hpr : yt ^ 2 = (16 / 9 : ℝ) * g3 ^ 2) :
    betaTopYukawa yt g3 = 0 := by
  unfold betaTopYukawa
  have hzero : (9 / 2 : ℝ) * yt ^ 2 - 8 * g3 ^ 2 = 0 := by rw [hpr]; ring
  rw [hzero, mul_zero]

/-- **Exact Sign Dichotomy for Top Yukawa Running**:
For `y_t > 0`, `β_{y_t} < 0 ↔ 9 y_t² < 16 g₃²` (QCD pulls `y_t` down below the IR quasi-FP). -/
theorem top_yukawa_beta_sign_dichotomy (yt g3 : ℝ) (hyt : 0 < yt) :
    betaTopYukawa yt g3 < 0 ↔ 9 * yt ^ 2 < 16 * g3 ^ 2 := by
  unfold betaTopYukawa
  have hpref : 0 < yt / (16 * Real.pi ^ 2) := by positivity
  constructor
  · intro h
    have : (9 / 2 : ℝ) * yt ^ 2 - 8 * g3 ^ 2 < 0 := by nlinarith
    linarith
  · intro h
    have : (9 / 2 : ℝ) * yt ^ 2 - 8 * g3 ^ 2 < 0 := by linarith
    exact mul_neg_of_pos_of_neg hpref this

/-! ## Part 2: Exact One-Loop Pure-QCD Asymptotic Freedom (`b₃ = -7`) -/

/-- Exact one-loop running of `g₃²(t)` (`t = ln(μ / μ₀)`) with SM coefficient `b₃ = -7`. -/
noncomputable def qcdG3SqRun (g3sq0 t : ℝ) : ℝ :=
  g3sq0 / (1 + (7 * g3sq0 / (8 * Real.pi ^ 2)) * t)

/-- **Exact One-Loop QCD RG ODE**:
`d(g₃²)/dt = -(7 / (8 π²)) (g₃²)²` wherever the denominator is nonzero. -/
theorem qcd_asymptotic_freedom_ode_exact (g3sq0 t : ℝ)
    (hden : 1 + (7 * g3sq0 / (8 * Real.pi ^ 2)) * t ≠ 0) :
    deriv (qcdG3SqRun g3sq0) t = -(7 / (8 * Real.pi ^ 2)) * (qcdG3SqRun g3sq0 t) ^ 2 := by
  have hpi : Real.pi ^ 2 ≠ 0 := ne_of_gt (sq_pos_of_pos Real.pi_pos)
  set c := 7 * g3sq0 / (8 * Real.pi ^ 2) with hc_def
  have hlin : HasDerivAt (fun x : ℝ => 1 + c * x) c t := by
    have h1 : HasDerivAt (fun x : ℝ => c * x) c t := by
      simpa using (hasDerivAt_id t).const_mul c
    simpa using (hasDerivAt_const t (1 : ℝ)).fun_add h1
  have hfun : qcdG3SqRun g3sq0 = fun x : ℝ => g3sq0 * (1 + c * x)⁻¹ := by
    ext x; unfold qcdG3SqRun; simp [div_eq_mul_inv, hc_def]
  have hinv : HasDerivAt (qcdG3SqRun g3sq0) (g3sq0 * (-c / (1 + c * t) ^ 2)) t := by
    rw [hfun]
    have h := (hlin.inv hden).const_mul g3sq0
    convert h using 1
  rw [hinv.deriv]
  unfold qcdG3SqRun
  rw [hc_def]
  field_simp [hpi, hden]

/-- `g₃²(t) > 0` for all `t ≥ 0` when `g₃₀² > 0` (no finite-scale UV Landau pole). -/
theorem qcd_asymptotic_freedom_pos (g3sq0 t : ℝ) (hg0 : 0 < g3sq0) (ht : 0 ≤ t) :
    0 < qcdG3SqRun g3sq0 t := by
  unfold qcdG3SqRun
  have hden : 0 < 1 + (7 * g3sq0 / (8 * Real.pi ^ 2)) * t := by
    have : 0 ≤ (7 * g3sq0 / (8 * Real.pi ^ 2)) * t := by positivity
    linarith
  exact div_pos hg0 hden

/-- **Exact Asymptotic Freedom Limit**: `g₃²(t) → 0` as `t = ln(μ / μ₀) → +∞`. -/
theorem qcd_asymptotic_freedom_tendsto_zero (g3sq0 : ℝ) (hg0 : 0 < g3sq0) :
    Tendsto (fun t : ℝ => qcdG3SqRun g3sq0 t) atTop (𝓝 0) := by
  unfold qcdG3SqRun
  have hc : 0 < 7 * g3sq0 / (8 * Real.pi ^ 2) := by positivity
  have hden_top : Tendsto (fun t : ℝ => 1 + (7 * g3sq0 / (8 * Real.pi ^ 2)) * t) atTop atTop :=
    tendsto_atTop_add_const_left atTop 1 (Tendsto.const_mul_atTop hc tendsto_id)
  exact tendsto_const_nhds.div_atTop hden_top

/-! ## Part 3: Two-Loop SM QCD Beta Function & Negative Controls -/

/-- Two-loop pure-QCD beta function in the Standard Model (`n_f = 6`: `b₃ = -7`, `B₃₃ = -26`). -/
noncomputable def twoLoopBetaQCD (g3 : ℝ) : ℝ :=
  -(7 : ℝ) * g3 ^ 3 / (16 * Real.pi ^ 2) - 26 * g3 ^ 5 / (16 * Real.pi ^ 2) ^ 2

/-- **Negative Control 1 (No Banks–Zaks Fixed Point in SM QCD)**:
For every `g₃ > 0`, the two-loop pure-QCD beta function is strictly negative, so no
perturbative IR fixed point exists in 6-flavor SM QCD. -/
theorem sm_qcd_no_banks_zaks_fp (g3 : ℝ) (hg3 : 0 < g3) :
    twoLoopBetaQCD g3 < 0 := by
  unfold twoLoopBetaQCD
  have h1 : 0 < 7 * g3 ^ 3 / (16 * Real.pi ^ 2) := by positivity
  have h2 : 0 < 26 * g3 ^ 5 / (16 * Real.pi ^ 2) ^ 2 := by positivity
  have hneg : -(7 : ℝ) * g3 ^ 3 / (16 * Real.pi ^ 2) = -(7 * g3 ^ 3 / (16 * Real.pi ^ 2)) := by
    ring
  rw [hneg]
  linarith

/-- **Negative Control 2 (Wrong-Sign `b₃ = +7`)**:
Flipping the one-loop QCD coefficient from `-7` to `+7` creates a finite-scale UV Landau
pole denominator zero at `t_* = 8 π² / (7 g₃₀²)`. -/
theorem wrong_sign_b3_gives_landau_pole (g3sq0 : ℝ) (hg0 : 0 < g3sq0) :
    1 - (7 * g3sq0 / (8 * Real.pi ^ 2)) * (8 * Real.pi ^ 2 / (7 * g3sq0)) = 0 := by
  have hpi : Real.pi ^ 2 ≠ 0 := ne_of_gt (sq_pos_of_pos Real.pi_pos)
  field_simp [ne_of_gt hg0, hpi]
  ring

end D0.GRClosure.TwoLoopSMBetaInvariants
