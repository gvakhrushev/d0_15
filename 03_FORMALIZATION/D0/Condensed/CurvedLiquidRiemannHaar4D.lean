import D0.Condensed.LiquidHaarContinuumLimit4D
import Mathlib.Tactic

/-!
# Curved 4D Liquid-to-Riemannian–Haar Continuum Limit (`√|det g|` Volume Density on `[0, 1]^4`)

Lifts `D0.Condensed.LiquidHaarContinuumLimit4D` from flat Haar measure on `[0, 1]^4` to
arbitrary curved 4D metric volume densities `w(x) = √|det g(x)| > 0`:

1. **4D Coordinatewise Lipschitz Product Algebra (`coordLipschitz4D_mul`)**:
   If `w` is bounded by `M_w` and coordinatewise `L_w`-Lipschitz, and `F` is bounded by `M_F`
   and coordinatewise `L_F`-Lipschitz, then the volume-weighted observable `w · F` is
   coordinatewise `(M_w * L_F + M_F * L_w)`-Lipschitz.
2. **Unnormalized Curved 4D Volume Integral Convergence (`curvedLiquidExpectation4D_error_le`)**:
   For every `N ≥ 1`:
   `|μ_N^w(F) - ∫_{[0,1]^4} w(x) F(x) dx| ≤ 2 * (M_w * L_F + M_F * L_w) / N`,
   and `Tendsto (curvedLiquidExpectation4D w F) atTop (nhds (curvedRiemannIntegral4D w F))`.
3. **Normalized Curved 4D Riemannian Expectation Convergence (`normalizedCurvedExpectation4D_error_le`)**:
   Under non-degeneracy of the 4D metric volume form `w(x) ≥ w_min > 0` on `[0, 1]^4`:
   - Proves `w_min ≤ uniformExpectation4D w N` and `w_min ≤ haarIntegral4D w`.
   - Proves the sharp explicit quotient bound:
     `|μ_N^w(F) / μ_N^w(1) - (∫ w F) / (∫ w)| ≤ 2 * (M_w * L_F + 2 * M_F * L_w) / (w_min * N)`.
   - Proves `Tendsto` to the exact continuum Riemannian expectation `(∫ w F) / (∫ w)`.
4. **Condensed `LightProfinite.{0}` `[EffectiveEpi]` Curved 4D Riemannian Descent**:
   Any two-verifier-reproducible observable `g : C(S, ℝ)` tracking `normalizedCurvedExpectation4D w F N`
   within `δ` descends uniquely to `g_T : C(T, ℝ)` obeying
   `|g_T (π_cov s) - normalizedCurvedIntegral4D w F| ≤ δ + 2 * (M_w * L_F + 2 * M_F * L_w) / (w_min * N)`.
-/

namespace D0.Condensed.CurvedLiquidRiemannHaar4D

open Filter Topology MeasureTheory
open D0.Condensed.LiquidHaarContinuumLimit
open D0.Condensed.LiquidHaarContinuumLimit4D

/-! ## Part 1: 4D Boundedness & Coordinatewise Lipschitz Product Lemma -/

/-- Global supremum bound `|F(x)| ≤ M` on a 4D observable. -/
structure CoordBounded4D (F : ℝ → ℝ → ℝ → ℝ → ℝ) (M : ℝ) : Prop where
  hM : 0 ≤ M
  bound : ∀ x₀ x₁ x₂ x₃, |F x₀ x₁ x₂ x₃| ≤ M

/-- Pointwise product of two 4D observables (e.g. `w(x) = √|det g(x)|` times `F(x)`). -/
def mul4D (w F : ℝ → ℝ → ℝ → ℝ → ℝ) : ℝ → ℝ → ℝ → ℝ → ℝ :=
  fun x₀ x₁ x₂ x₃ => w x₀ x₁ x₂ x₃ * F x₀ x₁ x₂ x₃

private lemma abs_mul_sub_mul_le {a₁ a₂ b₁ b₂ Ma Mb La Lb d : ℝ}
    (ha₁ : |a₁| ≤ Ma) (hb₂ : |b₂| ≤ Mb)
    (hda : |a₁ - a₂| ≤ La * d) (hdb : |b₁ - b₂| ≤ Lb * d) :
    |a₁ * b₁ - a₂ * b₂| ≤ (Ma * Lb + Mb * La) * d := by
  have hdecomp : a₁ * b₁ - a₂ * b₂ = a₁ * (b₁ - b₂) + (a₁ - a₂) * b₂ := by ring
  rw [hdecomp]
  have htri := abs_add_le (a₁ * (b₁ - b₂)) ((a₁ - a₂) * b₂)
  rw [abs_mul, abs_mul] at htri
  have h1 : |a₁| * |b₁ - b₂| ≤ Ma * (Lb * d) :=
    mul_le_mul ha₁ hdb (abs_nonneg _) (le_trans (abs_nonneg _) ha₁)
  have h2 : |a₁ - a₂| * |b₂| ≤ (La * d) * Mb :=
    mul_le_mul hda hb₂ (abs_nonneg _) (le_trans (abs_nonneg _) hda)
  linarith

