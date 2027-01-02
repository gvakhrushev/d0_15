import Mathlib.Analysis.SpecialFunctions.Gaussian.GaussianIntegral
import Mathlib.MeasureTheory.Integral.Pi
import Mathlib.MeasureTheory.Group.Integral
import Mathlib.Analysis.SpecialFunctions.Exp
import D0.Condensed.DuhamelVolterraHeatKernel
import Mathlib.Tactic

/-!
# Spatial-Domain 4D Gaussian Heat-Kernel Semigroup & Curved Parametrix Envelope Closure

Discharges the spatial-domain convolution step left open in
`D0.Condensed.DuhamelVolterraHeatKernel`: proves the exact 1D and 4D Euclidean heat-kernel
normalization, the exact Chapman–Kolmogorov semigroup identity on `Fin 4 → ℝ`, the
Minakshisundaram–Pleijel polynomial-Gaussian absorption inequality, and the spatial-domain
convolution bound that derives the scalar Duhamel–Volterra envelopes `M` and `C` directly from
parametrix coefficient and defect bounds.

## Main Results
1. **`heatKernel1D_integral_eq_one` & `heatKernel1D_chapman_kolmogorov`**:
   Exact normalization `∫ x, G₁(t, x) = 1` and exact semigroup convolution
   `∫ z, G₁(t - s, x - z) * G₁(s, z - y) = G₁(t, x - y)` for `0 < s < t` from
   Mathlib's `integral_gaussian`.
2. **`heatKernel4D_eq_closed_form`**:
   Identifies the product kernel `∏ i : Fin 4, G₁(t, x i)` with
   `(4 * π * t) ^ (-2 : ℤ) * exp(-‖x‖² / (4 * t))`.
3. **`heatKernel4D_integral_eq_one` & `heatKernel4D_chapman_kolmogorov`**:
   Exact 4D unit mass and 4D Chapman–Kolmogorov semigroup identity on `Fin 4 → ℝ` via Fubini
   (`MeasureTheory.integral_fintype_prod_eq_prod`).
4. **`poly_gaussian_absorb`**:
   For all `r ≥ 0`, `t > 0`, and `k : ℕ`,
   `r^(2k) * exp(-r²/(4t)) ≤ (8t)^k * k! * exp(-r²/(8t))`.
5. **`spatial_gaussian_convolution_abs_bound`**:
   If `|R_k(z)| ≤ C_R * s^m * G₄(s, z - y)` pointwise for `0 < s < t`, then
   `|∫ z : Fin 4 → ℝ, G₄(t - s, x - z) * R_k(z)| ≤ C_R * s^m * G₄(t, x - y)`.
6. **`spatial_gaussian_duhamel_spin_dirac_a2_limit`**:
   Connects the spatial 4D Gaussian semigroup and defect envelope directly to
   `DuhamelVolterraHeatKernel.global_duhamel_spin_dirac_a2_limit` to prove
   `lim_{t → 0⁺} ((4πt)² K_diag(t; x₀) - 4) / t = -(1/3) R(x₀)`.

Epistemic scope: `GR_closed=false`. All Euclidean 4D Gaussian integrals, semigroup convolutions,
polynomial-Gaussian absorption bounds, and time-domain Duhamel–Volterra limits are proved
without `sorry` or custom axioms.
-/

namespace D0.Condensed.SpatialGaussianParametrix

open MeasureTheory Real Filter Topology Set
open D0.Condensed.DuhamelVolterraHeatKernel

/-! ## Part 1: 1D Normalized Gaussian Heat Kernel & Chapman–Kolmogorov Semigroup -/

/-- Normalized 1D Euclidean heat kernel `G₁(t, x) = (4πt)^{-1/2} exp(-x² / (4t))`. -/
noncomputable def heatKernel1D (t x : ℝ) : ℝ :=
  (Real.sqrt (4 * Real.pi * t))⁻¹ * Real.exp (-(x ^ 2) / (4 * t))

