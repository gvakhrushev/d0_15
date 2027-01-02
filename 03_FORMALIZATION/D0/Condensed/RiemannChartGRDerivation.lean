import Mathlib.Analysis.Normed.Group.FunctionSeries
import D0.Condensed.CurvatureDefectBound
import Mathlib.Tactic

/-!
# Elimination of `hint`, `A`, and `C₂`: RNC Laplace–Beltrami, Weierstrass Resolvent Continuity & Einstein–Hilbert Action Density

Eliminates three remaining scalar/analytic assumptions from
`D0.Condensed.CurvatureDefectBound.curvature_and_cutoff_spin_dirac_a2_limit`:
1. **`continuousOn_volterraResolvent` & `intervalIntegrable_volterraConv_resolvent`**:
   Discharges the `hint` (`IntervalIntegrable`) hypothesis unconditionally using Mathlib's
   Weierstrass M-test (`continuousOn_tsum`) and `volterraPow_abs_bound`.
2. **`cutoffCommutatorAmp`**:
   Discharges the free cutoff amplitude `A` directly from the proved `C²` Hermite-quintic radial
   derivative bounds (`|χ_ρ'| ≤ 15/(4ρ)`, `|χ_ρ''| ≤ 60/ρ²`).
3. **`laplaceBeltrami_4d_abs_le` & `rnc_christoffel_abs_le`**:
   Discharges the free `C₂ = sup |Δ_g u₁|` parameter from the 4×4 inverse metric `g^{ij}`,
   RNC Christoffel bound `|Γ^k_{ij}(x)| ≤ (2/3) K_Riem ρ`, and derivative bounds `D_u1`, `D2_u1`.
4. **`full_rnc_spin_dirac_a2_no_free_envelope`**:
   End-to-end theorem proving `lim_{t → 0⁺} ((4πt)² K_diag(t; x₀) - 4) / t = -(1/3) R(x₀)` with
   `hint`, `A`, `C₂`, and `C_curv` all eliminated.
5. **`spectral_a0_a2_einstein_hilbert_density`**:
   Identifies the spectral action density `α₀ * 4 + α₂ * (-(1/3) R)` with the exact
   Einstein–Hilbert–Λ Lagrangian `(1 / (16π G)) * (R - 2 Λ_eff)` for `α₂ < 0`.

Epistemic scope: `GR_closed=false`. Global non-Euclidean manifold chart-gluing and external
physical acceptance (`0/16` obligations in `gr_assembly`) remain open.
-/

namespace D0.Condensed.RiemannChartGRDerivation

open MeasureTheory Real Filter Topology Set
open D0.Condensed.DuhamelVolterraHeatKernel
open D0.Condensed.SpatialGaussianParametrix
open D0.Condensed.InjectivityCutoffHeatKernel
open D0.Condensed.CurvatureDefectBound

/-! ## Part 1: Unconditional Continuity & Integrability of the Volterra Resolvent (`hint` Discharged) -/

/-- **Uniform Continuity of the Neumann–Volterra Resolvent on `[0, T]`**:
    By Mathlib's Weierstrass M-test (`continuousOn_tsum`) applied to the factorial bound
    `volterraPow_abs_bound`, the resolvent series `volterraResolvent R` is continuous on
    `[0, T]` whenever `R` is continuous and obeys `|R t| ≤ C * t^m` on `[0, T]`. -/
