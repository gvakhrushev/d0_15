import Mathlib.Analysis.Calculus.ParametricIntegral
import Mathlib.MeasureTheory.Integral.Bochner.Basic
import D0.Condensed.GlobalChartGluingSpectralAction
import Mathlib.Tactic

/-!
# Global First Variation of the Spectral Action, `L¹` Du Bois–Reymond Lemma & 10-Component 4D Einstein Equations

Completes the variational bridge from the global integrated Einstein–Hilbert–`Λ` spectral action
(`D0.Condensed.GlobalChartGluingSpectralAction`) to the full 10-component 4D Einstein field
equations `G_μν + Λ_eff g_μν = κ_eff T_μν` (`μ`-almost everywhere on any finite-measure space):

## Main Results
1. **`hasDerivAt_sqrt_volume_variation`**:
   Exact Jacobi volume-element first variation
   `(d/dε)|₀ √(V ε) = (1/2) * √(V 0) * tr(g⁻¹ h)` for `V 0 > 0`.
2. **`hasDerivAt_global_spectral_action`**:
   Differentiation under the global integral sign via Mathlib's
   `hasDerivAt_integral_of_dominated_loc_of_deriv_le`.
3. **`du_bois_reymond_ae_eq_zero`**:
   Exact `L¹` Fundamental Lemma of the Calculus of Variations: testing against the measurable
   sign function `s(x) = if 0 < F x then 1 else if F x < 0 then -1 else 0` proves
   `∫ F * h ∂μ = 0` for all `|h| ≤ 1` measurable `⇒ F =ᵐ[μ] 0`.
4. **`global_symmetric_stationarity_implies_10comp_einstein`**:
   Tests the global spectral-action first variation against symmetrized basis perturbations
   `h(x) = (1/2) * s(x) * (E_{ab} + E_{ba})` to deduce
   `G_μν(x) + Λ_eff g_μν(x) = κ_eff T_μν(x)` `μ`-almost everywhere for all 16 (10 independent)
   components, with `κ_eff = -3 / (2 * α₂) > 0` and `Λ_eff = 6 * α₀ / α₂`.
5. **`global_einstein_implies_trace_equation_ae`**:
   Contracts the a.e. 10-component Einstein equations with any inverse metric `g^{μν}(x)` to derive
   `R(x) = 4 * Λ_eff - κ_eff * ∑_{μ,ν} g^{μν}(x) * T_μν(x)` `μ`-almost everywhere.

Epistemic scope: `GR_closed=false`. Smooth manifold atlas construction from scratch in Mathlib
and external physical acceptance (`0/16` obligations in `gr_assembly`) remain open.
-/

namespace D0.Condensed.GlobalEinsteinVariation

open MeasureTheory Real Filter Topology Set Metric

/-! ## Part 1: Exact Jacobi Volume-Element Variation & Global Differentiation Under the Integral -/

/-- Exact first variation of the Riemannian/Lorentzian volume density `√(V ε)` at `ε = 0`
    when `V 0 > 0` and `V'(0) = V 0 * tr_g_h`. -/
