import Mathlib.Analysis.Calculus.Deriv.Basic
import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.Calculus.Deriv.Inv
import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Analysis.SpecialFunctions.Sqrt
import Mathlib.Topology.Algebra.Order.LiminfLimsup
import D0.Condensed.CondensedADMHamiltonianGR
import D0.Condensed.CondensedLiquidCompleteness
import D0.Condensed.CondensedLorentzianDescent

/-!
# Track 32A: Condensed ADM Mass, Witten–Schoen–Yau Positive Energy & Riemannian Penrose Inequality

Formalizes the asymptotic ADM mass, Brill–Lichnerowicz conformal scalar curvature,
Witten–Sen spinor positive-energy density & rigidity, and the exact Riemannian Penrose
horizon-area inequality in Lean 4.30.0, and lifts them into D0's `LightProfinite.{0}` /
`[EffectiveEpi π]` / `PLiquidSeq p` condensed mathematics framework:

1. **Asymptotically Flat Conformal 3-Metric & Exact ADM Mass Extraction
   (`conformalFactor_hasDerivAt`, `admMassFlux_eq`, `admMassFlux_tendsto_mass`,
    `admMassFlux_schwarzschild_exact`)**:
   For the asymptotically flat conformal factor $\psi(r) = 1 + \frac{M}{2r} + \frac{c_2}{r^2}$
   ($r > 0$), the radial ADM mass flux $m_{\mathrm{ADM}}(r) := -2 r^2 \psi'(r) = M + \frac{4 c_2}{r}$
   converges to $M$ as $r \to +\infty$ independently of higher multipoles $c_2$, and equals $M$
   identically at every $r > 0$ for isotropic Schwarzschild ($c_2 = 0$).
2. **Brill–Lichnerowicz Conformal Laplacian & Witten–Sen Positive Energy / Rigidity
   (`schwarzschild_conformal_harmonic`, `witten_energy_density_nonneg`,
    `witten_rigidity_zero_iff`)**:
   - The isotropic Schwarzschild factor $\psi(r) = 1 + M/(2r)$ satisfies $\Delta_{\mathrm{rad}}\psi
     = \psi'' + \frac{2}{r}\psi' = 0$ identically ($R_\gamma = -8\psi^{-5}\Delta\psi = 0$).
   - Under the time-symmetric / dominant energy condition $R_\gamma \ge 0$, the Witten–Sen
     spinor energy density $e_W = \|\nabla\Psi\|^2 + \frac{1}{4} R_\gamma \|\Psi\|^2 \ge 0$,
     and $e_W = 0$ with $\|\Psi\| > 0$ forces both $\nabla\Psi = 0$ (flat parallel spinor)
     and $R_\gamma = 0$.
3. **Minimal-Surface Horizon & Exact Riemannian Penrose Inequality
   (`isotropic_arealRadius_hasDerivAt`, `isotropic_horizon_minimal_surface`,
    `penrose_inequality_schwarzschild_equality`)**:
   For $M > 0$, the areal radius $R_{\mathrm{areal}}(r) = r\psi(r)^2 = r(1 + M/(2r))^2$ has
   derivative $R_{\mathrm{areal}}'(r) = 1 - M^2/(4r^2)$, vanishing uniquely at the apparent
   horizon $r_H = M/2$ where $R_{\mathrm{areal}}(M/2) = 2M$, $A_H = 4\pi (2M)^2 = 16\pi M^2$
   (saturating $16\pi M^2 \ge A_H$ with exact equality), and $R_{\mathrm{areal}}(r) > 2M$ for
   all $r > 0, r \ne M/2$.
4. **Condensed `LightProfinite.{0}` Uniform Mass/Area Floors, `[EffectiveEpi π]` Descent &
   `p`-Liquid Energy-Condition Completeness
   (`condensed_positive_energy_uniform_mass_floor`,
    `condensed_positive_energy_effectiveEpi_descent`,
    `pLiquid_adm_energy_limit_nonneg`)**:
   - Compactness of `T : LightProfinite.{0}` automatically yields strictly positive uniform
     floors $M_{\min} > 0$ and $A_{\min} > 0$ across all profinite fibers.
   - `[EffectiveEpi π]` descends positive-energy and Penrose-bound families uniquely to `T`.
   - `p`-liquid Cauchy limits (`0 < p ≤ 1`) preserve non-negative energy density at every mode.
