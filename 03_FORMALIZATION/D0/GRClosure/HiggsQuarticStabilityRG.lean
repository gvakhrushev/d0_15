import D0.GRClosure.SpectralActionRenormFlow
import Mathlib.Analysis.SpecialFunctions.Log.Deriv

/-!
# Track 26B: Higgs Quartic Potential, One-Loop Top–Higgs RG Flow & Vacuum Stability Boundary

Extends `D0.GRClosure.SpectralActionRenormFlow` with the **electroweak Higgs quartic sector**:

1. **Chamseddine–Connes Higgs potential & spontaneous symmetry breaking**:
   `V(φ) = λ (φ² - v²)²` with `λ > 0, v > 0`:
   - `V(φ) ≥ 0` everywhere, `V(v) = V(-v) = 0`, and `V''(v) = 8 λ v² > 0`
     (`higgs_potential_ssb_mass_exact`, computed via Mathlib `deriv`).
2. **One-loop Higgs–top beta function & exact stability fixed-point ratio**:
   `β_λ(λ, y_t) = (24 λ² + 12 λ y_t² - 6 y_t⁴) / (16 π²)`:
   - for `y_t > 0`, `β_λ = 0` at the unique positive ratio `λ / y_t² = (√5 - 1) / 4`
     (`higgs_top_zero_beta_exact`)
   - exact vacuum-stability sign dichotomy (`higgs_top_beta_sign_dichotomy`):
     for `λ > 0, y_t > 0`, `β_λ > 0 ↔ λ > ((√5 - 1)/4) y_t²`.
3. **Exact pure-scalar Landau pole trajectory**:
   `λ_run(λ₀, t) = λ₀ / (1 - (3 λ₀ / (2 π²)) t)` satisfies the exact one-loop RG ODE
   `dλ_run/dt = (3 / (2 π²)) λ_run² = β_λ(λ_run, 0)` via Mathlib `deriv`
   (`pure_scalar_rg_ode_exact`), and exhibits a Landau pole at `t_L = 2 π² / (3 λ₀)`
   (`pure_scalar_landau_pole_denom_zero`).
4. **Two sharp negative controls**:
   - `negative_quartic_unbounded_below`: for any `λ < 0` and any `c ∈ ℝ`,
     `φ ↦ λ φ⁴ + c φ²` is unbounded below.
   - `pure_top_destabilizes_quartic`: for `y_t ≠ 0`, `β_λ(0, y_t) < 0`
     (top Yukawa strictly drives the Higgs quartic negative).

Zero `sorry`, zero custom axioms.
-/

namespace D0.GRClosure.HiggsQuarticStabilityRG

open Filter Topology

/-- Spontaneous-symmetry-breaking Higgs potential `V(φ) = λ (φ² - v²)²`. -/
def higgsPotential (lam v phi : ℝ) : ℝ :=
  lam * (phi ^ 2 - v ^ 2) ^ 2

/-- **Exact SSB Minimum & Higgs Curvature Mass Relation**:
For `λ > 0, v > 0`, `V(φ) ≥ 0`, `V(±v) = 0`, `V'(v) = 0`, and `V''(v) = 8 λ v² > 0`. -/
theorem higgs_potential_ssb_mass_exact (lam v : ℝ) (hlam : 0 < lam) (_hv : 0 < v) :
    (∀ phi : ℝ, 0 ≤ higgsPotential lam v phi) ∧
    higgsPotential lam v v = 0 ∧
    higgsPotential lam v (-v) = 0 ∧
    deriv (higgsPotential lam v) v = 0 ∧
    deriv (deriv (higgsPotential lam v)) v = 8 * lam * v ^ 2 := by
  have hd1 : ∀ phi : ℝ, deriv (higgsPotential lam v) phi = 4 * lam * phi * (phi ^ 2 - v ^ 2) := by
    intro phi
    have hinner : HasDerivAt (fun x : ℝ => x ^ 2 - v ^ 2) (2 * phi) phi := by
      have hp : HasDerivAt (fun x : ℝ => x ^ 2) (2 * phi) phi := by
        simpa using hasDerivAt_pow 2 phi
      simpa using hp.fun_sub (hasDerivAt_const phi (v ^ 2))
    have hsq : HasDerivAt (fun x : ℝ => (x ^ 2 - v ^ 2) ^ 2)
        (2 * (phi ^ 2 - v ^ 2) * (2 * phi)) phi := by
      simpa [mul_assoc] using hinner.pow 2
    have h := hsq.const_mul lam
    convert h.deriv using 1
    ring
  have hd2 : deriv (deriv (higgsPotential lam v)) v = 8 * lam * v ^ 2 := by
    have heq : deriv (higgsPotential lam v) = fun x : ℝ => 4 * lam * x * (x ^ 2 - v ^ 2) :=
      funext hd1
    rw [heq]
    have h1 : HasDerivAt (fun x : ℝ => 4 * lam * x) (4 * lam) v := by
      simpa using (hasDerivAt_id v).const_mul (4 * lam)
    have h2 : HasDerivAt (fun x : ℝ => x ^ 2 - v ^ 2) (2 * v) v := by
      have hp : HasDerivAt (fun x : ℝ => x ^ 2) (2 * v) v := by
        simpa using hasDerivAt_pow 2 v
      simpa using hp.fun_sub (hasDerivAt_const v (v ^ 2))
    have h := h1.fun_mul h2
    convert h.deriv using 1
    ring
  refine ⟨fun phi => by unfold higgsPotential; positivity, ?_, ?_, ?_, hd2⟩
  · unfold higgsPotential; ring
  · unfold higgsPotential; ring
  · rw [hd1 v]; ring

