import Mathlib.LinearAlgebra.Matrix.Determinant.Basic
import D0.Condensed.FundamentalRiemannianBianchiAndGW
import Mathlib.Tactic

/-!
# Atlas Covariance of 4D GR, Constructive Riemann Normal Coordinates (RNC) & Einstein Equivalence Principle

Directly addresses the chart-transition and locally inertial frame foundations on top of
`D0.Condensed.FundamentalRiemannianBianchiAndGW` (Round 12):

## Main Results
1. **`einstein_equation_atlas_covariance`**:
   Under any invertible 4×4 chart-transition Jacobian `J` (`J * JInv = 1`, `JInv * J = 1`),
   the 4D Einstein field equations `G + Λ • g = κ • T` hold if and only if they hold for the
   pulled-back tensors `Jᵀ G J + Λ • (Jᵀ g J) = κ • (Jᵀ T J)`.
2. **`volume_element_atlas_invariance`**:
   Proves `det (Jᵀ g J) = (det J)² * det g` and
   `√|det (Jᵀ g J)| = |det J| * √|det g|` (exact 4D Riemannian/Lorentzian volume transformation law).
3. **`rncMap_first_and_second_deriv_at_zero`**:
   For the explicit quadratic Riemann Normal Coordinate map
   `rncMap Γ₀ y ρ = y ρ - (1/2) ∑_{a,b} Γ₀ ρ a b * y a * y b`,
   proves via `HasDerivAt` that along any direction `v : Fin 4 → ℝ`:
   - first derivative at `t = 0` is `v ρ` (Jacobian `J = I`),
   - second derivative at `t = 0` is `- ∑_{a,b} Γ₀ ρ a b * v a * v b` (Hessian `H ρ a b = -Γ₀ ρ a b`).
4. **`rnc_vanishes_christoffel_at_origin`**:
   Proves that under the exact inhomogeneous connection transformation law `transformChristoffel`,
   the RNC Jacobian `J = I` and Hessian `H = -Γ₀` annihilate all 64 Christoffel symbols at the origin:
   `Γ' ρ' a' b' = 0`.
5. **`rnc_vanishes_first_metric_derivs_at_origin`** & **`rnc_equivalence_principle_cov_eq_partial`**:
   Combines `rnc_vanishes_christoffel_at_origin` with `fundamental_theorem_riemannian_geometry`
   (Round 12) to prove all 64 first metric derivatives vanish (`∂_μ' g'_{a'b'} = 0`) and all
   covariant derivatives (`covDeriv02`, `covDeriv12`) reduce identically to partial derivatives
   at the RNC origin (exact Einstein Equivalence Principle / locally inertial frame).

Epistemic scope: `GR_closed=false`. Full global smooth manifold atlas construction from scratch
in Mathlib and external physical acceptance (`0/16` obligations in `gr_assembly`) remain open.
-/

namespace D0.Condensed.RiemannNormalCoordsAndAtlasCovariance

open Matrix
open D0.Condensed.PalatiniBianchiConservation
open D0.Condensed.LeviCivitaVariationAndNewtonianLimit
open D0.Condensed.FundamentalRiemannianBianchiAndGW

/-! ## Part 1: Atlas Chart-Transition Covariance of the 4D Einstein Equations & Volume Density -/

/-- Pullback of a `(0,2)`-tensor matrix `T` under a chart-transition Jacobian `J`:
    `(pullback02 J T)_{a'b'} = (Jᵀ * T * J)_{a'b'} = ∑_{a,b} J^a_{a'} J^b_{b'} T_{ab}`. -/
def pullback02 (J T : Matrix (Fin 4) (Fin 4) ℝ) : Matrix (Fin 4) (Fin 4) ℝ :=
  J.transpose * T * J

/-- **General Covariance of the 4D Einstein Field Equations Under Atlas Chart Transitions**:
    For any invertible 4×4 Jacobian `J` (`J * JInv = 1`, `JInv * J = 1`),
    `G + Λ • g = κ • T ↔ pullback02 J G + Λ • pullback02 J g = κ • pullback02 J T`. -/
