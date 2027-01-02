import Mathlib.MeasureTheory.Integral.DominatedConvergence
import D0.Condensed.RiemannChartGRDerivation
import Mathlib.Tactic

/-!
# Global Partition-of-Unity Gluing, Dominated Convergence & Integrated Einstein–Hilbert–`Λ` Action

Lifts the single-chart local RNC asymptotic limit from
`D0.Condensed.RiemannChartGRDerivation` to a compact 4-manifold covered by finitely many
normal-coordinate charts `{U_a}_{a ∈ Fin m}` with a partition of unity `{ψ_a}`:

## Main Results
1. **`partition_of_unity_a2_sum`**:
   For any partition of unity `∑ a, ψ a x = 1`, the glued local heat-trace integrand reproduces
   `-(1/3) R(x)` identically pointwise.
2. **`global_heat_trace_a2_limit_of_dominated`**:
   Interchanges `lim_{t → 0⁺}` with the global manifold integral `∫ x, ... ∂μ` via Mathlib's
   `MeasureTheory.tendsto_integral_filter_of_dominated_convergence`, using the uniform Duhamel–Volterra
   dominating function `|(1/3) R(x)| + U₀ * C_tot * exp(C_tot * t₀²) * t₀`.
3. **`global_partition_of_unity_trace_a2_limit`**:
   Interchanges `lim_{t → 0⁺}` with BOTH the finite chart sum `∑ a : Fin m` and the chart-wise
   integrals `∫ x, ψ a x * ... ∂(μ a)`, proving that the global glued heat trace converges to
   `∑ a, ∫ x, ψ a x * (-(1/3) * R_chart a x) ∂(μ a)`.
4. **`overlap_a2_uniqueness`**:
   If two charts produce diagonal heat kernels whose scaled difference is `O(t²)` as `t → 0⁺`,
   their extracted scalar curvatures coincide identically (`R_a = R_b`).
5. **`global_spectral_action_eq_einstein_hilbert`**:
   Combines the global integrated `a₀ = 4 * Vol(M)` and `a₂ = -(1/3) * ∫ R ∂μ` into the exact
   global 4D Einstein–Hilbert–`Λ` action `(-α₂ / 3) * ∫ (R(x) - 2 * Λ_eff) ∂μ` with
   `1 / (16π G_eff) = -α₂ / 3 > 0` and `Λ_eff = 6 * α₀ / α₂`.

Epistemic scope: `GR_closed=false`. External physical acceptance (`0/16` obligations in
`gr_assembly`) and smooth manifold atlas construction from scratch in Mathlib remain open.
-/

namespace D0.Condensed.GlobalChartGluingSpectralAction

open MeasureTheory Real Filter Topology Set
open D0.Condensed.DuhamelVolterraHeatKernel
open D0.Condensed.RiemannChartGRDerivation

/-! ## Part 1: Partition-of-Unity Pointwise Gluing & Chart Overlap Uniqueness -/

/-- Exact pointwise partition-of-unity gluing: if `∑ a, ψ a x = 1`, the weighted sum of local
    Seeley–DeWitt densities `-(1/3) R(x)` equals `-(1/3) R(x)` identically. -/
theorem partition_of_unity_a2_sum {m : ℕ} {X : Type*}
    (ψ : Fin m → X → ℝ) (R : X → ℝ)
    (hsum : ∀ x : X, ∑ a : Fin m, ψ a x = 1) (x : X) :
    ∑ a : Fin m, ψ a x * (-(1 / 3 : ℝ) * R x) = -(1 / 3 : ℝ) * R x := by
  rw [← Finset.sum_mul, hsum x, one_mul]

/-- **Chart-Overlap Uniqueness of Scalar Curvature from Heat-Kernel Asymptotics**:
    If two charts `a, b` yield limits `-(1/3) R_a` and `-(1/3) R_b` for the same diagonal
    heat-kernel quotient on the overlap `U_a ∩ U_b`, then `R_a = R_b`. -/
theorem overlap_a2_uniqueness {R_a R_b : ℝ} {q : ℝ → ℝ}
    (ha : Tendsto q (nhdsWithin 0 (Ioi 0)) (nhds (-(1 / 3 : ℝ) * R_a)))
    (hb : Tendsto q (nhdsWithin 0 (Ioi 0)) (nhds (-(1 / 3 : ℝ) * R_b))) :
    R_a = R_b := by
  have heq : -(1 / 3 : ℝ) * R_a = -(1 / 3 : ℝ) * R_b := tendsto_nhds_unique ha hb
  linarith

/-! ## Part 2: Global Dominated Convergence Using the Uniform Duhamel–Volterra Envelope -/

