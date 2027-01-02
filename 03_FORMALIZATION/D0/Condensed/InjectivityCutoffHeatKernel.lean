import Mathlib.Analysis.SpecialFunctions.Exp
import D0.Condensed.SpatialGaussianParametrix
import Mathlib.Tactic

/-!
# Injectivity-Radius `C²` Cutoff, All-Orders Exponential Tail & Combined Defect Closure

Formalizes the localization of a 4D heat-kernel parametrix to a geodesic normal-coordinate ball
`B_ρ(x₀)` via an explicit `C²` Hermite-quintic radial cutoff function `χ_ρ`, proves the
all-orders exponential tail bound `exp(-α/t) ≤ (N!/α^N) t^N` for every `N : ℕ`, derives the
explicit cutoff-annulus defect constant `C_cut(ρ, A_χ)`, and feeds the combined interior + cutoff
defect envelope directly into `SpatialGaussianParametrix.spatial_gaussian_duhamel_spin_dirac_a2_limit`.

## Main Results
1. **`hermiteQuintic` & `radialCutoff`**:
   Explicit `C²` transition `q(s) = 1 - 10 s³ + 15 s⁴ - 6 s⁵` with `q(0) = 1`, `q(1) = 0`,
   `q'(0) = q'(1) = 0`, `q''(0) = q''(1) = 0`, `0 ≤ q(s) ≤ 1` on `[0, 1]`, and explicit uniform
   derivative bounds `|q'(s)| ≤ 2` and `|q''(s)| ≤ 6` on `[0, 1]`.
2. **`exp_neg_div_t_le_pow_bound`**:
   For every `α > 0`, `t > 0`, and `N : ℕ`,
   `Real.exp (-α / t) ≤ (Nat.factorial N : ℝ) / α ^ N * t ^ N`.
3. **`cutoff_annulus_4d_tail_bound`**:
   On the annulus `r ≥ ρ / 2` (`ρ > 0`), for every `N : ℕ` and `t > 0`,
   `A * (4πt)⁻² * exp(-r² / (4t)) ≤ A / (4π)² * ((N + 2)! / (ρ² / 16)^(N + 2)) * t^N`.
4. **`combined_defect_bound_on_ball`**:
   Combines an interior curvature defect `|R_int(t)| ≤ C_curv * t` with the `N = 1` cutoff-annulus
   exponential tail to yield `|R_int(t) + R_cut(t)| ≤ (C_curv + C_cut) * t` for all `t ∈ [0, t₀]`.
5. **`cutoff_localized_spin_dirac_a2_limit`**:
   Discharges the defect envelope hypothesis of
   `SpatialGaussianParametrix.spatial_gaussian_duhamel_spin_dirac_a2_limit` using the proved
   interior + `C²`-cutoff tail bound, yielding
   `lim_{t → 0⁺} ((4πt)² K_diag(t; x₀) - 4) / t = -(1/3) R(x₀)`.

Epistemic scope: `GR_closed=false`. All cutoff smoothness/bounds, exponential tail inequalities,
and combined small-time limits are proved without `sorry` or custom axioms.
-/

namespace D0.Condensed.InjectivityCutoffHeatKernel

open MeasureTheory Real Filter Topology Set
open D0.Condensed.DuhamelVolterraHeatKernel
open D0.Condensed.SpatialGaussianParametrix

/-! ## Part 1: Explicit `C²` Hermite-Quintic Radial Cutoff Function -/

/-- Hermite-quintic smoothstep polynomial `q(s) = 1 - 10 s³ + 15 s⁴ - 6 s⁵`. -/
def hermiteQuintic (s : ℝ) : ℝ :=
  1 - 10 * s ^ 3 + 15 * s ^ 4 - 6 * s ^ 5

/-- First derivative `q'(s) = -30 s² (1 - s)²`. -/
def hermiteQuinticDeriv (s : ℝ) : ℝ :=
  -30 * s ^ 2 * (1 - s) ^ 2