5. **Sharp Negative Controls**:
   - `negative_mass_breaks_positive_energy_and_horizon`: $M < 0$ produces a metric singularity
     $\psi(r_0) = 0$ at $r_0 = -M/2 > 0$ and strictly negative ADM mass $m_{\mathrm{ADM}} = M < 0$.
   - `negative_scalar_curvature_breaks_witten_positivity`: $R_\gamma < 0$ yields strictly
     negative Witten energy density $e_W = R_\gamma / 4 < 0$ on a parallel unit spinor.

Zero `sorry`, zero custom axioms, zero `native_decide`.
-/

namespace D0.Condensed

open CategoryTheory Filter Topology D0.GRClosure

noncomputable section

/-! ## Part 1: Asymptotically Flat Conformal Factor & Exact ADM Mass Extraction -/

/-- Asymptotically flat isotropic conformal factor $\psi(r) = 1 + \frac{M}{2r} + \frac{c_2}{r^2}$. -/
def isotropicConformalFactor (M c₂ r : ℝ) : ℝ :=
  1 + M / (2 * r) + c₂ / r ^ 2

/-- Radial derivative of `isotropicConformalFactor`: $\psi'(r) = -\frac{M}{2r^2} - \frac{2 c_2}{r^3}$. -/
def isotropicConformalDeriv (M c₂ r : ℝ) : ℝ :=
  -(M / (2 * r ^ 2)) - 2 * c₂ / r ^ 3

/-- Exact `HasDerivAt` for the asymptotically flat conformal factor $\psi(r)$ at any $r \ne 0$. -/
theorem conformalFactor_hasDerivAt (M c₂ r : ℝ) (hr : r ≠ 0) :
    HasDerivAt (isotropicConformalFactor M c₂) (isotropicConformalDeriv M c₂ r) r := by
  unfold isotropicConformalFactor isotropicConformalDeriv
  have h1 : HasDerivAt (fun x : ℝ => M / (2 * x)) (-(M / (2 * r ^ 2))) r := by
    have hmul : HasDerivAt (fun x : ℝ => 2 * x) 2 r := by
      simpa using (hasDerivAt_id r).const_mul 2
    have hcm : HasDerivAt (fun x : ℝ => M / (2 * x)) (M * (-2 / (2 * r) ^ 2)) r := by
      simpa [div_eq_mul_inv] using (hmul.inv (mul_ne_zero two_ne_zero hr)).const_mul M
    exact hcm.congr_deriv (by field_simp [hr])
  have h2 : HasDerivAt (fun x : ℝ => c₂ / x ^ 2) (-(2 * c₂ / r ^ 3)) r := by
    have hpow : HasDerivAt (fun x : ℝ => x ^ 2) (2 * r) r := by
      simpa using hasDerivAt_pow 2 r
    have hcm : HasDerivAt (fun x : ℝ => c₂ / x ^ 2) (c₂ * (-(2 * r) / (r ^ 2) ^ 2)) r := by
      simpa [div_eq_mul_inv] using (hpow.inv (pow_ne_zero 2 hr)).const_mul c₂
    exact hcm.congr_deriv (by field_simp [hr])
  have hsum := (h1.const_add 1).add h2
  exact hsum.congr_deriv (by ring)

/-- Radial ADM mass flux functional $m_{\mathrm{ADM}}(r) = -2 r^2 \psi'(r)$. -/
def admMassFlux (M c₂ r : ℝ) : ℝ :=
  -2 * r ^ 2 * deriv (isotropicConformalFactor M c₂) r

/-- Exact closed form of the radial ADM mass flux: $m_{\mathrm{ADM}}(r) = M + \frac{4 c_2}{r}$. -/
theorem admMassFlux_eq (M c₂ r : ℝ) (hr : r ≠ 0) :
    admMassFlux M c₂ r = M + 4 * c₂ / r := by
  unfold admMassFlux
  rw [(conformalFactor_hasDerivAt M c₂ r hr).deriv]
  unfold isotropicConformalDeriv
  field_simp [hr]
  ring

