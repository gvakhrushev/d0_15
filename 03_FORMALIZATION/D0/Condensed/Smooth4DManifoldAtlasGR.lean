import Mathlib.Geometry.Manifold.ChartedSpace
import Mathlib.Analysis.Calculus.FDeriv.Comp
import Mathlib.LinearAlgebra.Matrix.ToLin
import D0.Condensed.RiemannNormalCoordsAndAtlasCovariance
import Mathlib.Tactic

/-!
# Smooth 4D Manifold Atlas (`ChartedSpace`), Transition Jacobian Cocycle & Chart-Independent Global GR

Builds a genuine Mathlib `ChartedSpace (Fin 4 → ℝ) M` smooth 4D manifold atlas layer on top of
`D0.Condensed.RiemannNormalCoordsAndAtlasCovariance` (Round 13), proving:

## Main Results
1. **`fderivToMatrix4_id`** & **`fderivToMatrix4_comp`**:
   Exact functoriality of the 4×4 Jacobian matrix representation `LinearMap.toMatrix'` for
   continuous linear maps `L : (Fin 4 → ℝ) →L[ℝ] (Fin 4 → ℝ)`.
2. **`atlas_transition_jacobian_inverse`**:
   On any Mathlib `ChartedSpace (Fin 4 → ℝ) M`, for any two charts `e₁, e₂ ∈ atlas (Fin 4 → ℝ) M`
   and `x ∈ e₁.source ∩ e₂.source`, differentiable transition maps `e₁.symm ≫ₕ e₂` and
   `e₂.symm ≫ₕ e₁` automatically satisfy `J₂₁ * J₁₂ = 1`, `J₁₂ * J₂₁ = 1`, and `det J₁₂ ≠ 0`
   by the analytic chain rule (`HasFDerivAt.comp` + `HasFDerivAt.congr_of_eventuallyEq`).
3. **`atlas_transition_jacobian_cocycle`**:
   On triple overlaps `x ∈ e₁.source ∩ e₂.source ∩ e₃.source`, the Fréchet Jacobian matrices of
   chart transitions satisfy the exact cocycle identity `J₂₃ * J₁₂ = J₁₃`.
4. **`GlobalTensor02`** & **`global_manifold_einstein_chart_independent`**:
   Defines global `(0,2)`-tensor fields on any `ChartedSpace (Fin 4 → ℝ) M` via the exact
   pullback cocycle `T_{e₂}(x) = pullback02 (J_{e₂→e₁}) (T_{e₁}(x))`, and proves that the 4D
   Einstein field equations `G + Λ • g = κ • T` at `x : M` are strictly independent of the choice
   of atlas chart containing `x` (equivalent to holding in `chartAt (Fin 4 → ℝ) x`).
5. **`global_manifold_volume_density_transform`**:
   Proves the exact chart-transition volume-density law
   `√|det g_{e₂}(x)| = |det J| * √|det g_{e₁}(x)|` with strictly nonzero `|det J| ≠ 0` on every
   overlap of a smooth 4D `ChartedSpace`.

Epistemic scope: `GR_closed=false`. External physical acceptance (`0/16` obligations in
`gr_assembly`) remains open.
-/

namespace D0.Condensed.Smooth4DManifoldAtlasGR

open Matrix Filter Topology Set
open D0.Condensed.RiemannNormalCoordsAndAtlasCovariance

/-- Standard 4D real coordinate Banach space `ℝ⁴ = Fin 4 → ℝ`. -/
abbrev E4 := Fin 4 → ℝ

/-! ## Part 1: 4×4 Fréchet Jacobian Matrix Representation -/

/-- Exact 4×4 matrix representation of a continuous linear map `L : E4 →L[ℝ] E4`. -/
noncomputable def fderivToMatrix4 (L : E4 →L[ℝ] E4) : Matrix (Fin 4) (Fin 4) ℝ :=
  LinearMap.toMatrix' L.toLinearMap