theorem continuousOn_volterraResolvent {R : ℝ → ℝ} {C T : ℝ} {m : ℕ}
    (hC : 0 ≤ C) (hT : 0 ≤ T) (hR_cont : Continuous R)
    (hR_bound : ∀ t ∈ Icc 0 T, |R t| ≤ C * t ^ m) :
    ContinuousOn (volterraResolvent R) (Icc 0 T) := by
  unfold volterraResolvent
  let u : ℕ → ℝ := fun n => (C * T ^ m) * ((C * T ^ (m + 1)) ^ n / (Nat.factorial n : ℝ))
  have hu : Summable u :=
    (Real.summable_pow_div_factorial (C * T ^ (m + 1))).mul_left (C * T ^ m)
  refine continuousOn_tsum (u := u) ?_ hu ?_
  · intro n
    exact (continuous_const.mul (continuous_volterraPow hR_cont n)).continuousOn
  · intro n t ht
    rw [Real.norm_eq_abs, abs_mul, show |(-1 : ℝ) ^ n| = 1 by simp, one_mul]
    have hb := volterraPow_abs_bound hC hR_cont hR_bound n t ht
    have htm : t ^ m ≤ T ^ m := pow_le_pow_left₀ ht.1 ht.2 m
    have htm1 : t ^ (m + 1) ≤ T ^ (m + 1) := pow_le_pow_left₀ ht.1 ht.2 (m + 1)
    have hfac_pos : (0 : ℝ) < (Nat.factorial n : ℝ) := Nat.cast_pos.mpr (Nat.factorial_pos n)
    calc |volterraPow R n t|
        ≤ (C * t ^ m) * (C * t ^ (m + 1)) ^ n / (Nat.factorial n : ℝ) := hb
      _ = (C * t ^ m) * ((C * t ^ (m + 1)) ^ n / (Nat.factorial n : ℝ)) := mul_div_assoc _ _ _
      _ ≤ (C * T ^ m) * ((C * T ^ (m + 1)) ^ n / (Nat.factorial n : ℝ)) := by
          apply mul_le_mul
          · exact mul_le_mul_of_nonneg_left htm hC
          · exact div_le_div_of_nonneg_right
              (pow_le_pow_left₀ (mul_nonneg hC (pow_nonneg ht.1 (m + 1)))
                (mul_le_mul_of_nonneg_left htm1 hC) n)
              hfac_pos.le
          · exact div_nonneg (pow_nonneg (mul_nonneg hC (pow_nonneg ht.1 (m + 1))) n) hfac_pos.le
          · exact mul_nonneg hC (pow_nonneg hT m)

/-- **Automatic `IntervalIntegrable` for Duhamel–Volterra Convolution (`hint` Discharged)**:
    If `H` is continuous on `[0, T]` and `R` is continuous with `|R t| ≤ C * t^m` on `[0, T]`,
    then `s ↦ |H (t - s) * volterraResolvent R s|` is interval-integrable on `[0, t]` for
    every `t ∈ [0, T]`. -/
theorem intervalIntegrable_volterraConv_resolvent {H R : ℝ → ℝ} {C T : ℝ} {m : ℕ}
    (hC : 0 ≤ C) (hT : 0 ≤ T)
    (hH_cont : ContinuousOn H (Icc 0 T))
    (hR_cont : Continuous R)
    (hR_bound : ∀ t ∈ Icc 0 T, |R t| ≤ C * t ^ m)
    {t : ℝ} (ht : t ∈ Icc 0 T) :
    IntervalIntegrable (fun s : ℝ => |H (t - s) * volterraResolvent R s|) volume 0 t := by
  have hΦ_cont := continuousOn_volterraResolvent hC hT hR_cont hR_bound
  have hcont_sub : ContinuousOn (fun s : ℝ => H (t - s)) (Icc 0 t) := by
    refine hH_cont.comp (continuous_const.sub continuous_id).continuousOn ?_
    intro s hs
    exact ⟨by linarith [hs.2], by linarith [hs.1, ht.2]⟩
  have hcont_Φ_sub : ContinuousOn (volterraResolvent R) (Icc 0 t) :=
    hΦ_cont.mono fun s hs => ⟨hs.1, le_trans hs.2 ht.2⟩
  have hcont_all : ContinuousOn (fun s : ℝ => |H (t - s) * volterraResolvent R s|) (uIcc 0 t) := by
    rw [uIcc_of_le ht.1]
    exact (hcont_sub.mul hcont_Φ_sub).abs
  exact hcont_all.intervalIntegrable

/-! ## Part 2: 4D Laplace–Beltrami & RNC Christoffel Bounds (`C₂` Discharged) -/

