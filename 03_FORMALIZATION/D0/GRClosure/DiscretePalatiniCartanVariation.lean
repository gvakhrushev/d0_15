import D0.GRClosure.ReggeHomotopyBridge
import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.LinearAlgebra.Matrix.Trace
import Mathlib.LinearAlgebra.Matrix.NonsingularInverse
import Mathlib.Tactic

/-!
# Discrete Cartan–Palatini Boundary Cancellation and Genuine `HasDerivAt` 4D Action Variation

Extends `D0.GRClosure.ReggeHomotopyBridge` (Parts 4b–6, which proved the general non-diagonal
4×4 Jacobi determinant derivative, inverse-metric derivative, Palatini trace decomposition, and
closed 4-torus discrete Stokes theorem) to **arbitrary finite oriented 4D cell / simplicial
complexes with non-empty boundary `∂Ω`** (Gawlik–McKee 2025/2026 Cartan moving-frame
distributional curvature).

## Main Proved Results (`0 sorry`, `0 custom axiom`, `0 native_decide`)
1. **Antisymmetric Face-Flux Cancellation (`interior_flux_sum_eq_zero`)**:
   On any finite domain `Ω : Finset Cell`, the sum of any antisymmetric Cartan/Palatini face
   flux `flux i j = -flux j i` over all interior pairs `(i, j) ∈ Ω × Ω` vanishes identically.
2. **Discrete Cartan–Stokes Divergence Theorem with Boundary (`bounded_domain_stokes_identity`)**:
   Summing the cell-wise Palatini divergence `cellDiv flux x = ∑ y, flux x y` over `x ∈ Ω`
   cancels all interior faces identically and leaves **only** the exterior boundary flux
   `∑ x ∈ Ω, ∑ y ∈ Finset.univ \ Ω, flux x y`.
3. **Compact-Support Boundary Vanishing (`compact_support_palatini_boundary_vanishes`)**:
   If the metric/connection variation is compactly supported in `Ω` (vanishing flux across `∂Ω`),
   the integrated Palatini boundary term vanishes identically without assuming periodicity.
4. **Genuine `HasDerivAt` Variation of the 4D Einstein–Hilbert + `Λ` Action on `Ω`
   (`hasDerivAt_bounded_complex_einstein_hilbert_action`,
   `hasDerivAt_compact_support_einstein_hilbert_action`)**:
   Derives the exact first variation of
   `S_EH(t) = ∑ x ∈ Ω, √(-det(g x + t • δg x)) * (tr((g x + t • δg x)⁻¹ * Ric x t) - 2 Λ)`
   directly from `HasDerivAt`, separating the bulk Einstein tensor from the explicit boundary
   integral over `∂Ω`.
5. **Global-to-Local 10-Component Tensor Einstein Equations on Bounded Domains
   (`bounded_complex_stationarity_iff_pointwise_einstein`)**:
   Stationarity of the bulk + matter first variation under all compactly supported symmetric
   perturbations in `Ω` holds if and only if `Ric x - (1/2) R₀(x) g(x) + Λ g(x) = κ T(x)`
   at every interior cell `x ∈ Ω`.

Epistemic scope: `GR_closed=false`. Proves the exact discrete Cartan–Stokes Palatini
cancellation and `HasDerivAt` variational derivation on any finite oriented 4D cell complex;
continuum $H^{-2}$ Lorentzian convergence of Regge moving frames remains an explicit interface.
-/

namespace D0.GRClosure.DiscretePalatiniCartanVariation

open D0.GRClosure.ReggeHomotopyBridge

/-! ## Part 1: Antisymmetric Cartan Moving-Frame Face Flux & Discrete Stokes Theorem with Boundary -/

/-- Discrete cell divergence `div_x(flux) = ∑ y, flux x y` of an oriented face-flux kernel
    representing the Cartan moving-frame Palatini boundary flux across shared 3-faces. -/
def cellDiv {Cell : Type*} [Fintype Cell] (flux : Cell → Cell → ℝ) (x : Cell) : ℝ :=
  ∑ y : Cell, flux x y

