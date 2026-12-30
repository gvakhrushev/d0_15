import Mathlib.Analysis.Calculus.Deriv.Basic
import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.Calculus.Deriv.Inv
import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Analysis.SpecialFunctions.Sqrt
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
import D0.Condensed.RecordProfile
import D0.Condensed.CondensedLiquidCompleteness

/-!
# Track 32A. Radial flux, scalar inequalities and descent of prescribed data

For a specific radial factor the flux defined below tends to its parameter M
of either sign. The Schwarzschild profile gives a radius minimum and an area
identity for M > 0. We do not identify the flux with a geometric surface
integral, construct initial data or prove an apparent horizon exists.

The Witten expression is a polynomial in three real numbers, with no spinor
equation or identity tying its integral to M. For families the sign of the
mass and the area bound are inputs. The results concern compactness, descent
and coordinatewise signs in the real sequence model of Track 28A. They do not
prove a positive mass theorem, geometric rigidity or a general Penrose inequality.
-/

namespace D0.Condensed

open CategoryTheory Filter Topology

noncomputable section

/-! ## The radial profile and its flux -/

/-- Prescribed radial factor with one inverse-square correction. -/
def isotropicConformalFactor (M c₂ r : ℝ) : ℝ :=
  1 + M / (2 * r) + c₂ / r ^ 2

/-- Candidate radial derivative away from zero. -/
def isotropicConformalDeriv (M c₂ r : ℝ) : ℝ :=
  -(M / (2 * r ^ 2)) - 2 * c₂ / r ^ 3

/-- Derivative at any nonzero radius. -/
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

/-- Radial flux defined by the derivative of the supplied factor. -/
def admMassFlux (M c₂ r : ℝ) : ℝ :=
  -2 * r ^ 2 * deriv (isotropicConformalFactor M c₂) r

/-- The correction to M is exactly 4 c₂ / r away from zero. -/
theorem admMassFlux_eq (M c₂ r : ℝ) (hr : r ≠ 0) :
    admMassFlux M c₂ r = M + 4 * c₂ / r := by
  unfold admMassFlux
  rw [(conformalFactor_hasDerivAt M c₂ r hr).deriv]
  unfold isotropicConformalDeriv
  field_simp [hr]
  ring