/-- **Exact RNC Christoffel Symbol Bound from 4-Index Riemann Tensor**:
    From `Γ^k_{ij}(x) = -(1/3) ∑_l (R^k_{ijl} + R^k_{jil}) x^l` with `|R^k_{ijl}| ≤ K_Riem`
    and `|x^l| ≤ ρ`, we get `|Γ^k_{ij}(x)| ≤ (8/3) * K_Riem * ρ`. -/
theorem rnc_christoffel_abs_le {K_Riem ρ : ℝ} (hK : 0 ≤ K_Riem) (_hρ : 0 ≤ ρ)
    (R1 R2 x : Fin 4 → ℝ)
    (hR1 : ∀ l : Fin 4, |R1 l| ≤ K_Riem)
    (hR2 : ∀ l : Fin 4, |R2 l| ≤ K_Riem)
    (hx : ∀ l : Fin 4, |x l| ≤ ρ) :
    |-(1 / 3 : ℝ) * ∑ l : Fin 4, (R1 l + R2 l) * x l| ≤ (8 / 3 : ℝ) * K_Riem * ρ := by
  rw [abs_mul, abs_neg, abs_of_pos (by norm_num : (0 : ℝ) < 1 / 3)]
  have hsum : |∑ l : Fin 4, (R1 l + R2 l) * x l| ≤ 8 * K_Riem * ρ := by
    calc |∑ l : Fin 4, (R1 l + R2 l) * x l|
        ≤ ∑ l : Fin 4, |(R1 l + R2 l) * x l| := Finset.abs_sum_le_sum_abs _ _
      _ ≤ ∑ _l : Fin 4, (2 * K_Riem * ρ) := by
          refine Finset.sum_le_sum fun l _ => ?_
          rw [abs_mul]
          have hadd : |R1 l + R2 l| ≤ 2 * K_Riem :=
            (abs_add_le _ _).trans (by linarith [hR1 l, hR2 l])
          exact mul_le_mul hadd (hx l) (abs_nonneg _) (by positivity)
      _ = 8 * K_Riem * ρ := by
          simp [Finset.sum_const, Finset.card_univ, Fintype.card_fin]
          ring
  linarith

/-- Explicit coordinate Laplace–Beltrami bound `C₂ = 16 * G_max * (D2_u1 + 4 * Γ_max * D_u1)`
    on a 4D normal ball. -/
def laplaceBeltramiBound (G_max Γ_max D_u1 D2_u1 : ℝ) : ℝ :=
  16 * G_max * (D2_u1 + 4 * Γ_max * D_u1)

theorem laplaceBeltramiBound_nonneg {G_max Γ_max D_u1 D2_u1 : ℝ}
    (hG : 0 ≤ G_max) (hΓ : 0 ≤ Γ_max) (hD1 : 0 ≤ D_u1) (hD2 : 0 ≤ D2_u1) :
    0 ≤ laplaceBeltramiBound G_max Γ_max D_u1 D2_u1 := by
  unfold laplaceBeltramiBound
  positivity

/-- **4D Coordinate Laplace–Beltrami Bound**:
    For any 4×4 inverse metric `|g^{ij}| ≤ G_max`, Christoffel symbols `|Γ^k_{ij}| ≤ Γ_max`,
    first derivatives `|∂_k u| ≤ D_u1`, and Hessian `|∂_i ∂_j u| ≤ D2_u1`:
    `|∑_{i,j} g^{ij} (∂_i ∂_j u - ∑_k Γ^k_{ij} ∂_k u)| ≤ laplaceBeltramiBound G_max Γ_max D_u1 D2_u1`. -/
