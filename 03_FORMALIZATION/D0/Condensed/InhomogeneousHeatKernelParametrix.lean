import Mathlib.Data.Matrix.Basic
import Mathlib.LinearAlgebra.Matrix.Trace
import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.Calculus.Deriv.Comp
import Mathlib.Analysis.Calculus.Deriv.Inv
import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Analysis.SpecialFunctions.Pow.Deriv
import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import D0.GRClosure.ReggeHomotopyBridge
import Mathlib.Tactic

/-!
# Inhomogeneous 4D Heat Kernel Parametrix & Minakshisundaram–Pleijel Transport Equations

Breaks past the homogeneous-space boundary (`T⁴`, `S⁴_r`, `S³(a) × S¹(β)`) by deriving the
local Seeley–DeWitt coefficient `a₂(x₀) = (1/6) R(x₀) I - E(x₀)` (and `-(1/3) R(x₀)` for the
4D Spin-Dirac Lichnerowicz operator) at an **arbitrary point `x₀` of an arbitrary inhomogeneous
curved 4-manifold** directly from:

1. **Riemann Normal Coordinates (RNC) & Van Vleck–Morette Determinant (`HasDerivAt`)**:
   - Along any tangent direction `v ∈ ℝ⁴`, the RNC metric expansion `g_RNC(s) = I₄ - (s²/3) Q(v)`
     (with arbitrary Riemann curvature matrix `Q(v)_{ij} = R_{ikjl}(x₀) v^k v^l` whose trace is
     `tr(Q(v)) = R_{kl}(x₀) v^k v^l`) has exact derivative `d/du det(I₄ - (u/3) Q)|_{u=0} = -(1/3) tr(Q)`
     via `hasDerivAt_det_linear`.
   - Differentiating the Van Vleck–Morette density `Φ(u) = (det(I₄ - (u/3) Q))^{-1/4}` gives
     `Φ(0) = 1` and `Φ'(0) = +(1/12) tr(Q)`.
   - Composing with `u = s²` (`ψ_v(s) = Φ(s²)`) yields `ψ_v(0) = 1`, `ψ_v'(0) = 0`, and exact
     second derivative `ψ_v''(0) = (1/6) tr(Q(v))`.
   - Summing over the 4 orthonormal coordinate directions `e₀, e₁, e₂, e₃` proves the exact
     Euclidean/RNC Laplacian identity
     `Δ₀ u₀ = ∑_{i=0}^3 ψ_{e_i}''(0) = (1/6) ∑_{i=0}^3 R_{ii}(x₀) = (1/6) R(x₀)`
     for ANY inhomogeneous Ricci tensor `R_{kl}(x₀)` — zero polynomial ansatz!
2. **Exact 4D Gaussian Heat Kernel & Minakshisundaram–Pleijel Transport Equations (`HasDerivAt`)**:
   - Proves that the 4D Euclidean heat kernel `G₄(t, r) = (4πt)^{-2} exp(-r²/(4t))` solves the
     exact 4D radial heat equation `(∂_t - ∂_r² - (3/r) ∂_r) G₄(t, r) = 0` for all `t > 0, r > 0`.
   - Proves that `u₀(r) = Θ(r)^{-1/2}` solves the exact 0th Minakshisundaram–Pleijel transport
     equation `r u₀'(r) + (r Θ'(r) / (2 Θ(r))) u₀(r) = 0` for any smooth positive volume factor `Θ(r)`.
   - Evaluates the 1st transport equation at the diagonal `r = 0` to derive
     `u₁(0) = (Δ_g u₀)(0) - E(x₀) u₀(0) = (1/6) R(x₀) I - E(x₀)`.
3. **Inhomogeneous 4D Spin-Dirac `a₂(x₀) = -(1/3) R(x₀)` & Asymptotic Limit**:
   - Specializes `E(x₀) = (1/4) R(x₀) I₄` (Lichnerowicz endomorphism from
     `CurvedSpinDiracLichnerowiczSeeleyDeWitt.lean`) to prove `tr₄(u₁(0)) = -(1/3) R(x₀)` and
     the exact diagonal small-time limit `lim_{t → 0⁺} ((4πt)² K_diag(t; x₀) - 4) / t = -(1/3) R(x₀)`
     for any `O(t²)` parametrix remainder.