/-- The correction vanishes at infinity for every fixed c₂ and every real M. -/
theorem admMassFlux_tendsto_mass (M c₂ : ℝ) :
    Tendsto (admMassFlux M c₂) atTop (𝓝 M) := by
  have hev : ∀ᶠ r in atTop, admMassFlux M c₂ r = M + 4 * c₂ / r := by
    filter_upwards [eventually_gt_atTop (0 : ℝ)] with r hr
    exact admMassFlux_eq M c₂ r (ne_of_gt hr)
  rw [tendsto_congr' hev]
  have hzero : Tendsto (fun r : ℝ => 4 * c₂ / r) atTop (𝓝 0) := by
    simpa [div_eq_mul_inv] using (tendsto_inv_atTop_zero.const_mul (4 * c₂))
  simpa using hzero.const_add M

/-- With c₂ = 0 the flux is M at every positive radius. -/
theorem admMassFlux_schwarzschild_exact (M r : ℝ) (hr : 0 < r) :
    admMassFlux M 0 r = M := by
  rw [admMassFlux_eq M 0 r (ne_of_gt hr)]
  ring

/-! ## Radial harmonicity and a scalar density -/

/-- The radial Laplacian expression vanishes away from zero at c₂ = 0.
There is no metric or curvature calculation in this identity. -/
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

/-- Scalar expression with independent inputs for two squared norms and curvature. -/
def wittenEnergyDensity (gradNormSq Rγ psiNormSq : ℝ) : ℝ :=
  gradNormSq + (1 / 4 : ℝ) * Rγ * psiNormSq

/-- Exact scalar sign test, allowing a negative curvature term to be
offset by the first input. -/
theorem witten_energy_density_nonneg_iff (g R ψ : ℝ) :
    0 ≤ wittenEnergyDensity g R ψ ↔ -4 * g ≤ R * ψ := by
  unfold wittenEnergyDensity
  constructor <;> intro h <;> linarith

/-- Nonnegative inputs suffice for a nonnegative scalar value. -/
theorem witten_energy_density_nonneg
    (gradNormSq Rγ psiNormSq : ℝ)
    (hg : 0 ≤ gradNormSq) (hR : 0 ≤ Rγ) (hψ : 0 ≤ psiNormSq) :
    0 ≤ wittenEnergyDensity gradNormSq Rγ psiNormSq := by
  exact (witten_energy_density_nonneg_iff _ _ _).mpr
    (le_trans (by linarith : -4 * gradNormSq ≤ 0) (mul_nonneg hR hψ))

/-- It suffices that both summands have nonnegative sign. At ψ = 0
the value puts no constraint on R. -/
theorem witten_energy_density_zero_iff (g R ψ : ℝ) (hg : 0 ≤ g) (hprod : 0 ≤ R * ψ) :
    wittenEnergyDensity g R ψ = 0 ↔ g = 0 ∧ (R = 0 ∨ ψ = 0) := by
  unfold wittenEnergyDensity
  rw [← mul_eq_zero]
  constructor
  · intro h
    constructor <;> linarith
  · rintro ⟨rfl, h⟩
    linarith

/-- With strictly positive psiNormSq, zero density forces both remaining inputs to vanish. -/
theorem witten_rigidity_zero_iff
    (gradNormSq Rγ psiNormSq : ℝ)
    (hg : 0 ≤ gradNormSq) (hR : 0 ≤ Rγ) (hψ : 0 < psiNormSq) :
    wittenEnergyDensity gradNormSq Rγ psiNormSq = 0 ↔ gradNormSq = 0 ∧ Rγ = 0 := by
  rw [witten_energy_density_zero_iff _ _ _ hg (mul_nonneg hR hψ.le), or_iff_left hψ.ne']

/-! ## The Schwarzschild radius profile -/

/-- Radius function for the c₂ = 0 profile. -/
def isotropicArealRadius (M r : ℝ) : ℝ :=
  r * (isotropicConformalFactor M 0 r) ^ 2

/-- Radial derivative away from zero. -/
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

/-- On the positive radial domain the only possible critical radius is
|M| / 2. For M = 0 there is none, and for negative M the factor vanishes there. -/
theorem isotropic_arealRadius_critical_iff (M r : ℝ) (hr : 0 < r) :
    HasDerivAt (isotropicArealRadius M) 0 r ↔ r = |M| / 2 := by
  have hd := isotropic_arealRadius_hasDerivAt M r hr.ne'
  have he : (1 - M ^ 2 / (4 * r ^ 2) = 0) ↔ r = |M| / 2 := by
    rw [sub_eq_zero, eq_div_iff (by positivity : (4 : ℝ) * r ^ 2 ≠ 0),
      ← sq_eq_sq₀ hr.le (by positivity : 0 ≤ |M| / 2), div_pow, sq_abs]
    constructor <;> intro h <;> linarith
  exact ⟨fun h => he.mp (hd.unique h), fun h => hd.congr_deriv (he.mpr h)⟩

/-- For positive M the unique minimum on r > 0 occurs at M / 2. Converting
the minimum radius to 4π times its square gives the Schwarzschild equality. -/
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
  · have hcrit := (isotropic_arealRadius_critical_iff M (M / 2) (by positivity)).mpr
      (by rw [abs_of_pos hM])
    exact (isotropic_arealRadius_hasDerivAt M (M / 2) (by positivity)).unique hcrit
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

/-! ## Bounds, descent and nonnegative sequence limits -/

/-- Three continuous scalar fields with the indicated signs and area bound
as hypotheses. No geometric realization or relation to the radial flux is imposed. -/
structure CondensedPositiveEnergyFamily (T : LightProfinite.{0}) where
  mass : C(T, ℝ)
  horizonArea : C(T, ℝ)
  scalarCurv : C(T, ℝ)
  hmass_pos : ∀ t : T, 0 < mass t
  harea_pos : ∀ t : T, 0 < horizonArea t
  hR_nonneg : ∀ t : T, 0 ≤ scalarCurv t
  hpenrose : ∀ t : T, horizonArea t ≤ 16 * Real.pi * (mass t) ^ 2

/-- Squaring loses the sign of M. The area bound alone controls |M|. -/
theorem area_bound_iff_sqrt_le_abs (M A : ℝ) :
    A ≤ 16 * Real.pi * M ^ 2 ↔ Real.sqrt (A / (16 * Real.pi)) ≤ |M| := by
  rw [Real.sqrt_le_iff, and_iff_right (abs_nonneg M), sq_abs,
    div_le_iff₀ (by positivity : (0 : ℝ) < 16 * Real.pi), mul_comm (M ^ 2)]

/-- A positive continuous area on a compact space and the area bound give a
uniform mass floor if the mass is nonnegative. This needs neither continuity
of mass, a curvature hypothesis nor an inhabited parameter space. -/
theorem mass_area_uniform_floor_of_compact
    {X : Type*} [TopologicalSpace X] [CompactSpace X]
    (mass : X → ℝ) (area : C(X, ℝ))
    (hm : ∀ x, 0 ≤ mass x) (ha : ∀ x, 0 < area x)
    (hbound : ∀ x, area x ≤ 16 * Real.pi * (mass x) ^ 2) :
    ∃ M_min A_min : ℝ, 0 < M_min ∧ 0 < A_min ∧
      (∀ x, M_min ≤ mass x) ∧ (∀ x, A_min ≤ area x) ∧
      (∀ x, Real.sqrt (area x / (16 * Real.pi)) ≤ mass x) := by
  obtain ⟨a, ha0, hle⟩ := isCompact_univ.exists_forall_le' area.continuous.continuousOn
    (fun x _ => ha x)
  have hroot (x : X) : Real.sqrt (area x / (16 * Real.pi)) ≤ mass x := by
    simpa only [abs_of_nonneg (hm x)] using (area_bound_iff_sqrt_le_abs _ _).mp (hbound x)
  have hπ : (0 : ℝ) < 16 * Real.pi := by positivity
  refine ⟨Real.sqrt (a / (16 * Real.pi)), a, Real.sqrt_pos.mpr (div_pos ha0 hπ),
    ha0, fun x => ?_, fun x => hle x (Set.mem_univ x), hroot⟩
  exact (Real.sqrt_le_sqrt (div_le_div_of_nonneg_right (hle x (Set.mem_univ x)) hπ.le)).trans
    (hroot x)

/-- The original specialization to a nonempty light profinite family. -/
theorem condensed_positive_energy_uniform_mass_floor
    (T : LightProfinite.{0}) [Nonempty T] (F : CondensedPositiveEnergyFamily T) :
    ∃ M_min A_min : ℝ, 0 < M_min ∧ 0 < A_min ∧
      (∀ t : T, M_min ≤ F.mass t) ∧
      (∀ t : T, A_min ≤ F.horizonArea t) ∧
      (∀ t : T, Real.sqrt (F.horizonArea t / (16 * Real.pi)) ≤ F.mass t) := by
  exact mass_area_uniform_floor_of_compact F.mass F.horizonArea (fun x => (F.hmass_pos x).le)
    F.harea_pos F.hpenrose

/-- The three fibre-invariant scalar fields descend uniquely, preserving
the given pointwise inequalities. -/
theorem condensed_positive_energy_unique_descent
    {S T : LightProfinite.{0}} (π : S ⟶ T) [EffectiveEpi π]
    (F : CondensedPositiveEnergyFamily S)
    (hm_inv : ∀ s₁ s₂ : S, π s₁ = π s₂ → F.mass s₁ = F.mass s₂)
    (ha_inv : ∀ s₁ s₂ : S, π s₁ = π s₂ → F.horizonArea s₁ = F.horizonArea s₂)
    (hR_inv : ∀ s₁ s₂ : S, π s₁ = π s₂ → F.scalarCurv s₁ = F.scalarCurv s₂) :
    ∃! FT : CondensedPositiveEnergyFamily T,
      (∀ s : S, FT.mass (π s) = F.mass s) ∧
      (∀ s : S, FT.horizonArea (π s) = F.horizonArea s) ∧
      (∀ s : S, FT.scalarCurv (π s) = F.scalarCurv s) := by
  have hsurj : Function.Surjective π :=
    (LightProfinite.effectiveEpi_iff_surjective π).mp inferInstance
  have hπ_cont : Continuous (π : S → T) := π.hom.hom.continuous
  obtain ⟨m, hm, um⟩ :=
    (Records.continuous_readout_iff (π : S → T) hπ_cont hsurj F.mass F.mass.continuous).mp hm_inv
  obtain ⟨a, ha, ua⟩ :=
    (Records.continuous_readout_iff (π : S → T) hπ_cont hsurj F.horizonArea
      F.horizonArea.continuous).mp ha_inv
  obtain ⟨R, hR, uR⟩ :=
    (Records.continuous_readout_iff (π : S → T) hπ_cont hsurj F.scalarCurv
      F.scalarCurv.continuous).mp hR_inv
  let FT : CondensedPositiveEnergyFamily T :=
    { mass := m
      horizonArea := a
      scalarCurv := R
      hmass_pos := fun t => by
        obtain ⟨s, rfl⟩ := hsurj t
        rw [hm s]
        exact F.hmass_pos s
      harea_pos := fun t => by
        obtain ⟨s, rfl⟩ := hsurj t
        rw [ha s]
        exact F.harea_pos s
      hR_nonneg := fun t => by
        obtain ⟨s, rfl⟩ := hsurj t
        rw [hR s]
        exact F.hR_nonneg s
      hpenrose := fun t => by
        obtain ⟨s, rfl⟩ := hsurj t
        rw [ha s, hm s]
        exact F.hpenrose s }
  refine ⟨FT, ⟨hm, ha, hR⟩, ?_⟩
  rintro ⟨m', a', R', _, _, _, _⟩ ⟨hm', ha', hR'⟩
  have hm_eq := um m' hm'
  have ha_eq := ua a' ha'
  have hR_eq := uR R' hR'
  subst m' a' R'
  rfl

/-- Existence statement for the same three prescribed fields and their bounds. -/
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
  exact (condensed_positive_energy_unique_descent π F hm_inv ha_inv hR_inv).exists

/-- Each coordinate need only be nonnegative at arbitrarily late stages.
The stages can depend on the coordinate. -/
theorem pLiquid_limit_nonneg_of_frequent
    {p : ℝ} (hp0 : 0 < p) (hp1 : p ≤ 1)
    (e : ℕ → PLiquidSeq p) (hcauchy : IsPLiquidCauchy e)
    (hnonneg : ∀ n N : ℕ, ∃ k ≥ N, 0 ≤ (e k).seq n) :
    ∃ L : PLiquidSeq p,
      (∀ ε > 0, ∃ N, ∀ m ≥ N, pLiquidDist (e m) L < ε) ∧
      (∀ n : ℕ, 0 ≤ L.seq n) := by
  obtain ⟨L, hconv⟩ := pLiquid_cauchy_converges hp0 hp1 e hcauchy
  refine ⟨L, hconv, fun n => ?_⟩
  by_contra! hneg
  have hpos := neg_pos.mpr hneg
  obtain ⟨N, hN⟩ := hconv ((-L.seq n) ^ p) (Real.rpow_pos_of_pos hpos p)
  obtain ⟨k, hk, hsign⟩ := hnonneg n N
  have hle : -L.seq n ≤ |(e k).seq n - L.seq n| :=
    le_trans (by linarith : -L.seq n ≤ (e k).seq n - L.seq n) (le_abs_self _)
  exact (not_le_of_gt (hN k hk)) ((Real.rpow_le_rpow hpos.le hle hp0.le).trans
    (pLiquid_coord_le_dist hp0 hp1 (e k) L n))

/-- In the real ℓᵖ model, nonnegative coordinates at every stage suffice.
Only the limiting sequence is unique. The distance ignores the stored bound. -/
theorem pLiquid_adm_energy_limit_nonneg
    {p : ℝ} (hp0 : 0 < p) (hp1 : p ≤ 1)
    (e : ℕ → PLiquidSeq p) (hcauchy : IsPLiquidCauchy e)
    (hnonneg : ∀ k n : ℕ, 0 ≤ (e k).seq n) :
    ∃ L : PLiquidSeq p,
      (∀ ε > 0, ∃ N, ∀ m ≥ N, pLiquidDist (e m) L < ε) ∧
      (∀ n : ℕ, 0 ≤ L.seq n) := by
  exact pLiquid_limit_nonneg_of_frequent hp0 hp1 e hcauchy
    (fun n N => ⟨N, le_rfl, hnonneg N n⟩)

/-! ## Checks on sign assumptions -/

/-- For negative M, the c₂ = 0 factor has a zero at positive radius
and its radial flux there is negative. This does not classify horizons. -/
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

/-- At the numerical inputs 0 and 1 the sign is the sign of Rγ.
These inputs do not exhibit a spinor on a particular space. -/
theorem negative_scalar_curvature_breaks_witten_positivity (Rγ : ℝ) (hR : Rγ < 0) :
    wittenEnergyDensity 0 Rγ 1 < 0 := by
  unfold wittenEnergyDensity
  linarith

end

end D0.Condensed