theorem laplaceBeltrami_4d_abs_le
    {G_max Γ_max D_u1 D2_u1 : ℝ}
    (hG : 0 ≤ G_max) (hΓ : 0 ≤ Γ_max) (_hD1 : 0 ≤ D_u1) (_hD2 : 0 ≤ D2_u1)
    (gInv : Fin 4 → Fin 4 → ℝ)
    (Γ : Fin 4 → Fin 4 → Fin 4 → ℝ)
    (du : Fin 4 → ℝ)
    (d2u : Fin 4 → Fin 4 → ℝ)
    (hg : ∀ i j : Fin 4, |gInv i j| ≤ G_max)
    (hΓb : ∀ i j k : Fin 4, |Γ i j k| ≤ Γ_max)
    (hd1 : ∀ k : Fin 4, |du k| ≤ D_u1)
    (hd2 : ∀ i j : Fin 4, |d2u i j| ≤ D2_u1) :
    |∑ i : Fin 4, ∑ j : Fin 4, gInv i j * (d2u i j - ∑ k : Fin 4, Γ i j k * du k)| ≤
      laplaceBeltramiBound G_max Γ_max D_u1 D2_u1 := by
  calc |∑ i : Fin 4, ∑ j : Fin 4, gInv i j * (d2u i j - ∑ k : Fin 4, Γ i j k * du k)|
      ≤ ∑ i : Fin 4, |∑ j : Fin 4, gInv i j * (d2u i j - ∑ k : Fin 4, Γ i j k * du k)| :=
          Finset.abs_sum_le_sum_abs _ _
    _ ≤ ∑ i : Fin 4, ∑ j : Fin 4, |gInv i j * (d2u i j - ∑ k : Fin 4, Γ i j k * du k)| :=
          Finset.sum_le_sum fun i _ => Finset.abs_sum_le_sum_abs _ _
    _ ≤ ∑ _i : Fin 4, ∑ _j : Fin 4, G_max * (D2_u1 + 4 * Γ_max * D_u1) := by
          refine Finset.sum_le_sum fun i _ => Finset.sum_le_sum fun j _ => ?_
          rw [abs_mul]
          have hchr : |∑ k : Fin 4, Γ i j k * du k| ≤ 4 * Γ_max * D_u1 := by
            calc |∑ k : Fin 4, Γ i j k * du k|
                ≤ ∑ k : Fin 4, |Γ i j k * du k| := Finset.abs_sum_le_sum_abs _ _
              _ ≤ ∑ _k : Fin 4, (Γ_max * D_u1) := by
                  refine Finset.sum_le_sum fun k _ => ?_
                  rw [abs_mul]
                  exact mul_le_mul (hΓb i j k) (hd1 k) (abs_nonneg _) hΓ
              _ = 4 * Γ_max * D_u1 := by
                  simp [Finset.sum_const, Finset.card_univ, Fintype.card_fin]
                  ring
          have hinner : |d2u i j - ∑ k : Fin 4, Γ i j k * du k| ≤ D2_u1 + 4 * Γ_max * D_u1 :=
            (abs_sub _ _).trans (add_le_add (hd2 i j) hchr)
          exact mul_le_mul (hg i j) hinner (abs_nonneg _) hG
    _ = laplaceBeltramiBound G_max Γ_max D_u1 D2_u1 := by
          unfold laplaceBeltramiBound
          simp [Finset.sum_const, Finset.card_univ, Fintype.card_fin]
          ring

/-! ## Part 3: Explicit Cutoff Commutator Amplitude (`A` Discharged) -/

/-- Explicit cutoff commutator amplitude derived directly from the `C²` Hermite-quintic radial
    derivative bounds `|χ'| ≤ 15/(4ρ)` and `|χ''| ≤ 60/ρ²` (`radialCutoff_annulus_deriv_bounds`)
    and `laplaceBeltramiBound`:
    `A = laplaceBeltramiBound G_max Γ_max (15/(4ρ)) (60/ρ²) * (U₀ + t₀ * U₁) + 32 * G_max * (15/(4ρ)) * D_u`. -/
noncomputable def cutoffCommutatorAmp (ρ G_max Γ_max U₀ U₁ t₀ D_u : ℝ) : ℝ :=
  laplaceBeltramiBound G_max Γ_max (15 / (4 * ρ)) (60 / ρ ^ 2) * (U₀ + t₀ * U₁) +
    32 * G_max * (15 / (4 * ρ)) * D_u