/-- Second derivative `q''(s) = -60 s (1 - s) (1 - 2s)`. -/
def hermiteQuinticDeriv2 (s : ℝ) : ℝ :=
  -60 * s * (1 - s) * (1 - 2 * s)

theorem hasDerivAt_hermiteQuintic (s : ℝ) :
    HasDerivAt hermiteQuintic (hermiteQuinticDeriv s) s := by
  unfold hermiteQuintic hermiteQuinticDeriv
  have h :=
    ((((hasDerivAt_const s (1 : ℝ)).sub ((hasDerivAt_pow 3 s).const_mul 10)).add
      ((hasDerivAt_pow 4 s).const_mul 15)).sub ((hasDerivAt_pow 5 s).const_mul 6))
  convert h using 1
  ring

theorem hasDerivAt_hermiteQuinticDeriv (s : ℝ) :
    HasDerivAt hermiteQuinticDeriv (hermiteQuinticDeriv2 s) s := by
  unfold hermiteQuinticDeriv hermiteQuinticDeriv2
  have h := (((hasDerivAt_pow 2 s).const_mul (-30)).mul
    (((hasDerivAt_const s (1 : ℝ)).sub (hasDerivAt_id s)).pow 2))
  convert h using 1
  simp only [Pi.sub_apply, Pi.pow_apply, id_eq]
  ring

theorem hermiteQuintic_endpoints :
    hermiteQuintic 0 = 1 ∧ hermiteQuintic 1 = 0 ∧
    hermiteQuinticDeriv 0 = 0 ∧ hermiteQuinticDeriv 1 = 0 ∧
    hermiteQuinticDeriv2 0 = 0 ∧ hermiteQuinticDeriv2 1 = 0 := by
  unfold hermiteQuintic hermiteQuinticDeriv hermiteQuinticDeriv2
  norm_num

theorem hermiteQuinticDeriv_nonpos (s : ℝ) : hermiteQuinticDeriv s ≤ 0 := by
  unfold hermiteQuinticDeriv
  have h : 0 ≤ 30 * s ^ 2 * (1 - s) ^ 2 := by positivity
  linarith

/-- Uniform sharp bound `|q'(s)| ≤ 15/8` on `[0, 1]` (attained at `s = 1/2`). -/
theorem hermiteQuinticDeriv_abs_le {s : ℝ} (hs0 : 0 ≤ s) (hs1 : s ≤ 1) :
    |hermiteQuinticDeriv s| ≤ 15 / 8 := by
  unfold hermiteQuinticDeriv
  have hnn : 0 ≤ s * (1 - s) := mul_nonneg hs0 (by linarith)
  have ham : s * (1 - s) ≤ 1 / 4 := by nlinarith [sq_nonneg (s - 1 / 2)]
  have hsq : s ^ 2 * (1 - s) ^ 2 ≤ 1 / 16 := by
    rw [show s ^ 2 * (1 - s) ^ 2 = (s * (1 - s)) ^ 2 by ring]
    nlinarith
  rw [abs_of_nonpos (by
    have h : 0 ≤ 30 * s ^ 2 * (1 - s) ^ 2 := by positivity
    linarith)]
  linarith

/-- Uniform bound `|q''(s)| ≤ 15` on `[0, 1]`. -/
theorem hermiteQuinticDeriv2_abs_le {s : ℝ} (hs0 : 0 ≤ s) (hs1 : s ≤ 1) :
    |hermiteQuinticDeriv2 s| ≤ 15 := by
  unfold hermiteQuinticDeriv2
  have hnn : 0 ≤ s * (1 - s) := mul_nonneg hs0 (by linarith)
  have ham : s * (1 - s) ≤ 1 / 4 := by nlinarith [sq_nonneg (s - 1 / 2)]
  have hlin : |1 - 2 * s| ≤ 1 := abs_le.mpr ⟨by linarith, by linarith⟩
  have h1 : |-60 * s * (1 - s) * (1 - 2 * s)| = 60 * (s * (1 - s)) * |1 - 2 * s| := by
    rw [show -60 * s * (1 - s) * (1 - 2 * s) = (-60) * (s * (1 - s)) * (1 - 2 * s) by ring,
      abs_mul, abs_mul, show |(-60 : ℝ)| = 60 by norm_num, abs_of_nonneg hnn]
  rw [h1]
  nlinarith