theorem fderivToMatrix4_id :
    fderivToMatrix4 (ContinuousLinearMap.id ℝ E4) = 1 := by
  unfold fderivToMatrix4
  exact LinearMap.toMatrix'_id

theorem fderivToMatrix4_comp (L₂ L₁ : E4 →L[ℝ] E4) :
    fderivToMatrix4 (L₂.comp L₁) = fderivToMatrix4 L₂ * fderivToMatrix4 L₁ := by
  unfold fderivToMatrix4
  exact LinearMap.toMatrix'_comp L₂.toLinearMap L₁.toLinearMap

/-! ## Part 2: Exact Analytic Chain-Rule Inverse & Cocycle Laws on a Mathlib `ChartedSpace E4 M` -/

/-- **Exact Analytic Inverse Law for Smooth Atlas Transition Jacobians**:
    On any Mathlib `ChartedSpace E4 M`, if `x ∈ e₁.source ∩ e₂.source` and the transition maps
    `e₁.symm ≫ₕ e₂` (at `e₁ x`) and `e₂.symm ≫ₕ e₁` (at `e₂ x`) have Fréchet derivatives `L₁₂`
    and `L₂₁`, then their 4×4 Jacobian matrices satisfy `J₂₁ * J₁₂ = 1`, `J₁₂ * J₂₁ = 1`,
    `det J₁₂ ≠ 0`, and `det J₂₁ ≠ 0`. -/
theorem atlas_transition_jacobian_inverse
    {M : Type*} [TopologicalSpace M]
    (e₁ e₂ : OpenPartialHomeomorph M E4) (x : M)
    (hx₁ : x ∈ e₁.source) (hx₂ : x ∈ e₂.source)
    (L₁₂ L₂₁ : E4 →L[ℝ] E4)
    (h₁₂ : HasFDerivAt (e₁.symm.trans e₂) L₁₂ (e₁ x))
    (h₂₁ : HasFDerivAt (e₂.symm.trans e₁) L₂₁ (e₂ x)) :
    let J₁₂ := fderivToMatrix4 L₁₂
    let J₂₁ := fderivToMatrix4 L₂₁
    J₂₁ * J₁₂ = 1 ∧ J₁₂ * J₂₁ = 1 ∧ J₁₂.det ≠ 0 ∧ J₂₁.det ≠ 0 := by
  intro J₁₂ J₂₁
  have hcomp_21_12 : L₂₁.comp L₁₂ = ContinuousLinearMap.id ℝ E4 := by
    have he1_val : (e₁.symm.trans e₂) (e₁ x) = e₂ x := by
      simp [OpenPartialHomeomorph.trans_apply, e₁.left_inv hx₁]
    have hcomp := (he1_val ▸ h₂₁).comp (e₁ x) h₁₂
    -- On the open neighborhood `(e₁.symm.trans e₂).source` of `e₁ x`, `(e₂.symm.trans e₁) ∘ (e₁.symm.trans e₂) = id`
    have hsrc_mem : e₁ x ∈ (e₁.symm.trans e₂).source := by
      simp [e₁.map_source hx₁, e₁.left_inv hx₁, hx₂]
    have hnhds : (e₁.symm.trans e₂).source ∈ 𝓝 (e₁ x) :=
      (e₁.symm.trans e₂).open_source.mem_nhds hsrc_mem
    have hev : ((e₂.symm.trans e₁) ∘ (e₁.symm.trans e₂)) =ᶠ[𝓝 (e₁ x)] id := by
      filter_upwards [hnhds] with y hy
      simp only [OpenPartialHomeomorph.trans_source, mem_inter_iff, mem_preimage] at hy
      rcases hy with ⟨hy1, hy2⟩
      simp only [Function.comp_apply, OpenPartialHomeomorph.trans_apply, id_eq]
      rw [e₂.left_inv hy2, e₁.right_inv hy1]
    have hid : HasFDerivAt ((e₂.symm.trans e₁) ∘ (e₁.symm.trans e₂))
        (ContinuousLinearMap.id ℝ E4) (e₁ x) :=
      (hasFDerivAt_id (e₁ x)).congr_of_eventuallyEq hev
    exact hcomp.unique hid
  have hcomp_12_21 : L₁₂.comp L₂₁ = ContinuousLinearMap.id ℝ E4 := by
    have he2_val : (e₂.symm.trans e₁) (e₂ x) = e₁ x := by
      simp [OpenPartialHomeomorph.trans_apply, e₂.left_inv hx₂]
    have hcomp := (he2_val ▸ h₁₂).comp (e₂ x) h₂₁
    have hsrc_mem : e₂ x ∈ (e₂.symm.trans e₁).source := by
      simp [e₂.map_source hx₂, e₂.left_inv hx₂, hx₁]
    have hnhds : (e₂.symm.trans e₁).source ∈ 𝓝 (e₂ x) :=
      (e₂.symm.trans e₁).open_source.mem_nhds hsrc_mem
    have hev : ((e₁.symm.trans e₂) ∘ (e₂.symm.trans e₁)) =ᶠ[𝓝 (e₂ x)] id := by
      filter_upwards [hnhds] with y hy
      simp only [OpenPartialHomeomorph.trans_source, mem_inter_iff, mem_preimage] at hy
      rcases hy with ⟨hy2, hy1⟩
      simp only [Function.comp_apply, OpenPartialHomeomorph.trans_apply, id_eq]
      rw [e₁.left_inv hy1, e₂.right_inv hy2]
    have hid : HasFDerivAt ((e₁.symm.trans e₂) ∘ (e₂.symm.trans e₁))
        (ContinuousLinearMap.id ℝ E4) (e₂ x) :=
      (hasFDerivAt_id (e₂ x)).congr_of_eventuallyEq hev
    exact hcomp.unique hid
  have hm1 : J₂₁ * J₁₂ = 1 := by
    dsimp only [J₁₂, J₂₁]
    rw [← fderivToMatrix4_comp, hcomp_21_12, fderivToMatrix4_id]
  have hm2 : J₁₂ * J₂₁ = 1 := by
    dsimp only [J₁₂, J₂₁]
    rw [← fderivToMatrix4_comp, hcomp_12_21, fderivToMatrix4_id]
  have hdet_prod : J₂₁.det * J₁₂.det = 1 := by
    rw [← Matrix.det_mul, hm1, Matrix.det_one]
  refine ⟨hm1, hm2, ?_, ?_⟩
  · intro h0; rw [h0, mul_zero] at hdet_prod; norm_num at hdet_prod
  · intro h0; rw [h0, zero_mul] at hdet_prod; norm_num at hdet_prod