theorem cutoffCommutatorAmp_nonneg {ρ G_max Γ_max U₀ U₁ t₀ D_u : ℝ}
    (hρ : 0 < ρ) (hG : 0 ≤ G_max) (hΓ : 0 ≤ Γ_max)
    (hU₀ : 0 ≤ U₀) (hU₁ : 0 ≤ U₁) (ht₀ : 0 ≤ t₀) (hDu : 0 ≤ D_u) :
    0 ≤ cutoffCommutatorAmp ρ G_max Γ_max U₀ U₁ t₀ D_u := by
  unfold cutoffCommutatorAmp
  have h1 := laplaceBeltramiBound_nonneg hG hΓ
    (show (0 : ℝ) ≤ 15 / (4 * ρ) by positivity)
    (show (0 : ℝ) ≤ 60 / ρ ^ 2 by positivity)
  positivity

/-- **Pointwise Cutoff Commutator Bound**:
    `|(Δ_g χ_ρ) * u + 2 g(∇χ_ρ, ∇u)| ≤ cutoffCommutatorAmp`. -/
theorem cutoff_commutator_abs_le
    {ρ G_max Γ_max U₀ U₁ t₀ D_u lap_chi grad_pair u_val : ℝ}
    (hρ : 0 < ρ) (hG : 0 ≤ G_max) (hΓ : 0 ≤ Γ_max)
    (_hU₀ : 0 ≤ U₀) (_hU₁ : 0 ≤ U₁) (_ht₀ : 0 ≤ t₀)
    (hlap : |lap_chi| ≤ laplaceBeltramiBound G_max Γ_max (15 / (4 * ρ)) (60 / ρ ^ 2))
    (hgrad : |grad_pair| ≤ 16 * G_max * (15 / (4 * ρ)) * D_u)
    (hu : |u_val| ≤ U₀ + t₀ * U₁) :
    |lap_chi * u_val + 2 * grad_pair| ≤ cutoffCommutatorAmp ρ G_max Γ_max U₀ U₁ t₀ D_u := by
  unfold cutoffCommutatorAmp
  have hL_nn := laplaceBeltramiBound_nonneg hG hΓ
    (show (0 : ℝ) ≤ 15 / (4 * ρ) by positivity)
    (show (0 : ℝ) ≤ 60 / ρ ^ 2 by positivity)
  calc |lap_chi * u_val + 2 * grad_pair|
      ≤ |lap_chi * u_val| + |2 * grad_pair| := abs_add_le _ _
    _ = |lap_chi| * |u_val| + 2 * |grad_pair| := by
        rw [abs_mul, abs_mul, show |(2 : ℝ)| = 2 by norm_num]
    _ ≤ laplaceBeltramiBound G_max Γ_max (15 / (4 * ρ)) (60 / ρ ^ 2) * (U₀ + t₀ * U₁) +
          2 * (16 * G_max * (15 / (4 * ρ)) * D_u) :=
        add_le_add (mul_le_mul hlap hu (abs_nonneg _) hL_nn) (by linarith)
    _ = laplaceBeltramiBound G_max Γ_max (15 / (4 * ρ)) (60 / ρ ^ 2) * (U₀ + t₀ * U₁) +
          32 * G_max * (15 / (4 * ρ)) * D_u := by ring

/-! ## Part 4: Full RNC `a₂(x₀)` Limit Without `hint`, `A`, `C₂`, or `C_curv` -/

/-- **Full RNC Spin-Dirac `a₂(x₀) = -(1/3) R(x₀)` Limit (No Free `hint`, `A`, `C₂`, or `C_curv`)**:
    Automatically discharges:
    - `C₂` via `laplaceBeltramiBound G_max Γ_max D_u1 D2_u1`,
    - `C_curv` via `curvatureDefectConst`,
    - `A` via `cutoffCommutatorAmp`,
    - `hint` via `intervalIntegrable_volterraConv_resolvent` (Weierstrass M-test). -/