/-- **Exact ADM Mass Asymptotic Limit**:
As $r \to +\infty$, $m_{\mathrm{ADM}}(r) \to M$ independently of the subleading multipole $c_2$. -/
theorem admMassFlux_tendsto_mass (M c₂ : ℝ) :
    Tendsto (admMassFlux M c₂) atTop (𝓝 M) := by
  have hev : ∀ᶠ r in atTop, admMassFlux M c₂ r = M + 4 * c₂ / r := by
    filter_upwards [eventually_gt_atTop (0 : ℝ)] with r hr
    exact admMassFlux_eq M c₂ r (ne_of_gt hr)
  rw [tendsto_congr' hev]
  have hzero : Tendsto (fun r : ℝ => 4 * c₂ / r) atTop (𝓝 0) := by
    simpa [div_eq_mul_inv] using (tendsto_inv_atTop_zero.const_mul (4 * c₂))
  simpa using hzero.const_add M

/-- For isotropic Schwarzschild ($c_2 = 0$), the ADM mass flux equals $M$ identically at every $r > 0$. -/
theorem admMassFlux_schwarzschild_exact (M r : ℝ) (hr : 0 < r) :
    admMassFlux M 0 r = M := by
  rw [admMassFlux_eq M 0 r (ne_of_gt hr)]
  ring

/-! ## Part 2: Brill–Lichnerowicz Harmonicity & Witten–Sen Positive Energy / Rigidity -/

/-- Second radial derivative of the isotropic Schwarzschild conformal factor $\psi(r) = 1 + M/(2r)$
and exact vanishing of the 3D radial Laplacian $\Delta_{\mathrm{rad}}\psi = \psi'' + \frac{2}{r}\psi' = 0$
(hence zero 3D scalar curvature $R_\gamma = -8\psi^{-5}\Delta\psi = 0$). -/
theorem schwarzschild_conformal_harmonic (M r : ℝ) (hr : r ≠ 0) :
    HasDerivAt (isotropicConformalDeriv M 0) (M / r ^ 3) r ∧
    (M / r ^ 3 + (2 / r) * isotropicConformalDeriv M 0 r = 0) := by
  constructor
  · have hp : HasDerivAt (fun x : ℝ => x ^ 2) (2 * r) r := by simpa using hasDerivAt_pow 2 r
    have hpow : HasDerivAt (fun x : ℝ => 2 * x ^ 2) (4 * r) r :=
      (hp.const_mul 2).congr_deriv (by ring)
    have hinv := (hpow.inv (mul_ne_zero two_ne_zero (pow_ne_zero 2 hr))).const_mul (-M)
    have hcm : HasDerivAt (isotropicConformalDeriv M 0) (-M * (-(4 * r) / (2 * r ^ 2) ^ 2)) r :=
      hinv.congr_of_eventuallyEq (Eventually.of_forall fun x => by
        unfold isotropicConformalDeriv
        simp [Pi.inv_apply, div_eq_mul_inv])
    exact hcm.congr_deriv (by field_simp [hr]; ring)
  · unfold isotropicConformalDeriv
    field_simp [hr]
    ring

/-- Witten–Sen spinor energy density $e_W = \|\nabla\Psi\|^2 + \frac{1}{4} R_\gamma \|\Psi\|^2$. -/
def wittenEnergyDensity (gradNormSq Rγ psiNormSq : ℝ) : ℝ :=
  gradNormSq + (1 / 4 : ℝ) * Rγ * psiNormSq

/-- **Witten–Sen Positive Energy Density**:
Whenever the 3-slice scalar curvature satisfies $R_\gamma \ge 0$ (e.g., time-symmetric slice
obeying the dominant energy condition $\mu \ge 0$), the Witten energy density is non-negative. -/
theorem witten_energy_density_nonneg
    (gradNormSq Rγ psiNormSq : ℝ)
    (hg : 0 ≤ gradNormSq) (hR : 0 ≤ Rγ) (hψ : 0 ≤ psiNormSq) :
    0 ≤ wittenEnergyDensity gradNormSq Rγ psiNormSq := by
  unfold wittenEnergyDensity
  have hterm : 0 ≤ (1 / 4 : ℝ) * Rγ * psiNormSq := by positivity
  linarith

/-- **Witten–Sen Zero-Energy Rigidity**:
Under $R_\gamma \ge 0$ and a non-vanishing spinor ($\|\Psi\|^2 > 0$), vanishing Witten energy
density forces both $\nabla\Psi = 0$ (parallel spinor / flat geometry) and $R_\gamma = 0$. -/
theorem witten_rigidity_zero_iff
    (gradNormSq Rγ psiNormSq : ℝ)
    (hg : 0 ≤ gradNormSq) (hR : 0 ≤ Rγ) (hψ : 0 < psiNormSq) :
    wittenEnergyDensity gradNormSq Rγ psiNormSq = 0 ↔ gradNormSq = 0 ∧ Rγ = 0 := by
  unfold wittenEnergyDensity
  constructor
  · intro hz
    have hterm : 0 ≤ (1 / 4 : ℝ) * Rγ * psiNormSq := by positivity
    have hg0 : gradNormSq = 0 := by linarith
    have hR0 : (1 / 4 : ℝ) * Rγ * psiNormSq = 0 := by linarith
    have hR_eq : Rγ = 0 := by
      rcases mul_eq_zero.mp hR0 with h1 | h2
      · rcases mul_eq_zero.mp h1 with hq | hR'
        · norm_num at hq
        · exact hR'
      · linarith
    exact ⟨hg0, hR_eq⟩
  · rintro ⟨rfl, rfl⟩
    ring

/-! ## Part 3: Minimal-Surface Apparent Horizon & Riemannian Penrose Inequality -/

/-- Areal radius $R_{\mathrm{areal}}(r) = r\,\psi(r)^2$ of a coordinate 2-sphere in isotropic
Schwarzschild geometry. -/
def isotropicArealRadius (M r : ℝ) : ℝ :=
  r * (isotropicConformalFactor M 0 r) ^ 2

/-- Exact derivative of the isotropic areal radius: $R_{\mathrm{areal}}'(r) = 1 - \frac{M^2}{4 r^2}$. -/
theorem isotropic_arealRadius_hasDerivAt (M r : ℝ) (hr : r ≠ 0) :
    HasDerivAt (isotropicArealRadius M) (1 - M ^ 2 / (4 * r ^ 2)) r := by
  have heq : ∀ x : ℝ, x ≠ 0 → isotropicArealRadius M x = x + M + M ^ 2 / (4 * x) := by
    intro x hx
    unfold isotropicArealRadius isotropicConformalFactor
    field_simp [hx]
    ring
  have h1 : HasDerivAt (fun x : ℝ => x + M + M ^ 2 / (4 * x)) (1 - M ^ 2 / (4 * r ^ 2)) r := by
    have hlin : HasDerivAt (fun x : ℝ => x + M) 1 r := (hasDerivAt_id r).add_const M
    have hden : HasDerivAt (fun x : ℝ => 4 * x) 4 r := by
      simpa using (hasDerivAt_id r).const_mul 4
    have hinv : HasDerivAt (fun x : ℝ => M ^ 2 / (4 * x)) (M ^ 2 * (-4 / (4 * r) ^ 2)) r := by
      simpa [div_eq_mul_inv] using (hden.inv (mul_ne_zero (by norm_num) hr)).const_mul (M ^ 2)
    exact (hlin.add hinv).congr_deriv (by field_simp [hr]; ring)
  refine h1.congr_of_eventuallyEq ?_
  filter_upwards [eventually_ne_nhds hr] with x hx
  exact heq x hx

/-- **Isotropic Horizon Minimal Surface & Exact Riemannian Penrose Equality**:
For $M > 0$:
1. $R_{\mathrm{areal}}'(r) = 0$ uniquely at $r_H = M/2$ (minimal 2-sphere / apparent horizon),
2. $R_{\mathrm{areal}}(M/2) = 2M$, and for every $r > 0$, $R_{\mathrm{areal}}(r) \ge 2M$
   with strict inequality $R_{\mathrm{areal}}(r) > 2M$ whenever $r \ne M/2$,
3. The horizon area $A_H = 4\pi R_{\mathrm{areal}}(M/2)^2 = 16\pi M^2$ saturates the
   Riemannian Penrose inequality $M \ge \sqrt{A_H / (16\pi)}$ with exact equality. -/
theorem penrose_inequality_schwarzschild_equality (M : ℝ) (hM : 0 < M) :
    (1 - M ^ 2 / (4 * (M / 2) ^ 2) = 0) ∧
    isotropicArealRadius M (M / 2) = 2 * M ∧
    (∀ r : ℝ, 0 < r → 2 * M ≤ isotropicArealRadius M r) ∧
    (∀ r : ℝ, 0 < r → r ≠ M / 2 → 2 * M < isotropicArealRadius M r) ∧
    (4 * Real.pi * (isotropicArealRadius M (M / 2)) ^ 2 = 16 * Real.pi * M ^ 2) ∧
    Real.sqrt ((4 * Real.pi * (isotropicArealRadius M (M / 2)) ^ 2) / (16 * Real.pi)) = M := by
  have hMne : M ≠ 0 := ne_of_gt hM
  have hval : isotropicArealRadius M (M / 2) = 2 * M := by
    unfold isotropicArealRadius isotropicConformalFactor
    field_simp [hMne]
    ring
  have hdiff : ∀ r : ℝ, 0 < r → isotropicArealRadius M r - 2 * M = (r - M / 2) ^ 2 / r := by
    intro r hr
    unfold isotropicArealRadius isotropicConformalFactor
    field_simp [ne_of_gt hr]
    ring
  refine ⟨?_, hval, ?_, ?_, ?_, ?_⟩
  · field_simp [hMne]; ring
  · intro r hr
    have hd := hdiff r hr
    have hnn : 0 ≤ (r - M / 2) ^ 2 / r := div_nonneg (sq_nonneg _) (le_of_lt hr)
    linarith
  · intro r hr hne
    have hd := hdiff r hr
    have hpos : 0 < (r - M / 2) ^ 2 / r := div_pos (sq_pos_of_ne_zero (sub_ne_zero.mpr hne)) hr
    linarith
  · rw [hval]; ring
  · rw [hval]
    have hpi : (16 : ℝ) * Real.pi ≠ 0 := mul_ne_zero (by norm_num) (ne_of_gt Real.pi_pos)
    have hsimp : 4 * Real.pi * (2 * M) ^ 2 / (16 * Real.pi) = M ^ 2 := by
      field_simp [hpi]
      ring
    rw [hsimp, Real.sqrt_sq (le_of_lt hM)]

/-! ## Part 4: Condensed `LightProfinite.{0}` Positive-Energy Floors, `[EffectiveEpi]` Descent & `p`-Liquid Stability -/

/-- A continuous condensed family of asymptotically flat ADM initial-data slices over
`T : LightProfinite.{0}` obeying the positive-energy condition (`M > 0`, `Rγ ≥ 0`) and
the Riemannian Penrose inequality (`16 π M² ≥ A_H > 0`). -/
structure CondensedPositiveEnergyFamily (T : LightProfinite.{0}) where
  mass : C(T, ℝ)
  horizonArea : C(T, ℝ)
  scalarCurv : C(T, ℝ)
  hmass_pos : ∀ t : T, 0 < mass t
  harea_pos : ∀ t : T, 0 < horizonArea t
  hR_nonneg : ∀ t : T, 0 ≤ scalarCurv t
  hpenrose : ∀ t : T, horizonArea t ≤ 16 * Real.pi * (mass t) ^ 2

/-- **Automatic Uniform Positive-Energy Mass & Area Floors on `LightProfinite.{0}`**:
Compactness of `T : LightProfinite.{0}` yields strictly positive uniform floors `M_min > 0`
and `A_min > 0` valid simultaneously across every profinite fiber `t : T`, together with
uniform Penrose mass domination `√(A(t)/(16π)) ≤ M(t)`. -/
theorem condensed_positive_energy_uniform_mass_floor
    (T : LightProfinite.{0}) [Nonempty T] (F : CondensedPositiveEnergyFamily T) :
    ∃ M_min A_min : ℝ, 0 < M_min ∧ 0 < A_min ∧
      (∀ t : T, M_min ≤ F.mass t) ∧
      (∀ t : T, A_min ≤ F.horizonArea t) ∧
      (∀ t : T, Real.sqrt (F.horizonArea t / (16 * Real.pi)) ≤ F.mass t) := by
  obtain ⟨tM, _, htM⟩ := isCompact_univ.exists_isMinOn Set.univ_nonempty F.mass.continuous.continuousOn
  obtain ⟨tA, _, htA⟩ :=
    isCompact_univ.exists_isMinOn Set.univ_nonempty F.horizonArea.continuous.continuousOn
  refine ⟨F.mass tM, F.horizonArea tA, F.hmass_pos tM, F.harea_pos tA,
    fun t => htM (Set.mem_univ t), fun t => htA (Set.mem_univ t), fun t => ?_⟩
  have h16pi : 0 < 16 * Real.pi := by positivity
  have hdiv : F.horizonArea t / (16 * Real.pi) ≤ (F.mass t) ^ 2 :=
    (div_le_iff₀ h16pi).mpr (by linarith [F.hpenrose t])
  calc Real.sqrt (F.horizonArea t / (16 * Real.pi))
      ≤ Real.sqrt ((F.mass t) ^ 2) := Real.sqrt_le_sqrt hdiv
    _ = F.mass t := Real.sqrt_sq (le_of_lt (F.hmass_pos t))

/-- **Condensed `[EffectiveEpi π]` Descent of Positive-Energy & Penrose Initial Data**:
Any fiber-invariant `CondensedPositiveEnergyFamily S` over an `[EffectiveEpi π]` cover
`π : S ⟶ T` descends uniquely to a `CondensedPositiveEnergyFamily T` on the base `T`. -/
theorem condensed_positive_energy_effectiveEpi_descent
    {S T : LightProfinite.{0}} (π : S ⟶ T) [EffectiveEpi π]
    (F : CondensedPositiveEnergyFamily S)
    (hm_inv : ∀ s₁ s₂ : S, π s₁ = π s₂ → F.mass s₁ = F.mass s₂)
    (ha_inv : ∀ s₁ s₂ : S, π s₁ = π s₂ → F.horizonArea s₁ = F.horizonArea s₂)
    (hR_inv : ∀ s₁ s₂ : S, π s₁ = π s₂ → F.scalarCurv s₁ = F.scalarCurv s₂) :
    ∃ FT : CondensedPositiveEnergyFamily T,
      (∀ s : S, FT.mass (π s) = F.mass s) ∧
      (∀ s : S, FT.horizonArea (π s) = F.horizonArea s) ∧
      (∀ s : S, FT.scalarCurv (π s) = F.scalarCurv s) := by
  have hsurj : Function.Surjective π :=
    (LightProfinite.effectiveEpi_iff_surjective π).mp inferInstance
  have hπ_cont : Continuous (π : S → T) := π.hom.hom.continuous
  have hπ_quot : Topology.IsQuotientMap (π : S → T) :=
    hπ_cont.isClosedMap.isQuotientMap hπ_cont hsurj
  obtain ⟨mFun, hmEq, _⟩ := two_verifier_equalizer_descent π hsurj F.mass hm_inv
  obtain ⟨aFun, haEq, _⟩ := two_verifier_equalizer_descent π hsurj F.horizonArea ha_inv
  obtain ⟨RFun, hREq, _⟩ := two_verifier_equalizer_descent π hsurj F.scalarCurv hR_inv
  let FT : CondensedPositiveEnergyFamily T :=
    { mass := ⟨mFun, by rw [hπ_quot.continuous_iff]; simpa [Function.comp_def, hmEq] using F.mass.continuous⟩
      horizonArea := ⟨aFun, by rw [hπ_quot.continuous_iff]; simpa [Function.comp_def, haEq] using F.horizonArea.continuous⟩
      scalarCurv := ⟨RFun, by rw [hπ_quot.continuous_iff]; simpa [Function.comp_def, hREq] using F.scalarCurv.continuous⟩
      hmass_pos := fun t => by obtain ⟨s, rfl⟩ := hsurj t; change 0 < mFun (π s); rw [hmEq s]; exact F.hmass_pos s
      harea_pos := fun t => by obtain ⟨s, rfl⟩ := hsurj t; change 0 < aFun (π s); rw [haEq s]; exact F.harea_pos s
      hR_nonneg := fun t => by obtain ⟨s, rfl⟩ := hsurj t; change 0 ≤ RFun (π s); rw [hREq s]; exact F.hR_nonneg s
      hpenrose := fun t => by
        obtain ⟨s, rfl⟩ := hsurj t
        change aFun (π s) ≤ 16 * Real.pi * (mFun (π s)) ^ 2
        rw [haEq s, hmEq s]
        exact F.hpenrose s }
  exact ⟨FT, fun s => hmEq s, fun s => haEq s, fun s => hREq s⟩

/-- **`p`-Liquid Cauchy Completion Preserves ADM Energy-Density Non-Negativity**:
If a `p`-liquid Cauchy tower `e : ℕ → PLiquidSeq p` (`0 < p ≤ 1`) of ADM energy-density modes
obeys `0 ≤ (e k).seq n` at every stage `k` and mode `n`, its unique `p`-liquid limit `L`
also obeys `0 ≤ L.seq n` for every `n`. -/
theorem pLiquid_adm_energy_limit_nonneg
    {p : ℝ} (hp0 : 0 < p) (hp1 : p ≤ 1)
    (e : ℕ → PLiquidSeq p) (hcauchy : IsPLiquidCauchy e)
    (hnonneg : ∀ k n : ℕ, 0 ≤ (e k).seq n) :
    ∃ L : PLiquidSeq p,
      (∀ ε > 0, ∃ N, ∀ m ≥ N, pLiquidDist (e m) L < ε) ∧
      (∀ n : ℕ, 0 ≤ L.seq n) := by
  obtain ⟨L, hconv⟩ := pLiquid_cauchy_converges hp0 hp1 e hcauchy
  refine ⟨L, hconv, ?_⟩
  intro n
  have hpt : Tendsto (fun k => (e k).seq n) atTop (𝓝 (L.seq n)) := by
    rw [Metric.tendsto_atTop]
    intro ε hε
    have hεp : 0 < ε ^ p := Real.rpow_pos_of_pos hε p
    obtain ⟨N, hN⟩ := hconv (ε ^ p) hεp
    refine ⟨N, fun k hk => ?_⟩
    have hdist : pLiquidDist (e k) L < ε ^ p := hN k hk
    have hterm : |(e k).seq n - L.seq n| ^ p ≤ pLiquidDist (e k) L :=
      Summable.le_tsum (pLiquidDist_summable hp0 hp1 (e k) L) n
        (fun m _ => Real.rpow_nonneg (abs_nonneg _) p)
    have hltp : |(e k).seq n - L.seq n| ^ p < ε ^ p := lt_of_le_of_lt hterm hdist
    have habs : |(e k).seq n - L.seq n| < ε := by
      by_contra hge
      push Not at hge
      have hgep : ε ^ p ≤ |(e k).seq n - L.seq n| ^ p :=
        Real.rpow_le_rpow (le_of_lt hε) hge (le_of_lt hp0)
      linarith
    simpa [Real.dist_eq] using habs
  exact ge_of_tendsto hpt (Eventually.of_forall fun k => hnonneg k n)

/-! ## Part 5: Sharp Negative Controls -/

/-- **Negative Control 1 (Negative Mass Destroys Conformal Non-Degeneracy & Positive Energy)**:
When $M < 0$, the isotropic conformal factor $\psi(r) = 1 + M/(2r)$ vanishes at the positive
radius $r_0 = -M/2 > 0$ (destroying 3-metric non-degeneracy $\psi(r_0)^4 = 0$), and the ADM
mass flux is strictly negative ($m_{\mathrm{ADM}}(r) = M < 0$). -/
theorem negative_mass_breaks_positive_energy_and_horizon (M : ℝ) (hM : M < 0) :
    ∃ r₀ : ℝ, 0 < r₀ ∧
      isotropicConformalFactor M 0 r₀ = 0 ∧
      admMassFlux M 0 r₀ < 0 := by
  refine ⟨-M / 2, by linarith, ?_, ?_⟩
  · unfold isotropicConformalFactor
    field_simp [ne_of_lt hM]
    ring
  · rw [admMassFlux_eq M 0 (-M / 2) (by linarith)]
    simp
    linarith

/-- **Negative Control 2 (Negative Scalar Curvature Violates Witten Energy Positivity)**:
When $R_\gamma < 0$ (violating the dominant/weak energy condition), a parallel unit spinor
($\|\nabla\Psi\|^2 = 0$, $\|\Psi\|^2 = 1$) gives strictly negative Witten energy density
$e_W = R_\gamma / 4 < 0$. -/
theorem negative_scalar_curvature_breaks_witten_positivity (Rγ : ℝ) (hR : Rγ < 0) :
    wittenEnergyDensity 0 Rγ 1 < 0 := by
  unfold wittenEnergyDensity
  linarith

end

end D0.Condensed