/-- **Exact Analytic Cocycle Law for Triple Atlas Overlaps**:
    On any triple overlap `x ∈ e₁.source ∩ e₂.source ∩ e₃.source`, the Fréchet Jacobian matrices
    satisfy `J₂₃ * J₁₂ = J₁₃`. -/
theorem atlas_transition_jacobian_cocycle
    {M : Type*} [TopologicalSpace M]
    (e₁ e₂ e₃ : OpenPartialHomeomorph M E4) (x : M)
    (hx₁ : x ∈ e₁.source) (hx₂ : x ∈ e₂.source) (hx₃ : x ∈ e₃.source)
    (L₁₂ L₂₃ L₁₃ : E4 →L[ℝ] E4)
    (h₁₂ : HasFDerivAt (e₁.symm.trans e₂) L₁₂ (e₁ x))
    (h₂₃ : HasFDerivAt (e₂.symm.trans e₃) L₂₃ (e₂ x))
    (h₁₃ : HasFDerivAt (e₁.symm.trans e₃) L₁₃ (e₁ x)) :
    fderivToMatrix4 L₂₃ * fderivToMatrix4 L₁₂ = fderivToMatrix4 L₁₃ := by
  have he1_val : (e₁.symm.trans e₂) (e₁ x) = e₂ x := by
    simp [OpenPartialHomeomorph.trans_apply, e₁.left_inv hx₁]
  have hcomp := (he1_val ▸ h₂₃).comp (e₁ x) h₁₂
  let U : Set E4 := (e₁.symm.trans e₂).source ∩ (e₁.symm.trans e₃).source
  have hU_open : IsOpen U :=
    (e₁.symm.trans e₂).open_source.inter (e₁.symm.trans e₃).open_source
  have hU_mem : e₁ x ∈ U := by
    simp [U, e₁.map_source hx₁, e₁.left_inv hx₁, hx₂, hx₃]
  have hev : ((e₂.symm.trans e₃) ∘ (e₁.symm.trans e₂)) =ᶠ[𝓝 (e₁ x)] (e₁.symm.trans e₃) := by
    filter_upwards [hU_open.mem_nhds hU_mem] with y hy
    rcases hy with ⟨hy12, hy13⟩
    simp only [OpenPartialHomeomorph.trans_source, mem_inter_iff, mem_preimage] at hy12 hy13
    simp only [Function.comp_apply, OpenPartialHomeomorph.trans_apply]
    rw [e₂.left_inv hy12.2]
  have hcomp' : HasFDerivAt ((e₂.symm.trans e₃) ∘ (e₁.symm.trans e₂)) L₁₃ (e₁ x) :=
    h₁₃.congr_of_eventuallyEq hev
  have hL : L₂₃.comp L₁₂ = L₁₃ := hcomp.unique hcomp'
  rw [← fderivToMatrix4_comp, hL]