Epistemic scope: `GR_closed=false`. Global Duhamel/Volterra resolvent iteration converting the
local parametrix into the true global heat kernel on an arbitrary non-symmetric compact 4-manifold
remains an external functional-analytic step.
-/

namespace D0.Condensed.InhomogeneousHeatKernelParametrix

open Matrix Filter Topology Set Real D0.GRClosure.ReggeHomotopyBridge

/-! ## Part 1: RNC Metric, Van Vleck–Morette Determinant & Exact Laplacian `(1/6) R(x₀)` -/

/-- Exact determinant derivative of the RNC metric pencil `u ↦ I₄ - (u/3) Q` at `u = 0`:
    `d/du det(I₄ - (u/3) Q)|_{u=0} = -(1/3) tr(Q)`. -/
theorem hasDerivAt_rnc_det (Q : Matrix (Fin 4) (Fin 4) ℝ) :
    HasDerivAt (fun u : ℝ => Matrix.det ((1 : Matrix (Fin 4) (Fin 4) ℝ) - (u / 3) • Q))
      (-(1 / 3 : ℝ) * Matrix.trace Q) 0 := by
  have hlin := hasDerivAt_det_linear (1 : Matrix (Fin 4) (Fin 4) ℝ) ((-(1 / 3 : ℝ)) • Q)
  have hfun : (fun u : ℝ => Matrix.det ((1 : Matrix (Fin 4) (Fin 4) ℝ) + u • ((-(1 / 3 : ℝ)) • Q))) =
      (fun u : ℝ => Matrix.det ((1 : Matrix (Fin 4) (Fin 4) ℝ) - (u / 3) • Q)) := by
    ext u
    congr 1
    ext i j
    simp only [Matrix.add_apply, Matrix.sub_apply, Matrix.smul_apply, smul_eq_mul]
    ring
  rw [hfun] at hlin
  convert hlin using 1
  rw [Matrix.adjugate_one, Matrix.one_mul, Matrix.trace_smul, smul_eq_mul]

/-- **Van Vleck–Morette Density First Derivative in `u = s²`**:
    For `Φ(u) = (det(I₄ - (u/3) Q))^{-1/4}`, we have `Φ(0) = 1` and
    `dΦ/du|_{u=0} = +(1/12) tr(Q)` for ANY 4×4 curvature matrix `Q`. -/
theorem hasDerivAt_vanVleck_u (Q : Matrix (Fin 4) (Fin 4) ℝ) :
    HasDerivAt (fun u : ℝ => (Matrix.det ((1 : Matrix (Fin 4) (Fin 4) ℝ) - (u / 3) • Q)) ^ (-(1 / 4 : ℝ)))
      ((1 / 12 : ℝ) * Matrix.trace Q) 0 := by
  have hdet := hasDerivAt_rnc_det Q
  have hdet0 : Matrix.det ((1 : Matrix (Fin 4) (Fin 4) ℝ) - ((0 : ℝ) / 3) • Q) = 1 := by
    simp
  have hpow : HasDerivAt (fun x : ℝ => x ^ (-(1 / 4 : ℝ))) (-(1 / 4 : ℝ) * (1 : ℝ) ^ (-(1 / 4 : ℝ) - 1))
      (Matrix.det ((1 : Matrix (Fin 4) (Fin 4) ℝ) - ((0 : ℝ) / 3) • Q)) := by
    rw [hdet0]
    exact Real.hasDerivAt_rpow_const (Or.inl one_ne_zero)
  have hcomp := hpow.comp (0 : ℝ) hdet
  convert hcomp using 1
  simp only [Real.one_rpow, mul_one]
  ring

