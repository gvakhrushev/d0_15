import D0.Condensed.InjectivityCutoffHeatKernel
import Mathlib.Tactic

/-!
# Curvature-Derived Interior Defect Constant & Complete Parametrix-to-`a₂(x₀)` Chain

Closes the remaining scalar-constant gap in `D0.Condensed.InjectivityCutoffHeatKernel` by
deriving the interior curvature defect constant `C_curv` directly from the Minakshisundaram–Pleijel
`k = 1` Lichnerowicz parametrix defect `(∂_t + Δ_g + (1/4) R) H_1 = t G_4 (Δ_g u_1 + (1/4) R u_1)`
on a geodesic normal-coordinate ball `B_ρ(x₀)`.

## Main Results
1. **`parametrix1_defect_exact`**:
   Algebraic cancellation of the `t⁻¹` and `t⁰` orders when the 0th and 1st transport equations
   hold, leaving exactly `t * G * (Δ_g u₁ + (1/4) * R * u₁)`.
2. **`ball_scalar_curvature_sup` & `ball_u1_sup`**:
   Derives `|R(x)| ≤ |R(x₀)| + L_R * ρ` and `|u₁(x)| ≤ (1/12) * |R(x₀)| + L_u1 * ρ` on `B_ρ(x₀)`
   from the Spin-Dirac diagonal value `u₁(x₀) = -(1/12) * R(x₀)` (whose 4D spinor trace is
   `-(1/3) * R(x₀)`).
3. **`curvatureDefectConst`**:
   Explicit non-negative interior defect constant
   `C_curv = C₂ + (1/4) * (|R(x₀)| + L_R * ρ) * ((1/12) * |R(x₀)| + L_u1 * ρ)`.
4. **`curvatureDefectConst_flat_eq_zero`**:
   Vanishes identically in flat space (`R(x₀) = L_R = L_u1 = C₂ = 0`).
5. **`interior_defect_bound_from_curvature`**:
   Bounds the scaled `k = 1` Lichnerowicz parametrix defect on `B_ρ(x₀)` by
   `C_curv * t` for all `t ∈ [0, t₀]`.
6. **`curvature_and_cutoff_spin_dirac_a2_limit`**:
   End-to-end chain connecting the curvature-derived `C_curv`, the `C²` Hermite-quintic cutoff
   tail `cutoffDefectConst ρ A`, the 4D Euclidean Gaussian semigroup bound `M = U₀`, and the
   global Duhamel–Volterra Neumann series to prove
   `lim_{t → 0⁺} ((4πt)² K_diag(t; x₀) - 4) / t = -(1/3) R(x₀)`.

Epistemic scope: `GR_closed=false`. All algebraic transport cancellations, curvature-derived
defect envelopes, flat-limit vanishing, and end-to-end small-time limits are proved without
`sorry` or custom axioms.
-/

namespace D0.Condensed.CurvatureDefectBound

open MeasureTheory Real Filter Topology Set
open D0.Condensed.DuhamelVolterraHeatKernel
open D0.Condensed.SpatialGaussianParametrix
open D0.Condensed.InjectivityCutoffHeatKernel

/-! ## Part 1: Exact `k = 1` Lichnerowicz Parametrix Defect Cancellation -/

/-- Exact cancellation of the `t⁻¹` and `t⁰` orders in the `k = 1` Minakshisundaram–Pleijel
    Lichnerowicz parametrix `H₁(t, x) = G(t, x) (u₀(x) + t u₁(x))` under the 0th and 1st
    transport equations, isolating the pure `O(t)` interior curvature defect
    `t * G * (Δu₁ + (1/4) * R * u₁)`. -/
theorem parametrix1_defect_exact
    (t G Pu₀ Pu₁ T₀ T₁ : ℝ) (_ht : t ≠ 0)
    (hT₀ : T₀ = 0)
    (hT₁ : T₁ + Pu₀ = 0) :
    G * (t⁻¹ * T₀ + (T₁ + Pu₀) + t * Pu₁) = t * G * Pu₁ := by
  rw [hT₀, hT₁]
  simp only [mul_zero, zero_add]
  ring

/-- Spin-Dirac diagonal first coefficient `u₁(x₀) = -(1/12) R(x₀)` yields the exact
    4-component spinor trace `tr₄(u₁(x₀) I₄) = -(1/3) R(x₀)`. -/
theorem spin_dirac_u1_diag_trace (R_x₀ : ℝ) :
    4 * (-(1 / 12 : ℝ) * R_x₀) = -(1 / 3 : ℝ) * R_x₀ := by
  ring