/-! ## Part 3: Global `(0,2)`-Tensor Fields & Chart-Independent 4D Einstein Equations on `ChartedSpace E4 M` -/

/-- A global `(0,2)`-tensor field on a Mathlib `ChartedSpace E4 M`, represented in each atlas chart
    by a 4×4 matrix field `localComp e x` obeying the exact pullback transition law on every
    differentiable chart overlap. -/
structure GlobalTensor02 (M : Type*) [TopologicalSpace M] [ChartedSpace E4 M] where
  localComp : OpenPartialHomeomorph M E4 → M → Matrix (Fin 4) (Fin 4) ℝ
  transform :
    ∀ {e₁ e₂ : OpenPartialHomeomorph M E4},
      e₁ ∈ atlas E4 M → e₂ ∈ atlas E4 M →
      ∀ {x : M}, x ∈ e₁.source → x ∈ e₂.source →
      ∀ {L₂₁ : E4 →L[ℝ] E4}, HasFDerivAt (e₂.symm.trans e₁) L₂₁ (e₂ x) →
      localComp e₂ x = pullback02 (fderivToMatrix4 L₂₁) (localComp e₁ x)

/-- **Chart-Independence of the Global 4D Einstein Field Equations on a Smooth `ChartedSpace E4 M`**:
    For any global `(0,2)`-tensor fields `G, g, T` on `M` and any two atlas charts `e₁, e₂`
    containing `x` with differentiable transition maps at `x`:
    `G_{e₁}(x) + Λ g_{e₁}(x) = κ T_{e₁}(x) ↔ G_{e₂}(x) + Λ g_{e₂}(x) = κ T_{e₂}(x)`. -/
theorem global_manifold_einstein_chart_independent
    {M : Type*} [TopologicalSpace M] [ChartedSpace E4 M]
    (G g T : GlobalTensor02 M) (Λ κ : ℝ)
    {e₁ e₂ : OpenPartialHomeomorph M E4}
    (he₁ : e₁ ∈ atlas E4 M) (he₂ : e₂ ∈ atlas E4 M)
    {x : M} (hx₁ : x ∈ e₁.source) (hx₂ : x ∈ e₂.source)
    {L₁₂ L₂₁ : E4 →L[ℝ] E4}
    (h₁₂ : HasFDerivAt (e₁.symm.trans e₂) L₁₂ (e₁ x))
    (h₂₁ : HasFDerivAt (e₂.symm.trans e₁) L₂₁ (e₂ x)) :
    G.localComp e₁ x + Λ • g.localComp e₁ x = κ • T.localComp e₁ x ↔
      G.localComp e₂ x + Λ • g.localComp e₂ x = κ • T.localComp e₂ x := by
  have ⟨hinv, _, _, _⟩ := atlas_transition_jacobian_inverse e₁ e₂ x hx₁ hx₂ L₁₂ L₂₁ h₁₂ h₂₁
  rw [G.transform he₁ he₂ hx₁ hx₂ h₂₁,
      g.transform he₁ he₂ hx₁ hx₂ h₂₁,
      T.transform he₁ he₂ hx₁ hx₂ h₂₁]
  exact einstein_equation_atlas_covariance
    (fderivToMatrix4 L₂₁) (fderivToMatrix4 L₁₂)
    (G.localComp e₁ x) (g.localComp e₁ x) (T.localComp e₁ x) Λ κ hinv