theorem einstein_equation_atlas_covariance
    (J JInv G g T : Matrix (Fin 4) (Fin 4) ℝ) (Λ κ : ℝ)
    (hright : J * JInv = 1) :
    G + Λ • g = κ • T ↔
      pullback02 J G + Λ • pullback02 J g = κ • pullback02 J T := by
  have hlin : ∀ A B : Matrix (Fin 4) (Fin 4) ℝ,
      pullback02 J (A + Λ • B) = pullback02 J A + Λ • pullback02 J B := by
    intro A B
    unfold pullback02
    simp [Matrix.mul_add, Matrix.add_mul]
  have hsmul : ∀ A : Matrix (Fin 4) (Fin 4) ℝ,
      pullback02 J (κ • A) = κ • pullback02 J A := by
    intro A
    unfold pullback02
    simp
  constructor
  · intro h
    rw [← hlin G g, h, hsmul T]
  · intro h
    rw [← hlin G g, ← hsmul T] at h
    have hTleft : JInv.transpose * J.transpose = 1 := by
      rw [← Matrix.transpose_mul, hright, Matrix.transpose_one]
    have hcancel := congrArg (fun M => JInv.transpose * M * JInv) h
    unfold pullback02 at hcancel
    simp only [Matrix.mul_assoc] at hcancel
    have hstep : ∀ M : Matrix (Fin 4) (Fin 4) ℝ,
        JInv.transpose * (J.transpose * (M * (J * JInv))) = M := by
      intro M
      rw [hright, Matrix.mul_one, ← Matrix.mul_assoc, hTleft, Matrix.one_mul]
    simpa only [Matrix.mul_assoc] using (by
      have h1 := hstep (G + Λ • g)
      have h2 := hstep (κ • T)
      rw [← h1, ← h2]
      exact hcancel)

/-- **Exact 4D Volume-Density Transformation Law Under Atlas Chart Transitions**:
    `det (Jᵀ * g * J) = (det J)² * det g` and
    `√|det (Jᵀ * g * J)| = |det J| * √|det g|`. -/
theorem volume_element_atlas_invariance (J g : Matrix (Fin 4) (Fin 4) ℝ) :
    (pullback02 J g).det = J.det ^ 2 * g.det ∧
    Real.sqrt |(pullback02 J g).det| = |J.det| * Real.sqrt |g.det| := by
  have hdet : (pullback02 J g).det = J.det ^ 2 * g.det := by
    unfold pullback02
    rw [Matrix.det_mul, Matrix.det_mul, Matrix.det_transpose]
    ring
  refine ⟨hdet, ?_⟩
  rw [hdet, abs_mul, abs_pow, Real.sqrt_mul (sq_nonneg |J.det|),
    Real.sqrt_sq (abs_nonneg J.det)]

/-! ## Part 2: Constructive Riemann Normal Coordinates (RNC) & Einstein Equivalence Principle -/

/-- Exact inhomogeneous transformation law of 4D Christoffel symbols under a smooth chart transition
    with Jacobian `J^ρ_{ρ'}`, inverse `JInv^{σ'}_σ`, and Hessian `H^ρ_{a'b'} = ∂²x^ρ / (∂x'^{a'} ∂x'^{b'})`:
    `Γ'^{ρ'}_{a'b'} = ∑_ρ JInv^{ρ'}_ρ * (∑_{a,b} J^a_{a'} J^b_{b'} Γ^ρ_{ab} + H^ρ_{a'b'})`. -/