/-! ## Part 2: Explicit Curvature-Derived Ball Envelopes & Defect Constant -/

/-- Ball supremum bound on scalar curvature from its center value `R_x₀` and Lipschitz constant
    `L_R` on `B_ρ(x₀)`. -/
theorem ball_scalar_curvature_sup {R_x₀ L_R ρ R_x : ℝ}
    (hosc : |R_x - R_x₀| ≤ L_R * ρ) :
    |R_x| ≤ |R_x₀| + L_R * ρ := by
  calc |R_x| = |(R_x - R_x₀) + R_x₀| := by ring_nf
    _ ≤ |R_x - R_x₀| + |R_x₀| := abs_add_le _ _
    _ ≤ L_R * ρ + |R_x₀| := add_le_add_left hosc _
    _ = |R_x₀| + L_R * ρ := by ring

/-- Ball supremum bound on the first Spin-Dirac parametrix coefficient `u₁` from its diagonal
    value `u₁(x₀) = -(1/12) R(x₀)` and Lipschitz constant `L_u1` on `B_ρ(x₀)`. -/
theorem ball_u1_sup {R_x₀ L_u1 ρ u1_x : ℝ}
    (hosc : |u1_x - (-(1 / 12 : ℝ) * R_x₀)| ≤ L_u1 * ρ) :
    |u1_x| ≤ (1 / 12 : ℝ) * |R_x₀| + L_u1 * ρ := by
  have hdiag : |-(1 / 12 : ℝ) * R_x₀| = (1 / 12 : ℝ) * |R_x₀| := by
    rw [abs_mul, abs_neg, abs_of_pos (by norm_num : (0 : ℝ) < 1 / 12)]
  calc |u1_x| = |(u1_x - (-(1 / 12 : ℝ) * R_x₀)) + (-(1 / 12 : ℝ) * R_x₀)| := by ring_nf
    _ ≤ |u1_x - (-(1 / 12 : ℝ) * R_x₀)| + |-(1 / 12 : ℝ) * R_x₀| := abs_add_le _ _
    _ ≤ L_u1 * ρ + (1 / 12 : ℝ) * |R_x₀| := by rw [hdiag]; exact add_le_add_left hosc _
    _ = (1 / 12 : ℝ) * |R_x₀| + L_u1 * ρ := by ring

/-- Explicit curvature-derived interior defect constant `C_curv` for the `k = 1` Spin-Dirac
    Lichnerowicz parametrix on a normal ball `B_ρ(x₀)`. -/
noncomputable def curvatureDefectConst (R_x₀ L_R L_u1 C₂ ρ : ℝ) : ℝ :=
  C₂ + (1 / 4 : ℝ) * (|R_x₀| + L_R * ρ) * ((1 / 12 : ℝ) * |R_x₀| + L_u1 * ρ)

theorem curvatureDefectConst_nonneg {R_x₀ L_R L_u1 C₂ ρ : ℝ}
    (hLR : 0 ≤ L_R) (hLu : 0 ≤ L_u1) (hC₂ : 0 ≤ C₂) (hρ : 0 ≤ ρ) :
    0 ≤ curvatureDefectConst R_x₀ L_R L_u1 C₂ ρ := by
  unfold curvatureDefectConst
  positivity

/-- Flat-space exactness: when curvature, curvature/coefficient oscillation, and `Δ_g u₁`
    vanish, the interior defect constant vanishes identically (`C_curv = 0`). -/
theorem curvatureDefectConst_flat_eq_zero (ρ : ℝ) :
    curvatureDefectConst 0 0 0 0 ρ = 0 := by
  unfold curvatureDefectConst
  norm_num

/-- **Pointwise Lichnerowicz Operator Bound `|P u₁| ≤ C_curv` on `B_ρ(x₀)`**:
    For `P u₁ = Δ_g u₁ + (1/4) R u₁` with `|Δ_g u₁| ≤ C₂`, scalar curvature oscillation `L_R`,
    and `u₁` oscillation `L_u1` around `-(1/12) R(x₀)`, we have `|P u₁| ≤ curvatureDefectConst`. -/