theorem hasDerivAt_sqrt_volume_variation {V : ℝ → ℝ} {tr_g_h : ℝ}
    (hpos : 0 < V 0) (hV : HasDerivAt V (V 0 * tr_g_h) 0) :
    HasDerivAt (fun ε => Real.sqrt (V ε)) ((1 / 2 : ℝ) * Real.sqrt (V 0) * tr_g_h) 0 := by
  have h := (Real.hasDerivAt_sqrt hpos.ne').comp 0 hV
  convert h using 1
  have hsq : Real.sqrt (V 0) ≠ 0 := ne_of_gt (Real.sqrt_pos.mpr hpos)
  have hsq2 : Real.sqrt (V 0) ^ 2 = V 0 := Real.sq_sqrt hpos.le
  field_simp [hsq]
  rw [hsq2]; ring

/-- **Global Differentiation Under the Integral Sign for a 1-Parameter Action Family**:
    Directly applies Mathlib's `hasDerivAt_integral_of_dominated_loc_of_deriv_le` to prove that
    the first variation of `ε ↦ ∫ x, L ε x ∂μ` at `ε = 0` equals `∫ x, dL 0 x ∂μ`. -/
theorem hasDerivAt_global_spectral_action
    {X : Type*} [MeasurableSpace X] (μ : Measure X)
    (L dL : ℝ → X → ℝ) (bound : X → ℝ) (r : ℝ)
    (hr : 0 < r)
    (hL_meas : ∀ᶠ ε in nhds (0 : ℝ), AEStronglyMeasurable (L ε) μ)
    (hL_int : Integrable (L 0) μ)
    (hdL_meas : AEStronglyMeasurable (dL 0) μ)
    (h_bound : ∀ᵐ x ∂μ, ∀ ε ∈ ball (0 : ℝ) r, |dL ε x| ≤ bound x)
    (hbound_int : Integrable bound μ)
    (h_diff : ∀ᵐ x ∂μ, ∀ ε ∈ ball (0 : ℝ) r, HasDerivAt (fun s => L s x) (dL ε x) ε) :
    Integrable (dL 0) μ ∧
      HasDerivAt (fun ε => ∫ x : X, L ε x ∂μ) (∫ x : X, dL 0 x ∂μ) 0 := by
  have hball : ball (0 : ℝ) r ∈ nhds (0 : ℝ) := ball_mem_nhds 0 hr
  have h_bound' : ∀ᵐ x ∂μ, ∀ ε ∈ ball (0 : ℝ) r, ‖dL ε x‖ ≤ bound x :=
    h_bound.mono fun x hx ε hε => by simpa only [Real.norm_eq_abs] using hx ε hε
  exact hasDerivAt_integral_of_dominated_loc_of_deriv_le
    hball hL_meas hL_int hdL_meas h_bound' hbound_int h_diff

/-! ## Part 2: Exact `L¹` Fundamental Lemma of the Calculus of Variations (Du Bois–Reymond) -/

/-- Bounded measurable sign test function `signFn F x ∈ {-1, 0, 1}`. -/
noncomputable def signFn {X : Type*} (F : X → ℝ) (x : X) : ℝ :=
  if 0 < F x then 1 else if F x < 0 then -1 else 0

theorem signFn_mul_eq_abs {X : Type*} (F : X → ℝ) (x : X) :
    F x * signFn F x = |F x| := by
  unfold signFn
  split_ifs with h1 h2
  · rw [mul_one, abs_of_pos h1]
  · rw [mul_neg_one, abs_of_neg h2]
  · have hz : F x = 0 := le_antisymm (not_lt.mp h1) (not_lt.mp h2)
    simp [hz]

theorem signFn_abs_le_one {X : Type*} (F : X → ℝ) (x : X) :
    |signFn F x| ≤ 1 := by
  unfold signFn
  split_ifs <;> norm_num

theorem signFn_aestronglyMeasurable {X : Type*} [MeasurableSpace X] {μ : Measure X}
    {F : X → ℝ} (hF : AEStronglyMeasurable F μ) :
    AEStronglyMeasurable (signFn F) μ := by
  have hm : AEMeasurable F μ := hF.aemeasurable
  let g : ℝ → ℝ := fun r => if 0 < r then 1 else if r < 0 then -1 else 0
  have hg : Measurable g :=
    Measurable.ite (measurableSet_Ioi) measurable_const
      (Measurable.ite (measurableSet_Iio) measurable_const measurable_const)
  exact (hg.comp_aemeasurable hm).aestronglyMeasurable

/-- **`L¹` Fundamental Lemma of the Calculus of Variations (Du Bois–Reymond)**:
    If `F ∈ L¹(X, μ)` satisfies `∫ x, F x * h x ∂μ = 0` for every bounded `μ`-a.e. strongly
    measurable test function `h` with `|h x| ≤ 1`, then `F =ᵐ[μ] 0`. -/
theorem du_bois_reymond_ae_eq_zero
    {X : Type*} [MeasurableSpace X] (μ : Measure X)
    (F : X → ℝ) (hF_int : Integrable F μ)
    (hstat : ∀ h : X → ℝ, AEStronglyMeasurable h μ → (∀ x, |h x| ≤ 1) →
      ∫ x : X, F x * h x ∂μ = 0) :
    F =ᵐ[μ] 0 := by
  have hs_meas := signFn_aestronglyMeasurable hF_int.aestronglyMeasurable
  have hint_zero : ∫ x : X, |F x| ∂μ = 0 := by
    have h := hstat (signFn F) hs_meas (signFn_abs_le_one F)
    have hrew : (fun x : X => F x * signFn F x) = (fun x : X => |F x|) := by
      ext x; exact signFn_mul_eq_abs F x
    rwa [hrew] at h
  have hnn : (0 : X → ℝ) ≤ᵐ[μ] (fun x => |F x|) := ae_of_all μ fun x => abs_nonneg _
  have habs_zero : (fun x : X => |F x|) =ᵐ[μ] 0 :=
    (integral_eq_zero_iff_of_nonneg_ae hnn hF_int.abs).mp hint_zero
  exact habs_zero.mono fun x hx => abs_eq_zero.mp hx

/-! ## Part 3: Full 10-Component 4D Einstein Field Equations & Trace Equation (`μ`-a.e.) -/

/-- Symmetrized `(a, b)` elementary basis perturbation
    `symBasis a b s x μ ν = (1/2) * s x * (δ_{μa} δ_{νb} + δ_{μb} δ_{νa})`. -/
noncomputable def symBasis {X : Type*} (a b : Fin 4) (s : X → ℝ) (x : X) (μ ν : Fin 4) : ℝ :=
  (1 / 2 : ℝ) * s x *
    ((if μ = a ∧ ν = b then (1 : ℝ) else 0) + (if μ = b ∧ ν = a then (1 : ℝ) else 0))

theorem symBasis_is_symmetric {X : Type*} (a b : Fin 4) (s : X → ℝ) (x : X) (μ ν : Fin 4) :
    symBasis a b s x μ ν = symBasis a b s x ν μ := by
  unfold symBasis
  have h1 : (μ = a ∧ ν = b) ↔ (ν = b ∧ μ = a) := and_comm
  have h2 : (μ = b ∧ ν = a) ↔ (ν = a ∧ μ = b) := and_comm
  simp [h1, h2, add_comm]

theorem symBasis_abs_le_one {X : Type*} (a b : Fin 4) (s : X → ℝ)
    (hs : ∀ x, |s x| ≤ 1) (x : X) (μ ν : Fin 4) :
    |symBasis a b s x μ ν| ≤ 1 := by
  unfold symBasis
  have hind : |(if μ = a ∧ ν = b then (1 : ℝ) else 0) +
      (if μ = b ∧ ν = a then (1 : ℝ) else 0)| ≤ 2 := by
    split_ifs <;> norm_num
  rw [abs_mul, abs_mul, abs_of_pos (by norm_num : (0 : ℝ) < 1 / 2)]
  have := mul_le_mul (mul_le_mul_of_nonneg_left (hs x) (by norm_num : (0 : ℝ) ≤ 1 / 2))
    hind (abs_nonneg _) (by norm_num)
  linarith

theorem sum_contract_symBasis {X : Type*} (E : X → Fin 4 → Fin 4 → ℝ)
    (hE_sym : ∀ x μ ν, E x μ ν = E x ν μ) (a b : Fin 4) (s : X → ℝ) (x : X) :
    ∑ μ : Fin 4, ∑ ν : Fin 4, E x μ ν * symBasis a b s x μ ν = E x a b * s x := by
  unfold symBasis
  have hsplit : ∀ μ ν : Fin 4,
      E x μ ν * ((1 / 2 : ℝ) * s x *
        ((if μ = a ∧ ν = b then (1 : ℝ) else 0) + (if μ = b ∧ ν = a then (1 : ℝ) else 0))) =
      ((1 / 2 : ℝ) * s x) *
        ((if μ = a ∧ ν = b then E x μ ν else 0) + (if μ = b ∧ ν = a then E x μ ν else 0)) := by
    intro μ ν
    split_ifs <;> ring
  simp_rw [hsplit, ← Finset.mul_sum, Finset.sum_add_distrib]
  have hs1 : ∑ μ : Fin 4, ∑ ν : Fin 4, (if μ = a ∧ ν = b then E x μ ν else 0) = E x a b := by
    simp [ite_and]
  have hs2 : ∑ μ : Fin 4, ∑ ν : Fin 4, (if μ = b ∧ ν = a then E x μ ν else 0) = E x b a := by
    simp [ite_and]
  rw [hs1, hs2, hE_sym x b a]
  ring

/-- **Global Stationarity of the Spectral Action ⇒ Full 10-Component 4D Einstein Equations (`μ`-a.e.)**:
    Given `α₂ < 0`, positive volume density `w(x) > 0` a.e., symmetric tensors `G, g, T`, and
    vanishing first variation against all bounded measurable symmetric perturbations `h`,
    every single one of the 16 (10 independent) components satisfies:
    `G_ab(x) + Λ_eff * g_ab(x) = κ_eff * T_ab(x)` `μ`-almost everywhere,
    with `Λ_eff = 6 * α₀ / α₂` and `κ_eff = -3 / (2 * α₂) > 0`. -/
theorem global_symmetric_stationarity_implies_10comp_einstein
    {X : Type*} [MeasurableSpace X] (μ : Measure X)
    (α₀ α₂ : ℝ) (hα₂ : α₂ < 0)
    (w : X → ℝ) (G g T : X → Fin 4 → Fin 4 → ℝ)
    (hw_pos : ∀ᵐ x ∂μ, 0 < w x)
    (hG_sym : ∀ x a b, G x a b = G x b a)
    (hg_sym : ∀ x a b, g x a b = g x b a)
    (hT_sym : ∀ x a b, T x a b = T x b a)
    (hInt : ∀ a b : Fin 4,
      Integrable
        (fun x : X =>
          w x * ((α₂ / 3) * (G x a b + (6 * α₀ / α₂) * g x a b) + (1 / 2 : ℝ) * T x a b)) μ)
    (hstat : ∀ h : X → Fin 4 → Fin 4 → ℝ,
      (∀ x a b, h x a b = h x b a) →
      (∀ a b, AEStronglyMeasurable (fun x => h x a b) μ) →
      (∀ x a b, |h x a b| ≤ 1) →
      ∫ x : X, w x * ∑ a : Fin 4, ∑ b : Fin 4,
        ((α₂ / 3) * (G x a b + (6 * α₀ / α₂) * g x a b) + (1 / 2 : ℝ) * T x a b) *
          h x a b ∂μ = 0) :
    ∀ a b : Fin 4,
      ∀ᵐ x ∂μ, G x a b + (6 * α₀ / α₂) * g x a b = (-3 / (2 * α₂)) * T x a b := by
  intro a b
  let E : X → Fin 4 → Fin 4 → ℝ := fun x p q =>
    (α₂ / 3) * (G x p q + (6 * α₀ / α₂) * g x p q) + (1 / 2 : ℝ) * T x p q
  have hE_sym : ∀ x p q, E x p q = E x q p := by
    intro x p q
    dsimp only [E]
    rw [hG_sym x p q, hg_sym x p q, hT_sym x p q]
  let F : X → ℝ := fun x => w x * E x a b
  have hF_zero : F =ᵐ[μ] 0 := by
    refine du_bois_reymond_ae_eq_zero μ F (hInt a b) ?_
    intro s hs_meas hs_bound
    have htest_sym : ∀ x p q, symBasis a b s x p q = symBasis a b s x q p :=
      fun x p q => symBasis_is_symmetric a b s x p q
    have htest_meas : ∀ p q, AEStronglyMeasurable (fun x => symBasis a b s x p q) μ := by
      intro p q
      unfold symBasis
      exact (hs_meas.const_mul (1 / 2 : ℝ)).mul aestronglyMeasurable_const
    have htest_bound : ∀ x p q, |symBasis a b s x p q| ≤ 1 :=
      fun x p q => symBasis_abs_le_one a b s hs_bound x p q
    have h0 := hstat (symBasis a b s) htest_sym htest_meas htest_bound
    have hrew : (fun x : X => w x * ∑ p : Fin 4, ∑ q : Fin 4, E x p q * symBasis a b s x p q) =
        (fun x : X => F x * s x) := by
      ext x
      rw [sum_contract_symBasis E hE_sym a b s x]
      dsimp only [F]
      ring
    rwa [hrew] at h0
  filter_upwards [hw_pos, hF_zero] with x hwx hFx
  have hEx : E x a b = 0 := (mul_eq_zero.mp hFx).resolve_left hwx.ne'
  dsimp only [E] at hEx
  have hα₂_ne : α₂ ≠ 0 := ne_of_lt hα₂
  have hcoeff : G x a b + (6 * α₀ / α₂) * g x a b = (-3 / (2 * α₂)) * T x a b := by
    have : (α₂ / 3) * (G x a b + (6 * α₀ / α₂) * g x a b) = -(1 / 2 : ℝ) * T x a b := by
      linarith
    have hmul := congrArg (fun z => (3 / α₂) * z) this
    field_simp [hα₂_ne] at hmul ⊢
    linarith
  exact hcoeff

/-- **Exact 4D Trace Equation (`μ`-a.e.) From the Global 10-Component Einstein Equations**:
    Contracting `G_ab(x) + Λ_eff g_ab(x) = κ_eff T_ab(x)` with any inverse metric `g^{ab}(x)`
    satisfying `∑ g^{ab} g_{ab} = 4` and `∑ g^{ab} G_{ab} = -R(x)` yields
    `R(x) = 4 * Λ_eff - κ_eff * ∑_{a,b} g^{ab}(x) * T_ab(x)` `μ`-almost everywhere. -/
theorem global_einstein_implies_trace_equation_ae
    {X : Type*} [MeasurableSpace X] (μ : Measure X)
    (Λ_eff κ_eff : ℝ) (R : X → ℝ) (gInv G g T : X → Fin 4 → Fin 4 → ℝ)
    (hEin : ∀ a b : Fin 4, ∀ᵐ x ∂μ, G x a b + Λ_eff * g x a b = κ_eff * T x a b)
    (htr_g : ∀ x, ∑ a : Fin 4, ∑ b : Fin 4, gInv x a b * g x a b = 4)
    (htr_G : ∀ x, ∑ a : Fin 4, ∑ b : Fin 4, gInv x a b * G x a b = -R x) :
    ∀ᵐ x ∂μ, R x = 4 * Λ_eff - κ_eff * ∑ a : Fin 4, ∑ b : Fin 4, gInv x a b * T x a b := by
  have hall : ∀ᵐ x ∂μ, ∀ a b : Fin 4, G x a b + Λ_eff * g x a b = κ_eff * T x a b :=
    ae_all_iff.mpr fun a => ae_all_iff.mpr fun b => hEin a b
  filter_upwards [hall] with x hx
  have hsum :
      ∑ a : Fin 4, ∑ b : Fin 4, gInv x a b * (G x a b + Λ_eff * g x a b) =
      ∑ a : Fin 4, ∑ b : Fin 4, gInv x a b * (κ_eff * T x a b) :=
    Finset.sum_congr rfl fun a _ => Finset.sum_congr rfl fun b _ => by rw [hx a b]
  have hlhs :
      ∑ a : Fin 4, ∑ b : Fin 4, gInv x a b * (G x a b + Λ_eff * g x a b) =
      -R x + 4 * Λ_eff := by
    simp_rw [mul_add, Finset.sum_add_distrib,
      show ∀ a b : Fin 4, gInv x a b * (Λ_eff * g x a b) = Λ_eff * (gInv x a b * g x a b) by
        intros; ring,
      ← Finset.mul_sum]
    rw [htr_G x, htr_g x]
    ring
  have hrhs :
      ∑ a : Fin 4, ∑ b : Fin 4, gInv x a b * (κ_eff * T x a b) =
      κ_eff * ∑ a : Fin 4, ∑ b : Fin 4, gInv x a b * T x a b := by
    simp_rw [show ∀ a b : Fin 4, gInv x a b * (κ_eff * T x a b) = κ_eff * (gInv x a b * T x a b) by
        intros; ring,
      ← Finset.mul_sum]
  rw [hlhs, hrhs] at hsum
  linarith

end D0.Condensed.GlobalEinsteinVariation