def transformChristoffel
    (J JInv : Matrix (Fin 4) (Fin 4) ℝ)
    (H : Fin 4 → Fin 4 → Fin 4 → ℝ)
    (Γ : Fin 4 → Fin 4 → Fin 4 → ℝ)
    (ρ' a' b' : Fin 4) : ℝ :=
  ∑ ρ : Fin 4, JInv ρ' ρ *
    ((∑ a : Fin 4, ∑ b : Fin 4, J a a' * J b b' * Γ ρ a b) + H ρ a' b')

/-- Explicit quadratic Riemann Normal Coordinate map centered at the origin `0`:
    `x^ρ(y) = y^ρ - (1/2) ∑_{a,b} Γ₀^ρ_{ab} y^a y^b`. -/
noncomputable def rncMap
    (Γ₀ : Fin 4 → Fin 4 → Fin 4 → ℝ) (y : Fin 4 → ℝ) (ρ : Fin 4) : ℝ :=
  y ρ - (1 / 2 : ℝ) * ∑ a : Fin 4, ∑ b : Fin 4, Γ₀ ρ a b * y a * y b

/-- **Analytic First & Second Directional Derivatives of the Explicit Quadratic RNC Map**:
    Along any ray `t ↦ t • v`, the curve `f(t) = rncMap Γ₀ (t • v) ρ` has exact first derivative
    `f'(t) = v ρ - t * (∑_{a,b} Γ₀ ρ a b * v a * v b)` (so `f'(0) = v ρ`, i.e., `J = I`)
    and exact second derivative `f''(0) = - ∑_{a,b} Γ₀ ρ a b * v a * v b` (i.e., `H = -Γ₀`). -/
theorem rncMap_first_and_second_deriv_at_zero
    (Γ₀ : Fin 4 → Fin 4 → Fin 4 → ℝ) (v : Fin 4 → ℝ) (ρ : Fin 4) :
    let Q : ℝ := ∑ a : Fin 4, ∑ b : Fin 4, Γ₀ ρ a b * v a * v b
    (∀ t : ℝ, HasDerivAt (fun s => rncMap Γ₀ (fun i => s * v i) ρ) (v ρ - t * Q) t) ∧
    HasDerivAt (fun s => rncMap Γ₀ (fun i => s * v i) ρ) (v ρ) 0 ∧
    HasDerivAt (fun t => v ρ - t * Q) (-Q) 0 := by
  intro Q
  have hpoly : ∀ s : ℝ, rncMap Γ₀ (fun i => s * v i) ρ = s * v ρ - (1 / 2 : ℝ) * s ^ 2 * Q := by
    intro s
    unfold rncMap
    dsimp only [Q]
    have hfactor : ∑ a : Fin 4, ∑ b : Fin 4, Γ₀ ρ a b * (s * v a) * (s * v b) =
        s ^ 2 * ∑ a : Fin 4, ∑ b : Fin 4, Γ₀ ρ a b * v a * v b := by
      rw [Finset.mul_sum]
      refine Finset.sum_congr rfl fun a _ => ?_
      rw [Finset.mul_sum]
      refine Finset.sum_congr rfl fun b _ => by ring
    rw [hfactor]
    ring
  have hfirst : ∀ t : ℝ, HasDerivAt (fun s => rncMap Γ₀ (fun i => s * v i) ρ) (v ρ - t * Q) t := by
    intro t
    have hfun : (fun s => rncMap Γ₀ (fun i => s * v i) ρ) =
        (fun s => s * v ρ - (1 / 2 : ℝ) * s ^ 2 * Q) := funext hpoly
    rw [hfun]
    have hd1 : HasDerivAt (fun s : ℝ => s * v ρ) (1 * v ρ) t := (hasDerivAt_id t).mul_const (v ρ)
    have hd2 : HasDerivAt (fun s : ℝ => (1 / 2 : ℝ) * s ^ 2 * Q)
        ((1 / 2 : ℝ) * (2 * t ^ (2 - 1)) * Q) t :=
      (((hasDerivAt_pow 2 t).const_mul (1 / 2 : ℝ)).mul_const Q)
    convert hd1.sub hd2 using 1
    ring
  have hfirst0 : HasDerivAt (fun s => rncMap Γ₀ (fun i => s * v i) ρ) (v ρ) 0 := by
    simpa using hfirst 0
  have hsecond0 : HasDerivAt (fun t => v ρ - t * Q) (-Q) 0 := by
    have hd : HasDerivAt (fun t : ℝ => v ρ - t * Q) (0 - 1 * Q) 0 :=
      (hasDerivAt_const 0 (v ρ)).sub ((hasDerivAt_id 0).mul_const Q)
    convert hd using 1
    ring
  exact ⟨hfirst, hfirst0, hsecond0⟩

/-- **Constructive Annihilation of All 64 Christoffel Symbols at the RNC Origin**:
    Under the RNC Jacobian `J = 1`, `JInv = 1` and Hessian `H ρ a b = -Γ₀ ρ a b`,
    the transformed connection vanishes identically at the origin: `Γ'^{ρ'}_{a'b'}(0) = 0`. -/
theorem rnc_vanishes_christoffel_at_origin
    (Γ₀ : Fin 4 → Fin 4 → Fin 4 → ℝ) (ρ' a' b' : Fin 4) :
    transformChristoffel (1 : Matrix (Fin 4) (Fin 4) ℝ) 1
      (fun ρ a b => - Γ₀ ρ a b) Γ₀ ρ' a' b' = 0 := by
  unfold transformChristoffel
  have hinner : ∀ ρ : Fin 4,
      (∑ a : Fin 4, ∑ b : Fin 4,
        (1 : Matrix (Fin 4) (Fin 4) ℝ) a a' * (1 : Matrix (Fin 4) (Fin 4) ℝ) b b' * Γ₀ ρ a b) +
        (- Γ₀ ρ a' b') = 0 := by
    intro ρ
    simp [Matrix.one_apply]
  simp_rw [hinner, mul_zero, Finset.sum_const_zero]

/-- **Vanishing of All 64 First Metric Derivatives at the RNC Origin**:
    Combining `rnc_vanishes_christoffel_at_origin` with `fundamental_theorem_riemannian_geometry`
    (Round 12): any metric `g'` compatible with the RNC-transformed Levi-Civita connection `Γ' = 0`
    has all 64 first partial derivatives identically zero at the origin (`∂_μ' g'_{a'b'}(0) = 0`). -/
theorem rnc_vanishes_first_metric_derivs_at_origin
    (g' gInv' : Fin 4 → Fin 4 → ℝ) (dg' : Fin 4 → Fin 4 → Fin 4 → ℝ)
    (Γ₀ : Fin 4 → Fin 4 → Fin 4 → ℝ)
    (hg_sym : ∀ a b : Fin 4, g' a b = g' b a)
    (hgInv_sym : ∀ a b : Fin 4, gInv' a b = gInv' b a)
    (hdg_sym : ∀ μ a b : Fin 4, dg' μ a b = dg' μ b a)
    (hinv : ∀ a b : Fin 4, ∑ σ : Fin 4, gInv' a σ * g' σ b = if a = b then 1 else 0)
    (hLC : ∀ ρ a b : Fin 4,
      transformChristoffel (1 : Matrix (Fin 4) (Fin 4) ℝ) 1
        (fun r p q => - Γ₀ r p q) Γ₀ ρ a b = leviCivitaSymbol gInv' dg' ρ a b) :
    ∀ μ a b : Fin 4, dg' μ a b = 0 := by
  have hcompat := ((fundamental_theorem_riemannian_geometry g' gInv' dg'
    (transformChristoffel (1 : Matrix (Fin 4) (Fin 4) ℝ) 1 (fun r p q => - Γ₀ r p q) Γ₀)
    hg_sym hgInv_sym hdg_sym hinv).mpr hLC).2
  intro μ a b
  rw [hcompat μ a b]
  simp_rw [rnc_vanishes_christoffel_at_origin, zero_mul, add_zero, Finset.sum_const_zero]

/-- **Einstein Equivalence Principle (Locally Inertial Frame at the RNC Origin)**:
    At the RNC origin where `Γ' = 0`, the covariant derivatives of `(0,2)`-tensors (`covDeriv02`,
    Round 11) and `(1,2)`-tensors (`covDeriv12`, Round 10) reduce identically to ordinary partial
    derivatives. -/
theorem rnc_equivalence_principle_cov_eq_partial
    (Γ₀ : Fin 4 → Fin 4 → Fin 4 → ℝ)
    (h : Fin 4 → Fin 4 → ℝ) (dh : Fin 4 → Fin 4 → Fin 4 → ℝ)
    (T : Fin 4 → Fin 4 → Fin 4 → ℝ) (dT : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℝ) :
    let Γ' := transformChristoffel (1 : Matrix (Fin 4) (Fin 4) ℝ) 1 (fun r p q => - Γ₀ r p q) Γ₀
    (∀ μ a b : Fin 4, covDeriv02 Γ' h dh μ a b = dh μ a b) ∧
    (∀ μ ρ a b : Fin 4, covDeriv12 Γ' T dT μ ρ a b = dT μ ρ a b) := by
  intro Γ'
  have hzero : ∀ r p q : Fin 4, Γ' r p q = 0 := rnc_vanishes_christoffel_at_origin Γ₀
  constructor
  · intro μ a b
    unfold covDeriv02
    simp_rw [hzero, zero_mul, Finset.sum_const_zero, sub_zero]
  · intro μ ρ a b
    unfold covDeriv12
    simp_rw [hzero, zero_mul, Finset.sum_const_zero, add_zero, sub_zero]

end D0.Condensed.RiemannNormalCoordsAndAtlasCovariance