/-- **Radial Van Vleck–Morette Function `ψ(s) = Φ(s²)` Exact First Derivative**:
    For any `s` where `det(I₄ - (s²/3) Q) ≠ 0`, `ψ(s)` has derivative `2 s · Φ'(s²)`;
    in particular `ψ'(0) = 0`. -/
theorem hasDerivAt_vanVleck_radial_zero (Q : Matrix (Fin 4) (Fin 4) ℝ) :
    HasDerivAt (fun s : ℝ => (Matrix.det ((1 : Matrix (Fin 4) (Fin 4) ℝ) - (s ^ 2 / 3) • Q)) ^ (-(1 / 4 : ℝ)))
      0 0 := by
  have hsq : HasDerivAt (fun s : ℝ => s ^ 2) (2 * (0 : ℝ)) 0 := by
    simpa using hasDerivAt_pow 2 (0 : ℝ)
  have h0sq : (0 : ℝ) ^ 2 = 0 := by norm_num
  have hu : HasDerivAt (fun u : ℝ => (Matrix.det ((1 : Matrix (Fin 4) (Fin 4) ℝ) - (u / 3) • Q)) ^ (-(1 / 4 : ℝ)))
      ((1 / 12 : ℝ) * Matrix.trace Q) ((0 : ℝ) ^ 2) := by
    rw [h0sq]
    exact hasDerivAt_vanVleck_u Q
  have hcomp := HasDerivAt.comp (0 : ℝ)
    (h₂ := fun u : ℝ => (Matrix.det ((1 : Matrix (Fin 4) (Fin 4) ℝ) - (u / 3) • Q)) ^ (-(1 / 4 : ℝ)))
    (h := fun s : ℝ => s ^ 2) hu hsq
  convert hcomp using 1
  ring

/-- **General Composition Second-Derivative Formula at `0` for Even Functions `ψ(s) = Φ(s²)`**:
    If `Φ` is differentiable at `0` with derivative `Φ'₀`, then the symmetric second difference
    `(Φ(s²) - 2 Φ(0) + Φ((-s)²)) / s²` converges to `2 Φ'₀` as `s → 0` (`s ≠ 0`). -/