/-- Uniform Duhamel–Volterra difference-quotient bound on `(0, t₀]`:
    if `|rem(t)| ≤ (U₀ * C_tot * exp(C_tot * t₀²)) * t²`, then
    `|(-(1/3) R + rem(t) / t)| ≤ (1/3) |R| + U₀ * C_tot * exp(C_tot * t₀²) * t₀`. -/
theorem duhamel_quotient_uniform_bound
    {R_x U₀ C_tot t₀ t rem : ℝ}
    (ht_pos : 0 < t) (ht_le : t ≤ t₀) (hU₀ : 0 ≤ U₀) (hC : 0 ≤ C_tot)
    (hrem : |rem| ≤ (U₀ * C_tot * Real.exp (C_tot * t₀ ^ 2)) * t ^ 2) :
    |(-(1 / 3 : ℝ) * R_x) + rem / t| ≤
      (1 / 3 : ℝ) * |R_x| + (U₀ * C_tot * Real.exp (C_tot * t₀ ^ 2)) * t₀ := by
  have h1 : |rem / t| ≤ (U₀ * C_tot * Real.exp (C_tot * t₀ ^ 2)) * t₀ := by
    rw [abs_div, abs_of_pos ht_pos]
    have hstep : |rem| / t ≤ (U₀ * C_tot * Real.exp (C_tot * t₀ ^ 2)) * t := by
      rw [div_le_iff₀ ht_pos]
      simpa only [sq, mul_assoc] using hrem
    have hB_nn : 0 ≤ U₀ * C_tot * Real.exp (C_tot * t₀ ^ 2) := by positivity
    exact hstep.trans (mul_le_mul_of_nonneg_left ht_le hB_nn)
  have h0 : |-(1 / 3 : ℝ) * R_x| = (1 / 3 : ℝ) * |R_x| := by
    rw [abs_mul, abs_neg, abs_of_pos (by norm_num : (0 : ℝ) < 1 / 3)]
  calc |(-(1 / 3 : ℝ) * R_x) + rem / t|
      ≤ |-(1 / 3 : ℝ) * R_x| + |rem / t| := abs_add_le _ _
    _ ≤ (1 / 3 : ℝ) * |R_x| + (U₀ * C_tot * Real.exp (C_tot * t₀ ^ 2)) * t₀ := by
        rw [h0]; exact add_le_add_right h1 _

/-- **Global Heat-Trace `a₂` Limit via Dominated Convergence**:
    Interchanges `lim_{t → 0⁺}` with the global integral `∫ x, ... ∂μ` on a finite-volume
    measure space `(X, μ)` using the uniform Duhamel–Volterra dominating envelope
    `(1/3) |R(x)| + U₀ * C_tot * exp(C_tot * t₀²) * t₀`. -/
theorem global_heat_trace_a2_limit_of_dominated
    {X : Type*} [MeasurableSpace X] (μ : Measure X) [IsFiniteMeasure μ]
    (R : X → ℝ) (rem : ℝ → X → ℝ)
    (U₀ C_tot t₀ : ℝ)
    (ht₀ : 0 < t₀) (hU₀ : 0 ≤ U₀) (hC : 0 ≤ C_tot)
    (hR_int : Integrable R μ)
    (hmeas : ∀ᶠ t in nhdsWithin (0 : ℝ) (Ioi 0),
      AEStronglyMeasurable (fun x : X => (-(1 / 3 : ℝ) * R x) + rem t x / t) μ)
    (hrem_unif : ∀ t : ℝ, 0 < t → t ≤ t₀ → ∀ x : X,
      |rem t x| ≤ (U₀ * C_tot * Real.exp (C_tot * t₀ ^ 2)) * t ^ 2) :
    Tendsto
      (fun t : ℝ => ∫ x : X, ((-(1 / 3 : ℝ) * R x) + rem t x / t) ∂μ)
      (nhdsWithin 0 (Ioi 0))
      (nhds (-(1 / 3 : ℝ) * ∫ x : X, R x ∂μ)) := by
  let B : ℝ := (U₀ * C_tot * Real.exp (C_tot * t₀ ^ 2)) * t₀
  let bound : X → ℝ := fun x => (1 / 3 : ℝ) * |R x| + B
  have hbound_int : Integrable bound μ :=
    (hR_int.abs.const_mul (1 / 3 : ℝ)).add (integrable_const B)
  have hdom : ∀ᶠ t in nhdsWithin (0 : ℝ) (Ioi 0),
      ∀ᵐ x ∂μ, ‖(-(1 / 3 : ℝ) * R x) + rem t x / t‖ ≤ bound x := by
    have hmem : Ioc (0 : ℝ) t₀ ∈ nhdsWithin (0 : ℝ) (Ioi 0) :=
      Ioc_mem_nhdsGT ht₀
    filter_upwards [hmem] with t ht
    refine ae_of_all μ fun x => ?_
    rw [Real.norm_eq_abs]
    exact duhamel_quotient_uniform_bound ht.1 ht.2 hU₀ hC (hrem_unif t ht.1 ht.2 x)
  have hlim_pt : ∀ᵐ x ∂μ,
      Tendsto (fun t : ℝ => (-(1 / 3 : ℝ) * R x) + rem t x / t)
        (nhdsWithin 0 (Ioi 0)) (nhds (-(1 / 3 : ℝ) * R x)) := by
    refine ae_of_all μ fun x => ?_
    have hzero : Tendsto (fun t : ℝ => rem t x / t) (nhdsWithin 0 (Ioi 0)) (nhds 0) := by
      have hsq : Tendsto (fun t : ℝ => (U₀ * C_tot * Real.exp (C_tot * t₀ ^ 2)) * t)
          (nhdsWithin 0 (Ioi 0)) (nhds 0) := by
        have hid : Tendsto (fun t : ℝ => t) (nhdsWithin (0 : ℝ) (Ioi 0)) (nhds 0) :=
          tendsto_id.mono_left nhdsWithin_le_nhds
        simpa only [mul_zero] using hid.const_mul (U₀ * C_tot * Real.exp (C_tot * t₀ ^ 2))
      refine tendsto_zero_iff_norm_tendsto_zero.mpr ?_
      refine squeeze_zero' (Eventually.of_forall fun _ => norm_nonneg _) ?_ hsq
      filter_upwards [Ioc_mem_nhdsGT ht₀] with t ht
      rw [Real.norm_eq_abs, abs_div, abs_of_pos ht.1, div_le_iff₀ ht.1]
      simpa only [sq, mul_assoc] using hrem_unif t ht.1 ht.2 x
    simpa using tendsto_const_nhds.add hzero
  have hmain :=
    MeasureTheory.tendsto_integral_filter_of_dominated_convergence
      (bound := bound) hmeas hdom hbound_int hlim_pt
  simpa only [integral_const_mul] using hmain