/-! ## Part 2: One-Loop Higgs–Top Beta Function & Exact Stability Ratio -/

/-- One-loop Standard Model Higgs–top quartic beta function
`β_λ(λ, y_t) = (24 λ² + 12 λ y_t² - 6 y_t⁴) / (16 π²)`. -/
noncomputable def betaLambdaHT (lam yt : ℝ) : ℝ :=
  (24 * lam ^ 2 + 12 * lam * yt ^ 2 - 6 * yt ^ 4) / (16 * Real.pi ^ 2)

/-- Critical Higgs-to-top ratio `ρ_* = (√5 - 1) / 4`. -/
noncomputable def criticalRatioHT : ℝ := (Real.sqrt 5 - 1) / 4

/-- **Exact Fixed-Point Zero of `β_λ`**:
At `λ = ((√5 - 1)/4) y_t²`, the one-loop Higgs–top beta function vanishes identically. -/
theorem higgs_top_zero_beta_exact (yt : ℝ) :
    betaLambdaHT (criticalRatioHT * yt ^ 2) yt = 0 := by
  unfold betaLambdaHT criticalRatioHT
  have hs : Real.sqrt 5 ^ 2 = 5 := Real.sq_sqrt (by norm_num)
  have hnum :
      24 * ((Real.sqrt 5 - 1) / 4 * yt ^ 2) ^ 2 +
      12 * ((Real.sqrt 5 - 1) / 4 * yt ^ 2) * yt ^ 2 -
      6 * yt ^ 4 = 0 := by
    ring_nf
    rw [hs]
    ring
  rw [hnum, zero_div]

/-- **Exact Vacuum-Stability Sign Dichotomy**:
For `λ > 0` and `y_t > 0`, `β_λ(λ, y_t) > 0 ↔ λ > ((√5 - 1)/4) y_t²`. -/
theorem higgs_top_beta_sign_dichotomy (lam yt : ℝ) (hlam : 0 < lam) (hyt : 0 < yt) :
    0 < betaLambdaHT lam yt ↔ criticalRatioHT * yt ^ 2 < lam := by
  unfold betaLambdaHT criticalRatioHT
  have hpi : 0 < 16 * Real.pi ^ 2 := by positivity
  rw [div_pos_iff_of_pos_right hpi]
  set s := Real.sqrt 5
  have hs_pos : 0 < s := Real.sqrt_pos.mpr (by norm_num)
  have hs_sq : s ^ 2 = 5 := Real.sq_sqrt (by norm_num)
  have hfac :
      24 * lam ^ 2 + 12 * lam * yt ^ 2 - 6 * yt ^ 4 =
      24 * (lam - (s - 1) / 4 * yt ^ 2) * (lam + (s + 1) / 4 * yt ^ 2) := by
    ring_nf
    rw [hs_sq]
    ring
  rw [hfac]
  have hpos_factor : 0 < lam + (s + 1) / 4 * yt ^ 2 := by positivity
  constructor
  · intro h
    nlinarith [hpos_factor]
  · intro h
    have : 0 < lam - (s - 1) / 4 * yt ^ 2 := by linarith
    positivity

/-! ## Part 3: Exact Pure-Scalar Landau Pole Solution -/

/-- Exact one-loop pure-scalar Higgs quartic trajectory (`t = ln(μ / μ₀)`). -/
noncomputable def pureScalarRun (lam0 t : ℝ) : ℝ :=
  lam0 / (1 - (3 * lam0 / (2 * Real.pi ^ 2)) * t)

