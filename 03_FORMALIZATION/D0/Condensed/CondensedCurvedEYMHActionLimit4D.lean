import D0.Spectral.KreinEinsteinYangMillsHiggsUnified
import D0.Condensed.CurvedLiquidRiemannHaar4D
import Mathlib.Tactic

/-!
# Condensed 4D Curved Einstein–Yang–Mills–Higgs Spectral Action Continuum Limit

Unifies `D0.Spectral.KreinEinsteinYangMillsHiggsUnified` and
`D0.Condensed.CurvedLiquidRiemannHaar4D` directly — proving that the **full 4D curved
Einstein–Yang–Mills–Higgs spectral action**
`S_EYMH = ∫_{[0,1]^4} L_EYMH(x) √|det g(x)| dx`
is the sharp `O(1/N)` continuum limit of discrete 4D liquid sums over `(Fin N)^4`,
with exact constants derived directly from the regularity of the physical fields `(R, F, v, φ)`:

1. **Field-Level Regularity ⇒ Exact Action Density Bounds (`eymhShifted_bounds`)**:
   If on `[0, 1]^4` the scalar curvature `R(x)`, the 6 gauge field components `F_{μ<ν}(x)`,
   the 4 Higgs gradient components `v_μ(x)`, and the Higgs field `φ(x)` are bounded and
   coordinatewise Lipschitz, then the shifted Euclidean EYMH density
   `L_EYMH^E,sh(x)` is globally bounded and coordinatewise Lipschitz with **explicit
   closed-form constants** `M_act` and `L_act` derived from `(κ_G, Λ, λ, μ, M_R, L_R, M_F, L_F, M_v, L_v, M_φ, L_φ)`.
2. **Discrete-to-Continuum 4D Curved EYMH Action Convergence (`curvedEYMHAction_error_le`)**:
   `|S_EYMH,N - S_EYMH| ≤ 2 * (M_w * L_act + M_act * L_w) / N`,
   and `Tendsto (curvedEYMHActionDiscrete ...) atTop (nhds (curvedEYMHActionContinuum ...))`.
3. **Global Nonnegativity (Both Discrete and Continuum)**:
   Under `κ_G ≥ 0`, `R(x) ≥ 2 Λ`, `λ > 0`, `μ > 0`, and `w(x) ≥ 0`:
   `0 ≤ S_EYMH,N` for every `N ≥ 1` and `0 ≤ S_EYMH` in the continuum limit.
4. **Condensed `LightProfinite.{0}` `[EffectiveEpi]` 4D Action Descent**:
   Any two-verifier-reproducible observable tracking the discrete 4D curved EYMH action
   within `δ` descends uniquely to `g_T : C(T, ℝ)` obeying
   `|g_T (π_cov s) - S_EYMH| ≤ δ + 2 * (M_w * L_act + M_act * L_w) / N`.
-/

namespace D0.Condensed.CondensedCurvedEYMHActionLimit4D

open Filter Topology MeasureTheory
open D0.Spectral.AlmostCommutativeKreinHiggsAction
open D0.Spectral.KreinEinsteinYangMillsHiggsUnified
open D0.Condensed.LiquidHaarContinuumLimit
open D0.Condensed.LiquidHaarContinuumLimit4D
open D0.Condensed.CurvedLiquidRiemannHaar4D

/-! ## Part 1: 4D Field-Level Algebra for Boundedness & Coordinatewise Lipschitz Regularity -/

abbrev Field4D := ℝ → ℝ → ℝ → ℝ → ℝ

lemma coordBounded4D_const (c : ℝ) : CoordBounded4D (fun _ _ _ _ => c) |c| where
  hM := abs_nonneg c
  bound := fun _ _ _ _ => le_rfl

lemma coordLipschitz4D_const (c : ℝ) : CoordLipschitz4D (fun _ _ _ _ => c) 0 where
  hL := le_rfl
  lip0 := fun _ _ _ _ _ => by simp
  lip1 := fun _ _ _ _ _ => by simp
  lip2 := fun _ _ _ _ _ => by simp
  lip3 := fun _ _ _ _ _ => by simp

lemma coordBounded4D_add {f g : Field4D} {Mf Mg : ℝ}
    (hf : CoordBounded4D f Mf) (hg : CoordBounded4D g Mg) :
    CoordBounded4D (fun a b c d => f a b c d + g a b c d) (Mf + Mg) where
  hM := add_nonneg hf.hM hg.hM
  bound := fun a b c d =>
    le_trans (abs_add_le _ _) (add_le_add (hf.bound a b c d) (hg.bound a b c d))