/-- **Global Multi-Chart Partition-of-Unity Heat-Trace `a₂` Limit**:
    Interchanges `lim_{t → 0⁺}` with the finite chart sum `∑ a : Fin m` and each chart-wise
    integral `∫ x, ψ a x * ... ∂μ`. -/
theorem global_partition_of_unity_trace_a2_limit
    {m : ℕ} {X : Type*} [MeasurableSpace X] (μ : Measure X) [IsFiniteMeasure μ]
    (ψ : Fin m → X → ℝ)
    (R : Fin m → X → ℝ) (rem : Fin m → ℝ → X → ℝ)
    (U₀ C_tot t₀ : ℝ)
    (ht₀ : 0 < t₀) (hU₀ : 0 ≤ U₀) (hC : 0 ≤ C_tot)
    (hψ_nonneg : ∀ a x, 0 ≤ ψ a x)
    (hψ_le_one : ∀ a x, ψ a x ≤ 1)
    (hψ_meas : ∀ a, Measurable (ψ a))
    (hR_int : ∀ a, Integrable (R a) μ)
    (hmeas : ∀ a, ∀ᶠ t in nhdsWithin (0 : ℝ) (Ioi 0),
      AEStronglyMeasurable (fun x : X => (-(1 / 3 : ℝ) * R a x) + rem a t x / t) μ)
    (hrem_unif : ∀ a, ∀ t : ℝ, 0 < t → t ≤ t₀ → ∀ x : X,
      |rem a t x| ≤ (U₀ * C_tot * Real.exp (C_tot * t₀ ^ 2)) * t ^ 2) :
    Tendsto
      (fun t : ℝ => ∑ a : Fin m, ∫ x : X, ψ a x * ((-(1 / 3 : ℝ) * R a x) + rem a t x / t) ∂μ)
      (nhdsWithin 0 (Ioi 0))
      (nhds (∑ a : Fin m, ∫ x : X, ψ a x * (-(1 / 3 : ℝ) * R a x) ∂μ)) := by
  refine tendsto_finsetSum Finset.univ fun a _ => ?_
  have hRa_int : Integrable (fun x : X => ψ a x * R a x) μ := by
    refine (hR_int a).abs.mono' ((hψ_meas a).aestronglyMeasurable.mul (hR_int a).aestronglyMeasurable) ?_
    refine ae_of_all μ fun x => ?_
    rw [Real.norm_eq_abs, abs_mul, abs_of_nonneg (hψ_nonneg a x)]
    calc ψ a x * |R a x| ≤ 1 * |R a x| :=
          mul_le_mul_of_nonneg_right (hψ_le_one a x) (abs_nonneg _)
      _ = |R a x| := one_mul _
  have hrema_unif : ∀ t : ℝ, 0 < t → t ≤ t₀ → ∀ x : X,
      |ψ a x * rem a t x| ≤ (U₀ * C_tot * Real.exp (C_tot * t₀ ^ 2)) * t ^ 2 := by
    intro t ht1 ht2 x
    rw [abs_mul, abs_of_nonneg (hψ_nonneg a x)]
    calc ψ a x * |rem a t x|
        ≤ 1 * ((U₀ * C_tot * Real.exp (C_tot * t₀ ^ 2)) * t ^ 2) :=
          mul_le_mul (hψ_le_one a x) (hrem_unif a t ht1 ht2 x) (abs_nonneg _) zero_le_one
      _ = (U₀ * C_tot * Real.exp (C_tot * t₀ ^ 2)) * t ^ 2 := one_mul _
  have hmeasa : ∀ᶠ t in nhdsWithin (0 : ℝ) (Ioi 0),
      AEStronglyMeasurable
        (fun x : X => (-(1 / 3 : ℝ) * (ψ a x * R a x)) + (ψ a x * rem a t x) / t) μ := by
    filter_upwards [hmeas a] with t ht
    have heq : (fun x : X => (-(1 / 3 : ℝ) * (ψ a x * R a x)) + (ψ a x * rem a t x) / t) =
        (fun x : X => ψ a x * ((-(1 / 3 : ℝ) * R a x) + rem a t x / t)) := by
      ext x; ring
    rw [heq]
    exact (hψ_meas a).aestronglyMeasurable.mul ht
  have hlim := global_heat_trace_a2_limit_of_dominated μ (fun x => ψ a x * R a x)
    (fun t x => ψ a x * rem a t x) U₀ C_tot t₀ ht₀ hU₀ hC hRa_int hmeasa hrema_unif
  have hrew_lhs : (fun t : ℝ =>
      ∫ x : X, ((-(1 / 3 : ℝ) * (ψ a x * R a x)) + (ψ a x * rem a t x) / t) ∂μ) =
      (fun t : ℝ => ∫ x : X, ψ a x * ((-(1 / 3 : ℝ) * R a x) + rem a t x / t) ∂μ) := by
    ext t; congr 1; ext x; ring
  have hrew_rhs : -(1 / 3 : ℝ) * ∫ x : X, ψ a x * R a x ∂μ =
      ∫ x : X, ψ a x * (-(1 / 3 : ℝ) * R a x) ∂μ := by
    rw [← integral_const_mul]
    congr 1; ext x; ring
  rwa [hrew_lhs, hrew_rhs] at hlim