/-- **Exact Interior Face-Flux Cancellation**:
    For any antisymmetric face flux (`flux x y = -flux y x`) on a finite domain `Ω`, the double
    sum over interior pairs `(x, y) ∈ Ω × Ω` vanishes identically. -/
theorem interior_flux_sum_eq_zero {Cell : Type*} [DecidableEq Cell]
    (Ω : Finset Cell) (flux : Cell → Cell → ℝ)
    (hAntisymm : ∀ x y : Cell, flux x y = -flux y x) :
    ∑ x ∈ Ω, ∑ y ∈ Ω, flux x y = 0 := by
  have hneg : (∑ x ∈ Ω, ∑ y ∈ Ω, flux x y) = -(∑ x ∈ Ω, ∑ y ∈ Ω, flux x y) := by
    calc ∑ x ∈ Ω, ∑ y ∈ Ω, flux x y
        = ∑ y ∈ Ω, ∑ x ∈ Ω, flux x y := Finset.sum_comm
      _ = ∑ y ∈ Ω, ∑ x ∈ Ω, -flux y x := by
          refine Finset.sum_congr rfl fun y _ => Finset.sum_congr rfl fun x _ => ?_
          exact hAntisymm x y
      _ = -(∑ y ∈ Ω, ∑ x ∈ Ω, flux y x) := by
          simp_rw [Finset.sum_neg_distrib]
  linarith

/-- **Discrete Cartan–Stokes Divergence Theorem on Bounded Domains with Boundary**:
    For any finite subset `Ω : Finset Cell` of a cell complex and any antisymmetric face flux,
    the bulk sum of cell divergences equals **purely the boundary flux across `∂Ω`**
    (pairs `(x, y)` with `x ∈ Ω` and `y ∈ Finset.univ \ Ω`). -/
theorem bounded_domain_stokes_identity {Cell : Type*} [Fintype Cell] [DecidableEq Cell]
    (Ω : Finset Cell) (flux : Cell → Cell → ℝ)
    (hAntisymm : ∀ x y : Cell, flux x y = -flux y x) :
    ∑ x ∈ Ω, cellDiv flux x = ∑ x ∈ Ω, ∑ y ∈ Finset.univ \ Ω, flux x y := by
  have hsplit : ∀ x : Cell,
      cellDiv flux x = (∑ y ∈ Finset.univ \ Ω, flux x y) + (∑ y ∈ Ω, flux x y) := by
    intro x
    unfold cellDiv
    exact (Finset.sum_sdiff (Finset.subset_univ Ω)).symm
  simp_rw [hsplit, Finset.sum_add_distrib]
  rw [interior_flux_sum_eq_zero Ω flux hAntisymm, add_zero]

/-- **Compact-Support Palatini Boundary Vanishing**:
    If the variation is compactly supported in `Ω` (zero face flux crossing `∂Ω`),
    the total Palatini divergence sum over `Ω` vanishes identically. -/
theorem compact_support_palatini_boundary_vanishes {Cell : Type*} [Fintype Cell] [DecidableEq Cell]
    (Ω : Finset Cell) (flux : Cell → Cell → ℝ)
    (hAntisymm : ∀ x y : Cell, flux x y = -flux y x)
    (hCompact : ∀ x ∈ Ω, ∀ y ∈ Finset.univ \ Ω, flux x y = 0) :
    ∑ x ∈ Ω, cellDiv flux x = 0 := by
  rw [bounded_domain_stokes_identity Ω flux hAntisymm]
  refine Finset.sum_eq_zero fun x hx => ?_
  exact Finset.sum_eq_zero fun y hy => hCompact x hx y hy

/-! ## Part 2: Genuine `HasDerivAt` 4D Einstein–Hilbert + `Λ` Action Variation on Bounded Complexes -/