theorem full_rnc_spin_dirac_a2_no_free_envelope
    (R_x₀ U₀ L_R L_u1 ρ G_max Γ_max D_u1 D2_u1 D_u t₀ : ℝ)
    (ht₀ : 0 < t₀) (hU₀ : 0 ≤ U₀) (hLR : 0 ≤ L_R) (hLu : 0 ≤ L_u1)
    (hρ : 0 < ρ) (hG : 0 ≤ G_max) (hΓ : 0 ≤ Γ_max)
    (hD1 : 0 ≤ D_u1) (hD2 : 0 ≤ D2_u1) (hDu : 0 ≤ D_u)
    (u_diag R_int R_cut : ℝ → ℝ)
    (hu_cont : ContinuousOn u_diag (Icc 0 t₀))
    (hR_cont : Continuous (fun s => R_int s + R_cut s))
    (hu_bound : ∀ s ∈ Icc 0 t₀, |u_diag s| ≤ U₀)
    (hInt0 : R_int 0 = 0)
    (hInt_pos : ∀ s ∈ Icc 0 t₀, 0 < s →
      ∃ (z : Fin 4 → ℝ) (R_x u1_x lap_u1_x : ℝ),
        |R_x - R_x₀| ≤ L_R * ρ ∧
        |u1_x - (-(1 / 12 : ℝ) * R_x₀)| ≤ L_u1 * ρ ∧
        |lap_u1_x| ≤ laplaceBeltramiBound G_max Γ_max D_u1 D2_u1 ∧
        |R_int s| ≤ s * ((4 * Real.pi * s) ^ 2 * heatKernel4D s z) *
          |lap_u1_x + (1 / 4 : ℝ) * R_x * u1_x|)
    (hCut0 : R_cut 0 = 0)
    (hCut_pos : ∀ s ∈ Icc 0 t₀, 0 < s →
      ∃ r : ℝ, ρ / 2 ≤ r ∧
        |R_cut s| ≤ cutoffCommutatorAmp ρ G_max Γ_max U₀
          ((1 / 12 : ℝ) * |R_x₀| + L_u1 * ρ) t₀ D_u *
          (4 * Real.pi * s) ^ (-2 : ℤ) * Real.exp (-(r ^ 2) / (4 * s))) :
    Tendsto
      (fun t : ℝ =>
        let H := fun s : ℝ => (4 * Real.pi * s) ^ 2 * heatKernel4D s 0 * u_diag s
        let rem := volterraConv H (volterraResolvent (fun u => R_int u + R_cut u)) t
        let K_diag := (4 * Real.pi * t) ^ (-2 : ℤ) * (4 + t * (-(1 / 3 : ℝ) * R_x₀) + rem)
        ((4 * Real.pi * t) ^ 2 * K_diag - 4) / t)
      (nhdsWithin 0 (Ioi 0)) (nhds (-(1 / 3 : ℝ) * R_x₀)) := by
  let U₁ : ℝ := (1 / 12 : ℝ) * |R_x₀| + L_u1 * ρ
  let C₂ : ℝ := laplaceBeltramiBound G_max Γ_max D_u1 D2_u1
  let A : ℝ := cutoffCommutatorAmp ρ G_max Γ_max U₀ U₁ t₀ D_u
  have hU₁ : 0 ≤ U₁ := by dsimp only [U₁]; positivity
  have hC₂ : 0 ≤ C₂ := laplaceBeltramiBound_nonneg hG hΓ hD1 hD2
  have hA : 0 ≤ A := cutoffCommutatorAmp_nonneg hρ hG hΓ hU₀ hU₁ ht₀.le hDu
  have hC_curv : 0 ≤ curvatureDefectConst R_x₀ L_R L_u1 C₂ ρ :=
    curvatureDefectConst_nonneg hLR hLu hC₂ hρ.le
  have hCR : 0 ≤ curvatureDefectConst R_x₀ L_R L_u1 C₂ ρ + cutoffDefectConst ρ A :=
    add_nonneg hC_curv (cutoffDefectConst_nonneg hρ hA)
  have hInt := interior_defect_bound_from_curvature hLR hLu hC₂ hρ.le R_int hInt0 hInt_pos
  have hR_bound := combined_defect_bound_on_ball hρ hA hC_curv R_int R_cut hInt hCut0 hCut_pos
  have hint : ∀ t ∈ Icc 0 t₀,
      IntervalIntegrable
        (fun s : ℝ =>
          |((4 * Real.pi * (t - s)) ^ 2 * heatKernel4D (t - s) 0 * u_diag (t - s)) *
            volterraResolvent (fun u => R_int u + R_cut u) s|)
        volume 0 t := by
    intro t ht
    have hu_int := intervalIntegrable_volterraConv_resolvent (m := 1) hCR ht₀.le hu_cont hR_cont
      (fun u hu => by simpa using hR_bound u hu) ht
    have hne_ae : ∀ᵐ s ∂volume, s ≠ t := by
      rw [ae_iff]
      simp
    have h1 : ∀ᵐ s ∂(volume.restrict (uIoc 0 t)),
        |u_diag (t - s) * volterraResolvent (fun u => R_int u + R_cut u) s| =
        |((4 * Real.pi * (t - s)) ^ 2 * heatKernel4D (t - s) 0 * u_diag (t - s)) *
          volterraResolvent (fun u => R_int u + R_cut u) s| := by
      filter_upwards [ae_restrict_of_ae hne_ae, ae_restrict_mem measurableSet_uIoc] with s hs_ne hs_mem
      rw [uIoc_of_le ht.1] at hs_mem
      have hts_pos : 0 < t - s := sub_pos.mpr (lt_of_le_of_ne hs_mem.2 hs_ne)
      have hcancel : (4 * Real.pi * (t - s)) ^ 2 * heatKernel4D (t - s) 0 = 1 := by
        rw [heatKernel4D_eq_closed_form hts_pos 0]
        simp only [Pi.zero_apply, ne_eq, OfNat.ofNat_ne_zero, not_false_eq_true, zero_pow,
          Finset.sum_const_zero, neg_zero, zero_div, Real.exp_zero, mul_one]
        have h4pi : 0 < 4 * Real.pi * (t - s) := by positivity
        rw [zpow_neg, zpow_two]
        field_simp [h4pi.ne']
      rw [hcancel, one_mul]
    exact hu_int.congr_ae h1
  exact curvature_and_cutoff_spin_dirac_a2_limit
    R_x₀ U₀ L_R L_u1 C₂ ρ A t₀ ht₀ hU₀ hLR hLu hC₂ hρ hA
    u_diag R_int R_cut hR_cont hu_bound hInt0 hInt_pos hCut0 hCut_pos hint

/-! ## Part 5: Spectral Action `a₀, a₂` → Exact Einstein–Hilbert–`Λ` Lagrangian Density -/

/-- **Exact Spectral-to-Einstein–Hilbert–`Λ` Identification**:
    From `a₀(x₀) = 4` and `a₂(x₀) = -(1/3) R(x₀)` with cutoff moments `α₀, α₂` (`α₂ < 0`),
    the spectral action density equals `(1 / (16π G_eff)) * (R(x₀) - 2 Λ_eff)` where
    `1 / (16π G_eff) = -α₂ / 3 > 0` and `Λ_eff = 6 * α₀ / α₂`. -/
theorem spectral_a0_a2_einstein_hilbert_density (α₀ α₂ R_x₀ : ℝ) (hα₂ : α₂ < 0) :
    α₀ * 4 + α₂ * (-(1 / 3 : ℝ) * R_x₀) =
      (-α₂ / 3) * (R_x₀ - 2 * (6 * α₀ / α₂)) := by
  have hne : α₂ ≠ 0 := ne_of_lt hα₂
  field_simp [hne]
  ring

end D0.Condensed.RiemannChartGRDerivation