/-! ## Part 3: Exact Global Einstein–Hilbert–`Λ` Action & Curvature Sign Corollaries -/

/-- **Global Spectral Action = Global 4D Einstein–Hilbert–`Λ` Action**:
    Integrating `spectral_a0_a2_einstein_hilbert_density` over any finite-volume measure space
    `(X, μ)` yields the exact global action
    `α₀ * (4 * μ.real univ) + α₂ * (-(1/3) * ∫ R ∂μ) = (-α₂ / 3) * ∫ (R(x) - 2 Λ_eff) ∂μ`
    with `1 / (16π G_eff) = -α₂ / 3 > 0` and `Λ_eff = 6 * α₀ / α₂`. -/
theorem global_spectral_action_eq_einstein_hilbert
    {X : Type*} [MeasurableSpace X] (μ : Measure X) [IsFiniteMeasure μ]
    (α₀ α₂ : ℝ) (hα₂ : α₂ < 0) (R : X → ℝ) (hR_int : Integrable R μ) :
    α₀ * (4 * μ.real univ) + α₂ * (-(1 / 3 : ℝ) * ∫ x : X, R x ∂μ) =
      (-α₂ / 3) * ∫ x : X, (R x - 2 * (6 * α₀ / α₂)) ∂μ := by
  have hint_sub : ∫ x : X, (R x - 2 * (6 * α₀ / α₂)) ∂μ =
      (∫ x : X, R x ∂μ) - (2 * (6 * α₀ / α₂)) * μ.real univ := by
    rw [integral_sub hR_int (integrable_const _), integral_const, smul_eq_mul, mul_comm]
  rw [hint_sub]
  have hne : α₂ ≠ 0 := ne_of_lt hα₂
  field_simp [hne]
  ring

/-- Flat compact 4-torus corollary: when `R ≡ 0`, the global `a₂` integral vanishes identically. -/
theorem global_a2_flat_vanishes
    {X : Type*} [MeasurableSpace X] (μ : Measure X) :
    -(1 / 3 : ℝ) * ∫ _x : X, (0 : ℝ) ∂μ = 0 := by
  simp

end D0.Condensed.GlobalChartGluingSpectralAction
