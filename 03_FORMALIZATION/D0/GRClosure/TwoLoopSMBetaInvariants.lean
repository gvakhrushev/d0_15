import D0.GRClosure.HiggsQuarticStabilityRG

/-!
# Track 27B. A zero of the Yukawa beta function and two QCD formulas

Research draft. The beta polynomials and the rational trajectory below
are supplied inputs. The time variable `t` ranges over the reals and can
be interpreted as `ln(μ/μ₀)` for positive scales.

* At `y_t² = (16/9) g₃²` the prescribed Yukawa beta function vanishes.
  The historical theorem name mentions Pendleton–Ross. With the running
  `g₃²` below, the ratio `y_t²/g₃²` actually has a positive derivative
  there under the stated local hypotheses.
* The rational trajectory for `g₃²` solves the chosen one-loop equation
  off its denominator zero. For positive initial value it stays positive
  at nonnegative times and tends to zero as `t → +∞`.
* The two-loop sign test concerns a separate polynomial in `g₃` with
  coefficients `-7` and `-26`. No mixed terms enter this calculation.

These results leave the coupled Standard Model flow, its fixed points
and the derivation of the coefficients from physical D0 data open.
-/

namespace D0.GRClosure.TwoLoopSMBetaInvariants

open Filter Topology

/-! ## Yukawa polynomial at a given gauge coupling -/

/-- Prescribed top and QCD terms with coefficients `9/2` and `-8`. -/
noncomputable def betaTopYukawa (yt g3 : ℝ) : ℝ :=
  (yt / (16 * Real.pi ^ 2)) * ((9 / 2 : ℝ) * yt ^ 2 - 8 * g3 ^ 2)

/-- A sufficient condition for the Yukawa beta function to vanish.
The equality also makes sense at `g₃ = 0` where the physical ratio is undefined. -/
theorem top_yukawa_pendleton_ross_exact (yt g3 : ℝ) (hpr : yt ^ 2 = (16 / 9 : ℝ) * g3 ^ 2) :
    betaTopYukawa yt g3 = 0 := by
  unfold betaTopYukawa
  have hzero : (9 / 2 : ℝ) * yt ^ 2 - 8 * g3 ^ 2 = 0 := by rw [hpr]; ring
  rw [hzero, mul_zero]

/-- For `y_t > 0` the sign test holds for every real `g₃`. -/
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

/-! ## One-loop trajectory for the squared coupling -/

/-- Rational trajectory with input coefficient `b₃ = -7`. -/
noncomputable def qcdG3SqRun (g3sq0 t : ℝ) : ℝ :=
  g3sq0 / (1 + (7 * g3sq0 / (8 * Real.pi ^ 2)) * t)

private theorem qcdG3SqRun_hasDerivAt (g3sq0 t : ℝ)
    (hden : 1 + (7 * g3sq0 / (8 * Real.pi ^ 2)) * t ≠ 0) :
    HasDerivAt (qcdG3SqRun g3sq0)
      (-(7 / (8 * Real.pi ^ 2)) * (qcdG3SqRun g3sq0 t) ^ 2) t := by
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
  convert hinv using 1
  unfold qcdG3SqRun
  rw [hc_def]
  field_simp [hpi, hden]

/-- The specified differential equation holds wherever the denominator is nonzero. -/
theorem qcd_asymptotic_freedom_ode_exact (g3sq0 t : ℝ)
    (hden : 1 + (7 * g3sq0 / (8 * Real.pi ^ 2)) * t ≠ 0) :
    deriv (qcdG3SqRun g3sq0) t = -(7 / (8 * Real.pi ^ 2)) * (qcdG3SqRun g3sq0 t) ^ 2 := by
  exact (qcdG3SqRun_hasDerivAt g3sq0 t hden).deriv

/-- With positive initial value the trajectory is positive for all `t ≥ 0`. -/
theorem qcd_asymptotic_freedom_pos (g3sq0 t : ℝ) (hg0 : 0 < g3sq0) (ht : 0 ≤ t) :
    0 < qcdG3SqRun g3sq0 t := by
  unfold qcdG3SqRun
  have hden : 0 < 1 + (7 * g3sq0 / (8 * Real.pi ^ 2)) * t := by
    have : 0 ≤ (7 * g3sq0 / (8 * Real.pi ^ 2)) * t := by positivity
    linarith
  exact div_pos hg0 hden