/-- **4D Coordinatewise Lipschitz Product Theorem**:
    `mul4D w F` is coordinatewise `(M_w * L_F + M_F * L_w)`-Lipschitz. -/
theorem coordLipschitz4D_mul {w F : ℝ → ℝ → ℝ → ℝ → ℝ} {Mw Mf Lw Lf : ℝ}
    (hbw : CoordBounded4D w Mw) (hbf : CoordBounded4D F Mf)
    (hlw : CoordLipschitz4D w Lw) (hlf : CoordLipschitz4D F Lf) :
    CoordLipschitz4D (mul4D w F) (Mw * Lf + Mf * Lw) where
  hL := add_nonneg (mul_nonneg hbw.hM hlf.hL) (mul_nonneg hbf.hM hlw.hL)
  lip0 := fun x₀ y₀ x₁ x₂ x₃ =>
    abs_mul_sub_mul_le (hbw.bound x₀ x₁ x₂ x₃) (hbf.bound y₀ x₁ x₂ x₃)
      (hlw.lip0 x₀ y₀ x₁ x₂ x₃) (hlf.lip0 x₀ y₀ x₁ x₂ x₃)
  lip1 := fun x₀ x₁ y₁ x₂ x₃ =>
    abs_mul_sub_mul_le (hbw.bound x₀ x₁ x₂ x₃) (hbf.bound x₀ y₁ x₂ x₃)
      (hlw.lip1 x₀ x₁ y₁ x₂ x₃) (hlf.lip1 x₀ x₁ y₁ x₂ x₃)
  lip2 := fun x₀ x₁ x₂ y₂ x₃ =>
    abs_mul_sub_mul_le (hbw.bound x₀ x₁ x₂ x₃) (hbf.bound x₀ x₁ y₂ x₃)
      (hlw.lip2 x₀ x₁ x₂ y₂ x₃) (hlf.lip2 x₀ x₁ x₂ y₂ x₃)
  lip3 := fun x₀ x₁ x₂ x₃ y₃ =>
    abs_mul_sub_mul_le (hbw.bound x₀ x₁ x₂ x₃) (hbf.bound x₀ x₁ x₂ y₃)
      (hlw.lip3 x₀ x₁ x₂ x₃ y₃) (hlf.lip3 x₀ x₁ x₂ x₃ y₃)

/-! ## Part 2: Curved 4D Volume-Weighted Liquid Expectation & Continuum Integral -/

/-- Discrete 4D liquid expectation weighted by metric volume density `w(x) = √|det g(x)|`. -/
noncomputable def curvedLiquidExpectation4D (w F : ℝ → ℝ → ℝ → ℝ → ℝ) (N : ℕ) : ℝ :=
  uniformExpectation4D (mul4D w F) N

/-- Exact 4D continuum Riemannian integral `∫_{[0,1]^4} w(x) F(x) dx`. -/
noncomputable def curvedRiemannIntegral4D (w F : ℝ → ℝ → ℝ → ℝ → ℝ) : ℝ :=
  haarIntegral4D (mul4D w F)

/-- Normalized discrete 4D Riemannian expectation `μ_N^w(F) / μ_N^w(1)`. -/
noncomputable def normalizedCurvedExpectation4D (w F : ℝ → ℝ → ℝ → ℝ → ℝ) (N : ℕ) : ℝ :=
  curvedLiquidExpectation4D w F N / uniformExpectation4D w N

/-- Normalized continuum 4D Riemannian expectation `(∫ w F) / (∫ w)`. -/
noncomputable def normalizedCurvedIntegral4D (w F : ℝ → ℝ → ℝ → ℝ → ℝ) : ℝ :=
  curvedRiemannIntegral4D w F / haarIntegral4D w

/-- **Unnormalized Curved 4D Convergence Bound**:
    `|μ_N^w(F) - ∫ w F| ≤ 2 * (M_w * L_F + M_F * L_w) / N`. -/
theorem curvedLiquidExpectation4D_error_le {w F : ℝ → ℝ → ℝ → ℝ → ℝ} {Mw Mf Lw Lf : ℝ}
    (hbw : CoordBounded4D w Mw) (hbf : CoordBounded4D F Mf)
    (hlw : CoordLipschitz4D w Lw) (hlf : CoordLipschitz4D F Lf)
    {N : ℕ} (hN : 0 < N) :
    |curvedLiquidExpectation4D w F N - curvedRiemannIntegral4D w F| ≤
      2 * (Mw * Lf + Mf * Lw) / (N : ℝ) :=
  uniformExpectation4D_haar_error_le (coordLipschitz4D_mul hbw hbf hlw hlf) hN

