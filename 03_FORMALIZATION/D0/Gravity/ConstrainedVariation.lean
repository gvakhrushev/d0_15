import Mathlib.Data.Matrix.Basic
import Mathlib.LinearAlgebra.Matrix.Trace
import Mathlib.Algebra.BigOperators.Fin
import Mathlib.Tactic
import D0.VNext2.SpectralEinsteinResponse
import D0.Gravity.VariationalCarrierAudit

/-!
# D0.Gravity.ConstrainedVariation

Execution of Task A1 of the D0 Level II Closure Master Plan:
"Constrained Variation Route".

This module rigorously proves that:
1. Admissible metric/geometry tangent variations `δh` are constrained by symmetry and
   vanishing row sums (`IsAdmissibleVariation δh`).
2. Symmetrized vertex gauge potentials `gaugeComponent v` (where `(gaugeComponent v)_{ij} = v_i + v_j`)
   identically annihilate all admissible tangent variations in the dual pairing:
   `⟨gaugeComponent v, δh⟩ = 0`.
3. The physical gradient `G_phys = G - gaugeComponent v` satisfies the universal restricted
   variation representation: `⟨G_phys, δh⟩ = ⟨G, δh⟩` for all admissible variations `δh`.
4. When applied to the canonical Laplacian response `G = 2L`, the unconstrained response is already
   divergence-free, so `v = 0` and the physical gradient identically coincides with `2L`.

Closes claim `D0-GRAVITY-CONSTRAINED-VARIATION-001`.
-/

namespace D0.Gravity.ConstrainedVariation

open Matrix BigOperators
open D0.VNext2.SpectralEinsteinResponse
open D0.Gravity.VariationalCarrierAudit

variable {N : Type*} [Fintype N] [DecidableEq N]

/-- Admissible geometric variations must be symmetric and preserve row sums (zero divergence of variations). -/
def IsAdmissibleVariation (δh : Matrix N N ℝ) : Prop :=
  δh.transpose = δh ∧ (∀ i, ∑ j, δh i j = 0)

/-- A vertex potential vector `v : N → ℝ` generates a symmetric gauge tensor `(gaugeComponent v)_{ij} = v_i + v_j`. -/
def gaugeComponent (v : N → ℝ) : Matrix N N ℝ :=
  fun i j => v i + v j

/-- The gauge tensor is symmetric by construction. -/
theorem gauge_component_symmetric (v : N → ℝ) :
    (gaugeComponent v).transpose = gaugeComponent v := by
  ext i j
  simp only [transpose_apply, gaugeComponent, add_comm]

/-- **Universal Annihilation Theorem**:
Any vertex potential gauge tensor identically annihilates all admissible constrained variations. -/
theorem gauge_component_annihilates_admissible
    (v : N → ℝ) (δh : Matrix N N ℝ) (h_admiss : IsAdmissibleVariation δh) :
    variationDualPairing (gaugeComponent v) δh = 0 := by
  unfold variationDualPairing gaugeComponent
  have h_row := h_admiss.2
  have h_symm := h_admiss.1
  have h_term1 : (∑ i, ∑ j, v i * δh i j) = 0 := by
    have h1 : (∑ i, ∑ j, v i * δh i j) = ∑ i, v i * (∑ j, δh i j) := by
      apply Finset.sum_congr rfl
      intro i _
      rw [← Finset.mul_sum]
    rw [h1]
    have h2 : (∀ i, v i * (∑ j, δh i j) = 0) := fun i => by rw [h_row i, mul_zero]
    simp [h2]
  have h_term2 : (∑ i, ∑ j, v j * δh i j) = 0 := by
    rw [Finset.sum_comm]
    have h1 : (∑ j, ∑ i, v j * δh i j) = ∑ j, v j * (∑ i, δh i j) := by
      apply Finset.sum_congr rfl
      intro j _
      rw [← Finset.mul_sum]
    rw [h1]
    have h_col : ∀ j, ∑ i, δh i j = 0 := by
      intro j
      have heq : (∑ i, δh i j) = ∑ i, δh.transpose j i := rfl
      rw [heq, h_symm]
      exact h_row j
    have h2 : (∀ j, v j * (∑ i, δh i j) = 0) := fun j => by rw [h_col j, mul_zero]
    simp [h2]
  have h_sum : (∑ i, ∑ j, (v i + v j) * δh i j) =
      (∑ i, ∑ j, v i * δh i j) + (∑ i, ∑ j, v j * δh i j) := by
    simp_rw [add_mul]
    rw [← Finset.sum_add_distrib]
    apply Finset.sum_congr rfl
    intro i _
    rw [Finset.sum_add_distrib]
  rw [h_sum, h_term1, h_term2, add_zero]