lemma coordLipschitz4D_add {f g : Field4D} {Lf Lg : ℝ}
    (hf : CoordLipschitz4D f Lf) (hg : CoordLipschitz4D g Lg) :
    CoordLipschitz4D (fun a b c d => f a b c d + g a b c d) (Lf + Lg) where
  hL := add_nonneg hf.hL hg.hL
  lip0 := fun x y b c d => by
    have heq : (f x b c d + g x b c d) - (f y b c d + g y b c d) =
        (f x b c d - f y b c d) + (g x b c d - g y b c d) := by ring
    rw [heq]; linarith [abs_add_le (f x b c d - f y b c d) (g x b c d - g y b c d),
      hf.lip0 x y b c d, hg.lip0 x y b c d]
  lip1 := fun a x y c d => by
    have heq : (f a x c d + g a x c d) - (f a y c d + g a y c d) =
        (f a x c d - f a y c d) + (g a x c d - g a y c d) := by ring
    rw [heq]; linarith [abs_add_le (f a x c d - f a y c d) (g a x c d - g a y c d),
      hf.lip1 a x y c d, hg.lip1 a x y c d]
  lip2 := fun a b x y d => by
    have heq : (f a b x d + g a b x d) - (f a b y d + g a b y d) =
        (f a b x d - f a b y d) + (g a b x d - g a b y d) := by ring
    rw [heq]; linarith [abs_add_le (f a b x d - f a b y d) (g a b x d - g a b y d),
      hf.lip2 a b x y d, hg.lip2 a b x y d]
  lip3 := fun a b c x y => by
    have heq : (f a b c x + g a b c x) - (f a b c y + g a b c y) =
        (f a b c x - f a b c y) + (g a b c x - g a b c y) := by ring
    rw [heq]; linarith [abs_add_le (f a b c x - f a b c y) (g a b c x - g a b c y),
      hf.lip3 a b c x y, hg.lip3 a b c x y]

lemma coordBounded4D_mul {f g : Field4D} {Mf Mg : ℝ}
    (hf : CoordBounded4D f Mf) (hg : CoordBounded4D g Mg) :
    CoordBounded4D (mul4D f g) (Mf * Mg) where
  hM := mul_nonneg hf.hM hg.hM
  bound := fun a b c d => by
    change |f a b c d * g a b c d| ≤ Mf * Mg
    rw [abs_mul]
    exact mul_le_mul (hf.bound a b c d) (hg.bound a b c d) (abs_nonneg _) hf.hM

lemma coordBounded4D_sq {f : Field4D} {Mf : ℝ} (hf : CoordBounded4D f Mf) :
    CoordBounded4D (fun a b c d => f a b c d ^ 2) (Mf ^ 2) where
  hM := sq_nonneg Mf
  bound := fun a b c d => by
    rw [show f a b c d ^ 2 = f a b c d * f a b c d by ring,
        show Mf ^ 2 = Mf * Mf by ring]
    exact (coordBounded4D_mul hf hf).bound a b c d

lemma coordLipschitz4D_sq {f : Field4D} {Mf Lf : ℝ}
    (hbf : CoordBounded4D f Mf) (hlf : CoordLipschitz4D f Lf) :
    CoordLipschitz4D (fun a b c d => f a b c d ^ 2) (2 * Mf * Lf) := by
  have h := coordLipschitz4D_mul hbf hbf hlf hlf
  have heq : mul4D f f = fun a b c d => f a b c d ^ 2 := by
    ext a b c d; change f a b c d * f a b c d = f a b c d ^ 2; ring
  have hL : Mf * Lf + Mf * Lf = 2 * Mf * Lf := by ring
  rw [heq, hL] at h
  exact h

lemma coordBounded4D_const_mul {f : Field4D} {Mf : ℝ} (c : ℝ)
    (hf : CoordBounded4D f Mf) :
    CoordBounded4D (fun a b x d => c * f a b x d) (|c| * Mf) :=
  coordBounded4D_mul (coordBounded4D_const c) hf