theorem tendsto_curvedLiquidExpectation4D {w F : ℝ → ℝ → ℝ → ℝ → ℝ} {Mw Mf Lw Lf : ℝ}
    (hbw : CoordBounded4D w Mw) (hbf : CoordBounded4D F Mf)
    (hlw : CoordLipschitz4D w Lw) (hlf : CoordLipschitz4D F Lf) :
    Tendsto (curvedLiquidExpectation4D w F) atTop (nhds (curvedRiemannIntegral4D w F)) :=
  tendsto_uniformExpectation4D_haar (coordLipschitz4D_mul hbw hbf hlw hlf)

/-! ## Part 3: Lower Bounds on Metric Volume Form & Normalized Riemannian Quotient Bound -/

private lemma uniformExpectation_ge_const {f : ℝ → ℝ} {c : ℝ} {N : ℕ} (hN : 0 < N)
    (hf : ∀ x, c ≤ f x) : c ≤ uniformExpectation f N := by
  unfold uniformExpectation
  have hNpos : (0 : ℝ) < (N : ℝ) := Nat.cast_pos.mpr hN
  have hNr : (N : ℝ) ≠ 0 := ne_of_gt hNpos
  calc c = (1 / (N : ℝ)) * ∑ _ ∈ Finset.range N, c := by simp; field_simp [hNr]
    _ ≤ (1 / (N : ℝ)) * ∑ k ∈ Finset.range N, f ((k : ℝ) / (N : ℝ)) := by
        gcongr with k _
        exact hf _

/-- Uniform lower bound on the discrete 4D metric volume `μ_N^w(1) ≥ w_min`. -/
theorem uniformExpectation4D_ge_const {w : ℝ → ℝ → ℝ → ℝ → ℝ} {wmin : ℝ} {N : ℕ} (hN : 0 < N)
    (hw : ∀ x₀ x₁ x₂ x₃, wmin ≤ w x₀ x₁ x₂ x₃) :
    wmin ≤ uniformExpectation4D w N := by
  unfold uniformExpectation4D
  refine uniformExpectation_ge_const hN fun x₀ => ?_
  refine uniformExpectation_ge_const hN fun x₁ => ?_
  refine uniformExpectation_ge_const hN fun x₂ => ?_
  exact uniformExpectation_ge_const hN fun x₃ => hw x₀ x₁ x₂ x₃

private lemma integral_ge_const {f : ℝ → ℝ} {c : ℝ}
    (hcont : Continuous f) (hf : ∀ x, c ≤ f x) :
    c ≤ ∫ x in (0 : ℝ)..1, f x := by
  have h1 : ∫ _ in (0 : ℝ)..1, c = c := by rw [intervalIntegral.integral_const, smul_eq_mul]; ring
  rw [← h1]
  exact intervalIntegral.integral_mono_on (zero_le_one : (0 : ℝ) ≤ 1)
    (continuous_const.intervalIntegrable 0 1) (hcont.intervalIntegrable 0 1) (fun x _ => hf x)

