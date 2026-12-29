import D0.GRClosure.SpectralActionRenormFlow
import Mathlib.Analysis.Calculus.Deriv.Inv
import Mathlib.Analysis.Calculus.Deriv.Pow

/-!
# Track 26B. A real quartic and a prescribed beta function

Research draft. The scalar potential, the coefficients of a two-variable
beta function and a rational trajectory are inputs. The first calculation
locates two minima and evaluates derivatives with respect to a real field.
Interpreting the second derivative as a particle mass squared would require
a kinetic normalization and a physical field identification.

The remaining calculations concern the supplied beta function. They give
a zero and a test for positivity at fixed `y_t`. Only the `y_t = 0` slice
is used to verify a differential equation for the rational trajectory.
Here `t` is a real variable conventionally read as `ln(μ/μ₀)` for positive
scales, with the opposite orientation to the parameter in Track 25.

A common physical normalization of the quartic and running parameters,
a coupled flow for the other couplings, vacuum stability along that flow
and a derivation from D0 data remain open here.
-/

namespace D0.GRClosure.HiggsQuarticStabilityRG

/-! ## Minima and derivatives of a one-variable potential -/

/-- Prescribed quartic `V(φ) = λ (φ² - v²)²`. -/
def higgsPotential (lam v phi : ℝ) : ℝ :=
  lam * (phi ^ 2 - v ^ 2) ^ 2

/-- The potential is nonnegative and vanishes at `±v`. Its first and
second derivatives at `v` are `0` and `8 λ v²`. Positivity of `v` makes the two
minima distinct and is unnecessary for the identities themselves. -/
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

/-! ## A zero and a positivity test at fixed Yukawa parameter -/

/-- Prescribed Higgs–top truncation with numerator coefficients `24, 12, -6`
and denominator `16π²`. No gauge terms or evolution law for `y_t` enter. -/
noncomputable def betaLambdaHT (lam yt : ℝ) : ℝ :=
  (24 * lam ^ 2 + 12 * lam * yt ^ 2 - 6 * yt ^ 4) / (16 * Real.pi ^ 2)

/-- Coefficient of `y_t²` at the nonnegative root. -/
noncomputable def criticalRatioHT : ℝ := (Real.sqrt 5 - 1) / 4

private theorem betaLambdaHT_factored (lam yt : ℝ) :
    betaLambdaHT lam yt =
      24 * (lam - criticalRatioHT * yt ^ 2) * (lam + (Real.sqrt 5 + 1) / 4 * yt ^ 2) /
        (16 * Real.pi ^ 2) := by
  unfold betaLambdaHT criticalRatioHT
  congr 1
  ring_nf
  rw [Real.sq_sqrt (by norm_num : (0 : ℝ) ≤ 5)]
  ring

/-- Substituting `λ = ((√5 - 1)/4) y_t²` gives a zero for every real `y_t`. -/
theorem higgs_top_zero_beta_exact (yt : ℝ) :
    betaLambdaHT (criticalRatioHT * yt ^ 2) yt = 0 := by
  rw [betaLambdaHT_factored]
  simp

/-- For positive inputs the sign test is pointwise. The threshold marks
where the prescribed beta function becomes strictly positive. -/
theorem higgs_top_beta_sign_dichotomy (lam yt : ℝ) (hlam : 0 < lam) (hyt : 0 < yt) :
    0 < betaLambdaHT lam yt ↔ criticalRatioHT * yt ^ 2 < lam := by
  have hpi : 0 < 16 * Real.pi ^ 2 := by positivity
  have hfactor : 0 < lam + (Real.sqrt 5 + 1) / 4 * yt ^ 2 :=
    add_pos hlam (mul_pos (by positivity) (pow_pos hyt 2))
  rw [betaLambdaHT_factored, div_pos_iff_of_pos_right hpi,
    mul_pos_iff_of_pos_right hfactor, mul_pos_iff_of_pos_left (by norm_num : (0 : ℝ) < 24),
    sub_pos]

/-! ## The scalar equation with `y_t = 0` -/

/-- Candidate trajectory with initial value `λ₀`. Its interpretation as a
solution is restricted to points with nonzero denominator. -/
noncomputable def pureScalarRun (lam0 t : ℝ) : ℝ :=
  lam0 / (1 - (3 * lam0 / (2 * Real.pi ^ 2)) * t)

/-- The derivative of the rational expression equals the supplied beta
function at `y_t = 0` wherever the denominator is nonzero. -/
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

/-- For positive `λ₀` the denominator vanishes at `t = 2π²/(3λ₀)`.
Lean defines division by zero to give zero. This identity alone gives
no one-sided divergence result for the trajectory. -/
theorem pure_scalar_landau_pole_denom_zero (lam0 : ℝ) (hlam0 : 0 < lam0) :
    1 - (3 * lam0 / (2 * Real.pi ^ 2)) * (2 * Real.pi ^ 2 / (3 * lam0)) = 0 := by
  have hpi : Real.pi ^ 2 ≠ 0 := ne_of_gt (sq_pos_of_pos Real.pi_pos)
  field_simp [ne_of_gt hlam0, hpi]
  ring

/-! ## Negative controls -/

/-- A negative leading coefficient makes `λ φ⁴ + c φ²` unbounded below
for every real quadratic coefficient `c`. -/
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

/-- At `λ = 0` the prescribed beta function is strictly negative for
nonzero `y_t`. Whether a physical trajectory reaches zero is a separate question. -/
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