lemma coordLipschitz4D_const_mul {f : Field4D} {Lf : ℝ} (c : ℝ)
    (hf : CoordLipschitz4D f Lf) :
    CoordLipschitz4D (fun a b x d => c * f a b x d) (|c| * Lf) where
  hL := mul_nonneg (abs_nonneg c) hf.hL
  lip0 := fun x y b c' d => by
    rw [← mul_sub, abs_mul]
    have h := mul_le_mul_of_nonneg_left (hf.lip0 x y b c' d) (abs_nonneg c)
    linarith
  lip1 := fun a x y c' d => by
    rw [← mul_sub, abs_mul]
    have h := mul_le_mul_of_nonneg_left (hf.lip1 a x y c' d) (abs_nonneg c)
    linarith
  lip2 := fun a b x y d => by
    rw [← mul_sub, abs_mul]
    have h := mul_le_mul_of_nonneg_left (hf.lip2 a b x y d) (abs_nonneg c)
    linarith
  lip3 := fun a b c' x y => by
    rw [← mul_sub, abs_mul]
    have h := mul_le_mul_of_nonneg_left (hf.lip3 a b c' x y) (abs_nonneg c)
    linarith

/-! ## Part 2: 4D Curved EYMH Spectral Action Field Bundle & Explicit Action Regularity -/

/-- A regular 4D classical field configuration `(R, F, v, φ)` over `[0, 1]^4`
    with explicit supremum and coordinatewise Lipschitz bounds. -/
structure EYMHFieldConfig4D (κ_G Λ lam mu : ℝ) where
  R : Field4D
  F : Fin 4 → Fin 4 → Field4D
  v : Fin 4 → Field4D
  phi : Field4D
  MR : ℝ
  LR : ℝ
  MF : ℝ
  LF : ℝ
  Mv : ℝ
  Lv : ℝ
  Mphi : ℝ
  Lphi : ℝ
  hR_b : CoordBounded4D R MR
  hR_l : CoordLipschitz4D R LR
  hF_b : ∀ μ ν, CoordBounded4D (F μ ν) MF
  hF_l : ∀ μ ν, CoordLipschitz4D (F μ ν) LF
  hv_b : ∀ μ, CoordBounded4D (v μ) Mv
  hv_l : ∀ μ, CoordLipschitz4D (v μ) Lv
  hphi_b : CoordBounded4D phi Mphi
  hphi_l : CoordLipschitz4D phi Lphi

/-- Pointwise shifted Euclidean EYMH density evaluated directly via `eymhEuclideanDensityShifted`. -/
noncomputable def eymhDensityField4D {κ_G Λ lam mu : ℝ}
    (cfg : EYMHFieldConfig4D κ_G Λ lam mu) : Field4D :=
  fun x₀ x₁ x₂ x₃ =>
    eymhEuclideanDensityShifted κ_G (cfg.R x₀ x₁ x₂ x₃) Λ lam mu
      (fun μ ν => cfg.F μ ν x₀ x₁ x₂ x₃)
      (fun μ => cfg.v μ x₀ x₁ x₂ x₃)
      (cfg.phi x₀ x₁ x₂ x₃)

/-- Closed-form polynomial formula for `eymhDensityField4D` (from Krein trace theorems). -/
theorem eymhDensityField4D_eq {κ_G Λ lam mu : ℝ}
    (cfg : EYMHFieldConfig4D κ_G Λ lam mu) (x₀ x₁ x₂ x₃ : ℝ) :
    eymhDensityField4D cfg x₀ x₁ x₂ x₃ =
      κ_G * (cfg.R x₀ x₁ x₂ x₃ - 2 * Λ) +
      (cfg.F 0 1 x₀ x₁ x₂ x₃ ^ 2 + cfg.F 0 2 x₀ x₁ x₂ x₃ ^ 2 + cfg.F 0 3 x₀ x₁ x₂ x₃ ^ 2 +
       cfg.F 1 2 x₀ x₁ x₂ x₃ ^ 2 + cfg.F 1 3 x₀ x₁ x₂ x₃ ^ 2 + cfg.F 2 3 x₀ x₁ x₂ x₃ ^ 2) +
      (cfg.v 0 x₀ x₁ x₂ x₃ ^ 2 + cfg.v 1 x₀ x₁ x₂ x₃ ^ 2 +
       cfg.v 2 x₀ x₁ x₂ x₃ ^ 2 + cfg.v 3 x₀ x₁ x₂ x₃ ^ 2) +
      (lam * (cfg.phi x₀ x₁ x₂ x₃ ^ 2) ^ 2 + (-(mu ^ 2)) * cfg.phi x₀ x₁ x₂ x₃ ^ 2 +
       mu ^ 4 / (4 * lam)) := by
  unfold eymhDensityField4D eymhEuclideanDensityShifted higgsPotential
  rw [D0.Spectral.KreinYangMillsCurvatureAction.trace_omegaE_hermitian_sq,
      trace_higgsGradE_hermitian_sq]
  have h1 : ((4 : ℂ) * ((cfg.F 0 1 x₀ x₁ x₂ x₃ : ℂ) ^ 2 + (cfg.F 0 2 x₀ x₁ x₂ x₃ : ℂ) ^ 2 +
        (cfg.F 0 3 x₀ x₁ x₂ x₃ : ℂ) ^ 2 + (cfg.F 1 2 x₀ x₁ x₂ x₃ : ℂ) ^ 2 +
        (cfg.F 1 3 x₀ x₁ x₂ x₃ : ℂ) ^ 2 + (cfg.F 2 3 x₀ x₁ x₂ x₃ : ℂ) ^ 2)).re =
      4 * (cfg.F 0 1 x₀ x₁ x₂ x₃ ^ 2 + cfg.F 0 2 x₀ x₁ x₂ x₃ ^ 2 +
        cfg.F 0 3 x₀ x₁ x₂ x₃ ^ 2 + cfg.F 1 2 x₀ x₁ x₂ x₃ ^ 2 +
        cfg.F 1 3 x₀ x₁ x₂ x₃ ^ 2 + cfg.F 2 3 x₀ x₁ x₂ x₃ ^ 2) := by
    norm_cast
  have h2 : ((4 : ℂ) * ((cfg.v 0 x₀ x₁ x₂ x₃ : ℂ) ^ 2 + (cfg.v 1 x₀ x₁ x₂ x₃ : ℂ) ^ 2 +
        (cfg.v 2 x₀ x₁ x₂ x₃ : ℂ) ^ 2 + (cfg.v 3 x₀ x₁ x₂ x₃ : ℂ) ^ 2)).re =
      4 * (cfg.v 0 x₀ x₁ x₂ x₃ ^ 2 + cfg.v 1 x₀ x₁ x₂ x₃ ^ 2 +
        cfg.v 2 x₀ x₁ x₂ x₃ ^ 2 + cfg.v 3 x₀ x₁ x₂ x₃ ^ 2) := by
    norm_cast
  rw [h1, h2]
  ring

/-- Explicit supremum bound `M_act` for the full 4D EYMH density derived from field bounds. -/
noncomputable def eymhBoundM {κ_G Λ lam mu : ℝ} (cfg : EYMHFieldConfig4D κ_G Λ lam mu) : ℝ :=
  |κ_G| * (cfg.MR + |2 * Λ|) +
  6 * cfg.MF ^ 2 + 4 * cfg.Mv ^ 2 +
  |lam| * (cfg.Mphi ^ 2) ^ 2 + mu ^ 2 * cfg.Mphi ^ 2 + |mu ^ 4 / (4 * lam)|

/-- Explicit coordinatewise Lipschitz constant `L_act` for the full 4D EYMH density. -/
def eymhLipL {κ_G Λ lam mu : ℝ} (cfg : EYMHFieldConfig4D κ_G Λ lam mu) : ℝ :=
  |κ_G| * cfg.LR +
  12 * cfg.MF * cfg.LF + 8 * cfg.Mv * cfg.Lv +
  4 * |lam| * cfg.Mphi ^ 3 * cfg.Lphi + 2 * mu ^ 2 * cfg.Mphi * cfg.Lphi

/-- **Main Regularity Theorem**: `eymhDensityField4D cfg` is globally bounded by `eymhBoundM cfg`. -/
theorem eymhDensityField4D_bounded {κ_G Λ lam mu : ℝ}
    (cfg : EYMHFieldConfig4D κ_G Λ lam mu) :
    CoordBounded4D (eymhDensityField4D cfg) (eymhBoundM cfg) := by
  have hG := coordBounded4D_const_mul κ_G
    (coordBounded4D_add cfg.hR_b (coordBounded4D_const (-2 * Λ)))
  have hF01 := coordBounded4D_sq (cfg.hF_b 0 1)
  have hF02 := coordBounded4D_sq (cfg.hF_b 0 2)
  have hF03 := coordBounded4D_sq (cfg.hF_b 0 3)
  have hF12 := coordBounded4D_sq (cfg.hF_b 1 2)
  have hF13 := coordBounded4D_sq (cfg.hF_b 1 3)
  have hF23 := coordBounded4D_sq (cfg.hF_b 2 3)
  have hFsum := coordBounded4D_add
    (coordBounded4D_add (coordBounded4D_add hF01 hF02) hF03)
    (coordBounded4D_add (coordBounded4D_add hF12 hF13) hF23)
  have hv0 := coordBounded4D_sq (cfg.hv_b 0)
  have hv1 := coordBounded4D_sq (cfg.hv_b 1)
  have hv2 := coordBounded4D_sq (cfg.hv_b 2)
  have hv3 := coordBounded4D_sq (cfg.hv_b 3)
  have hvsum := coordBounded4D_add (coordBounded4D_add hv0 hv1) (coordBounded4D_add hv2 hv3)
  have hp2 := coordBounded4D_sq cfg.hphi_b
  have hp4 := coordBounded4D_const_mul lam (coordBounded4D_sq hp2)
  have hpm := coordBounded4D_const_mul (-(mu ^ 2)) hp2
  have hpc := coordBounded4D_const (mu ^ 4 / (4 * lam))
  have hpot := coordBounded4D_add (coordBounded4D_add hp4 hpm) hpc
  have htot := coordBounded4D_add (coordBounded4D_add (coordBounded4D_add hG hFsum) hvsum) hpot
  refine ⟨?_, fun x₀ x₁ x₂ x₃ => ?_⟩
  · unfold eymhBoundM
    have := cfg.hR_b.hM; have := cfg.hF_b 0 1 |>.hM; have := cfg.hv_b 0 |>.hM
    have := cfg.hphi_b.hM; positivity
  · rw [eymhDensityField4D_eq]
    have hb := htot.bound x₀ x₁ x₂ x₃
    have hmu_abs : |-(mu ^ 2)| = mu ^ 2 := by rw [abs_neg, abs_of_nonneg (sq_nonneg mu)]
    have h2L_abs : |-2 * Λ| = |2 * Λ| := by rw [show (-2 * Λ) = -(2 * Λ) by ring, abs_neg]
    have heq_f :
        κ_G * (cfg.R x₀ x₁ x₂ x₃ - 2 * Λ) +
          (cfg.F 0 1 x₀ x₁ x₂ x₃ ^ 2 + cfg.F 0 2 x₀ x₁ x₂ x₃ ^ 2 + cfg.F 0 3 x₀ x₁ x₂ x₃ ^ 2 +
            cfg.F 1 2 x₀ x₁ x₂ x₃ ^ 2 + cfg.F 1 3 x₀ x₁ x₂ x₃ ^ 2 + cfg.F 2 3 x₀ x₁ x₂ x₃ ^ 2) +
          (cfg.v 0 x₀ x₁ x₂ x₃ ^ 2 + cfg.v 1 x₀ x₁ x₂ x₃ ^ 2 +
            cfg.v 2 x₀ x₁ x₂ x₃ ^ 2 + cfg.v 3 x₀ x₁ x₂ x₃ ^ 2) +
          (lam * (cfg.phi x₀ x₁ x₂ x₃ ^ 2) ^ 2 + -(mu ^ 2) * cfg.phi x₀ x₁ x₂ x₃ ^ 2 +
            mu ^ 4 / (4 * lam)) =
        κ_G * (cfg.R x₀ x₁ x₂ x₃ + (-2 * Λ)) +
          ((cfg.F 0 1 x₀ x₁ x₂ x₃ ^ 2 + cfg.F 0 2 x₀ x₁ x₂ x₃ ^ 2 + cfg.F 0 3 x₀ x₁ x₂ x₃ ^ 2) +
            (cfg.F 1 2 x₀ x₁ x₂ x₃ ^ 2 + cfg.F 1 3 x₀ x₁ x₂ x₃ ^ 2 + cfg.F 2 3 x₀ x₁ x₂ x₃ ^ 2)) +
          ((cfg.v 0 x₀ x₁ x₂ x₃ ^ 2 + cfg.v 1 x₀ x₁ x₂ x₃ ^ 2) +
            (cfg.v 2 x₀ x₁ x₂ x₃ ^ 2 + cfg.v 3 x₀ x₁ x₂ x₃ ^ 2)) +
          ((lam * (cfg.phi x₀ x₁ x₂ x₃ ^ 2) ^ 2 + -(mu ^ 2) * cfg.phi x₀ x₁ x₂ x₃ ^ 2) +
            mu ^ 4 / (4 * lam)) := by ring
    rw [heq_f]
    refine le_trans hb ?_
    unfold eymhBoundM
    rw [hmu_abs, h2L_abs]
    linarith

/-- **Main Regularity Theorem**: `eymhDensityField4D cfg` is coordinatewise `eymhLipL cfg`-Lipschitz. -/
theorem eymhDensityField4D_lipschitz {κ_G Λ lam mu : ℝ}
    (cfg : EYMHFieldConfig4D κ_G Λ lam mu) :
    CoordLipschitz4D (eymhDensityField4D cfg) (eymhLipL cfg) := by
  have hG := coordLipschitz4D_const_mul κ_G
    (coordLipschitz4D_add cfg.hR_l (coordLipschitz4D_const (-2 * Λ)))
  have hF01 := coordLipschitz4D_sq (cfg.hF_b 0 1) (cfg.hF_l 0 1)
  have hF02 := coordLipschitz4D_sq (cfg.hF_b 0 2) (cfg.hF_l 0 2)
  have hF03 := coordLipschitz4D_sq (cfg.hF_b 0 3) (cfg.hF_l 0 3)
  have hF12 := coordLipschitz4D_sq (cfg.hF_b 1 2) (cfg.hF_l 1 2)
  have hF13 := coordLipschitz4D_sq (cfg.hF_b 1 3) (cfg.hF_l 1 3)
  have hF23 := coordLipschitz4D_sq (cfg.hF_b 2 3) (cfg.hF_l 2 3)
  have hFsum := coordLipschitz4D_add
    (coordLipschitz4D_add (coordLipschitz4D_add hF01 hF02) hF03)
    (coordLipschitz4D_add (coordLipschitz4D_add hF12 hF13) hF23)
  have hv0 := coordLipschitz4D_sq (cfg.hv_b 0) (cfg.hv_l 0)
  have hv1 := coordLipschitz4D_sq (cfg.hv_b 1) (cfg.hv_l 1)
  have hv2 := coordLipschitz4D_sq (cfg.hv_b 2) (cfg.hv_l 2)
  have hv3 := coordLipschitz4D_sq (cfg.hv_b 3) (cfg.hv_l 3)
  have hvsum := coordLipschitz4D_add (coordLipschitz4D_add hv0 hv1) (coordLipschitz4D_add hv2 hv3)
  have hp2_b := coordBounded4D_sq cfg.hphi_b
  have hp2_l := coordLipschitz4D_sq cfg.hphi_b cfg.hphi_l
  have hp4 := coordLipschitz4D_const_mul lam (coordLipschitz4D_sq hp2_b hp2_l)
  have hpm := coordLipschitz4D_const_mul (-(mu ^ 2)) hp2_l
  have hpc := coordLipschitz4D_const (mu ^ 4 / (4 * lam))
  have hpot := coordLipschitz4D_add (coordLipschitz4D_add hp4 hpm) hpc
  have htot := coordLipschitz4D_add (coordLipschitz4D_add (coordLipschitz4D_add hG hFsum) hvsum) hpot
  have hfun : eymhDensityField4D cfg = fun x₀ x₁ x₂ x₃ =>
      κ_G * (cfg.R x₀ x₁ x₂ x₃ + (-2 * Λ)) +
        ((cfg.F 0 1 x₀ x₁ x₂ x₃ ^ 2 + cfg.F 0 2 x₀ x₁ x₂ x₃ ^ 2 + cfg.F 0 3 x₀ x₁ x₂ x₃ ^ 2) +
          (cfg.F 1 2 x₀ x₁ x₂ x₃ ^ 2 + cfg.F 1 3 x₀ x₁ x₂ x₃ ^ 2 + cfg.F 2 3 x₀ x₁ x₂ x₃ ^ 2)) +
        ((cfg.v 0 x₀ x₁ x₂ x₃ ^ 2 + cfg.v 1 x₀ x₁ x₂ x₃ ^ 2) +
          (cfg.v 2 x₀ x₁ x₂ x₃ ^ 2 + cfg.v 3 x₀ x₁ x₂ x₃ ^ 2)) +
        ((lam * (cfg.phi x₀ x₁ x₂ x₃ ^ 2) ^ 2 + -(mu ^ 2) * cfg.phi x₀ x₁ x₂ x₃ ^ 2) +
          mu ^ 4 / (4 * lam)) := by
    ext x₀ x₁ x₂ x₃; rw [eymhDensityField4D_eq]; ring
  have hL_eq :
      |κ_G| * (cfg.LR + 0) +
        ((2 * cfg.MF * cfg.LF + 2 * cfg.MF * cfg.LF + 2 * cfg.MF * cfg.LF) +
          (2 * cfg.MF * cfg.LF + 2 * cfg.MF * cfg.LF + 2 * cfg.MF * cfg.LF)) +
        ((2 * cfg.Mv * cfg.Lv + 2 * cfg.Mv * cfg.Lv) +
          (2 * cfg.Mv * cfg.Lv + 2 * cfg.Mv * cfg.Lv)) +
        ((|lam| * (2 * cfg.Mphi ^ 2 * (2 * cfg.Mphi * cfg.Lphi)) +
            |-(mu ^ 2)| * (2 * cfg.Mphi * cfg.Lphi)) + 0) =
      eymhLipL cfg := by
    unfold eymhLipL
    rw [abs_neg, abs_of_nonneg (sq_nonneg mu)]
    ring
  rw [hfun]
  rw [hL_eq] at htot
  exact htot

/-! ## Part 3: Full 4D Curved EYMH Spectral Action Continuum Limit & Descent -/

/-- Discrete 4D curved liquid EYMH spectral action sum over `(Fin N)^4`. -/
noncomputable def curvedEYMHActionDiscrete {κ_G Λ lam mu : ℝ}
    (w : Field4D) (cfg : EYMHFieldConfig4D κ_G Λ lam mu) (N : ℕ) : ℝ :=
  curvedLiquidExpectation4D w (eymhDensityField4D cfg) N

/-- Exact 4D continuum curved EYMH spectral action integral `∫_{[0,1]^4} L_EYMH(x) w(x) dx`. -/
noncomputable def curvedEYMHActionContinuum {κ_G Λ lam mu : ℝ}
    (w : Field4D) (cfg : EYMHFieldConfig4D κ_G Λ lam mu) : ℝ :=
  curvedRiemannIntegral4D w (eymhDensityField4D cfg)

/-- **Main Theorem 1 — Sharp `O(1/N)` Continuum Convergence of the 4D Curved EYMH Action**:
    `|S_EYMH,N - S_EYMH| ≤ 2 * (M_w * L_act + M_act * L_w) / N`. -/
theorem curvedEYMHAction_error_le {κ_G Λ lam mu Mw Lw : ℝ}
    (w : Field4D) (cfg : EYMHFieldConfig4D κ_G Λ lam mu)
    (hbw : CoordBounded4D w Mw) (hlw : CoordLipschitz4D w Lw)
    {N : ℕ} (hN : 0 < N) :
    |curvedEYMHActionDiscrete w cfg N - curvedEYMHActionContinuum w cfg| ≤
      2 * (Mw * eymhLipL cfg + eymhBoundM cfg * Lw) / (N : ℝ) :=
  curvedLiquidExpectation4D_error_le hbw (eymhDensityField4D_bounded cfg)
    hlw (eymhDensityField4D_lipschitz cfg) hN

/-- **Main Theorem 2 — `Tendsto` Convergence of the Discrete Liquid EYMH Action to the Continuum**. -/
theorem tendsto_curvedEYMHAction {κ_G Λ lam mu Mw Lw : ℝ}
    (w : Field4D) (cfg : EYMHFieldConfig4D κ_G Λ lam mu)
    (hbw : CoordBounded4D w Mw) (hlw : CoordLipschitz4D w Lw) :
    Tendsto (curvedEYMHActionDiscrete w cfg) atTop (nhds (curvedEYMHActionContinuum w cfg)) :=
  tendsto_curvedLiquidExpectation4D hbw (eymhDensityField4D_bounded cfg)
    hlw (eymhDensityField4D_lipschitz cfg)

/-- **Global Nonnegativity of the Discrete 4D Curved Shifted Euclidean EYMH Action**. -/
theorem curvedEYMHActionDiscrete_nonneg {κ_G Λ lam mu : ℝ}
    (hκ : 0 ≤ κ_G) (hlam : 0 < lam) (hmu : 0 < mu)
    (w : Field4D) (cfg : EYMHFieldConfig4D κ_G Λ lam mu)
    (hw_nn : ∀ x₀ x₁ x₂ x₃, 0 ≤ w x₀ x₁ x₂ x₃)
    (hR_ge : ∀ x₀ x₁ x₂ x₃, 2 * Λ ≤ cfg.R x₀ x₁ x₂ x₃)
    {N : ℕ} (hN : 0 < N) :
    0 ≤ curvedEYMHActionDiscrete w cfg N :=
  uniformExpectation4D_ge_const hN fun x₀ x₁ x₂ x₃ =>
    mul_nonneg (hw_nn x₀ x₁ x₂ x₃)
      (eymhEuclideanDensityShifted_nonneg hκ (hR_ge x₀ x₁ x₂ x₃) hlam hmu _ _ _)

/-- **Global Nonnegativity of the Continuum 4D Curved Shifted Euclidean EYMH Action**. -/
theorem curvedEYMHActionContinuum_nonneg {κ_G Λ lam mu Mw Lw : ℝ}
    (hκ : 0 ≤ κ_G) (hlam : 0 < lam) (hmu : 0 < mu)
    (w : Field4D) (cfg : EYMHFieldConfig4D κ_G Λ lam mu)
    (hbw : CoordBounded4D w Mw) (hlw : CoordLipschitz4D w Lw)
    (hw_nn : ∀ x₀ x₁ x₂ x₃, 0 ≤ w x₀ x₁ x₂ x₃)
    (hR_ge : ∀ x₀ x₁ x₂ x₃, 2 * Λ ≤ cfg.R x₀ x₁ x₂ x₃) :
    0 ≤ curvedEYMHActionContinuum w cfg :=
  haarIntegral4D_ge_const
    (coordLipschitz4D_mul hbw (eymhDensityField4D_bounded cfg) hlw (eymhDensityField4D_lipschitz cfg))
    fun x₀ x₁ x₂ x₃ =>
      mul_nonneg (hw_nn x₀ x₁ x₂ x₃)
        (eymhEuclideanDensityShifted_nonneg hκ (hR_ge x₀ x₁ x₂ x₃) hlam hmu _ _ _)

/-- **Main Theorem 3 — Condensed `LightProfinite.{0}` `[EffectiveEpi]` 4D EYMH Action Descent**. -/
theorem condensed_curvedEYMHAction_descent
    {S T : LightProfinite.{0}} (π_cov : S ⟶ T) [CategoryTheory.EffectiveEpi π_cov]
    {κ_G Λ lam mu Mw Lw δ : ℝ}
    (w : Field4D) (cfg : EYMHFieldConfig4D κ_G Λ lam mu)
    (hbw : CoordBounded4D w Mw) (hlw : CoordLipschitz4D w Lw)
    {N : ℕ} (hN : 0 < N)
    (g : C(S, ℝ))
    (hinv : ∀ s₁ s₂ : S, π_cov s₁ = π_cov s₂ → g s₁ = g s₂)
    (happrox : ∀ s : S, |g s - curvedEYMHActionDiscrete w cfg N| ≤ δ) :
    ∃! g_T : C(T, ℝ),
      (∀ s : S, g_T (π_cov s) = g s) ∧
      (∀ s : S, |g_T (π_cov s) - curvedEYMHActionContinuum w cfg| ≤
        δ + 2 * (Mw * eymhLipL cfg + eymhBoundM cfg * Lw) / (N : ℝ)) := by
  rcases (D0.Condensed.two_verifier_reproducibility_iff_descent π_cov g).mp hinv with
    ⟨g_T, hpull, huniq⟩
  refine ⟨g_T, ⟨hpull, fun s => ?_⟩, fun g_T' ⟨hpull', _⟩ => huniq g_T' hpull'⟩
  rw [hpull s]
  have htri : |g s - curvedEYMHActionContinuum w cfg| ≤
      |g s - curvedEYMHActionDiscrete w cfg N| +
      |curvedEYMHActionDiscrete w cfg N - curvedEYMHActionContinuum w cfg| := by
    calc |g s - curvedEYMHActionContinuum w cfg|
        = |(g s - curvedEYMHActionDiscrete w cfg N) +
            (curvedEYMHActionDiscrete w cfg N - curvedEYMHActionContinuum w cfg)| := by ring_nf
      _ ≤ _ := abs_add_le _ _
  linarith [happrox s, curvedEYMHAction_error_le w cfg hbw hlw hN]

end D0.Condensed.CondensedCurvedEYMHActionLimit4D