/-- Uniform lower bound on the continuum 4D metric volume `∫_{[0,1]^4} w(x) dx ≥ w_min`. -/
theorem haarIntegral4D_ge_const {w : ℝ → ℝ → ℝ → ℝ → ℝ} {Lw wmin : ℝ}
    (hlw : CoordLipschitz4D w Lw)
    (hw : ∀ x₀ x₁ x₂ x₃, wmin ≤ w x₀ x₁ x₂ x₃) :
    wmin ≤ haarIntegral4D w := by
  let I3 : ℝ → ℝ → ℝ → ℝ := fun x₀ x₁ x₂ => ∫ x₃ in (0 : ℝ)..1, w x₀ x₁ x₂ x₃
  let I2 : ℝ → ℝ → ℝ := fun x₀ x₁ => ∫ x₂ in (0 : ℝ)..1, I3 x₀ x₁ x₂
  let I1 : ℝ → ℝ := fun x₀ => ∫ x₁ in (0 : ℝ)..1, I2 x₀ x₁
  have hcont3 : ∀ x₀ x₁ x₂, Continuous (fun x₃ => w x₀ x₁ x₂ x₃) :=
    fun x₀ x₁ x₂ => continuous_of_lipschitz_bound hlw.hL (fun a b => hlw.lip3 x₀ x₁ x₂ a b)
  have hI3_ge : ∀ x₀ x₁ x₂, wmin ≤ I3 x₀ x₁ x₂ :=
    fun x₀ x₁ x₂ => integral_ge_const (hcont3 x₀ x₁ x₂) (fun x₃ => hw x₀ x₁ x₂ x₃)
  have hI3_lip2 : ∀ x₀ x₁ a b, |I3 x₀ x₁ a - I3 x₀ x₁ b| ≤ Lw * |a - b| :=
    fun x₀ x₁ => integral_lipschitz_param (hcont3 x₀ x₁) (fun a b t => hlw.lip2 x₀ x₁ a b t)
  have hI3_lip1 : ∀ x₀ a b x₂, |I3 x₀ a x₂ - I3 x₀ b x₂| ≤ Lw * |a - b| :=
    fun x₀ a b x₂ => integral_lipschitz_param (fun y => hcont3 x₀ y x₂) (fun a' b' t => hlw.lip1 x₀ a' b' x₂ t) a b
  have hI3_lip0 : ∀ a b x₁ x₂, |I3 a x₁ x₂ - I3 b x₁ x₂| ≤ Lw * |a - b| :=
    fun a b x₁ x₂ => integral_lipschitz_param (fun y => hcont3 y x₁ x₂) (fun a' b' t => hlw.lip0 a' b' x₁ x₂ t) a b
  have hcont2 : ∀ x₀ x₁, Continuous (fun x₂ => I3 x₀ x₁ x₂) :=
    fun x₀ x₁ => continuous_of_lipschitz_bound hlw.hL (hI3_lip2 x₀ x₁)
  have hI2_ge : ∀ x₀ x₁, wmin ≤ I2 x₀ x₁ :=
    fun x₀ x₁ => integral_ge_const (hcont2 x₀ x₁) (fun x₂ => hI3_ge x₀ x₁ x₂)
  have hI2_lip1 : ∀ x₀ a b, |I2 x₀ a - I2 x₀ b| ≤ Lw * |a - b| :=
    fun x₀ => integral_lipschitz_param (hcont2 x₀) (fun a b t => hI3_lip1 x₀ a b t)
  have hI2_lip0 : ∀ a b x₁, |I2 a x₁ - I2 b x₁| ≤ Lw * |a - b| :=
    fun a b x₁ => integral_lipschitz_param (fun y => hcont2 y x₁) (fun a' b' t => hI3_lip0 a' b' x₁ t) a b
  have hcont1 : ∀ x₀, Continuous (fun x₁ => I2 x₀ x₁) :=
    fun x₀ => continuous_of_lipschitz_bound hlw.hL (hI2_lip1 x₀)
  have hI1_ge : ∀ x₀, wmin ≤ I1 x₀ :=
    fun x₀ => integral_ge_const (hcont1 x₀) (fun x₁ => hI2_ge x₀ x₁)
  have hI1_lip0 : ∀ a b, |I1 a - I1 b| ≤ Lw * |a - b| :=
    integral_lipschitz_param hcont1 (fun a b t => hI2_lip0 a b t)
  have hcont0 : Continuous I1 := continuous_of_lipschitz_bound hlw.hL hI1_lip0
  exact integral_ge_const hcont0 hI1_ge

private lemma abs_integral_le_integral_of_le {f g : ℝ → ℝ}
    (hf : Continuous f) (hg : Continuous g) (hfg : ∀ x, |f x| ≤ g x) :
    |∫ x in (0 : ℝ)..1, f x| ≤ ∫ x in (0 : ℝ)..1, g x := by
  have h1 := intervalIntegral.abs_integral_le_integral_abs (μ := volume) (zero_le_one : (0 : ℝ) ≤ 1)
    (f := f)
  have h2 : ∫ x in (0 : ℝ)..1, |f x| ≤ ∫ x in (0 : ℝ)..1, g x :=
    intervalIntegral.integral_mono_on (zero_le_one : (0 : ℝ) ≤ 1)
      (hf.abs.intervalIntegrable 0 1) (hg.intervalIntegrable 0 1) (fun x _ => hfg x)
  linarith