/-- **Exact One-Loop RG ODE Verification**:
`d/dt (pureScalarRun lam0 t) = β_λ(pureScalarRun lam0 t, 0)` wherever the denominator is nonzero. -/
theorem pure_scalar_rg_ode_exact (lam0 t : ℝ)
    (hden : 1 - (3 * lam0 / (2 * Real.pi ^ 2)) * t ≠ 0) :
    deriv (pureScalarRun lam0) t = betaLambdaHT (pureScalarRun lam0 t) 0 := by
  have hpi : Real.pi ^ 2 ≠ 0 := ne_of_gt (sq_pos_of_pos Real.pi_pos)
  set c := 3 * lam0 / (2 * Real.pi ^ 2) with hc_def
  have hlin : HasDerivAt (fun x : ℝ => 1 - c * x) (-c) t := by
    have h1 : HasDerivAt (fun x : ℝ => c * x) c t := by
      simpa using (hasDerivAt_id t).const_mul c
    simpa using (hasDerivAt_const t (1 : ℝ)).fun_sub h1
  have hfun : pureScalarRun lam0 = fun x : ℝ => lam0 * (1 - c * x)⁻¹ := by
    ext x; unfold pureScalarRun; simp [div_eq_mul_inv, hc_def]
  have hinv : HasDerivAt (pureScalarRun lam0) (lam0 * (c / (1 - c * t) ^ 2)) t := by
    rw [hfun]
    have h := (hlin.inv hden).const_mul lam0
    convert h using 1
    ring
  rw [hinv.deriv]
  unfold betaLambdaHT pureScalarRun
  rw [hc_def]
  field_simp [hpi, hden]
  ring

/-- The pure-scalar trajectory denominator vanishes identically at the Landau pole
`t_L = 2 π² / (3 λ₀)`. -/
theorem pure_scalar_landau_pole_denom_zero (lam0 : ℝ) (hlam0 : 0 < lam0) :
    1 - (3 * lam0 / (2 * Real.pi ^ 2)) * (2 * Real.pi ^ 2 / (3 * lam0)) = 0 := by
  have hpi : Real.pi ^ 2 ≠ 0 := ne_of_gt (sq_pos_of_pos Real.pi_pos)
  field_simp [ne_of_gt hlam0, hpi]
  ring

/-! ## Part 4: Sharp Negative Controls -/

/-- **Negative Control 1**: Any negative quartic coupling `λ < 0` renders `λ φ⁴ + c φ²`
unbounded below for every quadratic mass term `c ∈ ℝ`. -/
theorem negative_quartic_unbounded_below (lam c B : ℝ) (hlam : lam < 0) :
    ∃ phi : ℝ, lam * phi ^ 4 + c * phi ^ 2 < B := by
  set a := -lam
  have ha : 0 < a := by linarith
  set u := max 1 (max (3 * |c| / a) (3 * |B| / a))
  have hu1 : 1 ≤ u := le_max_left _ _
  have hu_pos : 0 < u := by linarith
  have huc : 3 * |c| / a ≤ u := le_trans (le_max_left _ _) (le_max_right _ _)
  have huB : 3 * |B| / a ≤ u := le_trans (le_max_right _ _) (le_max_right _ _)
  have hcu : 3 * |c| ≤ a * u := by rw [div_le_iff₀ ha] at huc; linarith
  have hBu : 3 * |B| ≤ a * u := by rw [div_le_iff₀ ha] at huB; linarith
  refine ⟨Real.sqrt u, ?_⟩
  have hsq : Real.sqrt u ^ 2 = u := Real.sq_sqrt (le_of_lt hu_pos)
  have h4 : Real.sqrt u ^ 4 = u ^ 2 := by
    calc Real.sqrt u ^ 4 = (Real.sqrt u ^ 2) ^ 2 := by ring
      _ = u ^ 2 := by rw [hsq]
  rw [h4, hsq]
  have hc_bound : c * u ≤ |c| * u := mul_le_mul_of_nonneg_right (le_abs_self c) (le_of_lt hu_pos)
  have hB_bound : -|B| ≤ B := neg_abs_le B
  have h1 : 3 * |c| * u ≤ a * u ^ 2 := by
    have := mul_le_mul_of_nonneg_right hcu (le_of_lt hu_pos)
    linarith
  have h2 : 3 * |B| ≤ a * u ^ 2 := by
    have hu_sq : u ≤ u ^ 2 := by nlinarith [hu1]
    have : a * u ≤ a * u ^ 2 := mul_le_mul_of_nonneg_left hu_sq (le_of_lt ha)
    linarith
  have hlam_eq : lam * u ^ 2 = -(a * u ^ 2) := by rw [show a = -lam from rfl]; ring
  rw [hlam_eq]
  have hpos_au2 : 0 < a * u ^ 2 := by positivity
  linarith [hc_bound, hB_bound, h1, h2, hpos_au2, abs_nonneg B]

/-- **Negative Control 2**: At `λ = 0`, any nonzero top Yukawa coupling strictly drives
`β_λ < 0` (destabilizing the Higgs quartic potential). -/
theorem pure_top_destabilizes_quartic (yt : ℝ) (hyt : yt ≠ 0) :
    betaLambdaHT 0 yt < 0 := by
  unfold betaLambdaHT
  have hyt4 : 0 < yt ^ 4 := by
    have : 0 < yt ^ 2 := sq_pos_of_ne_zero hyt
    nlinarith
  have hpi : 0 < 16 * Real.pi ^ 2 := by positivity
  have hnum : 24 * (0 : ℝ) ^ 2 + 12 * 0 * yt ^ 2 - 6 * yt ^ 4 < 0 := by linarith
  exact div_neg_of_neg_of_pos hnum hpi

end D0.GRClosure.HiggsQuarticStabilityRG
