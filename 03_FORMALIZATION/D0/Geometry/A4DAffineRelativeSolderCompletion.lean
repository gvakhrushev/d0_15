import Mathlib.Tactic
import D0.Geometry.A4DObserverPositiveExterior

/-!
# Affine relative-solder completion

This module formalizes the row-level algebra of the merged relative-solder
packet.  It proves the observer-flattened affine shift law, the residual
\((1-\lambda)\tau^\\flat\) term and its unique homogeneous selector, plus
matched-edge invariance for every functional that factors through the
\(\lambda=1\) relative solder.

The finite L=2 rank and the 192-dimensional nongauge excess remain research
certificates.  This module does not identify the relative-solder action with a
final physical completion.
-/

namespace D0.Geometry

open scoped Matrix

noncomputable section

/-- The one-parameter observer-relative solder row
\(\widehat\Theta^{(\lambda)}=\Theta-\lambda b^{\\flat_n}\). -/
def affineRelativeSolderRow (Θ : Module.Dual ℝ RoleSpace)
    (b : RoleSpace) (n : RoleVector) (lambda : ℝ) : Module.Dual ℝ RoleSpace :=
  Θ - lambda • observerFlat n b

/-- Affine transport of a solder row, with the row pull by \(g^{-1}\) and
the observer-flattened translation term. -/
def affineRelativeSolderRowTransport (Θ : Module.Dual ℝ RoleSpace)
    (g : RoleSpace ≃ₗ[ℝ] RoleSpace) (n : RoleVector) (τ : RoleSpace) :
    Module.Dual ℝ RoleSpace :=
  Θ.comp g.symm.toLinearMap + observerFlat (g n) τ

/-- Affine transport of the independent connection shift. -/
def affineRelativeSolderVectorTransport (b : RoleSpace)
    (g : RoleSpace ≃ₗ[ℝ] RoleSpace) (τ : RoleSpace) : RoleSpace :=
  g b + τ

/-- Proper-Lorentz transport of the observer metric in matrix coordinates.
This is the existing observer congruence, restated at the relative-solder
owner boundary. -/
theorem affineRelativeSolder_observerMetric_congruence
    (Λ : Matrix Role Role ℝ) (hΛ : IsRoleLorentz Λ) (n : RoleVector) :
    (Λ⁻¹).transpose * observerMetric (Λ⁻¹ *ᵥ n) * Λ⁻¹ =
      observerMetric n :=
  observerMetric_vector_congruence Λ hΛ n