/-- Pointwise dominance `|∫ w F| ≤ M_F · ∫ w` for nonnegative `w` and `|F| ≤ M_F`. -/
theorem abs_curvedRiemannIntegral4D_le {w F : ℝ → ℝ → ℝ → ℝ → ℝ} {Mw Mf Lw Lf : ℝ}
    (hbw : CoordBounded4D w Mw) (hbf : CoordBounded4D F Mf)
    (hlw : CoordLipschitz4D w Lw) (hlf : CoordLipschitz4D F Lf)
    (hw_nn : ∀ x₀ x₁ x₂ x₃, 0 ≤ w x₀ x₁ x₂ x₃) :
    |curvedRiemannIntegral4D w F| ≤ Mf * haarIntegral4D w := by
  have hprod := coordLipschitz4D_mul hbw hbf hlw hlf
  let P := mul4D w F
  let P3 : ℝ → ℝ → ℝ → ℝ := fun x₀ x₁ x₂ => ∫ x₃ in (0 : ℝ)..1, P x₀ x₁ x₂ x₃
  let P2 : ℝ → ℝ → ℝ := fun x₀ x₁ => ∫ x₂ in (0 : ℝ)..1, P3 x₀ x₁ x₂
  let P1 : ℝ → ℝ := fun x₀ => ∫ x₁ in (0 : ℝ)..1, P2 x₀ x₁
  let W3 : ℝ → ℝ → ℝ → ℝ := fun x₀ x₁ x₂ => ∫ x₃ in (0 : ℝ)..1, w x₀ x₁ x₂ x₃
  let W2 : ℝ → ℝ → ℝ := fun x₀ x₁ => ∫ x₂ in (0 : ℝ)..1, W3 x₀ x₁ x₂
  let W1 : ℝ → ℝ := fun x₀ => ∫ x₁ in (0 : ℝ)..1, W2 x₀ x₁
  have hPcont3 : ∀ x₀ x₁ x₂, Continuous (fun x₃ => P x₀ x₁ x₂ x₃) :=
    fun x₀ x₁ x₂ => continuous_of_lipschitz_bound hprod.hL (fun a b => hprod.lip3 x₀ x₁ x₂ a b)
  have hWcont3 : ∀ x₀ x₁ x₂, Continuous (fun x₃ => w x₀ x₁ x₂ x₃) :=
    fun x₀ x₁ x₂ => continuous_of_lipschitz_bound hlw.hL (fun a b => hlw.lip3 x₀ x₁ x₂ a b)
  have h3 : ∀ x₀ x₁ x₂, |P3 x₀ x₁ x₂| ≤ Mf * W3 x₀ x₁ x₂ := by
    intro x₀ x₁ x₂
    have hmul : Mf * W3 x₀ x₁ x₂ = ∫ x₃ in (0 : ℝ)..1, (Mf * w x₀ x₁ x₂ x₃) := by
      dsimp only [W3]; rw [intervalIntegral.integral_const_mul]
    rw [hmul]
    refine abs_integral_le_integral_of_le (hPcont3 x₀ x₁ x₂) (continuous_const.mul (hWcont3 x₀ x₁ x₂)) fun x₃ => ?_
    change |w x₀ x₁ x₂ x₃ * F x₀ x₁ x₂ x₃| ≤ Mf * w x₀ x₁ x₂ x₃
    rw [abs_mul, abs_of_nonneg (hw_nn x₀ x₁ x₂ x₃), mul_comm]
    exact mul_le_mul_of_nonneg_right (hbf.bound x₀ x₁ x₂ x₃) (hw_nn x₀ x₁ x₂ x₃)
  have hPcont2 : ∀ x₀ x₁, Continuous (fun x₂ => P3 x₀ x₁ x₂) :=
    fun x₀ x₁ => continuous_of_lipschitz_bound hprod.hL
      (integral_lipschitz_param (hPcont3 x₀ x₁) (fun a b t => hprod.lip2 x₀ x₁ a b t))
  have hWcont2 : ∀ x₀ x₁, Continuous (fun x₂ => W3 x₀ x₁ x₂) :=
    fun x₀ x₁ => continuous_of_lipschitz_bound hlw.hL
      (integral_lipschitz_param (hWcont3 x₀ x₁) (fun a b t => hlw.lip2 x₀ x₁ a b t))
  have h2 : ∀ x₀ x₁, |P2 x₀ x₁| ≤ Mf * W2 x₀ x₁ := by
    intro x₀ x₁
    have hmul : Mf * W2 x₀ x₁ = ∫ x₂ in (0 : ℝ)..1, (Mf * W3 x₀ x₁ x₂) := by
      dsimp only [W2]; rw [intervalIntegral.integral_const_mul]
    rw [hmul]
    exact abs_integral_le_integral_of_le (hPcont2 x₀ x₁) (continuous_const.mul (hWcont2 x₀ x₁))
      (fun x₂ => h3 x₀ x₁ x₂)
  have hP3_lip1 : ∀ x₀ a b x₂, |P3 x₀ a x₂ - P3 x₀ b x₂| ≤ (Mw * Lf + Mf * Lw) * |a - b| :=
    fun x₀ a b x₂ => integral_lipschitz_param (fun y => hPcont3 x₀ y x₂) (fun a' b' t => hprod.lip1 x₀ a' b' x₂ t) a b
  have hW3_lip1 : ∀ x₀ a b x₂, |W3 x₀ a x₂ - W3 x₀ b x₂| ≤ Lw * |a - b| :=
    fun x₀ a b x₂ => integral_lipschitz_param (fun y => hWcont3 x₀ y x₂) (fun a' b' t => hlw.lip1 x₀ a' b' x₂ t) a b
  have hPcont1 : ∀ x₀, Continuous (fun x₁ => P2 x₀ x₁) :=
    fun x₀ => continuous_of_lipschitz_bound hprod.hL
      (integral_lipschitz_param (hPcont2 x₀) (fun a b t => hP3_lip1 x₀ a b t))
  have hWcont1 : ∀ x₀, Continuous (fun x₁ => W2 x₀ x₁) :=
    fun x₀ => continuous_of_lipschitz_bound hlw.hL
      (integral_lipschitz_param (hWcont2 x₀) (fun a b t => hW3_lip1 x₀ a b t))
  have h1 : ∀ x₀, |P1 x₀| ≤ Mf * W1 x₀ := by
    intro x₀
    have hmul : Mf * W1 x₀ = ∫ x₁ in (0 : ℝ)..1, (Mf * W2 x₀ x₁) := by
      dsimp only [W1]; rw [intervalIntegral.integral_const_mul]
    rw [hmul]
    exact abs_integral_le_integral_of_le (hPcont1 x₀) (continuous_const.mul (hWcont1 x₀))
      (fun x₁ => h2 x₀ x₁)
  have hP3_lip0 : ∀ a b x₁ x₂, |P3 a x₁ x₂ - P3 b x₁ x₂| ≤ (Mw * Lf + Mf * Lw) * |a - b| :=
    fun a b x₁ x₂ => integral_lipschitz_param (fun y => hPcont3 y x₁ x₂) (fun a' b' t => hprod.lip0 a' b' x₁ x₂ t) a b
  have hW3_lip0 : ∀ a b x₁ x₂, |W3 a x₁ x₂ - W3 b x₁ x₂| ≤ Lw * |a - b| :=
    fun a b x₁ x₂ => integral_lipschitz_param (fun y => hWcont3 y x₁ x₂) (fun a' b' t => hlw.lip0 a' b' x₁ x₂ t) a b
  have hP2_lip0 : ∀ a b x₁, |P2 a x₁ - P2 b x₁| ≤ (Mw * Lf + Mf * Lw) * |a - b| :=
    fun a b x₁ => integral_lipschitz_param (fun y => hPcont2 y x₁) (fun a' b' t => hP3_lip0 a' b' x₁ t) a b
  have hW2_lip0 : ∀ a b x₁, |W2 a x₁ - W2 b x₁| ≤ Lw * |a - b| :=
    fun a b x₁ => integral_lipschitz_param (fun y => hWcont2 y x₁) (fun a' b' t => hW3_lip0 a' b' x₁ t) a b
  have hPcont0 : Continuous P1 :=
    continuous_of_lipschitz_bound hprod.hL
      (integral_lipschitz_param hPcont1 (fun a b t => hP2_lip0 a b t))
  have hWcont0 : Continuous W1 :=
    continuous_of_lipschitz_bound hlw.hL
      (integral_lipschitz_param hWcont1 (fun a b t => hW2_lip0 a b t))
  have hmul : Mf * haarIntegral4D w = ∫ x₀ in (0 : ℝ)..1, (Mf * W1 x₀) := by
    unfold haarIntegral4D
    rw [intervalIntegral.integral_const_mul]
  rw [hmul]
  exact abs_integral_le_integral_of_le hPcont0 (continuous_const.mul hWcont0) h1