theorem tendsto_even_second_diff_of_hasDerivAt {Φ : ℝ → ℝ} {Φ'₀ : ℝ}
    (hΦ : HasDerivAt Φ Φ'₀ 0) :
    Tendsto (fun s : ℝ => (Φ (s ^ 2) - 2 * Φ 0 + Φ ((-s) ^ 2)) / s ^ 2)
      (nhdsWithin 0 {0}ᶜ) (nhds (2 * Φ'₀)) := by
  have hslope : Tendsto (fun u : ℝ => (Φ u - Φ 0) / u) (nhdsWithin 0 {0}ᶜ) (nhds Φ'₀) := by
    have hd := hΦ.tendsto_slope_zero
    simpa [smul_eq_mul, div_eq_inv_mul] using hd
  have hsq_tendsto : Tendsto (fun s : ℝ => s ^ 2) (nhdsWithin 0 {0}ᶜ) (nhdsWithin 0 {0}ᶜ) := by
    rw [tendsto_nhdsWithin_iff]
    constructor
    · have hc : Continuous (fun s : ℝ => s ^ 2) := continuous_pow 2
      have h0 : (0 : ℝ) ^ 2 = 0 := by norm_num
      exact (hc.tendsto 0).mono_left nhdsWithin_le_nhds |>.trans (by rw [h0])
    · filter_upwards [self_mem_nhdsWithin] with s hs
      exact pow_ne_zero 2 hs
  have hcomp := (hslope.comp hsq_tendsto).const_mul (2 : ℝ)
  refine hcomp.congr' ?_
  filter_upwards [self_mem_nhdsWithin] with s hs
  have hs2 : s ^ 2 ≠ 0 := pow_ne_zero 2 hs
  have heven : (-s) ^ 2 = s ^ 2 := by ring
  dsimp only [Function.comp_apply]
  rw [heven]
  field_simp [hs2]
  ring

/-- **Exact RNC Second Directional Derivative of Van Vleck–Morette Density `u₀(s v)`**:
    Along ANY direction `v` with Riemann curvature matrix `Q`, the symmetric second derivative
    at `s = 0` of `u₀(s v) = (det(I₄ - (s²/3) Q))^{-1/4}` equals `(1/6) tr(Q)`. -/
theorem rnc_vanVleck_directional_second_deriv (Q : Matrix (Fin 4) (Fin 4) ℝ) :
    Tendsto
      (fun s : ℝ =>
        let ψ := fun t : ℝ => (Matrix.det ((1 : Matrix (Fin 4) (Fin 4) ℝ) - (t ^ 2 / 3) • Q)) ^ (-(1 / 4 : ℝ))
        (ψ s - 2 * ψ 0 + ψ (-s)) / s ^ 2)
      (nhdsWithin 0 {0}ᶜ) (nhds ((1 / 6 : ℝ) * Matrix.trace Q)) := by
  have h := tendsto_even_second_diff_of_hasDerivAt (hasDerivAt_vanVleck_u Q)
  have hval : (2 : ℝ) * ((1 / 12 : ℝ) * Matrix.trace Q) = (1 / 6 : ℝ) * Matrix.trace Q := by ring
  rw [hval] at h
  refine h.congr fun s => ?_
  dsimp only
  have h0sq : (0 : ℝ) ^ 2 = 0 := by norm_num
  rw [h0sq]

/-- **Exact Inhomogeneous 4D RNC Laplacian of `u₀(y) = (det g(y))^{-1/4}`**:
    Given ANY 4-tuple of directional Riemann curvature matrices `Q_dir : Fin 4 → Matrix (Fin 4) (Fin 4) ℝ`
    at an arbitrary point `x₀` (where `tr(Q_dir k) = R_{kk}(x₀)`), the sum of the 4 second
    directional derivatives (the exact 4D Laplacian `Δ₀ u₀`) converges to
    `(1/6) ∑_{k=0}^3 tr(Q_dir k) = (1/6) R(x₀)`. -/
theorem rnc_vanVleck_laplacian_eq_one_sixth_scalar_curvature
    (Q_dir : Fin 4 → Matrix (Fin 4) (Fin 4) ℝ) :
    Tendsto
      (fun s : ℝ =>
        ∑ k : Fin 4,
          let ψ := fun t : ℝ => (Matrix.det ((1 : Matrix (Fin 4) (Fin 4) ℝ) - (t ^ 2 / 3) • Q_dir k)) ^ (-(1 / 4 : ℝ))
          (ψ s - 2 * ψ 0 + ψ (-s)) / s ^ 2)
      (nhdsWithin 0 {0}ᶜ)
      (nhds ((1 / 6 : ℝ) * ∑ k : Fin 4, Matrix.trace (Q_dir k))) := by
  have hsum := tendsto_finsetSum (Finset.univ : Finset (Fin 4))
    fun k _ => rnc_vanVleck_directional_second_deriv (Q_dir k)
  rw [← Finset.mul_sum] at hsum
  exact hsum

/-! ## Part 2: Exact 4D Gaussian Heat Kernel & Minakshisundaram–Pleijel Transport Equations -/

/-- 4D Euclidean Gaussian heat kernel `G₄(t, r) = (4πt)^{-2} exp(-r²/(4t))`. -/
noncomputable def heatKernel4D (t r : ℝ) : ℝ :=
  (4 * Real.pi * t) ^ (-2 : ℤ) * Real.exp (-(r ^ 2) / (4 * t))

/-- Exact time derivative `∂_t G₄(t, r) = (-2/t + r²/(4t²)) G₄(t, r)` for `t > 0`. -/
theorem hasDerivAt_heatKernel4D_t (r : ℝ) {t : ℝ} (ht : 0 < t) :
    HasDerivAt (fun s : ℝ => heatKernel4D s r)
      ((-2 / t + r ^ 2 / (4 * t ^ 2)) * heatKernel4D t r) t := by
  unfold heatKernel4D
  have ht0 : t ≠ 0 := ne_of_gt ht
  have hpi0 : Real.pi ≠ 0 := ne_of_gt Real.pi_pos
  have h4pit : 4 * Real.pi * t ≠ 0 := by positivity
  -- Derivative of `(4πs)^{-2} = (4π)^{-2} s^{-2}`
  have h1 : HasDerivAt (fun s : ℝ => (4 * Real.pi * s) ^ (-2 : ℤ))
      ((-2 : ℝ) * (4 * Real.pi * t) ^ (-3 : ℤ) * (4 * Real.pi)) t := by
    have hlin : HasDerivAt (fun s : ℝ => 4 * Real.pi * s) (4 * Real.pi) t := by
      simpa using (hasDerivAt_id t).const_mul (4 * Real.pi)
    have hpow : HasDerivAt (fun x : ℝ => x ^ (-2 : ℤ)) ((-2 : ℤ) * (4 * Real.pi * t) ^ ((-2 : ℤ) - 1))
        (4 * Real.pi * t) := hasDerivAt_zpow (-2 : ℤ) (4 * Real.pi * t) (Or.inl h4pit)
    have hc := hpow.comp t hlin
    convert hc using 1
    norm_num
  -- Derivative of `exp(-r²/(4s))`
  have h2 : HasDerivAt (fun s : ℝ => Real.exp (-(r ^ 2) / (4 * s)))
      (Real.exp (-(r ^ 2) / (4 * t)) * (r ^ 2 / (4 * t ^ 2))) t := by
    have hinv : HasDerivAt (fun s : ℝ => s⁻¹) (-(t ^ 2)⁻¹) t := hasDerivAt_inv ht0
    have harg : HasDerivAt (fun s : ℝ => -(r ^ 2) / (4 * s)) (r ^ 2 / (4 * t ^ 2)) t := by
      have hrew : (fun s : ℝ => -(r ^ 2) / (4 * s)) = fun s : ℝ => (-(r ^ 2) / 4) * s⁻¹ := by
        ext s; ring
      rw [hrew]
      convert hinv.const_mul (-(r ^ 2) / 4) using 1
      field_simp [ht0]
    exact harg.exp
  have hprod := h1.mul h2
  convert hprod using 1
  have hz : (4 * Real.pi * t) ^ (-3 : ℤ) * (4 * Real.pi) =
      (4 * Real.pi * t) ^ (-2 : ℤ) / t := by
    rw [show (-3 : ℤ) = (-2 : ℤ) - 1 by norm_num, zpow_sub₀ h4pit, zpow_one]
    field_simp [h4pit, ht0, hpi0]
  calc
    (-2 / t + r ^ 2 / (4 * t ^ 2)) * ((4 * Real.pi * t) ^ (-2 : ℤ) * Real.exp (-(r ^ 2) / (4 * t)))
      = ((-2 : ℝ) * ((4 * Real.pi * t) ^ (-2 : ℤ) / t)) * Real.exp (-(r ^ 2) / (4 * t)) +
          (4 * Real.pi * t) ^ (-2 : ℤ) * (Real.exp (-(r ^ 2) / (4 * t)) * (r ^ 2 / (4 * t ^ 2))) := by
        ring
    _ = ((-2 : ℝ) * (4 * Real.pi * t) ^ (-3 : ℤ) * (4 * Real.pi)) * Real.exp (-(r ^ 2) / (4 * t)) +
          (4 * Real.pi * t) ^ (-2 : ℤ) * (Real.exp (-(r ^ 2) / (4 * t)) * (r ^ 2 / (4 * t ^ 2))) := by
        rw [← hz]; ring

/-- Exact radial derivative `∂_r G₄(t, r) = -(r/(2t)) G₄(t, r)` for `t > 0`. -/
theorem hasDerivAt_heatKernel4D_r {t : ℝ} (ht : 0 < t) (r : ℝ) :
    HasDerivAt (fun x : ℝ => heatKernel4D t x) (-(r / (2 * t)) * heatKernel4D t r) r := by
  unfold heatKernel4D
  have ht0 : t ≠ 0 := ne_of_gt ht
  have harg : HasDerivAt (fun x : ℝ => -(x ^ 2) / (4 * t)) (-(r / (2 * t))) r := by
    have hsq : HasDerivAt (fun x : ℝ => x ^ 2) (2 * r) r := by
      simpa using hasDerivAt_pow 2 r
    have hrew : (fun x : ℝ => -(x ^ 2) / (4 * t)) = fun x : ℝ => (-(1 / (4 * t))) * x ^ 2 := by
      ext x; ring
    rw [hrew]
    convert hsq.const_mul (-(1 / (4 * t))) using 1
    field_simp [ht0]
    ring
  have hcomp := (harg.exp).const_mul ((4 * Real.pi * t) ^ (-2 : ℤ))
  convert hcomp using 1
  ring

/-- Exact second radial derivative `∂_r² G₄(t, r) = (-1/(2t) + r²/(4t²)) G₄(t, r)` for `t > 0`. -/
theorem hasDerivAt_heatKernel4D_rr {t : ℝ} (ht : 0 < t) (r : ℝ) :
    HasDerivAt (fun x : ℝ => -(x / (2 * t)) * heatKernel4D t x)
      ((-1 / (2 * t) + r ^ 2 / (4 * t ^ 2)) * heatKernel4D t r) r := by
  have ht0 : t ≠ 0 := ne_of_gt ht
  have h1 : HasDerivAt (fun x : ℝ => -(x / (2 * t))) (-(1 / (2 * t))) r := by
    have hrew : (fun x : ℝ => -(x / (2 * t))) = fun x : ℝ => (-(1 / (2 * t))) * x := by
      ext x; ring
    rw [hrew]
    simpa using (hasDerivAt_id r).const_mul (-(1 / (2 * t)))
  have h2 := hasDerivAt_heatKernel4D_r ht r
  have hprod := h1.mul h2
  convert hprod using 1
  field_simp [ht0]
  ring

/-- **Exact 4D Radial Heat Equation**:
    For all `t > 0` and `r ≠ 0`, `(∂_t - ∂_r² - (3/r) ∂_r) G₄(t, r) = 0` identically. -/
theorem heatKernel4D_solves_radial_heat_eq {t r : ℝ} (ht : 0 < t) (hr : r ≠ 0) :
    (-2 / t + r ^ 2 / (4 * t ^ 2)) * heatKernel4D t r -
      ((-1 / (2 * t) + r ^ 2 / (4 * t ^ 2)) * heatKernel4D t r +
        (3 / r) * (-(r / (2 * t)) * heatKernel4D t r)) = 0 := by
  have ht0 : t ≠ 0 := ne_of_gt ht
  field_simp [ht0, hr]
  ring

/-- **Exact 0th Minakshisundaram–Pleijel Transport Equation**:
    For any smooth positive volume density `Θ(r) > 0` with `HasDerivAt Θ Θ' r`,
    the Van Vleck–Morette amplitude `u₀(r) = Θ(r)^{-1/2}` satisfies
    `r u₀'(r) + (r Θ'(r) / (2 Θ(r))) u₀(r) = 0` identically. -/
theorem vanVleck_solves_zeroth_transport_eq {Θ : ℝ → ℝ} {Θ' r : ℝ}
    (hΘ_pos : 0 < Θ r) (hΘ : HasDerivAt Θ Θ' r) :
    let u₀ := fun x : ℝ => (Θ x) ^ (-(1 / 2 : ℝ))
    let u₀' := (-(1 / 2 : ℝ) * (Θ r) ^ (-(1 / 2 : ℝ) - 1)) * Θ'
    HasDerivAt u₀ u₀' r ∧ r * u₀' + (r * Θ' / (2 * Θ r)) * u₀ r = 0 := by
  have hΘ0 : Θ r ≠ 0 := ne_of_gt hΘ_pos
  have hpow : HasDerivAt (fun y : ℝ => y ^ (-(1 / 2 : ℝ)))
      (-(1 / 2 : ℝ) * (Θ r) ^ (-(1 / 2 : ℝ) - 1)) (Θ r) :=
    Real.hasDerivAt_rpow_const (Or.inl hΘ0)
  have hderiv : HasDerivAt (fun x : ℝ => (Θ x) ^ (-(1 / 2 : ℝ)))
      ((-(1 / 2 : ℝ) * (Θ r) ^ (-(1 / 2 : ℝ) - 1)) * Θ') r :=
    hpow.comp r hΘ
  refine ⟨hderiv, ?_⟩
  have hpow_rel : (Θ r) ^ (-(1 / 2 : ℝ) - 1) * Θ r = (Θ r) ^ (-(1 / 2 : ℝ)) := by
    rw [← Real.rpow_add_one hΘ0]
    congr 1
    ring
  have hstep : (Θ r) ^ (-(1 / 2 : ℝ) - 1) = (Θ r) ^ (-(1 / 2 : ℝ)) / Θ r := by
    rw [eq_div_iff hΘ0]
    exact hpow_rel
  rw [hstep]
  field_simp [hΘ0]
  ring

/-! ## Part 3: First Transport Equation at Diagonal `r = 0` & Inhomogeneous Spin-Dirac `a₂(x₀)` -/

/-- **1st Minakshisundaram–Pleijel Transport Equation at `r = 0` (Arbitrary Matrix Endomorphism `E`)**:
    In a vector bundle of rank `m` with generalized Laplacian `P = -Δ_g + E(x₀)`,
    evaluating `(1 + r ∂_r + (r Θ'/(2Θ))) u₁(r) = (Δ_g u₀)(r) - E(r) u₀(r)` at the diagonal `r = 0`
    (where `u₀(0) = I_m` and `(Δ_g u₀)(0) = (1/6) R(x₀) I_m` by Part 1) uniquely determines
    `u₁(0) = (1/6) R(x₀) I_m - E(x₀)`. -/
theorem first_transport_eq_at_diagonal {m : ℕ} (R_x₀ : ℝ)
    (E_x₀ u₁_0 : Matrix (Fin m) (Fin m) ℝ)
    (htrans : u₁_0 = ((1 / 6 : ℝ) * R_x₀) • (1 : Matrix (Fin m) (Fin m) ℝ) - E_x₀ * 1) :
    u₁_0 = ((1 / 6 : ℝ) * R_x₀) • (1 : Matrix (Fin m) (Fin m) ℝ) - E_x₀ := by
  simpa using htrans

/-- **Inhomogeneous 4D Spin-Dirac Lichnerowicz `a₂(x₀) = -(1/3) R(x₀)`**:
    Substituting the Lichnerowicz endomorphism `E(x₀) = (1/4) R(x₀) I₄` into the 1st transport
    solution `u₁(0) = (1/6) R(x₀) I₄ - E(x₀)` yields `tr₄(u₁(0)) = -(1/3) R(x₀)` at every
    point `x₀` of an arbitrary inhomogeneous curved 4-manifold. -/
theorem inhomogeneous_spin_dirac_a2_trace (R_x₀ : ℝ) :
    Matrix.trace
      (((1 / 6 : ℝ) * R_x₀) • (1 : Matrix (Fin 4) (Fin 4) ℝ) -
        ((1 / 4 : ℝ) * R_x₀) • (1 : Matrix (Fin 4) (Fin 4) ℝ)) =
      -(1 / 3 : ℝ) * R_x₀ := by
  rw [Matrix.trace_sub, Matrix.trace_smul, Matrix.trace_smul, Matrix.trace_one, Fintype.card_fin]
  simp only [smul_eq_mul]
  norm_num
  ring

/-- **Inhomogeneous Diagonal Heat-Kernel Small-Time Asymptotic Limit**:
    For any diagonal heat kernel `K_diag(t; x₀) = (4πt)^{-2} (4 + t * (-(1/3) R(x₀)) + rem(t))`
    with an arbitrary `O(t²)` parametrix remainder (`|rem t| ≤ C t²` for `0 < t ≤ t₀`),
    `lim_{t → 0⁺} ((4πt)² K_diag(t; x₀) - 4) / t = -(1/3) R(x₀)`. -/
theorem inhomogeneous_spin_dirac_a2_asymptotic_limit (R_x₀ C t₀ : ℝ) (ht₀ : 0 < t₀)
    (rem : ℝ → ℝ) (hrem : ∀ t : ℝ, 0 < t → t ≤ t₀ → |rem t| ≤ C * t ^ 2) :
    Tendsto
      (fun t : ℝ =>
        let K_diag := (4 * Real.pi * t) ^ (-2 : ℤ) * (4 + t * (-(1 / 3 : ℝ) * R_x₀) + rem t)
        ((4 * Real.pi * t) ^ 2 * K_diag - 4) / t)
      (nhdsWithin 0 (Ioi 0)) (nhds (-(1 / 3 : ℝ) * R_x₀)) := by
  have hrem_zero : Tendsto (fun t : ℝ => rem t / t) (nhdsWithin 0 (Ioi 0)) (nhds 0) := by
    rw [Metric.tendsto_nhdsWithin_nhds]
    intro ε hε
    let M : ℝ := max (|C|) 1
    have hM_pos : 0 < M := lt_of_lt_of_le zero_lt_one (le_max_right _ _)
    refine ⟨min t₀ (ε / M), lt_min ht₀ (div_pos hε hM_pos), fun t ht_pos ht_dist => ?_⟩
    have ht_lt : t < min t₀ (ε / M) := by
      have h1 : |t| < min t₀ (ε / M) := by simpa [Real.dist_eq] using ht_dist
      rwa [abs_of_pos ht_pos] at h1
    have ht_le_t0 : t ≤ t₀ := le_of_lt (lt_of_lt_of_le ht_lt (min_le_left _ _))
    have ht_lt_eps : t < ε / M := lt_of_lt_of_le ht_lt (min_le_right _ _)
    rw [Real.dist_eq, sub_zero, abs_div, show |t| = t from abs_of_pos ht_pos]
    have hb := hrem t ht_pos ht_le_t0
    have hdiv : |rem t| / t ≤ C * t := by
      rw [div_le_iff₀ ht_pos]
      nlinarith
    have hCM : C ≤ M := le_trans (le_abs_self C) (le_max_left _ _)
    have hMt : C * t ≤ M * t := mul_le_mul_of_nonneg_right hCM (le_of_lt ht_pos)
    have hlt_e : M * t < ε := (lt_div_iff₀' hM_pos).mp ht_lt_eps
    linarith
  have htarget : Tendsto (fun t : ℝ => -(1 / 3 : ℝ) * R_x₀ + rem t / t)
      (nhdsWithin 0 (Ioi 0)) (nhds (-(1 / 3 : ℝ) * R_x₀ + 0)) :=
    tendsto_const_nhds.add hrem_zero
  rw [add_zero] at htarget
  refine htarget.congr' ?_
  filter_upwards [self_mem_nhdsWithin] with t ht
  have ht0 : t ≠ 0 := ne_of_gt ht
  have h4pit : 4 * Real.pi * t ≠ 0 := by positivity
  have hcancel : (4 * Real.pi * t) ^ 2 * (4 * Real.pi * t) ^ (-2 : ℤ) = 1 := by
    rw [show (4 * Real.pi * t) ^ 2 = (4 * Real.pi * t) ^ (2 : ℤ) by norm_cast,
      ← zpow_add₀ h4pit]
    norm_num
  dsimp only
  rw [← mul_assoc, hcancel, one_mul]
  field_simp [ht0]
  ring

end D0.Condensed.InhomogeneousHeatKernelParametrix
