import D0.GRClosure.CurvedSpectralActionA4

/-!
# Curvature polynomials and a prescribed scaling law

Research draft. The scalar curvature and volume are supplied by the sphere
model. The two squared contractions are given explicitly below. The first
calculation evaluates a normalized density using these formulas. It does
not construct the tensors or identify a topological Euler characteristic.

The second calculation compares the constant defined as `a4S4` with the
value of a chosen curvature polynomial. The small-time limit for the
specified series is proved separately in `dirac_S4_seeley_dewitt_a4`.

Finally a real number `F2`, its coefficient and its power of the scale
are inputs. The dimension test concerns this scaling law alone. Deriving
it from a field, a trace and a volume measure requires further data.
-/

namespace D0.GRClosure.SpectralActionGaugeCurvature

open D0.GRClosure.SeeleyDeWittCurvature D0.GRClosure.CurvedSpectralAction
  D0.GRClosure.CurvedSpectralActionA4

/-! ## Curvature contractions at a supplied radius -/

/-- Prescribed squared Ricci contraction for the round sphere model. -/
noncomputable def ricciSqS4 (r : ℝ) : ℝ := 36 / r ^ 4

/-- Prescribed squared Riemann contraction for the same model. -/
noncomputable def riemannSqS4 (r : ℝ) : ℝ := 24 / r ^ 4

/-- 4D Weyl squared curvature invariant `C² = Riem² - 2 Ric² + (1/3) R²`. -/
noncomputable def weylSq (riem2 ric2 R : ℝ) : ℝ :=
  riem2 - 2 * ric2 + (1 / 3 : ℝ) * R ^ 2

/-- 4D Euler–Gauss–Bonnet density `ℰ = Riem² - 4 Ric² + R²`. -/
noncomputable def eulerDensity (riem2 ric2 R : ℝ) : ℝ :=
  riem2 - 4 * ric2 + R ^ 2

/-- The Weyl polynomial vanishes at the prescribed values. -/
theorem weylSqS4_zero (r : ℝ) (hr : r ≠ 0) :
    weylSq (riemannSqS4 r) (ricciSqS4 r) (scalarCurvatureS4 r) = 0 := by
  unfold weylSq riemannSqS4 ricciSqS4 scalarCurvatureS4
  field_simp [hr]
  ring

/-- The Euler density polynomial evaluates to `24 / r⁴`. -/
theorem eulerDensityS4_eq (r : ℝ) (hr : r ≠ 0) :
    eulerDensity (riemannSqS4 r) (ricciSqS4 r) (scalarCurvatureS4 r) = 24 / r ^ 4 := by
  unfold eulerDensity riemannSqS4 ricciSqS4 scalarCurvatureS4
  field_simp [hr]
  ring

/-- At positive radius the normalized product of density and volume equals two. -/
theorem chern_gauss_bonnet_S4 (r : ℝ) (hr : 0 < r) :
    (1 / (32 * Real.pi ^ 2)) *
      eulerDensity (riemannSqS4 r) (ricciSqS4 r) (scalarCurvatureS4 r) *
      volumeS4 r = 2 := by
  have hrne : r ≠ 0 := ne_of_gt hr
  have hpi : Real.pi ≠ 0 := ne_of_gt Real.pi_pos
  rw [eulerDensityS4_eq r hrne]
  unfold volumeS4
  field_simp [hrne, hpi]
  ring

/-! ## Comparison with the coefficient of the given series -/

/-- The 4D Dirac Gilkey integrand (for `D² = -(∇² + E)` with `E = -R/4`, `tr(I) = 4`,
and spin curvature `tr(Ω_{μν}Ω^{μν}) = -(1/2) Riem²`). -/
noncomputable def gilkeyDiracIntegrand (riem2 ric2 R : ℝ) : ℝ :=
  let E := -R / 4
  let grav := 4 * (5 * R ^ 2 - 2 * ric2 + 2 * riem2 + 60 * R * E + 180 * E ^ 2)
  let spin := 30 * (-(1 / 2 : ℝ) * riem2)
  grav + spin

/-- The identity holds for arbitrary scalar inputs. -/
theorem gilkey_dirac_integrand_polynomial (riem2 ric2 R : ℝ) :
    gilkeyDiracIntegrand riem2 ric2 R =
      11 * eulerDensity riem2 ric2 R - 18 * weylSq riem2 ric2 R := by
  unfold gilkeyDiracIntegrand eulerDensity weylSq
  ring

/-- The original signature is retained for callers supplying the Einstein
relation. The preceding identity does not need this restriction. -/
theorem gilkey_dirac_integrand_eq_euler_weyl (riem2 ric2 R : ℝ)
    (heinstein : ric2 = R ^ 2 / 4) :
    gilkeyDiracIntegrand riem2 ric2 R =
      11 * eulerDensity riem2 ric2 R - 18 * weylSq riem2 ric2 R := by
  rw [heinstein]
  exact gilkey_dirac_integrand_polynomial _ _ _

/-- The supplied scalar and Ricci formulas obey the stated relation. -/
lemma S4_satisfies_einstein_inv (r : ℝ) (hr : r ≠ 0) :
    ricciSqS4 r = (scalarCurvatureS4 r) ^ 2 / 4 := by
  unfold ricciSqS4 scalarCurvatureS4
  field_simp [hr]
  ring