/-- **Main Theorem — Normalized Curved 4D Riemannian Continuum Limit Bound**:
    For any non-degenerate 4D volume density `w(x) = √|det g(x)| ≥ w_min > 0` and any
    bounded coordinatewise Lipschitz observable `F`:
    `|μ_N^w(F) / μ_N^w(1) - (∫ w F) / (∫ w)| ≤ 2 * (M_w * L_F + 2 * M_F * L_w) / (w_min * N)`. -/
theorem normalizedCurvedExpectation4D_error_le {w F : ℝ → ℝ → ℝ → ℝ → ℝ}
    {Mw Mf Lw Lf wmin : ℝ} (hwmin : 0 < wmin)
    (hbw : CoordBounded4D w Mw) (hbf : CoordBounded4D F Mf)
    (hlw : CoordLipschitz4D w Lw) (hlf : CoordLipschitz4D F Lf)
    (hw_ge : ∀ x₀ x₁ x₂ x₃, wmin ≤ w x₀ x₁ x₂ x₃)
    {N : ℕ} (hN : 0 < N) :
    |normalizedCurvedExpectation4D w F N - normalizedCurvedIntegral4D w F| ≤
      2 * (Mw * Lf + 2 * Mf * Lw) / (wmin * (N : ℝ)) := by
  unfold normalizedCurvedExpectation4D normalizedCurvedIntegral4D
  set AN := curvedLiquidExpectation4D w F N
  set A := curvedRiemannIntegral4D w F
  set BN := uniformExpectation4D w N
  set B := haarIntegral4D w
  have hBN_ge : wmin ≤ BN := uniformExpectation4D_ge_const hN hw_ge
  have hB_ge : wmin ≤ B := haarIntegral4D_ge_const hlw hw_ge
  have hBN_pos : 0 < BN := lt_of_lt_of_le hwmin hBN_ge
  have hB_pos : 0 < B := lt_of_lt_of_le hwmin hB_ge
  have hdiff : AN / BN - A / B = (AN - A) / BN + (A / B) * ((B - BN) / BN) := by
    field_simp [ne_of_gt hBN_pos, ne_of_gt hB_pos]
    ring
  rw [hdiff]
  have htri := abs_add_le ((AN - A) / BN) ((A / B) * ((B - BN) / BN))
  rw [abs_div, abs_of_pos hBN_pos, abs_mul, abs_div, abs_of_pos hB_pos,
    abs_div, abs_of_pos hBN_pos, abs_sub_comm B BN] at htri
  have hA_le : |A| ≤ Mf * B :=
    abs_curvedRiemannIntegral4D_le hbw hbf hlw hlf (fun a b c d => le_trans (le_of_lt hwmin) (hw_ge a b c d))
  have hAB_le : |A| / B ≤ Mf := (div_le_iff₀ hB_pos).mpr hA_le
  have hnum : |AN - A| ≤ 2 * (Mw * Lf + Mf * Lw) / (N : ℝ) :=
    curvedLiquidExpectation4D_error_le hbw hbf hlw hlf hN
  have hden : |BN - B| ≤ 2 * Lw / (N : ℝ) :=
    uniformExpectation4D_haar_error_le hlw hN
  have h1 : |AN - A| / BN ≤ (2 * (Mw * Lf + Mf * Lw) / (N : ℝ)) / wmin := by
    calc |AN - A| / BN
        ≤ (2 * (Mw * Lf + Mf * Lw) / (N : ℝ)) / BN :=
            div_le_div_of_nonneg_right hnum (le_of_lt hBN_pos)
      _ ≤ (2 * (Mw * Lf + Mf * Lw) / (N : ℝ)) / wmin := by
            have hnn : 0 ≤ 2 * (Mw * Lf + Mf * Lw) / (N : ℝ) := by
              have hNpos : (0 : ℝ) < (N : ℝ) := Nat.cast_pos.mpr hN
              have := hbw.hM; have := hbf.hM; have := hlw.hL; have := hlf.hL
              positivity
            exact div_le_div_of_nonneg_left hnn hwmin hBN_ge
  have h2 : |A| / B * (|BN - B| / BN) ≤ Mf * ((2 * Lw / (N : ℝ)) / wmin) := by
    have hden_div : |BN - B| / BN ≤ (2 * Lw / (N : ℝ)) / wmin := by
      calc |BN - B| / BN
          ≤ (2 * Lw / (N : ℝ)) / BN := div_le_div_of_nonneg_right hden (le_of_lt hBN_pos)
        _ ≤ (2 * Lw / (N : ℝ)) / wmin := by
              have hnn : 0 ≤ 2 * Lw / (N : ℝ) := by
                have hNpos : (0 : ℝ) < (N : ℝ) := Nat.cast_pos.mpr hN
                have := hlw.hL; positivity
              exact div_le_div_of_nonneg_left hnn hwmin hBN_ge
    exact mul_le_mul hAB_le hden_div (div_nonneg (abs_nonneg _) (le_of_lt hBN_pos)) hbf.hM
  have halg : (2 * (Mw * Lf + Mf * Lw) / (N : ℝ)) / wmin + Mf * ((2 * Lw / (N : ℝ)) / wmin) =
      2 * (Mw * Lf + 2 * Mf * Lw) / (wmin * (N : ℝ)) := by
    have hNpos : (0 : ℝ) < (N : ℝ) := Nat.cast_pos.mpr hN
    field_simp [ne_of_gt hNpos, ne_of_gt hwmin]
    ring
  linarith

