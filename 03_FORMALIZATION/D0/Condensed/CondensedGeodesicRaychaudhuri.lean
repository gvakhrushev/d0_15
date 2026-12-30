import Mathlib.Analysis.Calculus.Deriv.Basic
import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.Calculus.Deriv.Inv
import Mathlib.Analysis.Calculus.Deriv.MeanValue
import D0.Condensed.CondensedLiquidCompleteness
import D0.Condensed.CondensedLorentzianDescent

/-!
# Track 31B. Scalar Raychaudhuri comparison and families of initial values

Research draft. We assume a scalar differential equation for real functions.
For positive `d` and negative initial value, a nonnegative sum of the two
source terms gives the strict endpoint bound `T < d / (-θ 0)` on a closed
interval of existence. The zero-source solution shows the bound is sharp.
Its left limit at the critical time is negative infinity.

No spacetime, geodesic equation, congruence or Jacobi fields are constructed.
Loss of a finite expansion scalar alone does not imply a geodesic ends.
The historical theorem names do not establish a focal point, trapped surface
or the global hypotheses and conclusion of a singularity theorem.

Compactness bounds the scalar expression for a continuous family of initial
values. A separate ℓᵖ calculation passes coordinate signs to a limit.
Neither argument produces a solution of a spacetime evolution equation.
-/

namespace D0.Condensed

open CategoryTheory Filter Topology D0.GRClosure

noncomputable section

/-! ## Comparison for a scalar differential equation -/

/-- Supplied scalar law at one time. Here `σSq` and `RicUU` are arbitrary
real functions. Their signs and geometric interpretation are separate inputs. -/
def RaychaudhuriEq (d : ℝ) (θ σSq RicUU : ℝ → ℝ) (τ : ℝ) : Prop :=
  HasDerivAt θ (-(θ τ) ^ 2 / d - σSq τ - RicUU τ) τ

/-- For the specified equation, the derivative bound uses exactly the
sign of the sum. This equivalence is local to the comparison step. -/
theorem raychaudhuri_comparison_iff_sum {d : ℝ} {θ σSq RicUU : ℝ → ℝ} {τ : ℝ}
    (hEq : RaychaudhuriEq d θ σSq RicUU τ) :
    deriv θ τ ≤ -(θ τ) ^ 2 / d ↔ 0 ≤ σSq τ + RicUU τ := by
  rw [hEq.deriv]
  constructor <;> intro h <;> linarith

/-- Separate nonnegative source terms suffice for the comparison. -/
theorem raychaudhuri_focusing_inequality
    (d : ℝ) (hd : 0 < d) (θ σSq RicUU : ℝ → ℝ) (τ : ℝ)
    (hEq : RaychaudhuriEq d θ σSq RicUU τ)
    (hσ : 0 ≤ σSq τ) (hRic : 0 ≤ RicUU τ) :
    deriv θ τ ≤ -(θ τ) ^ 2 / d ∧ deriv θ τ ≤ 0 := by
  have h := (raychaudhuri_comparison_iff_sum hEq).mpr (add_nonneg hσ hRic)
  exact ⟨h, h.trans (div_nonpos_of_nonpos_of_nonneg (neg_nonpos.mpr (sq_nonneg _)) hd.le)⟩