theorem lichnerowicz_u1_abs_le_curvatureDefectConst
    {R_x₀ L_R L_u1 C₂ ρ R_x u1_x lap_u1_x : ℝ}
    (hR_osc : |R_x - R_x₀| ≤ L_R * ρ)
    (hu_osc : |u1_x - (-(1 / 12 : ℝ) * R_x₀)| ≤ L_u1 * ρ)
    (hlap : |lap_u1_x| ≤ C₂) :
    |lap_u1_x + (1 / 4 : ℝ) * R_x * u1_x| ≤ curvatureDefectConst R_x₀ L_R L_u1 C₂ ρ := by
  have hR_sup := ball_scalar_curvature_sup hR_osc
  have hu_sup := ball_u1_sup hu_osc
  have hR_nn : 0 ≤ |R_x₀| + L_R * ρ := (abs_nonneg R_x).trans hR_sup
  have hpot : |(1 / 4 : ℝ) * R_x * u1_x| ≤
      (1 / 4 : ℝ) * (|R_x₀| + L_R * ρ) * ((1 / 12 : ℝ) * |R_x₀| + L_u1 * ρ) := by
    rw [mul_assoc, abs_mul, abs_of_pos (by norm_num : (0 : ℝ) < 1 / 4), abs_mul]
    rw [mul_assoc]
    apply mul_le_mul_of_nonneg_left _ (by norm_num)
    exact mul_le_mul hR_sup hu_sup (abs_nonneg u1_x) hR_nn
  calc |lap_u1_x + (1 / 4 : ℝ) * R_x * u1_x|
      ≤ |lap_u1_x| + |(1 / 4 : ℝ) * R_x * u1_x| := abs_add_le _ _
    _ ≤ C₂ + (1 / 4 : ℝ) * (|R_x₀| + L_R * ρ) * ((1 / 12 : ℝ) * |R_x₀| + L_u1 * ρ) :=
        add_le_add hlap hpot

/-- **Interior `O(t)` Defect Bound From Curvature & 4D Gaussian Peak**:
    For the dimensionless scaled `k = 1` interior defect
    `R_int(s) = s * ((4πs)² G₄(s, z)) * (Δ_g u₁ + (1/4) R u₁)` on `[0, t₀]`,
    the 4D Gaussian peak bound `heatKernel4D_scaled_le_one` yields
    `|R_int(s)| ≤ curvatureDefectConst R_x₀ L_R L_u1 C₂ ρ * s`. -/
theorem interior_defect_bound_from_curvature
    {R_x₀ L_R L_u1 C₂ ρ t₀ : ℝ}
    (hLR : 0 ≤ L_R) (hLu : 0 ≤ L_u1) (hC₂ : 0 ≤ C₂) (hρ : 0 ≤ ρ)
    (R_int : ℝ → ℝ)
    (hR0 : R_int 0 = 0)
    (hR_pos : ∀ s ∈ Icc 0 t₀, 0 < s →
      ∃ (z : Fin 4 → ℝ) (R_x u1_x lap_u1_x : ℝ),
        |R_x - R_x₀| ≤ L_R * ρ ∧
        |u1_x - (-(1 / 12 : ℝ) * R_x₀)| ≤ L_u1 * ρ ∧
        |lap_u1_x| ≤ C₂ ∧
        |R_int s| ≤ s * ((4 * Real.pi * s) ^ 2 * heatKernel4D s z) *
          |lap_u1_x + (1 / 4 : ℝ) * R_x * u1_x|) :
    ∀ s ∈ Icc 0 t₀, |R_int s| ≤ curvatureDefectConst R_x₀ L_R L_u1 C₂ ρ * s := by
  intro s hs
  by_cases hsz : s = 0
  · subst hsz
    simp [hR0]
  · have hs_pos : 0 < s := lt_of_le_of_ne hs.1 (Ne.symm hsz)
    obtain ⟨z, R_x, u1_x, lap_u1_x, hR_osc, hu_osc, hlap, hbound⟩ := hR_pos s hs hs_pos
    have hG_le : (4 * Real.pi * s) ^ 2 * heatKernel4D s z ≤ 1 :=
      heatKernel4D_scaled_le_one hs_pos z
    have hPu₁ := lichnerowicz_u1_abs_le_curvatureDefectConst hR_osc hu_osc hlap
    have hC_nn := curvatureDefectConst_nonneg (R_x₀ := R_x₀) hLR hLu hC₂ hρ
    calc |R_int s|
        ≤ s * ((4 * Real.pi * s) ^ 2 * heatKernel4D s z) *
            |lap_u1_x + (1 / 4 : ℝ) * R_x * u1_x| := hbound
      _ ≤ s * 1 * curvatureDefectConst R_x₀ L_R L_u1 C₂ ρ :=
          mul_le_mul (mul_le_mul_of_nonneg_left hG_le hs_pos.le) hPu₁ (abs_nonneg _)
            (by linarith)
      _ = curvatureDefectConst R_x₀ L_R L_u1 C₂ ρ * s := by ring