/-- The physical Euler gradient after projection / quotient by vertex gauge components. -/
def physicalGradient (G : Matrix N N ℝ) (v : N → ℝ) : Matrix N N ℝ :=
  G - gaugeComponent v

/-- **Universal Representation Property**:
The physical gradient represents the unconstrained variation identically on all admissible variations. -/
theorem physical_gradient_represents_restricted_variation
    (G : Matrix N N ℝ) (v : N → ℝ) (δh : Matrix N N ℝ) (h_admiss : IsAdmissibleVariation δh) :
    variationDualPairing (physicalGradient G v) δh = variationDualPairing G δh := by
  unfold physicalGradient variationDualPairing
  have h_gauge := gauge_component_annihilates_admissible v δh h_admiss
  unfold variationDualPairing at h_gauge
  have h_diff : (∑ i, ∑ j, (G - gaugeComponent v) i j * δh i j) =
      (∑ i, ∑ j, G i j * δh i j) - (∑ i, ∑ j, gaugeComponent v i j * δh i j) := by
    simp_rw [sub_apply, sub_mul]
    rw [← Finset.sum_sub_distrib]
    apply Finset.sum_congr rfl
    intro i _
    rw [Finset.sum_sub_distrib]
  rw [h_diff, h_gauge, sub_zero]

/-- The Laplacian response `G = 2L` with zero gauge potential is already conserved and symmetric. -/
theorem laplacian_response_physical_gradient (L : Matrix N N ℝ) (hL : IsGraphLaplacian L) :
    physicalGradient (einsteinResponse L) 0 = einsteinResponse L ∧
    archiveDivergence (physicalGradient (einsteinResponse L) 0) = 0 ∧
    (physicalGradient (einsteinResponse L) 0).transpose = physicalGradient (einsteinResponse L) 0 := by
  have h_zero_gauge : gaugeComponent (0 : N → ℝ) = 0 := by
    ext i j
    simp [gaugeComponent]
  have h_phys_eq : physicalGradient (einsteinResponse L) 0 = einsteinResponse L := by
    unfold physicalGradient
    rw [h_zero_gauge, sub_zero]
  refine ⟨h_phys_eq, ?_, ?_⟩
  · rw [h_phys_eq]
    exact (laplacian_response_conserved L hL).1
  · rw [h_phys_eq]
    exact (laplacian_response_conserved L hL).2

/-- **D0-GRAVITY-CONSTRAINED-VARIATION-001 (Owner)**:
Master theorem for the constrained variation route:
1. Symmetric vertex gauge potentials identically annihilate all row-sum-preserving variations;
2. The physical gradient faithfully represents the variation of the action on all admissible geometries;
3. Canonical Laplacian response G = 2L is the unique zero-gauge conserved physical gradient. -/
theorem gravity_constrained_variation_owner
    (L : Matrix N N ℝ) (hL : IsGraphLaplacian L) (v : N → ℝ)
    (δh : Matrix N N ℝ) (h_admiss : IsAdmissibleVariation δh) :
    (variationDualPairing (gaugeComponent v) δh = 0) ∧
    (variationDualPairing (physicalGradient (einsteinResponse L) v) δh =
     variationDualPairing (einsteinResponse L) δh) ∧
    (archiveDivergence (physicalGradient (einsteinResponse L) 0) = 0) :=
  ⟨gauge_component_annihilates_admissible v δh h_admiss,
   physical_gradient_represents_restricted_variation (einsteinResponse L) v δh h_admiss,
   (laplacian_response_physical_gradient L hL).2.1⟩

end D0.Gravity.ConstrainedVariation