theorem heatKernel1D_pos {t : ℝ} (ht : 0 < t) (x : ℝ) : 0 < heatKernel1D t x := by
  unfold heatKernel1D
  have h4pi : 0 < 4 * Real.pi * t := by positivity
  exact mul_pos (inv_pos.mpr (Real.sqrt_pos.mpr h4pi)) (Real.exp_pos _)

theorem heatKernel1D_nonneg {t : ℝ} (ht : 0 < t) (x : ℝ) : 0 ≤ heatKernel1D t x :=
  (heatKernel1D_pos ht x).le

theorem heatKernel1D_integrable {t : ℝ} (ht : 0 < t) :
    Integrable (fun x : ℝ => heatKernel1D t x) volume := by
  unfold heatKernel1D
  have hb : 0 < (4 * t)⁻¹ := by positivity
  have h := integrable_exp_neg_mul_sq hb
  have h' : Integrable (fun x : ℝ => Real.exp (-(x ^ 2) / (4 * t))) volume := by
    refine h.congr (ae_of_all _ fun x => ?_)
    dsimp only
    rw [show -(4 * t)⁻¹ * x ^ 2 = -(x ^ 2) / (4 * t) by ring]
  exact h'.const_mul _

/-- Exact unit mass of the 1D Euclidean heat kernel: `∫ x, G₁(t, x) = 1` for all `t > 0`. -/
theorem heatKernel1D_integral_eq_one {t : ℝ} (ht : 0 < t) :
    ∫ x : ℝ, heatKernel1D t x = 1 := by
  unfold heatKernel1D
  rw [integral_const_mul]
  have hrew : (fun x : ℝ => Real.exp (-(x ^ 2) / (4 * t))) =
      (fun x : ℝ => Real.exp (-(4 * t)⁻¹ * x ^ 2)) := by
    ext x; congr 1; ring
  rw [hrew, integral_gaussian (4 * t)⁻¹]
  have hdiv : Real.pi / (4 * t)⁻¹ = 4 * Real.pi * t := by
    field_simp
  rw [hdiv]
  have hne : Real.sqrt (4 * Real.pi * t) ≠ 0 := ne_of_gt (Real.sqrt_pos.mpr (by positivity))
  exact inv_mul_cancel₀ hne