/-- **Normalized Curved 4D Riemannian Continuum Convergence**:
    `normalizedCurvedExpectation4D w F N → normalizedCurvedIntegral4D w F` as `N → ∞`. -/
theorem tendsto_normalizedCurvedExpectation4D {w F : ℝ → ℝ → ℝ → ℝ → ℝ}
    {Mw Mf Lw Lf wmin : ℝ} (hwmin : 0 < wmin)
    (hbw : CoordBounded4D w Mw) (hbf : CoordBounded4D F Mf)
    (hlw : CoordLipschitz4D w Lw) (hlf : CoordLipschitz4D F Lf)
    (hw_ge : ∀ x₀ x₁ x₂ x₃, wmin ≤ w x₀ x₁ x₂ x₃) :
    Tendsto (normalizedCurvedExpectation4D w F) atTop (nhds (normalizedCurvedIntegral4D w F)) := by
  rw [Metric.tendsto_atTop]
  intro ε hε
  set C := 2 * (Mw * Lf + 2 * Mf * Lw) / wmin
  obtain ⟨M, hM⟩ := exists_nat_gt (C / ε)
  refine ⟨max M 1, fun N hN => ?_⟩
  have hN1 : 0 < N := lt_of_lt_of_le Nat.zero_lt_one (le_trans (le_max_right M 1) hN)
  have hNM : (M : ℝ) ≤ (N : ℝ) := by exact_mod_cast le_trans (le_max_left M 1) hN
  rw [Real.dist_eq]
  have herr := normalizedCurvedExpectation4D_error_le hwmin hbw hbf hlw hlf hw_ge hN1
  have hNpos : (0 : ℝ) < (N : ℝ) := Nat.cast_pos.mpr hN1
  have hrewrite : 2 * (Mw * Lf + 2 * Mf * Lw) / (wmin * (N : ℝ)) = C / (N : ℝ) := by
    simp only [C]; field_simp [ne_of_gt hwmin, ne_of_gt hNpos]
  rw [hrewrite] at herr
  have hlt : C / (N : ℝ) < ε := by
    rw [div_lt_iff₀ hNpos]
    have h1 : C / ε < (N : ℝ) := lt_of_lt_of_le hM hNM
    have h2 := (div_lt_iff₀ hε).mp h1
    linarith
  exact lt_of_le_of_lt herr hlt