/-- The curvature polynomial evaluates to `264 / r⁴`. -/
theorem gilkeyDiracIntegrandS4_eq (r : ℝ) (hr : r ≠ 0) :
    gilkeyDiracIntegrand (riemannSqS4 r) (ricciSqS4 r) (scalarCurvatureS4 r) = 264 / r ^ 4 := by
  rw [gilkey_dirac_integrand_polynomial,
      eulerDensityS4_eq r hr, weylSqS4_zero r hr]
  ring

/-- Two expressions for the same numerical coefficient, using the sphere
volume and the normalized density. The proof only uses the definition
of `a4S4` and the preceding polynomial identities. -/
theorem a4S4_eq_gilkey_gauss_bonnet (r : ℝ) (hr : 0 < r) :
    a4S4 = (volumeS4 r / 360) *
        gilkeyDiracIntegrand (riemannSqS4 r) (ricciSqS4 r) (scalarCurvatureS4 r) ∧
    a4S4 = (11 / 360 : ℝ) * (32 * Real.pi ^ 2 *
        ((1 / (32 * Real.pi ^ 2)) *
          eulerDensity (riemannSqS4 r) (ricciSqS4 r) (scalarCurvatureS4 r) *
          volumeS4 r)) := by
  have hrne : r ≠ 0 := ne_of_gt hr
  constructor
  · rw [gilkeyDiracIntegrandS4_eq r hrne]
    unfold a4S4 volumeS4
    field_simp [hrne]
    ring
  · rw [chern_gauss_bonnet_S4 r hr]
    unfold a4S4
    ring

/-! ## Adding and rescaling one scalar contribution -/

/-- Add the term `F2 / 12` by definition. No sign condition on `F2`
is needed to define the sum. -/
noncomputable def a4ProductWithGauge (r : ℝ) (μ : Fin 16 → ℝ) (F2 : ℝ) : ℝ :=
  a4Product r μ + (1 / 12 : ℝ) * F2

/-- A strictly positive input increases the coefficient. -/
theorem a4_ym_term_strictly_pos (r : ℝ) (μ : Fin 16 → ℝ) (F2 : ℝ) (hF : 0 < F2) :
    a4Product r μ < a4ProductWithGauge r μ F2 := by
  unfold a4ProductWithGauge
  linarith

/-- Expansion into a constant, two finite spectral moments and the supplied
scalar term. The equality follows from the product formula and arithmetic. -/
theorem a4ProductWithGauge_four_sector_decomp (r : ℝ) (_hr : 0 < r)
    (μ : Fin 16 → ℝ) (F2 : ℝ) :
    a4ProductWithGauge r μ F2 =
      16 * ((11 / 360 : ℝ) * (32 * Real.pi ^ 2 * 2)) +
      (1 / 3 : ℝ) * scalarCurvatureS4 r * volumeS4 r * fiberTraceSq μ +
      2 * volumeS4 r * fiberTracePow4 μ +
      (1 / 12 : ℝ) * F2 := by
  unfold a4ProductWithGauge
  rw [a4Product_decomposition]
  ring

/-- Prescribed transformation of the scalar term under constant rescaling. -/
noncomputable def ymScaledAction (D : ℕ) (lam F2 : ℝ) : ℝ :=
  lam ^ ((D : ℤ) - 4) * ((1 / 12 : ℝ) * F2)

/-- At a positive scale different from one and a nonzero scalar input,
the prescribed factor leaves the term unchanged exactly in dimension four.
The cases `lam = 1` and `F2 = 0` give equality in any dimension. -/
theorem ym_spectral_action_scale_invariant_iff_D4 (D : ℕ) (lam F2 : ℝ)
    (hlam_pos : 0 < lam) (hlam_ne_one : lam ≠ 1) (hF : F2 ≠ 0) :
    ymScaledAction D lam F2 = (1 / 12 : ℝ) * F2 ↔ D = 4 := by
  unfold ymScaledAction
  have hc : (1 / 12 : ℝ) * F2 ≠ 0 := mul_ne_zero (by norm_num) hF
  constructor
  · intro h
    have hpow : lam ^ ((D : ℤ) - 4) = 1 := by
      have : lam ^ ((D : ℤ) - 4) * ((1 / 12 : ℝ) * F2) = 1 * ((1 / 12 : ℝ) * F2) := by
        simpa using h
      exact mul_right_cancel₀ hc this
    by_contra hne
    have hz : (D : ℤ) - 4 ≠ 0 := by omega
    rcases lt_or_gt_of_ne hlam_ne_one with hlt | hgt
    · rcases lt_or_gt_of_ne hz with hzn | hzp
      · have h1 : 1 < (lam⁻¹) ^ (-((D : ℤ) - 4)) := by
          exact one_lt_zpow₀ ((one_lt_inv₀ hlam_pos).mpr hlt) (by omega)
        rw [inv_zpow, zpow_neg, inv_inv] at h1
        linarith
      · have h1 : 1 < (lam⁻¹) ^ ((D : ℤ) - 4) := by
          exact one_lt_zpow₀ ((one_lt_inv₀ hlam_pos).mpr hlt) hzp
        rw [inv_zpow, hpow] at h1
        norm_num at h1
    · rcases lt_or_gt_of_ne hz with hzn | hzp
      · have h1 : 1 < lam ^ (-((D : ℤ) - 4)) := one_lt_zpow₀ hgt (by omega)
        rw [zpow_neg, hpow] at h1
        norm_num at h1
      · have h1 : 1 < lam ^ ((D : ℤ) - 4) := one_lt_zpow₀ hgt hzp
        linarith
  · intro hD
    subst hD
    norm_num

end D0.GRClosure.SpectralActionGaugeCurvature