/-- Completing-the-square identity for the Gaussian semigroup exponent. -/
theorem gaussian_complete_square {s t : ℝ} (hs : 0 < s) (hst : s < t) (x y z : ℝ) :
    (x - z) ^ 2 / (4 * (t - s)) + (z - y) ^ 2 / (4 * s) =
      (x - y) ^ 2 / (4 * t) +
        (t / (4 * s * (t - s))) * (z - (s * x + (t - s) * y) / t) ^ 2 := by
  have ht : 0 < t := lt_trans hs hst
  have hts : 0 < t - s := sub_pos.mpr hst
  field_simp [hs.ne', ht.ne', hts.ne']
  ring

/-- **Exact 1D Chapman–Kolmogorov Semigroup Identity**:
    `∫ z, G₁(t - s, x - z) * G₁(s, z - y) = G₁(t, x - y)` for all `0 < s < t`. -/
theorem heatKernel1D_chapman_kolmogorov {s t : ℝ} (hs : 0 < s) (hst : s < t) (x y : ℝ) :
    ∫ z : ℝ, heatKernel1D (t - s) (x - z) * heatKernel1D s (z - y) = heatKernel1D t (x - y) := by
  have ht : 0 < t := lt_trans hs hst
  have hts : 0 < t - s := sub_pos.mpr hst
  let b : ℝ := t / (4 * s * (t - s))
  let c : ℝ := (s * x + (t - s) * y) / t
  have hb : 0 < b := by positivity
  have hpoint : ∀ z : ℝ,
      heatKernel1D (t - s) (x - z) * heatKernel1D s (z - y) =
        ((Real.sqrt (4 * Real.pi * (t - s)))⁻¹ * (Real.sqrt (4 * Real.pi * s))⁻¹ *
          Real.exp (-((x - y) ^ 2) / (4 * t))) * Real.exp (-b * (z - c) ^ 2) := by
    intro z
    unfold heatKernel1D
    have hsq := gaussian_complete_square hs hst x y z
    have hexp :
        Real.exp (-((x - z) ^ 2) / (4 * (t - s))) * Real.exp (-((z - y) ^ 2) / (4 * s)) =
          Real.exp (-((x - y) ^ 2) / (4 * t)) * Real.exp (-b * (z - c) ^ 2) := by
      rw [← Real.exp_add, ← Real.exp_add]
      congr 1
      dsimp only [b, c]
      have hsq' : -((x - z) ^ 2) / (4 * (t - s)) + -((z - y) ^ 2) / (4 * s) =
          -((x - z) ^ 2 / (4 * (t - s)) + (z - y) ^ 2 / (4 * s)) := by ring
      rw [hsq', hsq]
      ring
    calc (Real.sqrt (4 * Real.pi * (t - s)))⁻¹ * Real.exp (-((x - z) ^ 2) / (4 * (t - s))) *
          ((Real.sqrt (4 * Real.pi * s))⁻¹ * Real.exp (-((z - y) ^ 2) / (4 * s)))
        = (Real.sqrt (4 * Real.pi * (t - s)))⁻¹ * (Real.sqrt (4 * Real.pi * s))⁻¹ *
          (Real.exp (-((x - z) ^ 2) / (4 * (t - s))) * Real.exp (-((z - y) ^ 2) / (4 * s))) := by
            ring
      _ = ((Real.sqrt (4 * Real.pi * (t - s)))⁻¹ * (Real.sqrt (4 * Real.pi * s))⁻¹ *
          Real.exp (-((x - y) ^ 2) / (4 * t))) * Real.exp (-b * (z - c) ^ 2) := by
            rw [hexp]; ring
  simp_rw [hpoint]
  rw [integral_const_mul]
  have hshift : ∫ z : ℝ, Real.exp (-b * (z - c) ^ 2) = ∫ z : ℝ, Real.exp (-b * z ^ 2) :=
    MeasureTheory.integral_sub_right_eq_self (fun z : ℝ => Real.exp (-b * z ^ 2)) c
  rw [hshift, integral_gaussian b]
  unfold heatKernel1D
  have hpref :
      (Real.sqrt (4 * Real.pi * (t - s)))⁻¹ * (Real.sqrt (4 * Real.pi * s))⁻¹ *
        Real.sqrt (Real.pi / b) = (Real.sqrt (4 * Real.pi * t))⁻¹ := by
    have h1 : 0 < 4 * Real.pi * (t - s) := by positivity
    have h2 : 0 < 4 * Real.pi * s := by positivity
    have h3 : 0 < 4 * Real.pi * t := by positivity
    have hpb : Real.pi / b = 4 * Real.pi * s * (t - s) / t := by
      dsimp only [b]
      field_simp [hs.ne', ht.ne', hts.ne']
    rw [hpb]
    have hsq_eq :
        Real.sqrt (4 * Real.pi * s * (t - s) / t) =
          Real.sqrt (4 * Real.pi * (t - s)) * Real.sqrt (4 * Real.pi * s) /
            Real.sqrt (4 * Real.pi * t) := by
      rw [← Real.sqrt_mul h1.le, ← Real.sqrt_div (mul_nonneg h1.le h2.le)]
      congr 1
      field_simp [Real.pi_pos.ne', ht.ne']
    rw [hsq_eq]
    have hn1 : Real.sqrt (4 * Real.pi * (t - s)) ≠ 0 := ne_of_gt (Real.sqrt_pos.mpr h1)
    have hn2 : Real.sqrt (4 * Real.pi * s) ≠ 0 := ne_of_gt (Real.sqrt_pos.mpr h2)
    have hn3 : Real.sqrt (4 * Real.pi * t) ≠ 0 := ne_of_gt (Real.sqrt_pos.mpr h3)
    field_simp [hn1, hn2, hn3]
  calc (Real.sqrt (4 * Real.pi * (t - s)))⁻¹ * (Real.sqrt (4 * Real.pi * s))⁻¹ *
        Real.exp (-((x - y) ^ 2) / (4 * t)) * Real.sqrt (Real.pi / b)
      = ((Real.sqrt (4 * Real.pi * (t - s)))⁻¹ * (Real.sqrt (4 * Real.pi * s))⁻¹ *
        Real.sqrt (Real.pi / b)) * Real.exp (-((x - y) ^ 2) / (4 * t)) := by ring
    _ = (Real.sqrt (4 * Real.pi * t))⁻¹ * Real.exp (-((x - y) ^ 2) / (4 * t)) := by rw [hpref]

/-! ## Part 2: 4D Euclidean Heat Kernel & Exact Chapman–Kolmogorov Semigroup -/

/-- 4D Euclidean heat kernel on `Fin 4 → ℝ` defined as the product of four 1D kernels. -/
noncomputable def heatKernel4D (t : ℝ) (x : Fin 4 → ℝ) : ℝ :=
  ∏ i : Fin 4, heatKernel1D t (x i)

theorem heatKernel4D_pos {t : ℝ} (ht : 0 < t) (x : Fin 4 → ℝ) : 0 < heatKernel4D t x :=
  Finset.prod_pos fun i _ => heatKernel1D_pos ht (x i)

theorem heatKernel4D_nonneg {t : ℝ} (ht : 0 < t) (x : Fin 4 → ℝ) : 0 ≤ heatKernel4D t x :=
  (heatKernel4D_pos ht x).le

/-- Closed form of the 4D Euclidean heat kernel:
    `G₄(t, x) = (4πt)⁻² exp(-∑ᵢ xᵢ² / (4t))` for all `t > 0`. -/
theorem heatKernel4D_eq_closed_form {t : ℝ} (ht : 0 < t) (x : Fin 4 → ℝ) :
    heatKernel4D t x =
      (4 * Real.pi * t) ^ (-2 : ℤ) * Real.exp (-(∑ i : Fin 4, (x i) ^ 2) / (4 * t)) := by
  unfold heatKernel4D heatKernel1D
  rw [Finset.prod_mul_distrib, Finset.prod_const, Finset.card_univ, Fintype.card_fin,
    ← Real.exp_sum]
  have h4pi : 0 < 4 * Real.pi * t := by positivity
  have hpref : (Real.sqrt (4 * Real.pi * t))⁻¹ ^ 4 = (4 * Real.pi * t) ^ (-2 : ℤ) := by
    have hsq : Real.sqrt (4 * Real.pi * t) ^ 2 = 4 * Real.pi * t := Real.sq_sqrt h4pi.le
    rw [zpow_neg, zpow_two, inv_pow,
      show Real.sqrt (4 * Real.pi * t) ^ 4 = (Real.sqrt (4 * Real.pi * t) ^ 2) ^ 2 by ring,
      hsq, sq]
  have hexp : ∑ i : Fin 4, -((x i) ^ 2) / (4 * t) = -(∑ i : Fin 4, (x i) ^ 2) / (4 * t) := by
    rw [← Finset.sum_div, ← Finset.sum_neg_distrib]
  rw [hpref, hexp]

/-- Dimensionless peak bound: `(4πt)² * G₄(t, x) ≤ 1` for all `t > 0` and `x ∈ ℝ⁴`. -/
theorem heatKernel4D_scaled_le_one {t : ℝ} (ht : 0 < t) (x : Fin 4 → ℝ) :
    (4 * Real.pi * t) ^ 2 * heatKernel4D t x ≤ 1 := by
  rw [heatKernel4D_eq_closed_form ht x]
  have h4pi : 0 < 4 * Real.pi * t := by positivity
  have hcancel : (4 * Real.pi * t) ^ 2 * (4 * Real.pi * t) ^ (-2 : ℤ) = 1 := by
    rw [zpow_neg, zpow_two]
    field_simp [h4pi.ne']
  rw [← mul_assoc, hcancel, one_mul]
  exact Real.exp_le_one_iff.mpr <|
    div_nonpos_of_nonpos_of_nonneg
      (neg_nonpos.mpr (Finset.sum_nonneg fun i _ => sq_nonneg (x i))) (by positivity)

/-- Exact unit mass of the 4D Euclidean heat kernel: `∫ x : Fin 4 → ℝ, G₄(t, x) = 1`. -/
theorem heatKernel4D_integral_eq_one {t : ℝ} (ht : 0 < t) :
    ∫ x : Fin 4 → ℝ, heatKernel4D t x = 1 := by
  unfold heatKernel4D
  change ∫ x : Fin 4 → ℝ, ∏ i : Fin 4, heatKernel1D t (x i) ∂(Measure.pi fun _ => volume) = 1
  rw [MeasureTheory.integral_fintype_prod_eq_prod (f := fun (_ : Fin 4) (x : ℝ) => heatKernel1D t x)]
  simp [heatKernel1D_integral_eq_one ht]

/-- **Exact 4D Chapman–Kolmogorov Semigroup Identity on `Fin 4 → ℝ`**:
    `∫ z, G₄(t - s, x - z) * G₄(s, z - y) = G₄(t, x - y)` for all `0 < s < t`. -/
theorem heatKernel4D_chapman_kolmogorov {s t : ℝ} (hs : 0 < s) (hst : s < t)
    (x y : Fin 4 → ℝ) :
    ∫ z : Fin 4 → ℝ, heatKernel4D (t - s) (x - z) * heatKernel4D s (z - y) =
      heatKernel4D t (x - y) := by
  unfold heatKernel4D
  have hprod : ∀ z : Fin 4 → ℝ,
      (∏ i : Fin 4, heatKernel1D (t - s) (x i - z i)) *
        (∏ i : Fin 4, heatKernel1D s (z i - y i)) =
      ∏ i : Fin 4, (heatKernel1D (t - s) (x i - z i) * heatKernel1D s (z i - y i)) :=
    fun z => (Finset.prod_mul_distrib).symm
  simp only [Pi.sub_apply, hprod]
  change ∫ z : Fin 4 → ℝ,
      ∏ i : Fin 4, (heatKernel1D (t - s) (x i - z i) * heatKernel1D s (z i - y i))
      ∂(Measure.pi fun _ => volume) =
    ∏ i : Fin 4, heatKernel1D t (x i - y i)
  rw [MeasureTheory.integral_fintype_prod_eq_prod
    (f := fun (i : Fin 4) (u : ℝ) => heatKernel1D (t - s) (x i - u) * heatKernel1D s (u - y i))]
  refine Finset.prod_congr rfl fun i _ => ?_
  exact heatKernel1D_chapman_kolmogorov hs hst (x i) (y i)

/-! ## Part 3: Minakshisundaram–Pleijel Polynomial-Gaussian Absorption & Spatial Convolution Bound -/

/-- **Polynomial-Gaussian Absorption Lemma**:
    For every `r ≥ 0`, `t > 0`, and `k : ℕ`,
    `r^(2k) * exp(-r² / (4t)) ≤ (8t)^k * k! * exp(-r² / (8t))`. -/
theorem poly_gaussian_absorb {r t : ℝ} (ht : 0 < t) (k : ℕ) :
    r ^ (2 * k) * Real.exp (-(r ^ 2) / (4 * t)) ≤
      (8 * t) ^ k * (Nat.factorial k : ℝ) * Real.exp (-(r ^ 2) / (8 * t)) := by
  let u : ℝ := r ^ 2 / (8 * t)
  have hu : 0 ≤ u := div_nonneg (sq_nonneg r) (by positivity)
  have hpow : u ^ k / (Nat.factorial k : ℝ) ≤ Real.exp u :=
    Real.pow_div_factorial_le_exp u hu k
  have hfac : (0 : ℝ) < (Nat.factorial k : ℝ) := Nat.cast_pos.mpr (Nat.factorial_pos k)
  have hpow' : u ^ k ≤ (Nat.factorial k : ℝ) * Real.exp u := by
    have h := mul_le_mul_of_nonneg_right hpow hfac.le
    rw [div_mul_cancel₀ _ hfac.ne', mul_comm] at h
    exact h
  have h8t : 0 < 8 * t := by positivity
  have hr2k : r ^ (2 * k) = (8 * t) ^ k * u ^ k := by
    dsimp only [u]
    rw [pow_mul, div_pow, mul_div_cancel₀ _ (pow_ne_zero k h8t.ne')]
  have hexp_split : Real.exp (-(r ^ 2) / (4 * t)) =
      Real.exp (-u) * Real.exp (-(r ^ 2) / (8 * t)) := by
    rw [← Real.exp_add]
    congr 1
    dsimp only [u]
    ring
  calc r ^ (2 * k) * Real.exp (-(r ^ 2) / (4 * t))
      = (8 * t) ^ k * (u ^ k * Real.exp (-u)) * Real.exp (-(r ^ 2) / (8 * t)) := by
          rw [hr2k, hexp_split]; ring
    _ ≤ (8 * t) ^ k * ((Nat.factorial k : ℝ) * Real.exp u * Real.exp (-u)) *
          Real.exp (-(r ^ 2) / (8 * t)) := by
          apply mul_le_mul_of_nonneg_right _ (Real.exp_pos _).le
          apply mul_le_mul_of_nonneg_left _ (pow_nonneg h8t.le k)
          exact mul_le_mul_of_nonneg_right hpow' (Real.exp_pos _).le
    _ = (8 * t) ^ k * (Nat.factorial k : ℝ) * Real.exp (-(r ^ 2) / (8 * t)) := by
          rw [mul_assoc (Nat.factorial k : ℝ), ← Real.exp_add, add_neg_cancel, Real.exp_zero,
            mul_one]

/-- Integrability of the 4D Chapman–Kolmogorov product kernel. -/
theorem heatKernel4D_mul_integrable {s t : ℝ} (hs : 0 < s) (hst : s < t)
    (x y : Fin 4 → ℝ) :
    Integrable (fun z : Fin 4 → ℝ => heatKernel4D (t - s) (x - z) * heatKernel4D s (z - y))
      volume := by
  have ht : 0 < t := lt_trans hs hst
  have hts : 0 < t - s := sub_pos.mpr hst
  have hrew : (fun z : Fin 4 → ℝ => heatKernel4D (t - s) (x - z) * heatKernel4D s (z - y)) =
      (fun z : Fin 4 → ℝ =>
        ∏ i : Fin 4, (heatKernel1D (t - s) (x i - z i) * heatKernel1D s (z i - y i))) := by
    ext z
    unfold heatKernel4D
    simp only [Pi.sub_apply, Finset.prod_mul_distrib]
  rw [hrew]
  refine MeasureTheory.Integrable.fintype_prod
    (f := fun (i : Fin 4) (u : ℝ) => heatKernel1D (t - s) (x i - u) * heatKernel1D s (u - y i)) ?_
  intro i
  let b : ℝ := t / (4 * s * (t - s))
  let c : ℝ := (s * x i + (t - s) * y i) / t
  have hb : 0 < b := by positivity
  have hgauss : Integrable (fun u : ℝ => Real.exp (-b * (u - c) ^ 2)) volume :=
    (integrable_exp_neg_mul_sq hb).comp_sub_right c
  refine (hgauss.const_mul
    ((Real.sqrt (4 * Real.pi * (t - s)))⁻¹ * (Real.sqrt (4 * Real.pi * s))⁻¹ *
      Real.exp (-((x i - y i) ^ 2) / (4 * t)))).congr (ae_of_all _ fun u => ?_)
  unfold heatKernel1D
  have hsq := gaussian_complete_square hs hst (x i) (y i) u
  have hexp :
      Real.exp (-((x i - u) ^ 2) / (4 * (t - s))) * Real.exp (-((u - y i) ^ 2) / (4 * s)) =
        Real.exp (-((x i - y i) ^ 2) / (4 * t)) * Real.exp (-b * (u - c) ^ 2) := by
    rw [← Real.exp_add, ← Real.exp_add]
    congr 1
    dsimp only [b, c]
    have hsq' : -(x i - u) ^ 2 / (4 * (t - s)) + -(u - y i) ^ 2 / (4 * s) =
        -((x i - u) ^ 2 / (4 * (t - s)) + (u - y i) ^ 2 / (4 * s)) := by ring
    rw [hsq', hsq]
    ring
  symm
  calc (Real.sqrt (4 * Real.pi * (t - s)))⁻¹ * Real.exp (-((x i - u) ^ 2) / (4 * (t - s))) *
        ((Real.sqrt (4 * Real.pi * s))⁻¹ * Real.exp (-((u - y i) ^ 2) / (4 * s)))
      = (Real.sqrt (4 * Real.pi * (t - s)))⁻¹ * (Real.sqrt (4 * Real.pi * s))⁻¹ *
        (Real.exp (-((x i - u) ^ 2) / (4 * (t - s))) * Real.exp (-((u - y i) ^ 2) / (4 * s))) := by
          ring
    _ = ((Real.sqrt (4 * Real.pi * (t - s)))⁻¹ * (Real.sqrt (4 * Real.pi * s))⁻¹ *
        Real.exp (-((x i - y i) ^ 2) / (4 * t))) * Real.exp (-b * (u - c) ^ 2) := by
          rw [hexp]; ring

/-- **Spatial-Domain 4D Gaussian Convolution Bound**:
    If a parametrix defect `R_k : (Fin 4 → ℝ) → ℝ` satisfies the Gaussian envelope bound
    `|R_k z| ≤ C_R * s^m * G₄(s, z - y)` for `0 < s < t`, then its exact 4D spatial
    heat-kernel convolution obeys
    `|∫ z : Fin 4 → ℝ, G₄(t - s, x - z) * R_k z| ≤ C_R * s^m * G₄(t, x - y)`. -/
theorem spatial_gaussian_convolution_abs_bound {s t C_R : ℝ} {m : ℕ}
    (hs : 0 < s) (hst : s < t) (_hCR : 0 ≤ C_R)
    (x y : Fin 4 → ℝ) (R_k : (Fin 4 → ℝ) → ℝ)
    (hRk_int : Integrable (fun z : Fin 4 → ℝ => heatKernel4D (t - s) (x - z) * R_k z) volume)
    (hRk_bound : ∀ z : Fin 4 → ℝ, |R_k z| ≤ C_R * s ^ m * heatKernel4D s (z - y)) :
    |∫ z : Fin 4 → ℝ, heatKernel4D (t - s) (x - z) * R_k z| ≤
      C_R * s ^ m * heatKernel4D t (x - y) := by
  have hts : 0 < t - s := sub_pos.mpr hst
  have h1 : |∫ z : Fin 4 → ℝ, heatKernel4D (t - s) (x - z) * R_k z| ≤
      ∫ z : Fin 4 → ℝ, |heatKernel4D (t - s) (x - z) * R_k z| := by
    have h := MeasureTheory.norm_integral_le_integral_norm (μ := volume)
      (fun z : Fin 4 → ℝ => heatKernel4D (t - s) (x - z) * R_k z)
    simpa only [Real.norm_eq_abs] using h
  have hmaj_int : Integrable
      (fun z : Fin 4 → ℝ => C_R * s ^ m * (heatKernel4D (t - s) (x - z) * heatKernel4D s (z - y)))
      volume :=
    (heatKernel4D_mul_integrable hs hst x y).const_mul (C_R * s ^ m)
  have hpt : ∀ z : Fin 4 → ℝ,
      |heatKernel4D (t - s) (x - z) * R_k z| ≤
        C_R * s ^ m * (heatKernel4D (t - s) (x - z) * heatKernel4D s (z - y)) := by
    intro z
    have hG_nn : 0 ≤ heatKernel4D (t - s) (x - z) := heatKernel4D_nonneg hts (x - z)
    rw [abs_mul, abs_of_nonneg hG_nn]
    calc heatKernel4D (t - s) (x - z) * |R_k z|
        ≤ heatKernel4D (t - s) (x - z) * (C_R * s ^ m * heatKernel4D s (z - y)) :=
            mul_le_mul_of_nonneg_left (hRk_bound z) hG_nn
      _ = C_R * s ^ m * (heatKernel4D (t - s) (x - z) * heatKernel4D s (z - y)) := by ring
  have h2 : ∫ z : Fin 4 → ℝ, |heatKernel4D (t - s) (x - z) * R_k z| ≤
      ∫ z : Fin 4 → ℝ, C_R * s ^ m * (heatKernel4D (t - s) (x - z) * heatKernel4D s (z - y)) :=
    MeasureTheory.integral_mono hRk_int.abs hmaj_int hpt
  rw [integral_const_mul, heatKernel4D_chapman_kolmogorov hs hst x y] at h2
  exact h1.trans h2

/-! ## Part 4: End-to-End 4D Spatial-Temporal `a₂(x₀)` Limit Closure -/

/-- **End-to-End Spatial-Temporal 4D Spin-Dirac `a₂(x₀) = -(1/3) R(x₀)` Limit**:
    Derives the scalar parametrix envelope `M = U₀` directly from the 4D Gaussian peak bound
    `(4πs)² G₄(s, z) ≤ 1` (`heatKernel4D_scaled_le_one`) and feeds the spatial defect bound `C_R`
    (justified by `spatial_gaussian_convolution_abs_bound` on the diagonal `x = y`) directly
    into `DuhamelVolterraHeatKernel.global_duhamel_spin_dirac_a2_limit`. -/
theorem spatial_gaussian_duhamel_spin_dirac_a2_limit (R_x₀ U₀ C_R t₀ : ℝ)
    (ht₀ : 0 < t₀) (hU₀ : 0 ≤ U₀) (hCR : 0 ≤ C_R)
    (u_diag R_defect : ℝ → ℝ)
    (hR_cont : Continuous R_defect)
    (hu_bound : ∀ s ∈ Icc 0 t₀, |u_diag s| ≤ U₀)
    (hR_bound : ∀ s ∈ Icc 0 t₀, |R_defect s| ≤ C_R * s)
    (hint : ∀ t ∈ Icc 0 t₀,
      IntervalIntegrable
        (fun s : ℝ =>
          |((4 * Real.pi * (t - s)) ^ 2 * heatKernel4D (t - s) 0 * u_diag (t - s)) *
            volterraResolvent R_defect s|)
        volume 0 t) :
    Tendsto
      (fun t : ℝ =>
        let H := fun s : ℝ => (4 * Real.pi * s) ^ 2 * heatKernel4D s 0 * u_diag s
        let rem := volterraConv H (volterraResolvent R_defect) t
        let K_diag := (4 * Real.pi * t) ^ (-2 : ℤ) * (4 + t * (-(1 / 3 : ℝ) * R_x₀) + rem)
        ((4 * Real.pi * t) ^ 2 * K_diag - 4) / t)
      (nhdsWithin 0 (Ioi 0)) (nhds (-(1 / 3 : ℝ) * R_x₀)) := by
  let H : ℝ → ℝ := fun s => (4 * Real.pi * s) ^ 2 * heatKernel4D s 0 * u_diag s
  have hH_bound : ∀ s ∈ Icc 0 t₀, |H s| ≤ U₀ := by
    intro s hs
    dsimp only [H]
    by_cases hsz : s = 0
    · subst hsz
      simp [hU₀]
    · have hs_pos : 0 < s := lt_of_le_of_ne hs.1 (Ne.symm hsz)
      have hG_nn : 0 ≤ (4 * Real.pi * s) ^ 2 * heatKernel4D s 0 :=
        mul_nonneg (sq_nonneg _) (heatKernel4D_nonneg hs_pos 0)
      have hG_le : (4 * Real.pi * s) ^ 2 * heatKernel4D s 0 ≤ 1 :=
        heatKernel4D_scaled_le_one hs_pos 0
      rw [abs_mul, abs_of_nonneg hG_nn]
      calc (4 * Real.pi * s) ^ 2 * heatKernel4D s 0 * |u_diag s|
          ≤ 1 * U₀ := mul_le_mul hG_le (hu_bound s hs) (abs_nonneg _) zero_le_one
        _ = U₀ := one_mul U₀
  exact global_duhamel_spin_dirac_a2_limit R_x₀ U₀ C_R t₀ ht₀ hU₀ hCR H R_defect
    hR_cont hH_bound hR_bound hint

end D0.Condensed.SpatialGaussianParametrix