/-- **Genuine `HasDerivAt` Variation of the 4D Einstein–Hilbert + `Λ` Action with Boundary**:
    On any finite oriented 4D cell complex `Ω`, combines the non-diagonal 4×4 Jacobi formula
    (`hasDerivAt_lorentz_sqrt_neg_det_fin4`), the non-diagonal Palatini trace decomposition
    (`hasDerivAt_trace_inv_mul_ricci`), and the discrete Cartan–Stokes theorem
    (`bounded_domain_stokes_identity`) to derive the exact bulk + boundary first variation. -/
theorem hasDerivAt_bounded_complex_einstein_hilbert_action
    {Cell : Type*} [Fintype Cell] [DecidableEq Cell]
    (Ω : Finset Cell)
    (g δg : Cell → Matrix (Fin 4) (Fin 4) ℝ)
    (hneg : ∀ x ∈ Ω, (g x).det < 0)
    (Ric_curve : Cell → ℝ → Matrix (Fin 4) (Fin 4) ℝ)
    (δRic : Cell → Matrix (Fin 4) (Fin 4) ℝ)
    (hRic : ∀ x ∈ Ω, ∀ i j : Fin 4, HasDerivAt (fun t : ℝ => Ric_curve x t i j) (δRic x i j) 0)
    (flux : Cell → Cell → ℝ)
    (hAntisymm : ∀ x y : Cell, flux x y = -flux y x)
    (hPalatini : ∀ x ∈ Ω,
      Real.sqrt (-(g x).det) * Matrix.trace ((g x)⁻¹ * δRic x) = cellDiv flux x)
    (Λ : ℝ) :
    HasDerivAt
      (fun t : ℝ => ∑ x ∈ Ω,
        Real.sqrt (-(g x + t • δg x).det) *
          (Matrix.trace ((g x + t • δg x)⁻¹ * Ric_curve x t) - 2 * Λ))
      ((∑ x ∈ Ω,
        Real.sqrt (-(g x).det) *
          Matrix.trace
            ((Ric_curve x 0 - ((1 / 2 : ℝ) * Matrix.trace ((g x)⁻¹ * Ric_curve x 0)) • g x + Λ • g x) *
              (-(g x)⁻¹ * δg x * (g x)⁻¹))) +
       ∑ x ∈ Ω, ∑ y ∈ Finset.univ \ Ω, flux x y)
      0 := by
  have hcell : ∀ x ∈ Ω,
      HasDerivAt
        (fun t : ℝ => Real.sqrt (-(g x + t • δg x).det) *
          (Matrix.trace ((g x + t • δg x)⁻¹ * Ric_curve x t) - 2 * Λ))
        (Real.sqrt (-(g x).det) *
          Matrix.trace
            ((Ric_curve x 0 - ((1 / 2 : ℝ) * Matrix.trace ((g x)⁻¹ * Ric_curve x 0)) • g x + Λ • g x) *
              (-(g x)⁻¹ * δg x * (g x)⁻¹)) +
          cellDiv flux x) 0 := by
    intro x hx
    have hdet_ne : (g x).det ≠ 0 := ne_of_lt (hneg x hx)
    have hvol := hasDerivAt_lorentz_sqrt_neg_det_fin4 (g x) (δg x) (hneg x hx)
    have hR := (hasDerivAt_trace_inv_mul_ricci (g x) (δg x) hdet_ne
      (Ric_curve x) (δRic x) (hRic x hx)).sub_const (2 * Λ)
    have hprod := hvol.mul hR
    have h0_vol : Real.sqrt (-(g x + (0 : ℝ) • δg x).det) = Real.sqrt (-(g x).det) := by simp
    have h0_inv : (g x + (0 : ℝ) • δg x)⁻¹ = (g x)⁻¹ := by simp
    have hginv : g x * (g x)⁻¹ = 1 := Matrix.mul_nonsing_inv (g x) (isUnit_iff_ne_zero.mpr hdet_ne)
    have htr_g : Matrix.trace (g x * (-(g x)⁻¹ * δg x * (g x)⁻¹)) = -Matrix.trace ((g x)⁻¹ * δg x) := by
      have hmul : g x * (-(g x)⁻¹ * δg x * (g x)⁻¹) = -(δg x * (g x)⁻¹) := by
        calc g x * (-(g x)⁻¹ * δg x * (g x)⁻¹)
            = -((g x * (g x)⁻¹) * (δg x * (g x)⁻¹)) := by noncomm_ring
          _ = -(δg x * (g x)⁻¹) := by rw [hginv, Matrix.one_mul]
      rw [hmul, Matrix.trace_neg, Matrix.trace_mul_comm (δg x) (g x)⁻¹]
    have htr_ric : Matrix.trace (Ric_curve x 0 * (-(g x)⁻¹ * δg x * (g x)⁻¹)) =
        Matrix.trace ((-(g x)⁻¹ * δg x * (g x)⁻¹) * Ric_curve x 0) :=
      Matrix.trace_mul_comm _ _
    convert hprod using 1
    rw [h0_vol, h0_inv, ← hPalatini x hx]
    have hlin : Matrix.trace
        ((Ric_curve x 0 - ((1 / 2 : ℝ) * Matrix.trace ((g x)⁻¹ * Ric_curve x 0)) • g x + Λ • g x) *
          (-(g x)⁻¹ * δg x * (g x)⁻¹)) =
        Matrix.trace ((-(g x)⁻¹ * δg x * (g x)⁻¹) * Ric_curve x 0) +
          (1 / 2 : ℝ) * (Matrix.trace ((g x)⁻¹ * Ric_curve x 0) - 2 * Λ) *
            Matrix.trace ((g x)⁻¹ * δg x) := by
      rw [Matrix.add_mul, Matrix.sub_mul, Matrix.trace_add, Matrix.trace_sub,
          Matrix.smul_mul, Matrix.smul_mul, Matrix.trace_smul, Matrix.trace_smul,
          smul_eq_mul, smul_eq_mul, htr_g, htr_ric]
      ring
    rw [hlin]
    ring
  have hsum := HasDerivAt.fun_sum (u := Ω) hcell
  convert hsum using 1
  rw [Finset.sum_add_distrib, bounded_domain_stokes_identity Ω flux hAntisymm]