/-- A nonpositive derivative on the closed interval orders its endpoint values. -/
lemma nonincreasing_of_hasDerivAt_nonpos
    {f f' : ℝ → ℝ} {a b : ℝ} (hab : a ≤ b)
    (hderiv : ∀ τ ∈ Set.Icc a b, HasDerivAt f (f' τ) τ)
    (hnonpos : ∀ τ ∈ Set.Icc a b, f' τ ≤ 0) :
    f b ≤ f a := by
  rcases eq_or_lt_of_le hab with rfl | hlt
  · exact le_rfl
  · have hcont : ContinuousOn f (Set.Icc a b) :=
      fun τ hτ => (hderiv τ hτ).continuousAt.continuousWithinAt
    have hdiff : DifferentiableOn ℝ f (Set.Ioo a b) :=
      fun τ hτ => (hderiv τ ⟨le_of_lt hτ.1, le_of_lt hτ.2⟩).differentiableAt.differentiableWithinAt
    obtain ⟨c, hc, hslope⟩ := exists_deriv_eq_slope f hlt hcont hdiff
    have hc_icc : c ∈ Set.Icc a b := ⟨le_of_lt hc.1, le_of_lt hc.2⟩
    have hdc : deriv f c = f' c := (hderiv c hc_icc).deriv
    have hle0 : (f b - f a) / (b - a) ≤ 0 := by
      rw [← hslope, hdc]
      exact hnonpos c hc_icc
    have hpos : 0 < b - a := sub_pos.mpr hlt
    have hsub : f b - f a ≤ 0 := by
      have hm := mul_nonpos_of_nonpos_of_nonneg hle0 (le_of_lt hpos)
      rwa [div_mul_cancel₀ _ (ne_of_gt hpos)] at hm
    linarith

/-- Apply the preceding comparison to the negative of the function. -/
lemma nondecreasing_of_hasDerivAt_nonneg
    {f f' : ℝ → ℝ} {a b : ℝ} (hab : a ≤ b)
    (hderiv : ∀ τ ∈ Set.Icc a b, HasDerivAt f (f' τ) τ)
    (hnonneg : ∀ τ ∈ Set.Icc a b, 0 ≤ f' τ) :
    f a ≤ f b := by
  have h := nonincreasing_of_hasDerivAt_nonpos (f := fun τ => -f τ) (f' := fun τ => -f' τ) hab
    (fun τ hτ => (hderiv τ hτ).neg) (fun τ hτ => neg_nonpos.mpr (hnonneg τ hτ))
  linarith

/-- For negative initial data the expansion stays negative, and its
reciprocal grows at least linearly. Only the sum needs a sign. -/
theorem raychaudhuri_reciprocal_growth_of_sum
    (d T : ℝ) (hd : 0 < d)
    (θ σSq RicUU : ℝ → ℝ)
    (hEq : ∀ τ ∈ Set.Icc 0 T, RaychaudhuriEq d θ σSq RicUU τ)
    (hsum : ∀ τ ∈ Set.Icc 0 T, 0 ≤ σSq τ + RicUU τ)
    (hinit : θ 0 < 0) :
    (∀ τ ∈ Set.Icc 0 T, θ τ ≤ θ 0 ∧ θ τ < 0) ∧
    (∀ τ ∈ Set.Icc 0 T, 1 / θ 0 + τ / d ≤ 1 / θ τ) := by
  have hθ_neg : ∀ τ ∈ Set.Icc 0 T, θ τ ≤ θ 0 ∧ θ τ < 0 := by
    intro τ hτ
    have hle : θ τ ≤ θ 0 :=
      nonincreasing_of_hasDerivAt_nonpos hτ.1
        (fun s hs => hEq s ⟨hs.1, le_trans hs.2 hτ.2⟩)
        (fun s hs => by
          have hsT : s ∈ Set.Icc 0 T := ⟨hs.1, le_trans hs.2 hτ.2⟩
          have hsq : 0 ≤ (θ s) ^ 2 / d := div_nonneg (sq_nonneg (θ s)) (le_of_lt hd)
          have hneg : -(θ s) ^ 2 / d = -((θ s) ^ 2 / d) := by ring
          linarith [hsum s hsT])
    exact ⟨hle, lt_of_le_of_lt hle hinit⟩
  refine ⟨hθ_neg, ?_⟩
  intro τ hτ
  let f : ℝ → ℝ := fun s => 1 / θ s - s / d
  let f' : ℝ → ℝ := fun s => -(-(θ s) ^ 2 / d - σSq s - RicUU s) / (θ s) ^ 2 - 1 / d
  have hf_deriv : ∀ s ∈ Set.Icc 0 τ, HasDerivAt f (f' s) s := by
    intro s hs
    have hsT : s ∈ Set.Icc 0 T := ⟨hs.1, le_trans hs.2 hτ.2⟩
    have hθs_ne : θ s ≠ 0 := ne_of_lt (hθ_neg s hsT).2
    have hinv : HasDerivAt (fun u => 1 / θ u)
        (-(-(θ s) ^ 2 / d - σSq s - RicUU s) / (θ s) ^ 2) s := by
      have h1 := (hEq s hsT).inv hθs_ne
      convert h1 using 1
      · funext u; exact one_div (θ u)
    have hlin : HasDerivAt (fun u => u / d) (1 / d) s := by
      simpa using (hasDerivAt_id s).div_const d
    exact hinv.sub hlin
  have hf_nonneg : ∀ s ∈ Set.Icc 0 τ, 0 ≤ f' s := by
    intro s hs
    have hsT : s ∈ Set.Icc 0 T := ⟨hs.1, le_trans hs.2 hτ.2⟩
    have hθs_ne : θ s ≠ 0 := ne_of_lt (hθ_neg s hsT).2
    have hθ2 : 0 < (θ s) ^ 2 := sq_pos_of_ne_zero hθs_ne
    have hsimp : f' s = (σSq s + RicUU s) / (θ s) ^ 2 := by
      simp only [f']
      field_simp [hθs_ne, ne_of_gt hd]
      ring
    rw [hsimp]
    exact div_nonneg (hsum s hsT) hθ2.le
  have hgrow := nondecreasing_of_hasDerivAt_nonneg hτ.1 hf_deriv hf_nonneg
  simp only [f, zero_div, sub_zero] at hgrow
  linarith

/-- Original comparison with separate nonnegative sources. -/
theorem raychaudhuri_reciprocal_growth
    (d T : ℝ) (hd : 0 < d)
    (θ σSq RicUU : ℝ → ℝ)
    (hEq : ∀ τ ∈ Set.Icc 0 T, RaychaudhuriEq d θ σSq RicUU τ)
    (hσ : ∀ τ ∈ Set.Icc 0 T, 0 ≤ σSq τ)
    (hRic : ∀ τ ∈ Set.Icc 0 T, 0 ≤ RicUU τ)
    (hinit : θ 0 < 0) :
    (∀ τ ∈ Set.Icc 0 T, θ τ ≤ θ 0 ∧ θ τ < 0) ∧
    (∀ τ ∈ Set.Icc 0 T, 1 / θ 0 + τ / d ≤ 1 / θ τ) :=
  raychaudhuri_reciprocal_growth_of_sum d T hd θ σSq RicUU hEq
    (fun s hs => add_nonneg (hσ s hs) (hRic s hs)) hinit

/-- A real-valued solution on the entire closed interval cannot reach
the comparison time. The argument needs no separate source signs. -/
theorem raychaudhuri_interval_bound_of_sum
    (d T : ℝ) (hd : 0 < d) (hT : 0 ≤ T)
    (θ σSq RicUU : ℝ → ℝ)
    (hEq : ∀ τ ∈ Set.Icc 0 T, RaychaudhuriEq d θ σSq RicUU τ)
    (hsum : ∀ τ ∈ Set.Icc 0 T, 0 ≤ σSq τ + RicUU τ)
    (hinit : θ 0 < 0) :
    T < d / (-θ 0) := by
  obtain ⟨hneg, hrec⟩ :=
    raychaudhuri_reciprocal_growth_of_sum d T hd θ σSq RicUU hEq hsum hinit
  have hT_mem : T ∈ Set.Icc 0 T := ⟨hT, le_rfl⟩
  have hθT_neg : θ T < 0 := (hneg T hT_mem).2
  have hinvT_neg : 1 / θ T < 0 := div_neg_of_pos_of_neg one_pos hθT_neg
  have hle : 1 / θ 0 + T / d < 0 := lt_of_le_of_lt (hrec T hT_mem) hinvT_neg
  have hTd : T / d < 1 / (-θ 0) := by
    have heq : 1 / θ 0 = -(1 / (-θ 0)) := by field_simp [ne_of_lt hinit]
    linarith
  have hmul := (div_lt_iff₀ hd).mp hTd
  have hrhs : 1 / (-θ 0) * d = d / (-θ 0) := by ring
  linarith

/-- This historical name denotes a scalar interval bound only. -/
theorem penrose_hawking_incompleteness_bound
    (d T : ℝ) (hd : 0 < d) (hT : 0 ≤ T)
    (θ σSq RicUU : ℝ → ℝ)
    (hEq : ∀ τ ∈ Set.Icc 0 T, RaychaudhuriEq d θ σSq RicUU τ)
    (hσ : ∀ τ ∈ Set.Icc 0 T, 0 ≤ σSq τ)
    (hRic : ∀ τ ∈ Set.Icc 0 T, 0 ≤ RicUU τ)
    (hinit : θ 0 < 0) :
    T < d / (-θ 0) :=
  raychaudhuri_interval_bound_of_sum d T hd hT θ σSq RicUU hEq
    (fun s hs => add_nonneg (hσ s hs) (hRic s hs)) hinit

/-- The same comparison holds with a vorticity term if the other terms
dominate it throughout the interval. Vanishing vorticity is unnecessary. -/
theorem raychaudhuri_interval_bound_with_vorticity
    (d T : ℝ) (hd : 0 < d) (hT : 0 ≤ T)
    (θ σSq RicUU ωSq : ℝ → ℝ)
    (hEq : ∀ τ ∈ Set.Icc 0 T,
      HasDerivAt θ (-(θ τ) ^ 2 / d - σSq τ + ωSq τ - RicUU τ) τ)
    (hdom : ∀ τ ∈ Set.Icc 0 T, ωSq τ ≤ σSq τ + RicUU τ)
    (hinit : θ 0 < 0) :
    T < d / (-θ 0) := by
  refine raychaudhuri_interval_bound_of_sum d T hd hT θ (fun τ => σSq τ - ωSq τ) RicUU
    ?_ ?_ hinit
  · intro τ hτ
    unfold RaychaudhuriEq
    convert hEq τ hτ using 1
    ring
  · intro τ hτ
    linarith [hdom τ hτ]

/-! ## Sharpness for the zero-source scalar equation -/

/-- The rational expression solves the equation off its denominator zero.
This identity alone does not assert a singularity for arbitrary initial data. -/
theorem raychaudhuri_exact_blowup_solution
    (d θ₀ τ : ℝ) (hd : 0 < d) (hden : 1 + θ₀ * τ / d ≠ 0) :
    RaychaudhuriEq d (fun s => θ₀ / (1 + θ₀ * s / d)) (fun _ => 0) (fun _ => 0) τ := by
  unfold RaychaudhuriEq
  have hlin : HasDerivAt (fun s : ℝ => 1 + θ₀ * s / d) (θ₀ / d) τ := by
    have h1 : HasDerivAt (fun s : ℝ => θ₀ * s / d) (θ₀ / d) τ := by
      have hmul := (hasDerivAt_id τ).const_mul θ₀
      simpa using hmul.div_const d
    exact h1.const_add 1
  have hquot := (hlin.inv hden).const_mul θ₀
  convert hquot using 1
  field_simp [hden, ne_of_gt hd]
  ring

private theorem raychaudhuri_denominator_pos {d θ₀ τ : ℝ} (hd : 0 < d) (hθ : θ₀ < 0)
    (hτ : τ < d / (-θ₀)) : 0 < 1 + θ₀ * τ / d := by
  have h := (lt_div_iff₀ (neg_pos.mpr hθ)).mp hτ
  apply pos_of_mul_pos_left _ hd.le
  rw [add_mul, one_mul, div_mul_cancel₀ _ hd.ne']
  linarith

/-- Every shorter closed interval is attained with the two sources zero.
No finite solution starting at zero time lasts to the critical time. -/
theorem raychaudhuri_zero_source_interval_iff (d θ₀ T : ℝ)
    (hd : 0 < d) (hθ : θ₀ < 0) (hT : 0 ≤ T) :
    (∃ θ : ℝ → ℝ, θ 0 = θ₀ ∧
      ∀ τ ∈ Set.Icc 0 T, RaychaudhuriEq d θ (fun _ => 0) (fun _ => 0) τ) ↔
    T < d / (-θ₀) := by
  constructor
  · rintro ⟨θ, h0, hEq⟩
    have h := penrose_hawking_incompleteness_bound d T hd hT θ _ _ hEq
      (fun _ _ => le_rfl) (fun _ _ => le_rfl) (by rwa [h0])
    rwa [h0] at h
  · intro h
    refine ⟨fun s => θ₀ / (1 + θ₀ * s / d), by simp, fun τ hτ => ?_⟩
    exact raychaudhuri_exact_blowup_solution d θ₀ τ hd
      (raychaudhuri_denominator_pos hd hθ (hτ.2.trans_lt h)).ne'

/-- The explicit solution diverges to negative infinity from the left.
No value of a division by zero enters this limit. -/
theorem raychaudhuri_zero_source_left_limit {d θ₀ : ℝ} (hd : 0 < d) (hθ : θ₀ < 0) :
    Tendsto (fun s => θ₀ / (1 + θ₀ * s / d)) (𝓝[<] (d / (-θ₀))) atBot := by
  let D := fun s : ℝ => 1 + θ₀ * s / d
  let t := d / (-θ₀)
  have hzero : D t = 0 := by
    unfold D t
    field_simp [hd.ne', hθ.ne]
    ring
  have hcont : Continuous D := by unfold D; fun_prop
  have hlim : Tendsto D (𝓝[<] t) (𝓝[>] 0) := by
    refine tendsto_nhdsWithin_iff.mpr ⟨?_, ?_⟩
    · simpa only [hzero] using
        (hcont.tendsto t).mono_left (nhdsWithin_le_nhds : 𝓝[<] t ≤ 𝓝 t)
    · filter_upwards [self_mem_nhdsWithin] with s hs
      exact raychaudhuri_denominator_pos hd hθ hs
  simpa only [div_eq_mul_inv, Pi.inv_apply, D, t] using
    hlim.inv_tendsto_nhdsGT_zero.const_mul_atTop_of_neg hθ

/-! ## A derivative identity and an algebraic triple -/

/-- At the chosen point the supplied function `A'` agrees with the
derivative of `A` and has derivative `A''`. To identify `A''` with the
second derivative of `A`, it suffices to identify `A'` with its first
derivative throughout a neighborhood. That hypothesis is absent here. -/
theorem null_area_radius_nonpos_of_sum
    (A A' : ℝ → ℝ) (A'' : ℝ) (σSq RicKK : ℝ → ℝ) (τ : ℝ)
    (hA_pos : 0 < A τ)
    (hA : HasDerivAt A (A' τ) τ)
    (hA' : HasDerivAt A' A'' τ)
    (hRay : RaychaudhuriEq 2 (fun s => 2 * A' s / A s) σSq RicKK τ)
    (hsum : 0 ≤ σSq τ + RicKK τ) :
    A'' = -(1 / 2 : ℝ) * (σSq τ + RicKK τ) * A τ ∧ A'' ≤ 0 := by
  have hAne : A τ ≠ 0 := ne_of_gt hA_pos
  have hnum : HasDerivAt (fun s => 2 * A' s) (2 * A'' ) τ := hA'.const_mul 2
  have hquot := hnum.div hA hAne
  have heq : (2 * A'' * A τ - 2 * A' τ * A' τ) / (A τ) ^ 2 =
      -((2 * A' τ / A τ) ^ 2) / 2 - σSq τ - RicKK τ :=
    hquot.unique hRay
  have hA''_eq : A'' = -(1 / 2 : ℝ) * (σSq τ + RicKK τ) * A τ := by
    have hmul : A τ * (2 * A'' + A τ * (σSq τ + RicKK τ)) = 0 := by
      field_simp [hAne] at heq
      linarith
    have hz := (mul_eq_zero.mp hmul).resolve_left hAne
    linarith
  refine ⟨hA''_eq, ?_⟩
  rw [hA''_eq]
  exact mul_nonpos_of_nonpos_of_nonneg
    (mul_nonpos_of_nonpos_of_nonneg (by norm_num) hsum) hA_pos.le

/-- The separate sign assumptions imply the same pointwise result. -/
theorem null_area_radius_concave
    (A A' : ℝ → ℝ) (A'' : ℝ) (σSq RicKK : ℝ → ℝ) (τ : ℝ)
    (hA_pos : 0 < A τ)
    (hA : HasDerivAt A (A' τ) τ)
    (hA' : HasDerivAt A' A'' τ)
    (hRay : RaychaudhuriEq 2 (fun s => 2 * A' s / A s) σSq RicKK τ)
    (hσ : 0 ≤ σSq τ) (hRic : 0 ≤ RicKK τ) :
    A'' = -(1 / 2 : ℝ) * (σSq τ + RicKK τ) * A τ ∧ A'' ≤ 0 :=
  null_area_radius_nonpos_of_sum A A' A'' σSq RicKK τ hA_pos hA hA' hRay (add_nonneg hσ hRic)

/-- Three prescribed entries motivated by Schwarzschild tidal values. -/
def schwarzschildTidal (M r : ℝ) : Fin 3 → ℝ :=
  ![-(2 * M / r ^ 3), M / r ^ 3, M / r ^ 3]

/-- Sum, signs and squared norm of the given triple. No curvature tensor
is computed and the vanishing sum gives no vacuum field equation here. -/
theorem schwarzschild_tidal_tensor_traceless (M r : ℝ) (hM : 0 < M) (hr : 0 < r) :
    (∑ i : Fin 3, schwarzschildTidal M r i) = 0 ∧
    schwarzschildTidal M r 0 < 0 ∧
    0 < schwarzschildTidal M r 1 ∧
    (∑ i : Fin 3, (schwarzschildTidal M r i) ^ 2) = 6 * M ^ 2 / r ^ 6 ∧
    0 < ∑ i : Fin 3, (schwarzschildTidal M r i) ^ 2 := by
  have hr3 : 0 < r ^ 3 := pow_pos hr 3
  have hr6 : 0 < r ^ 6 := pow_pos hr 6
  have hsum : (∑ i : Fin 3, schwarzschildTidal M r i) = 0 := by
    simp [Fin.sum_univ_three, schwarzschildTidal]
    ring
  have hsq : (∑ i : Fin 3, (schwarzschildTidal M r i) ^ 2) = 6 * M ^ 2 / r ^ 6 := by
    simp [Fin.sum_univ_three, schwarzschildTidal]
    field_simp [ne_of_gt hr]
    ring
  refine ⟨hsum, ?_, ?_, hsq, ?_⟩
  · simp only [schwarzschildTidal, Matrix.cons_val_zero]
    linarith [div_pos (mul_pos two_pos hM) hr3]
  · simp only [schwarzschildTidal, Matrix.cons_val_one]
    exact div_pos hM hr3
  · rw [hsq]
    exact div_pos (mul_pos (by norm_num) (sq_pos_of_pos hM)) hr6

/-! ## Compact families of initial data -/

/-- A positive real parameter and a continuous negative function.
This record contains no trajectory or geometric fields. -/
structure CondensedFocusingFamily (T : LightProfinite.{0}) where
  d : ℝ
  hd : 0 < d
  θ₀ : C(T, ℝ)
  hneg : ∀ t : T, θ₀ t < 0

/-- Compactness gives an upper bound for `d / (-θ₀)`. The strict comparison
applies separately to each supplied scalar solution with that initial value. -/
theorem condensed_uniform_focal_time_bound
    (T : LightProfinite.{0}) [Nonempty T] (F : CondensedFocusingFamily T) :
    ∃ τ_max : ℝ, 0 < τ_max ∧
      (∀ t : T, F.d / (-F.θ₀ t) ≤ τ_max) ∧
      (∀ (t : T) (T_end : ℝ) (θ σSq RicUU : ℝ → ℝ),
        0 ≤ T_end →
        θ 0 = F.θ₀ t →
        (∀ τ ∈ Set.Icc 0 T_end, RaychaudhuriEq F.d θ σSq RicUU τ) →
        (∀ τ ∈ Set.Icc 0 T_end, 0 ≤ σSq τ) →
        (∀ τ ∈ Set.Icc 0 T_end, 0 ≤ RicUU τ) →
        T_end < τ_max) := by
  have hcont : Continuous (fun t : T => F.d / (-F.θ₀ t)) :=
    continuous_const.div F.θ₀.continuous.neg (fun t => by linarith [F.hneg t])
  obtain ⟨t₀, _, ht₀⟩ := isCompact_univ.exists_isMaxOn Set.univ_nonempty hcont.continuousOn
  let τ_max : ℝ := F.d / (-F.θ₀ t₀)
  have hτ_pos : 0 < τ_max := div_pos F.hd (by linarith [F.hneg t₀])
  have hbound : ∀ t : T, F.d / (-F.θ₀ t) ≤ τ_max := fun t => ht₀ (Set.mem_univ t)
  refine ⟨τ_max, hτ_pos, hbound, ?_⟩
  intro t T_end θ σSq RicUU hTend h0 hEq hσ hRic
  have hlt : T_end < F.d / (-θ 0) :=
    penrose_hawking_incompleteness_bound F.d T_end F.hd hTend θ σSq RicUU hEq hσ hRic
      (h0 ▸ F.hneg t)
  rw [h0] at hlt
  exact lt_of_lt_of_le hlt (hbound t)

/-- The initial value function descends along a surjection if constant
on each fiber. The real parameter is copied. No solutions are transported. -/
theorem condensed_focusing_effectiveEpi_descent
    {S T : LightProfinite.{0}} (π : S ⟶ T) [EffectiveEpi π]
    (F : CondensedFocusingFamily S)
    (hinv : ∀ s₁ s₂ : S, π s₁ = π s₂ → F.θ₀ s₁ = F.θ₀ s₂) :
    ∃ FT : CondensedFocusingFamily T,
      FT.d = F.d ∧ ∀ s : S, FT.θ₀ (π s) = F.θ₀ s := by
  have hsurj : Function.Surjective π :=
    (LightProfinite.effectiveEpi_iff_surjective π).mp inferInstance
  obtain ⟨g, hg, _⟩ :=
    (Records.continuous_readout_iff (π : S → T) π.hom.hom.continuous hsurj
      F.θ₀ F.θ₀.continuous).mp hinv
  have hneg (t : T) : g t < 0 := by
    obtain ⟨s, rfl⟩ := hsurj t
    rw [hg s]
    exact F.hneg s
  exact ⟨⟨F.d, F.hd, g, hneg⟩, rfl, hg⟩

/-- Nonnegativity passes to each coordinate of a real ℓᵖ limit.
No map from these coordinates to the source functions of the differential
equation is given. Only sequence fields are unique in this pseudometric. -/
theorem pLiquid_raychaudhuri_limit_preserves_focusing
    {p : ℝ} (hp0 : 0 < p) (hp1 : p ≤ 1)
    (a : ℕ → PLiquidSeq p) (hcauchy : IsPLiquidCauchy a)
    (hnonneg : ∀ k n : ℕ, 0 ≤ (a k).seq n) :
    ∃ L : PLiquidSeq p,
      (∀ ε > 0, ∃ N, ∀ m ≥ N, pLiquidDist (a m) L < ε) ∧
      (∀ n : ℕ, 0 ≤ L.seq n) := by
  obtain ⟨L, hconv⟩ := pLiquid_cauchy_converges hp0 hp1 a hcauchy
  refine ⟨L, hconv, ?_⟩
  intro n
  have hpt : Tendsto (fun k => (a k).seq n) atTop (𝓝 (L.seq n)) := by
    rw [Metric.tendsto_atTop]
    intro ε hε
    have hεp : 0 < ε ^ p := Real.rpow_pos_of_pos hε p
    obtain ⟨N, hN⟩ := hconv (ε ^ p) hεp
    refine ⟨N, fun k hk => ?_⟩
    have hdist : pLiquidDist (a k) L < ε ^ p := hN k hk
    have hterm : |(a k).seq n - L.seq n| ^ p ≤ pLiquidDist (a k) L :=
      pLiquid_coord_le_dist hp0 hp1 (a k) L n
    have hltp : |(a k).seq n - L.seq n| ^ p < ε ^ p := lt_of_le_of_lt hterm hdist
    have habs : |(a k).seq n - L.seq n| < ε := by
      by_contra hge
      push Not at hge
      have hgep : ε ^ p ≤ |(a k).seq n - L.seq n| ^ p :=
        Real.rpow_le_rpow (le_of_lt hε) hge (le_of_lt hp0)
      linarith
    simpa [Real.dist_eq] using habs
  exact ge_of_tendsto hpt (Eventually.of_forall fun k => hnonneg k n)

/-! ## Limits of the comparison argument -/

/-- A negative source cancels the quadratic term and allows a constant
negative scalar solution for all times. The de Sitter label refers to
the choice of numbers. No spacetime realization enters this example. -/
theorem negative_ricci_deSitter_avoids_focusing (d H : ℝ) (hd : 0 < d) (hH : 0 < H) :
    (∀ τ : ℝ, RaychaudhuriEq d (fun _ => -(d * H)) (fun _ => 0) (fun _ => -(d * H ^ 2)) τ) ∧
    (-(d * H) < 0) ∧
    (d / (-(-(d * H))) < 2 / H) := by
  refine ⟨fun τ => ?_, by nlinarith, ?_⟩
  · unfold RaychaudhuriEq
    have hconst : HasDerivAt (fun _ : ℝ => -(d * H)) 0 τ := hasDerivAt_const τ (-(d * H))
    convert hconst using 1
    field_simp [ne_of_gt hd]
    ring
  · have h1 : d / (-(-(d * H))) = 1 / H := by
      field_simp [ne_of_gt hd, ne_of_gt hH]
    rw [h1]
    have : (1 : ℝ) / H < 2 / H := div_lt_div_of_pos_right (by norm_num) hH
    exact this

/-- An added term exceeding the quadratic contribution reverses the sign
of this scalar expression at one point. This gives no trajectory and no
necessity of zero vorticity. See `raychaudhuri_interval_bound_with_vorticity`. -/
theorem vorticity_counterexample_blocks_focusing
    (d θ₀ ωSq : ℝ) (hω : θ₀ ^ 2 / d < ωSq) :
    0 < -(θ₀ ^ 2) / d + ωSq := by
  have hneg : -(θ₀ ^ 2) / d = -(θ₀ ^ 2 / d) := by ring
  linarith

end

end D0.Condensed