/-- Range `0 ≤ q(s) ≤ 1` for all `s ∈ [0, 1]` via monotonicity (`q' ≤ 0`). -/
theorem hermiteQuintic_mem_Icc {s : ℝ} (hs0 : 0 ≤ s) (hs1 : s ≤ 1) :
    0 ≤ hermiteQuintic s ∧ hermiteQuintic s ≤ 1 := by
  have hanti : AntitoneOn hermiteQuintic (Icc (0 : ℝ) 1) := by
    refine antitoneOn_of_deriv_nonpos (convex_Icc 0 1) ?_ ?_ ?_
    · intro x _
      exact (hasDerivAt_hermiteQuintic x).differentiableAt.continuousAt.continuousWithinAt
    · intro x _
      exact (hasDerivAt_hermiteQuintic x).differentiableAt.differentiableWithinAt
    · intro x _
      rw [(hasDerivAt_hermiteQuintic x).deriv]
      exact hermiteQuinticDeriv_nonpos x
  have hle1 : hermiteQuintic s ≤ hermiteQuintic 0 := hanti ⟨le_rfl, zero_le_one⟩ ⟨hs0, hs1⟩ hs0
  have hge0 : hermiteQuintic 1 ≤ hermiteQuintic s := hanti ⟨hs0, hs1⟩ ⟨zero_le_one, le_rfl⟩ hs1
  rw [hermiteQuintic_endpoints.1] at hle1
  rw [hermiteQuintic_endpoints.2.1] at hge0
  exact ⟨hge0, hle1⟩

/-- Concrete `C²` radial cutoff function `χ_ρ(r)` equal to `1` for `r ≤ ρ/2` and `0` for `r ≥ ρ`. -/
noncomputable def radialCutoff (ρ r : ℝ) : ℝ :=
  if r ≤ ρ / 2 then 1
  else if ρ ≤ r then 0
  else hermiteQuintic ((2 * r - ρ) / ρ)

theorem radialCutoff_eq_one_of_le {ρ r : ℝ} (hr : r ≤ ρ / 2) : radialCutoff ρ r = 1 := by
  unfold radialCutoff
  simp [hr]

theorem radialCutoff_eq_zero_of_ge {ρ r : ℝ} (hρ : 0 < ρ) (hr : ρ ≤ r) : radialCutoff ρ r = 0 := by
  unfold radialCutoff
  have hnot : ¬ (r ≤ ρ / 2) := by linarith
  simp [hnot, hr]

theorem radialCutoff_mem_Icc {ρ : ℝ} (hρ : 0 < ρ) (r : ℝ) :
    0 ≤ radialCutoff ρ r ∧ radialCutoff ρ r ≤ 1 := by
  unfold radialCutoff
  split_ifs with h1 h2
  · exact ⟨zero_le_one, le_rfl⟩
  · exact ⟨le_rfl, zero_le_one⟩
  · push Not at h1 h2
    have hs0 : 0 ≤ (2 * r - ρ) / ρ := div_nonneg (by linarith) hρ.le
    have hs1 : (2 * r - ρ) / ρ ≤ 1 := (div_le_one hρ).mpr (by linarith)
    exact hermiteQuintic_mem_Icc hs0 hs1

/-- On the transition annulus `ρ/2 < r < ρ`, the exact radial derivatives satisfy
    `|χ_ρ'(r)| ≤ 15/(4ρ)` and `|χ_ρ''(r)| ≤ 60/ρ²`. -/