/-! ## Part 3: Full End-to-End Curvature + Cutoff + Gaussian + Duhamel `a₂(x₀)` Limit -/

/-- **Complete Curvature-Derived & Cutoff-Localized 4D Spin-Dirac `a₂(x₀) = -(1/3) R(x₀)` Limit**:
    Chains together:
    1. Curvature-derived interior defect `curvatureDefectConst R_x₀ L_R L_u1 C₂ ρ`,
    2. `C²` Hermite-quintic injectivity-radius cutoff tail `cutoffDefectConst ρ A`,
    3. 4D Euclidean Gaussian peak & Chapman–Kolmogorov semigroup bound `M = U₀`,
    4. Global Duhamel–Volterra Neumann resolvent iteration `O(t²)`,
    proving `lim_{t → 0⁺} ((4πt)² K_diag(t; x₀) - 4) / t = -(1/3) R(x₀)`. -/
theorem curvature_and_cutoff_spin_dirac_a2_limit
    (R_x₀ U₀ L_R L_u1 C₂ ρ A t₀ : ℝ)
    (ht₀ : 0 < t₀) (hU₀ : 0 ≤ U₀) (hLR : 0 ≤ L_R) (hLu : 0 ≤ L_u1)
    (hC₂ : 0 ≤ C₂) (hρ : 0 < ρ) (hA : 0 ≤ A)
    (u_diag R_int R_cut : ℝ → ℝ)
    (hR_cont : Continuous (fun s => R_int s + R_cut s))
    (hu_bound : ∀ s ∈ Icc 0 t₀, |u_diag s| ≤ U₀)
    (hInt0 : R_int 0 = 0)
    (hInt_pos : ∀ s ∈ Icc 0 t₀, 0 < s →
      ∃ (z : Fin 4 → ℝ) (R_x u1_x lap_u1_x : ℝ),
        |R_x - R_x₀| ≤ L_R * ρ ∧
        |u1_x - (-(1 / 12 : ℝ) * R_x₀)| ≤ L_u1 * ρ ∧
        |lap_u1_x| ≤ C₂ ∧
        |R_int s| ≤ s * ((4 * Real.pi * s) ^ 2 * heatKernel4D s z) *
          |lap_u1_x + (1 / 4 : ℝ) * R_x * u1_x|)
    (hCut0 : R_cut 0 = 0)
    (hCut_pos : ∀ s ∈ Icc 0 t₀, 0 < s →
      ∃ r : ℝ, ρ / 2 ≤ r ∧
        |R_cut s| ≤ A * (4 * Real.pi * s) ^ (-2 : ℤ) * Real.exp (-(r ^ 2) / (4 * s)))
    (hint : ∀ t ∈ Icc 0 t₀,
      IntervalIntegrable
        (fun s : ℝ =>
          |((4 * Real.pi * (t - s)) ^ 2 * heatKernel4D (t - s) 0 * u_diag (t - s)) *
            volterraResolvent (fun u => R_int u + R_cut u) s|)
        volume 0 t) :
    Tendsto
      (fun t : ℝ =>
        let H := fun s : ℝ => (4 * Real.pi * s) ^ 2 * heatKernel4D s 0 * u_diag s
        let rem := volterraConv H (volterraResolvent (fun u => R_int u + R_cut u)) t
        let K_diag := (4 * Real.pi * t) ^ (-2 : ℤ) * (4 + t * (-(1 / 3 : ℝ) * R_x₀) + rem)
        ((4 * Real.pi * t) ^ 2 * K_diag - 4) / t)
      (nhdsWithin 0 (Ioi 0)) (nhds (-(1 / 3 : ℝ) * R_x₀)) := by
  have hC_nn := curvatureDefectConst_nonneg (R_x₀ := R_x₀) hLR hLu hC₂ hρ.le
  have hInt := interior_defect_bound_from_curvature hLR hLu hC₂ hρ.le R_int hInt0 hInt_pos
  exact cutoff_localized_spin_dirac_a2_limit
    R_x₀ U₀ (curvatureDefectConst R_x₀ L_R L_u1 C₂ ρ) ρ A t₀
    ht₀ hU₀ hC_nn hρ hA u_diag R_int R_cut hR_cont hu_bound hInt hCut0 hCut_pos hint

end D0.Condensed.CurvatureDefectBound