/-- With positive initial value the rational trajectory tends to zero at `+∞`. -/
theorem qcd_asymptotic_freedom_tendsto_zero (g3sq0 : ℝ) (hg0 : 0 < g3sq0) :
    Tendsto (fun t : ℝ => qcdG3SqRun g3sq0 t) atTop (𝓝 0) := by
  unfold qcdG3SqRun
  have hc : 0 < 7 * g3sq0 / (8 * Real.pi ^ 2) := by positivity
  have hden_top : Tendsto (fun t : ℝ => 1 + (7 * g3sq0 / (8 * Real.pi ^ 2)) * t) atTop atTop :=
    tendsto_atTop_add_const_left atTop 1 (Tendsto.const_mul_atTop hc tendsto_id)
  exact tendsto_const_nhds.div_atTop hden_top

/-- At a zero of the Yukawa beta function on the `16/9` line, the running denominator makes the
ratio increase to first order. This requires the stated derivative of `y`
at just one time and makes no assumption about its global evolution. -/
theorem top_yukawa_ratio_deriv_pos_at_beta_zero (y : ℝ → ℝ) (g3 g3sq0 t : ℝ)
    (hg0 : 0 < g3sq0) (ht : 0 ≤ t)
    (hg : g3 ^ 2 = qcdG3SqRun g3sq0 t)
    (hy : HasDerivAt y (betaTopYukawa (y t) g3) t)
    (hzero : y t ^ 2 = (16 / 9 : ℝ) * qcdG3SqRun g3sq0 t) :
    0 < deriv (fun s => y s ^ 2 / qcdG3SqRun g3sq0 s) t := by
  have hq := qcd_asymptotic_freedom_pos g3sq0 t hg0 ht
  have hden : 1 + (7 * g3sq0 / (8 * Real.pi ^ 2)) * t ≠ 0 := by positivity
  have hb := top_yukawa_pendleton_ross_exact (y t) g3 (by rw [hg, hzero])
  rw [hb] at hy
  have hsq : HasDerivAt (fun s => y s ^ 2) 0 t := by simpa using hy.pow 2
  rw [(hsq.fun_div (qcdG3SqRun_hasDerivAt g3sq0 t hden) hq.ne').deriv]
  simp only [zero_mul, zero_sub, neg_mul, mul_neg, neg_neg, hzero]
  positivity

/-! ## Sign of a two-loop truncation and a one-loop sign reversal -/

/-- Prescribed cubic and quintic terms for `g₃`. -/
noncomputable def twoLoopBetaQCD (g3 : ℝ) : ℝ :=
  -(7 : ℝ) * g3 ^ 3 / (16 * Real.pi ^ 2) - 26 * g3 ^ 5 / (16 * Real.pi ^ 2) ^ 2

/-- This single-variable truncation is strictly negative for `g₃ > 0`
and consequently has no positive zero. -/
theorem sm_qcd_no_banks_zaks_fp (g3 : ℝ) (hg3 : 0 < g3) :
    twoLoopBetaQCD g3 < 0 := by
  unfold twoLoopBetaQCD
  have h1 : 0 < 7 * g3 ^ 3 / (16 * Real.pi ^ 2) := by positivity
  have h2 : 0 < 26 * g3 ^ 5 / (16 * Real.pi ^ 2) ^ 2 := by positivity
  have hneg : -(7 : ℝ) * g3 ^ 3 / (16 * Real.pi ^ 2) = -(7 * g3 ^ 3 / (16 * Real.pi ^ 2)) := by
    ring
  rw [hneg]
  linarith

/-- Reversing the one-loop sign makes the modified denominator vanish
at `t = 8π²/(7 g₃₀²)` for positive initial data. The identity alone
does not prove a one-sided divergence. -/
theorem wrong_sign_b3_gives_landau_pole (g3sq0 : ℝ) (hg0 : 0 < g3sq0) :
    1 - (7 * g3sq0 / (8 * Real.pi ^ 2)) * (8 * Real.pi ^ 2 / (7 * g3sq0)) = 0 := by
  have hpi : Real.pi ^ 2 ≠ 0 := ne_of_gt (sq_pos_of_pos Real.pi_pos)
  field_simp [ne_of_gt hg0, hpi]
  ring

end D0.GRClosure.TwoLoopSMBetaInvariants