/-- Observer flattening turns the affine vector shift into the required
contragredient row shift. -/
theorem affineRelativeSolder_flattenedShift_law
    (g : RoleSpace ≃ₗ[ℝ] RoleSpace) (n : RoleVector)
    (hL : preservesObserverForm g n) (b τ : RoleSpace) :
    observerFlat (g n) (g b + τ) =
      (observerFlat n b).comp g.symm.toLinearMap +
        observerFlat (g n) τ := by
  have hlinear : observerFlat (g n) (g b + τ) =
      observerFlat (g n) (g b) + observerFlat (g n) τ := by
    ext v
    simp [observerFlat, Matrix.toBilin'_apply]
  rw [hlinear, observerFlat_contragredient g n hL b]

/-- Exact affine transform of the relative-solder family. -/
theorem affineRelativeSolderRow_transform
    (Θ : Module.Dual ℝ RoleSpace) (b : RoleSpace) (n : RoleVector)
    (g : RoleSpace ≃ₗ[ℝ] RoleSpace) (hL : preservesObserverForm g n)
    (τ : RoleSpace) (lambda : ℝ) :
    affineRelativeSolderRow
        (affineRelativeSolderRowTransport Θ g n τ)
        (affineRelativeSolderVectorTransport b g τ) (g n) lambda =
      (affineRelativeSolderRow Θ b n lambda).comp g.symm.toLinearMap +
        (1 - lambda) • observerFlat (g n) τ := by
  simp only [affineRelativeSolderRow, affineRelativeSolderRowTransport,
    affineRelativeSolderVectorTransport]
  rw [show observerFlat (g n) (g b + τ) =
      observerFlat (g n) (g b) + observerFlat (g n) τ from
        by
          ext v
          simp [observerFlat, Matrix.toBilin'_apply]]
  rw [observerFlat_contragredient g n hL b]
  ext v
  simp only [LinearMap.comp_apply, LinearMap.add_apply, LinearMap.sub_apply,
    LinearMap.smul_apply]
  module

/-- A nonzero flattened translation witness forces the unique homogeneous
member of the relative-solder family to be \(\lambda=1\). -/
theorem affineRelativeSolder_homogeneous_iff_lambda_eq_one
    (Θ : Module.Dual ℝ RoleSpace) (b : RoleSpace) (n : RoleVector)
    (g : RoleSpace ≃ₗ[ℝ] RoleSpace) (hL : preservesObserverForm g n)
    (τ : RoleSpace) (hτ : observerFlat (g n) τ ≠ 0) (lambda : ℝ) :
    affineRelativeSolderRow
        (affineRelativeSolderRowTransport Θ g n τ)
        (affineRelativeSolderVectorTransport b g τ) (g n) lambda =
      (affineRelativeSolderRow Θ b n lambda).comp g.symm.toLinearMap ↔
        lambda = 1 := by
  rw [affineRelativeSolderRow_transform Θ b n g hL τ lambda]
  constructor
  · intro h
    have hzero : (1 - lambda) • observerFlat (g n) τ = 0 := by
      exact add_left_cancel (by simpa only [add_zero] using h)
    rcases smul_eq_zero.mp hzero with hcoef | hflat
    · linarith
    · exact False.elim (hτ hflat)
  · intro h_eq
    rw [h_eq]
    simp

/-- At \(\lambda=1\), the relative solder transforms homogeneously under
every observer-preserving linear frame change and every affine translation. -/
theorem affineRelativeSolder_lambda_one_covariant
    (Θ : Module.Dual ℝ RoleSpace) (b : RoleSpace) (n : RoleVector)
    (g : RoleSpace ≃ₗ[ℝ] RoleSpace) (hL : preservesObserverForm g n)
    (τ : RoleSpace) :
    affineRelativeSolderRow
        (affineRelativeSolderRowTransport Θ g n τ)
        (affineRelativeSolderVectorTransport b g τ) (g n) 1 =
      (affineRelativeSolderRow Θ b n 1).comp g.symm.toLinearMap := by
  rw [affineRelativeSolderRow_transform Θ b n g hL τ 1]
  simp

/-- Matched edge-diagonal shifts leave the canonical relative solder unchanged. -/
theorem affineRelativeSolder_matchedEdge_invariant
    (Θ : Module.Dual ℝ RoleSpace) (b u : RoleSpace) (n : RoleVector) :
    affineRelativeSolderRow (Θ + observerFlat n u) (b + u) n 1 =
      affineRelativeSolderRow Θ b n 1 := by
  simp only [affineRelativeSolderRow]
  have hlinear : observerFlat n (b + u) =
      observerFlat n b + observerFlat n u := by
    ext v
    simp [observerFlat, Matrix.toBilin'_apply]
  rw [hlinear]
  module

/-- Every functional that sees the fields only through the canonical
relative-solder row is blind to every matched edge-diagonal shift. -/
theorem affineRelativeSolder_factoredFunctional_matchedEdge_invariant
    {α : Type*} (F : Module.Dual ℝ RoleSpace → α)
    (Θ : Module.Dual ℝ RoleSpace) (b u : RoleSpace) (n : RoleVector) :
    F (affineRelativeSolderRow (Θ + observerFlat n u) (b + u) n 1) =
      F (affineRelativeSolderRow Θ b n 1) := by
  rw [affineRelativeSolder_matchedEdge_invariant]

end
end D0.Geometry