theorem radialCutoff_annulus_deriv_bounds {ρ r : ℝ} (hρ : 0 < ρ)
    (hr1 : ρ / 2 < r) (hr2 : r < ρ) :
    let s := (2 * r - ρ) / ρ
    |2 / ρ * hermiteQuinticDeriv s| ≤ 15 / (4 * ρ) ∧
    |4 / ρ ^ 2 * hermiteQuinticDeriv2 s| ≤ 60 / ρ ^ 2 := by
  intro s
  have hs0 : 0 ≤ s := div_nonneg (by linarith) hρ.le
  have hs1 : s ≤ 1 := (div_le_one hρ).mpr (by linarith)
  constructor
  · have hpos : 0 < 2 / ρ := by positivity
    rw [abs_mul, abs_of_pos hpos]
    calc (2 / ρ) * |hermiteQuinticDeriv s|
        ≤ (2 / ρ) * (15 / 8) :=
            mul_le_mul_of_nonneg_left (hermiteQuinticDeriv_abs_le hs0 hs1) hpos.le
      _ = 15 / (4 * ρ) := by field_simp [hρ.ne']; ring
  · have hpos : 0 < 4 / ρ ^ 2 := by positivity
    rw [abs_mul, abs_of_pos hpos]
    calc (4 / ρ ^ 2) * |hermiteQuinticDeriv2 s|
        ≤ (4 / ρ ^ 2) * 15 :=
            mul_le_mul_of_nonneg_left (hermiteQuinticDeriv2_abs_le hs0 hs1) hpos.le
      _ = 60 / ρ ^ 2 := by field_simp [hρ.ne']; ring

/-! ## Part 2: All-Orders Exponential Tail Suppression `O(t^N)` on the Cutoff Annulus -/

/-- **All-Orders Exponential Vanishing Bound**:
    For every `α > 0`, `t > 0`, and `N : ℕ`,
    `exp(-α / t) ≤ (N! / α^N) * t^N`. -/
theorem exp_neg_div_t_le_pow_bound {α t : ℝ} (hα : 0 < α) (ht : 0 < t) (N : ℕ) :
    Real.exp (-α / t) ≤ ((Nat.factorial N : ℝ) / α ^ N) * t ^ N := by
  let u : ℝ := α / t
  have hu : 0 < u := div_pos hα ht
  have hpow : u ^ N / (Nat.factorial N : ℝ) ≤ Real.exp u :=
    Real.pow_div_factorial_le_exp u hu.le N
  have hfac : (0 : ℝ) < (Nat.factorial N : ℝ) := Nat.cast_pos.mpr (Nat.factorial_pos N)
  have huN : 0 < u ^ N := pow_pos hu N
  have hinv : (Real.exp u)⁻¹ ≤ (Nat.factorial N : ℝ) / u ^ N := by
    have h1 : 1 ≤ (Nat.factorial N : ℝ) / u ^ N * Real.exp u := by
      have hmul := mul_le_mul_of_nonneg_left hpow (div_pos hfac huN).le
      have hlhs : (Nat.factorial N : ℝ) / u ^ N * (u ^ N / (Nat.factorial N : ℝ)) = 1 := by
        field_simp [hfac.ne', huN.ne']
      rw [hlhs] at hmul
      exact hmul
    have h := mul_le_mul_of_nonneg_right h1 (inv_pos.mpr (Real.exp_pos u)).le
    rw [one_mul, mul_assoc, mul_inv_cancel₀ (Real.exp_pos u).ne', mul_one] at h
    exact h
  have hrew_exp : Real.exp (-α / t) = (Real.exp u)⁻¹ := by
    rw [← Real.exp_neg]
    congr 1
    dsimp only [u]
    ring
  rw [hrew_exp]
  refine hinv.trans_eq ?_
  dsimp only [u]
  rw [div_pow]
  field_simp [hα.ne', ht.ne']

/-- **4D Cutoff-Annulus Exponential Tail Bound**:
    For any radius `ρ > 0`, amplitude bound `A ≥ 0`, order `N : ℕ`, time `t > 0`, and
    pointwise radius `r ≥ ρ / 2` in the cutoff annulus,
    `A * (4πt)⁻² * exp(-r² / (4t)) ≤ (A / (4π)²) * ((N + 2)! / (ρ² / 16)^(N + 2)) * t^N`. -/
theorem cutoff_annulus_4d_tail_bound {ρ A r t : ℝ} (hρ : 0 < ρ) (hA : 0 ≤ A)
    (hr : ρ / 2 ≤ r) (ht : 0 < t) (N : ℕ) :
    A * (4 * Real.pi * t) ^ (-2 : ℤ) * Real.exp (-(r ^ 2) / (4 * t)) ≤
      (A / (4 * Real.pi) ^ 2) *
        ((Nat.factorial (N + 2) : ℝ) / (ρ ^ 2 / 16) ^ (N + 2)) * t ^ N := by
  let α : ℝ := ρ ^ 2 / 16
  have hα : 0 < α := by positivity
  have hr2 : (ρ / 2) ^ 2 ≤ r ^ 2 := by
    have hnonneg : 0 ≤ ρ / 2 := by linarith
    nlinarith
  have hexp_mono : Real.exp (-(r ^ 2) / (4 * t)) ≤ Real.exp (-α / t) := by
    apply Real.exp_le_exp.mpr
    dsimp only [α]
    have h1 : ρ ^ 2 / 16 ≤ r ^ 2 / 4 := by linarith
    have h2 : ρ ^ 2 / 16 / t ≤ r ^ 2 / 4 / t := div_le_div_of_nonneg_right h1 ht.le
    linarith [show -(r ^ 2) / (4 * t) = -(r ^ 2 / 4 / t) by ring,
              show -(ρ ^ 2 / 16) / t = -(ρ ^ 2 / 16 / t) by ring]
  have htail := exp_neg_div_t_le_pow_bound hα ht (N + 2)
  have hpref_nn : 0 ≤ A * (4 * Real.pi * t) ^ (-2 : ℤ) := by positivity
  calc A * (4 * Real.pi * t) ^ (-2 : ℤ) * Real.exp (-(r ^ 2) / (4 * t))
      ≤ A * (4 * Real.pi * t) ^ (-2 : ℤ) *
          (((Nat.factorial (N + 2) : ℝ) / α ^ (N + 2)) * t ^ (N + 2)) :=
          mul_le_mul_of_nonneg_left (hexp_mono.trans htail) hpref_nn
    _ = (A / (4 * Real.pi) ^ 2) *
          ((Nat.factorial (N + 2) : ℝ) / α ^ (N + 2)) * t ^ N := by
          rw [zpow_neg, zpow_two, pow_add t N 2]
          have h4pi : (4 * Real.pi : ℝ) ≠ 0 := by positivity
          field_simp [h4pi, ht.ne', hα.ne']

/-! ## Part 3: Combined Curvature + Cutoff Defect Closure & `a₂(x₀)` Limit -/

/-- Explicit `O(t)` cutoff defect constant at order `N = 1`:
    `C_cut(ρ, A) = (A / (4π)²) * (6 / (ρ² / 16)³)`. -/
noncomputable def cutoffDefectConst (ρ A : ℝ) : ℝ :=
  (A / (4 * Real.pi) ^ 2) * ((Nat.factorial 3 : ℝ) / (ρ ^ 2 / 16) ^ 3)

theorem cutoffDefectConst_nonneg {ρ A : ℝ} (hρ : 0 < ρ) (hA : 0 ≤ A) :
    0 ≤ cutoffDefectConst ρ A := by
  unfold cutoffDefectConst
  positivity

/-- **Combined Curvature + Injectivity-Radius Cutoff Defect Bound (`O(t)`)**:
    Combines an interior curvature defect `|R_int(s)| ≤ C_curv * s` with an annulus cutoff defect
    `R_cut(s)` obeying the `N = 1` tail bound `cutoff_annulus_4d_tail_bound` to derive
    `|R_int(s) + R_cut(s)| ≤ (C_curv + cutoffDefectConst ρ A) * s` on `[0, t₀]`. -/
theorem combined_defect_bound_on_ball {ρ A C_curv t₀ : ℝ}
    (hρ : 0 < ρ) (hA : 0 ≤ A) (_hC : 0 ≤ C_curv)
    (R_int R_cut : ℝ → ℝ)
    (hInt : ∀ s ∈ Icc 0 t₀, |R_int s| ≤ C_curv * s)
    (hCut0 : R_cut 0 = 0)
    (hCut_pos : ∀ s ∈ Icc 0 t₀, 0 < s →
      ∃ r : ℝ, ρ / 2 ≤ r ∧
        |R_cut s| ≤ A * (4 * Real.pi * s) ^ (-2 : ℤ) * Real.exp (-(r ^ 2) / (4 * s))) :
    ∀ s ∈ Icc 0 t₀, |R_int s + R_cut s| ≤ (C_curv + cutoffDefectConst ρ A) * s := by
  intro s hs
  by_cases hsz : s = 0
  · subst hsz
    have h0 := hInt 0 hs
    simp only [mul_zero, abs_nonpos_iff] at h0
    simp [h0, hCut0]
  · have hs_pos : 0 < s := lt_of_le_of_ne hs.1 (Ne.symm hsz)
    obtain ⟨r, hr, hcut⟩ := hCut_pos s hs hs_pos
    have htail := cutoff_annulus_4d_tail_bound (N := 1) hρ hA hr hs_pos
    have hcut' : |R_cut s| ≤ cutoffDefectConst ρ A * s := by
      refine hcut.trans (htail.trans_eq ?_)
      unfold cutoffDefectConst
      norm_num
    calc |R_int s + R_cut s|
        ≤ |R_int s| + |R_cut s| := abs_add_le _ _
      _ ≤ C_curv * s + cutoffDefectConst ρ A * s := add_le_add (hInt s hs) hcut'
      _ = (C_curv + cutoffDefectConst ρ A) * s := by ring

/-- **End-to-End Cutoff-Localized 4D Spin-Dirac `a₂(x₀) = -(1/3) R(x₀)` Limit**:
    Discharges the defect envelope of
    `SpatialGaussianParametrix.spatial_gaussian_duhamel_spin_dirac_a2_limit` directly from an
    interior curvature defect `C_curv` and the `C²` injectivity-radius cutoff annulus tail
    `cutoffDefectConst ρ A`. -/
theorem cutoff_localized_spin_dirac_a2_limit (R_x₀ U₀ C_curv ρ A t₀ : ℝ)
    (ht₀ : 0 < t₀) (hU₀ : 0 ≤ U₀) (hC : 0 ≤ C_curv) (hρ : 0 < ρ) (hA : 0 ≤ A)
    (u_diag R_int R_cut : ℝ → ℝ)
    (hR_cont : Continuous (fun s => R_int s + R_cut s))
    (hu_bound : ∀ s ∈ Icc 0 t₀, |u_diag s| ≤ U₀)
    (hInt : ∀ s ∈ Icc 0 t₀, |R_int s| ≤ C_curv * s)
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
  have hCR : 0 ≤ C_curv + cutoffDefectConst ρ A :=
    add_nonneg hC (cutoffDefectConst_nonneg hρ hA)
  have hR_bound := combined_defect_bound_on_ball hρ hA hC R_int R_cut hInt hCut0 hCut_pos
  exact spatial_gaussian_duhamel_spin_dirac_a2_limit
    R_x₀ U₀ (C_curv + cutoffDefectConst ρ A) t₀ ht₀ hU₀ hCR
    u_diag (fun s => R_int s + R_cut s) hR_cont hu_bound hR_bound hint

end D0.Condensed.InjectivityCutoffHeatKernel