/-- **Global Volume-Density Transformation on a Smooth `ChartedSpace E4 M`**:
    On any differentiable chart overlap containing `x`, the local volume density transforms by
    `√|det g_{e₂}(x)| = |det J₂₁| * √|det g_{e₁}(x)|` with strictly positive Jacobian factor
    `0 < |det J₂₁|`. -/
theorem global_manifold_volume_density_transform
    {M : Type*} [TopologicalSpace M] [ChartedSpace E4 M]
    (g : GlobalTensor02 M)
    {e₁ e₂ : OpenPartialHomeomorph M E4}
    (he₁ : e₁ ∈ atlas E4 M) (he₂ : e₂ ∈ atlas E4 M)
    {x : M} (hx₁ : x ∈ e₁.source) (hx₂ : x ∈ e₂.source)
    {L₁₂ L₂₁ : E4 →L[ℝ] E4}
    (h₁₂ : HasFDerivAt (e₁.symm.trans e₂) L₁₂ (e₁ x))
    (h₂₁ : HasFDerivAt (e₂.symm.trans e₁) L₂₁ (e₂ x)) :
    Real.sqrt |(g.localComp e₂ x).det| =
      |(fderivToMatrix4 L₂₁).det| * Real.sqrt |(g.localComp e₁ x).det| ∧
    0 < |(fderivToMatrix4 L₂₁).det| := by
  have ⟨_, _, _, hdet21⟩ := atlas_transition_jacobian_inverse e₁ e₂ x hx₁ hx₂ L₁₂ L₂₁ h₁₂ h₂₁
  rw [g.transform he₁ he₂ hx₁ hx₂ h₂₁]
  exact ⟨(volume_element_atlas_invariance (fderivToMatrix4 L₂₁) (g.localComp e₁ x)).2,
    abs_pos.mpr hdet21⟩

/-- Concrete non-vacuous instantiation on `M = E4 = Fin 4 → ℝ` with Mathlib's canonical
    `ChartedSpace E4 E4`: every constant 4×4 matrix defines a valid `GlobalTensor02 E4`. -/
def constGlobalTensor02 (A : Matrix (Fin 4) (Fin 4) ℝ) : GlobalTensor02 E4 where
  localComp := fun _ _ => A
  transform := by
    intro e₁ e₂ he₁ he₂ x _ _ L₂₁ h₂₁
    have he1_eq : e₁ = OpenPartialHomeomorph.refl E4 := by simpa [atlas] using he₁
    have he2_eq : e₂ = OpenPartialHomeomorph.refl E4 := by simpa [atlas] using he₂
    subst he1_eq; subst he2_eq
    have hid : HasFDerivAt ((OpenPartialHomeomorph.refl E4).symm.trans (OpenPartialHomeomorph.refl E4))
        (ContinuousLinearMap.id ℝ E4) x := by
      simpa using (hasFDerivAt_id (𝕜 := ℝ) x)
    have hL : L₂₁ = ContinuousLinearMap.id ℝ E4 := h₂₁.unique hid
    rw [hL, fderivToMatrix4_id]
    unfold pullback02
    simp

end D0.Condensed.Smooth4DManifoldAtlasGR