/-- **Condensed `LightProfinite.{0}` `[EffectiveEpi]` Curved 4D Riemannian Descent**:
    Two-verifier-reproducible curved 4D observables descend uniquely across any
    `LightProfinite` effective epimorphism with the exact curved continuum error bound. -/
theorem condensed_curved_riemann4D_descent
    {S T : LightProfinite.{0}} (π_cov : S ⟶ T) [CategoryTheory.EffectiveEpi π_cov]
    {w F : ℝ → ℝ → ℝ → ℝ → ℝ} {Mw Mf Lw Lf wmin δ : ℝ} (hwmin : 0 < wmin)
    (hbw : CoordBounded4D w Mw) (hbf : CoordBounded4D F Mf)
    (hlw : CoordLipschitz4D w Lw) (hlf : CoordLipschitz4D F Lf)
    (hw_ge : ∀ x₀ x₁ x₂ x₃, wmin ≤ w x₀ x₁ x₂ x₃)
    {N : ℕ} (hN : 0 < N)
    (g : C(S, ℝ))
    (hinv : ∀ s₁ s₂ : S, π_cov s₁ = π_cov s₂ → g s₁ = g s₂)
    (happrox : ∀ s : S, |g s - normalizedCurvedExpectation4D w F N| ≤ δ) :
    ∃! g_T : C(T, ℝ),
      (∀ s : S, g_T (π_cov s) = g s) ∧
      (∀ s : S, |g_T (π_cov s) - normalizedCurvedIntegral4D w F| ≤
        δ + 2 * (Mw * Lf + 2 * Mf * Lw) / (wmin * (N : ℝ))) := by
  rcases (D0.Condensed.two_verifier_reproducibility_iff_descent π_cov g).mp hinv with
    ⟨g_T, hpull, huniq⟩
  refine ⟨g_T, ⟨hpull, fun s => ?_⟩, fun g_T' ⟨hpull', _⟩ => huniq g_T' hpull'⟩
  rw [hpull s]
  have htri : |g s - normalizedCurvedIntegral4D w F| ≤
      |g s - normalizedCurvedExpectation4D w F N| +
      |normalizedCurvedExpectation4D w F N - normalizedCurvedIntegral4D w F| := by
    calc |g s - normalizedCurvedIntegral4D w F|
        = |(g s - normalizedCurvedExpectation4D w F N) +
            (normalizedCurvedExpectation4D w F N - normalizedCurvedIntegral4D w F)| := by ring_nf
      _ ≤ _ := abs_add_le _ _
  linarith [happrox s, normalizedCurvedExpectation4D_error_le hwmin hbw hbf hlw hlf hw_ge hN]

end D0.Condensed.CurvedLiquidRiemannHaar4D
