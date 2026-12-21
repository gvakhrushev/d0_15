import D0.Geometry.ArchiveHodgeCARDiracKernel
import Mathlib.LinearAlgebra.Matrix.Rank

/-! Truncating the cubical differential after the edge space omits the
next degree. The kernel is larger even at side two. -/

namespace D0.Geometry

open Matrix Module

noncomputable section

def hodgeDiracKernelDim (d L : ℕ) := (d - 1) * (L ^ d) + 2
def hodgeDiracKernelDim4D (L : ℕ) := 3 * (L ^ 4) + 2

/-- The scaled forward incidence, with one row per site and role.
Coincident neighbours at L=2 still contribute different oriented edges. -/
def vertexIncidence (n : ℕ) :
    Matrix (Role × ArchiveRolePhaseGroup n) (ArchiveRolePhaseGroup n) ℝ :=
  fun e y => forwardDifferenceScale n *
    ((if roleTranslatePlus n e.1 e.2 = y then 1 else 0) - (if e.2 = y then 1 else 0))

theorem incidence_apply (n : ℕ) (f : ArchiveRolePhaseGroup n → ℝ)
    (r : Role) (x : ArchiveRolePhaseGroup n) :
    (vertexIncidence n *ᵥ f) (r,x) = forwardDifference n r f x := by
  simp [mulVec, dotProduct, vertexIncidence, forwardDifference, mul_assoc,
    ← Finset.mul_sum, sub_mul, Finset.sum_sub_distrib, ite_mul]

private lemma incidence_ker (n : ℕ) (f : ArchiveRolePhaseGroup n → ℝ) :
    f ∈ LinearMap.ker (vertexIncidence n).mulVecLin ↔ ∀ x y, f x = f y := by
  have hs : forwardDifferenceScale n ≠ 0 := by unfold forwardDifferenceScale archiveFibers; positivity
  rw [← phaseInvariant_iff_constant, LinearMap.mem_ker]
  constructor
  · intro h r x
    have e := congrFun h (r,x)
    change (vertexIncidence n *ᵥ f) (r,x) = 0 at e
    rw [incidence_apply, forwardDifference] at e
    exact sub_eq_zero.mp ((mul_eq_zero.mp e).resolve_left hs)
  intro h
  funext ⟨r,x⟩
  change (vertexIncidence n *ᵥ f) (r,x) = 0
  rw [incidence_apply, forwardDifference, h r x, sub_self, mul_zero]

theorem incidence_nullity (n : ℕ) :
    finrank ℝ (LinearMap.ker (vertexIncidence n).mulVecLin) = 1 := by
  let e : LinearMap.ker (vertexIncidence n).mulVecLin ≃ₗ[ℝ] ℝ :=
    { toFun := fun f => f.val 0
      invFun := fun a => ⟨fun _ => a, (incidence_ker n _).mpr (fun _ _ => rfl)⟩
      left_inv := fun f => Subtype.ext (funext fun x => (incidence_ker n _).mp f.property 0 x)
      right_inv := fun _ => rfl
      map_add' := fun _ _ => rfl
      map_smul' := fun _ _ => rfl }
  rw [e.finrank_eq, finrank_self]

/-- Incidence Dirac on vertices and edges only. -/
def truncatedDirac {V E : Type} [Fintype V] [Fintype E] (B : Matrix E V ℝ) :
    ((V → ℝ) × (E → ℝ)) →ₗ[ℝ] ((V → ℝ) × (E → ℝ)) where
  toFun p := (Bᵀ *ᵥ p.2, B *ᵥ p.1)
  map_add' p q := by simp [Matrix.mulVec_add]
  map_smul' c p := by simp [Matrix.mulVec_smul]

private theorem split_ker {V E : Type} [Fintype V] [Fintype E] (B : Matrix E V ℝ) :
    finrank ℝ (LinearMap.ker (truncatedDirac B)) =
      finrank ℝ (LinearMap.ker B.mulVecLin) +
      finrank ℝ (LinearMap.ker Bᵀ.mulVecLin) := by
  let e : LinearMap.ker (truncatedDirac B) ≃ₗ[ℝ]
      LinearMap.ker B.mulVecLin × LinearMap.ker Bᵀ.mulVecLin :=
    { toFun := fun p =>
        (⟨p.val.1, congrArg Prod.snd (LinearMap.mem_ker.mp p.property)⟩,
         ⟨p.val.2, congrArg Prod.fst (LinearMap.mem_ker.mp p.property)⟩)
      invFun := fun q => ⟨(q.1.val, q.2.val),
        LinearMap.mem_ker.mpr (Prod.ext q.2.property q.1.property)⟩
      left_inv := fun _ => rfl
      right_inv := fun _ => rfl
      map_add' := fun _ _ => rfl
      map_smul' := fun _ _ => rfl }
  rw [e.finrank_eq, finrank_prod]

theorem truncated_kernel_finrank (n : ℕ) :
    finrank ℝ (LinearMap.ker (truncatedDirac (vertexIncidence n))) =
      hodgeDiracKernelDim4D (archiveFibers n) := by
  have rank_null {V E : Type} [Fintype V] [Fintype E] (B : Matrix E V ℝ) :
      B.rank + finrank ℝ (LinearMap.ker B.mulVecLin) = Fintype.card V := by
    rw [Matrix.rank, LinearMap.finrank_range_add_finrank_ker, finrank_pi]
  have hv := rank_null (vertexIncidence n)
  have he := rank_null (vertexIncidence n)ᵀ
  rw [incidence_nullity, card_archive_role_phase_group] at hv
  rw [rank_transpose, Fintype.card_prod, card_role, card_archive_role_phase_group] at he
  rw [split_ker, incidence_nullity]
  unfold archiveModes at *
  unfold hodgeDiracKernelDim4D
  omega

/-- The dimensions used in earlier arithmetic checks. -/
def hodgeVertexDim (d L : ℕ) := L ^ d
def hodgeEdgeDim (d L : ℕ) := d * L ^ d
def hodgeCoboundaryRank (L d : ℕ) := L ^ d - 1

theorem hodge_kernel_formula_4D (L : ℕ) :
    hodgeDiracKernelDim 4 L = hodgeDiracKernelDim4D L := rfl

theorem hodge_kernel_at_two : hodgeDiracKernelDim4D 2 = 50 := rfl

theorem hodge_kernel_pollution_divergence (L : ℕ) (hL : 2 ≤ L) :
    16 < hodgeDiracKernelDim4D L := by
  unfold hodgeDiracKernelDim4D
  have hp : 16 ≤ L^4 := Nat.pow_le_pow_left hL 4
  omega

theorem archive_truncated_01_hodge_zero_mode_pollution_nogo_owner (n : ℕ) :
    16 < finrank ℝ (LinearMap.ker (truncatedDirac (vertexIncidence n))) := by
  rw [truncated_kernel_finrank]
  exact hodge_kernel_pollution_divergence _ (by unfold archiveFibers; omega)

theorem archive_hodge_dirac_zero_mode_pollution_nogo_owner :
    (hodgeDiracKernelDim 4 2 = 50) ∧
    (∀ L : ℕ, 2 ≤ L → 16 < hodgeDiracKernelDim4D L) :=
  ⟨hodge_kernel_at_two, hodge_kernel_pollution_divergence⟩

end

end D0.Geometry