/-- **Compactly Supported 4D Einstein–Hilbert + `Λ` Action Variation (Zero Boundary Term)**:
    When the Cartan/Palatini flux vanishes across `∂Ω`, the exact `HasDerivAt` first variation
    reduces purely to the bulk Einstein + `Λ` integral over `Ω`. -/
theorem hasDerivAt_compact_support_einstein_hilbert_action
    {Cell : Type*} [Fintype Cell] [DecidableEq Cell]
    (Ω : Finset Cell)
    (g δg : Cell → Matrix (Fin 4) (Fin 4) ℝ)
    (hneg : ∀ x ∈ Ω, (g x).det < 0)
    (Ric_curve : Cell → ℝ → Matrix (Fin 4) (Fin 4) ℝ)
    (δRic : Cell → Matrix (Fin 4) (Fin 4) ℝ)
    (hRic : ∀ x ∈ Ω, ∀ i j : Fin 4, HasDerivAt (fun t : ℝ => Ric_curve x t i j) (δRic x i j) 0)
    (flux : Cell → Cell → ℝ)
    (hAntisymm : ∀ x y : Cell, flux x y = -flux y x)
    (hCompact : ∀ x ∈ Ω, ∀ y ∈ Finset.univ \ Ω, flux x y = 0)
    (hPalatini : ∀ x ∈ Ω,
      Real.sqrt (-(g x).det) * Matrix.trace ((g x)⁻¹ * δRic x) = cellDiv flux x)
    (Λ : ℝ) :
    HasDerivAt
      (fun t : ℝ => ∑ x ∈ Ω,
        Real.sqrt (-(g x + t • δg x).det) *
          (Matrix.trace ((g x + t • δg x)⁻¹ * Ric_curve x t) - 2 * Λ))
      (∑ x ∈ Ω,
        Real.sqrt (-(g x).det) *
          Matrix.trace
            ((Ric_curve x 0 - ((1 / 2 : ℝ) * Matrix.trace ((g x)⁻¹ * Ric_curve x 0)) • g x + Λ • g x) *
              (-(g x)⁻¹ * δg x * (g x)⁻¹)))
      0 := by
  have h := hasDerivAt_bounded_complex_einstein_hilbert_action
    Ω g δg hneg Ric_curve δRic hRic flux hAntisymm hPalatini Λ
  have hbdry : ∑ x ∈ Ω, ∑ y ∈ Finset.univ \ Ω, flux x y = 0 := by
    refine Finset.sum_eq_zero fun x hx => Finset.sum_eq_zero fun y hy => hCompact x hx y hy
  rwa [hbdry, add_zero] at h

/-! ## Part 3: Global-to-Local Stationarity on Bounded Domains ⇔ Full 10-Component Tensor Einstein Equations -/

/-- **Bounded-Domain Stationarity ⇔ Pointwise Full 10-Component Tensor Einstein Equations**:
    Vanishing of the bulk Einstein–Hilbert + `Λ` + matter first variation over `Ω` for all
    symmetric perturbations `δg` supported in `Ω` holds **if and only if** the full 10-component
    tensor Einstein equations `Ric x - (1/2) R₀(x) g(x) + Λ g(x) = κ T(x)` hold at every
    cell `x ∈ Ω`. -/
theorem bounded_complex_stationarity_iff_pointwise_einstein
    {Cell : Type*} [DecidableEq Cell]
    (Ω : Finset Cell)
    (g Ric T : Cell → Matrix (Fin 4) (Fin 4) ℝ)
    (hg_symm : ∀ x ∈ Ω, (g x).IsSymm) (hneg : ∀ x ∈ Ω, (g x).det < 0)
    (hRic_symm : ∀ x ∈ Ω, (Ric x).IsSymm) (hT_symm : ∀ x ∈ Ω, (T x).IsSymm)
    (R0 : Cell → ℝ) (Λ κ : ℝ) :
    (∀ δg : Cell → Matrix (Fin 4) (Fin 4) ℝ,
      (∀ x ∈ Ω, (δg x).IsSymm) →
      (∀ x, x ∉ Ω → δg x = 0) →
      ∑ x ∈ Ω,
        Real.sqrt (-(g x).det) *
          Matrix.trace ((Ric x - ((1 / 2 : ℝ) * R0 x) • g x + Λ • g x - κ • T x) *
            (-(g x)⁻¹ * δg x * (g x)⁻¹)) = 0) ↔
    ∀ x ∈ Ω, Ric x - ((1 / 2 : ℝ) * R0 x) • g x + Λ • g x = κ • T x := by
  constructor
  · intro hstat x hx
    rw [← einstein_hilbert_stationarity_iff_tensor_einstein_fin4 (g x) (Ric x) (T x)
      (hg_symm x hx) (hneg x hx) (hRic_symm x hx) (hT_symm x hx) (R0 x) Λ κ]
    intro δg_x hδg_x
    let δg : Cell → Matrix (Fin 4) (Fin 4) ℝ := fun y => if y = x then δg_x else 0
    have hδg_symm : ∀ y ∈ Ω, (δg y).IsSymm := by
      intro y _
      by_cases hy : y = x
      · simpa [δg, hy] using hδg_x
      · simp [δg, hy, Matrix.IsSymm]
    have hδg_supp : ∀ y, y ∉ Ω → δg y = 0 := by
      intro y hy
      have hne : y ≠ x := fun h => hy (h ▸ hx)
      simp [δg, hne]
    have hzero := hstat δg hδg_symm hδg_supp
    rw [Finset.sum_eq_single x] at hzero
    · simpa [δg] using hzero
    · intro y _ hy
      simp [δg, hy]
    · intro hnot
      exact absurd hx hnot
  · intro heq δg _ _
    refine Finset.sum_eq_zero fun x hx => ?_
    rw [heq x hx, sub_self, Matrix.zero_mul, Matrix.trace_zero, mul_zero]

end D0.GRClosure.DiscretePalatiniCartanVariation
