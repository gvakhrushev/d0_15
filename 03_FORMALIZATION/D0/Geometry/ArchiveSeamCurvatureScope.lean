import D0.Geometry.ArchiveSeamCanonicity
import D0.Geometry.ArchiveProductLaplacian
import Mathlib.LinearAlgebra.Matrix.Kronecker

/-! §07.29. The Kronecker sum of the four role operators with the coordinatewise
lift. The two one-dimensional Gram entries distinguish the two-vertex base. -/

namespace D0.Geometry.ArchiveSeamCurvatureScope

open ArchiveSeamCanonicity

noncomputable section

open scoped Kronecker

section Product

variable {I J : Type} [Fintype I] [Fintype J]

/-- Sum of the two identical one-factor operators on independent coordinates. -/
def twice [DecidableEq I] (A : Matrix I I ℝ) : Matrix (I × I) (I × I) ℝ :=
  A ⊗ₖ (1 : Matrix I I ℝ) + (1 : Matrix I I ℝ) ⊗ₖ A

private lemma twice_comm [DecidableEq I] [DecidableEq J]
    (A : Matrix I I ℝ) (L : Matrix J J ℝ) (B : Matrix I J ℝ) :
    twice A * (B ⊗ₖ B) - (B ⊗ₖ B) * twice L =
      (A*B - B*L) ⊗ₖ B + B ⊗ₖ (A*B - B*L) := by
  simp only [twice, Matrix.add_mul, Matrix.mul_add, ← Matrix.mul_kronecker_mul,
    Matrix.one_mul, Matrix.mul_one]
  ext ⟨i,k⟩ ⟨j,l⟩
  simp only [Matrix.add_apply, Matrix.sub_apply, Matrix.kronecker_apply]
  ring

private lemma pair_tensor (A B C D : Matrix I J ℝ) :
    pair (A ⊗ₖ B) (C ⊗ₖ D) = pair A C * pair B D := by
  simp only [pair, Fintype.sum_prod_type, Matrix.kronecker_apply, Finset.sum_mul]
  simp only [Finset.mul_sum]
  apply Finset.sum_congr rfl
  intro i _
  rw [Finset.sum_comm]
  apply Finset.sum_congr rfl
  intro j _
  apply Finset.sum_congr rfl
  intro k _
  apply Finset.sum_congr rfl
  intro l _
  ring

private lemma pair_symm (A B : Matrix I J ℝ) : pair A B = pair B A := by
  simp only [pair, mul_comm]

private lemma pair_add (A B C : Matrix I J ℝ) :
    pair (A+B) C = pair A C + pair B C := by
  simp only [pair, Matrix.add_apply, add_mul, Finset.sum_add_distrib]

private lemma pair_add' (A B C : Matrix I J ℝ) :
    pair A (B+C) = pair A B + pair A C := by
  simp only [pair, Matrix.add_apply, mul_add, Finset.sum_add_distrib]

theorem four_density [DecidableEq I] [DecidableEq J]
    (A : Matrix I I ℝ) (L : Matrix J J ℝ) (B : Matrix I J ℝ) :
    let C := A*B - B*L
    let V := (B ⊗ₖ B) ⊗ₖ (B ⊗ₖ B)
    let D := twice (twice A) * V - V * twice (twice L)
    pair D D = 4 * pair C C * pair B B ^ 3 + 12 * pair C B ^ 2 * pair B B ^ 2 := by
  dsimp only
  simp only [twice_comm, pair_add, pair_add', pair_tensor, pair_symm B (A*B - B*L)]
  ring

end Product

open ArchiveRolePhaseProductCarrier ArchiveProductLaplacian

def roleCoords (n : ℕ) :
    ArchiveRolePhasePoint n ≃ (archivePhaseIndex n × archivePhaseIndex n) ×
      (archivePhaseIndex n × archivePhaseIndex n) where
  toFun f := ((f A, f C), (f D, f B))
  invFun p r := if r.1 = 0 then (if r.2 = 0 then p.1.1 else p.1.2)
                else (if r.2 = 0 then p.2.1 else p.2.2)
  left_inv f := by
    funext ⟨a,b⟩
    fin_cases a <;> fin_cases b <;> rfl
  right_inv _ := rfl

theorem four_roles (n : ℕ) (x y : ArchiveRolePhasePoint n) :
    archiveProductLaplacian n x y =
      twice (twice (archiveCanonicalLaplacian n)) (roleCoords n x) (roleCoords n y) := by
  simp [archiveProductLaplacian, roleLaplacian, roleCoords, twice, Fintype.sum_prod_type,
    Role, Dyad, A, B, C, D, Fin.sum_univ_two, Matrix.one_apply, Fin.forall_fin_two]
  split_ifs <;> simp_all

theorem four_lift (n : ℕ) (x : ArchiveRolePhasePoint (n+1)) (y : ArchiveRolePhasePoint n) :
    let T := archiveLiftOperator n
    ((T ⊗ₖ T) ⊗ₖ (T ⊗ₖ T)) (roleCoords (n+1) x) (roleCoords n y) =
      if archiveRGPhaseProjection n ∘ x = y then (1:ℝ) else 0 := by
  classical
  simp [roleCoords, archiveLiftOperator, A, B, C, D, funext_iff,
    Role, Dyad, Fin.forall_fin_two]
  split_ifs <;> simp_all

open scoped Matrix

private lemma twice_pull {I J : Type} [Fintype I] [DecidableEq I]
    (A : Matrix I I ℝ) (B : Matrix I J ℝ) :
    (B ⊗ₖ B)ᵀ * (twice A * (B ⊗ₖ B)) =
      (Bᵀ * (A * B)) ⊗ₖ (Bᵀ * B) + (Bᵀ * B) ⊗ₖ (Bᵀ * (A * B)) := by
  rw [show (B ⊗ₖ B)ᵀ = Bᵀ ⊗ₖ Bᵀ from rfl]
  simp only [twice, Matrix.add_mul, Matrix.mul_add, ← Matrix.mul_kronecker_mul, Matrix.one_mul]

private lemma four_pull_diag {I J : Type} [Fintype I] [DecidableEq I]
    (A : Matrix I I ℝ) (B : Matrix I J ℝ) (i : J) :
    let V := (B ⊗ₖ B) ⊗ₖ (B ⊗ₖ B)
    let x := ((i,i),(i,i))
    (Vᵀ * (twice (twice A) * V)) x x =
      4 * (Bᵀ * (A * B)) i i * ((Bᵀ * B) i i)^3 := by
  have gram : (B ⊗ₖ B)ᵀ * (B ⊗ₖ B) = (Bᵀ * B) ⊗ₖ (Bᵀ * B) :=
    (Matrix.mul_kronecker_mul Bᵀ B Bᵀ B).symm
  dsimp only
  simp only [twice_pull, gram, Matrix.add_apply, Matrix.kronecker_apply]
  ring

/-- Diagonal ratios at the all-zero and all-one sites differ by eight.
No scalar rescaling of the whole coarse Laplacian suffices. -/
theorem four_pull_no_scalar (n : ℕ) (c : ℝ) :
    let T := archiveLiftOperator n
    let V := (T ⊗ₖ T) ⊗ₖ (T ⊗ₖ T)
    Vᵀ * (twice (twice (archiveCanonicalLaplacian (n+1))) * V) ≠
      c • twice (twice (archiveCanonicalLaplacian n)) := by
  intro T V h
  have test (i : archivePhaseIndex n) :
      4 * (if n = 0 then (2:ℝ) else 1) * (if n = 0 then 1 else 2) *
        (1 + if 0 = i.val then 1 else 0)^3 =
      c * (4 * (if n = 0 then 1 else 2)) := by
    have d := congrArg (fun M => M ((i,i),(i,i)) ((i,i),(i,i))) h
    dsimp only [T, V] at d
    rw [four_pull_diag, pullback_matrix, gram_diag] at d
    simp only [Matrix.smul_apply, smul_eq_mul, twice, Matrix.add_apply,
      Matrix.kronecker_apply, Matrix.one_apply_eq, phase_diag, mul_one, one_mul, Fin.ext_iff, Fin.val_zero] at d
    convert d using 1 <;> ring
  let i : archivePhaseIndex n := ⟨0, by unfold archiveFibers; omega⟩
  let j : archivePhaseIndex n := ⟨1, by unfold archiveFibers; omega⟩
  have h0 := test i
  have h1 := test j
  simp only [i, j, Nat.zero_ne_one, if_true, if_false] at h0 h1
  split at h0 <;> split at h1 <;> first | contradiction | linarith

/-- The actual four-factor commutator, before metric rescaling. -/
def productSeam (n : ℕ) :=
  let B := archiveLiftOperator n
  let V := (B ⊗ₖ B) ⊗ₖ (B ⊗ₖ B)
  twice (twice (archiveCanonicalLaplacian (n+1))) * V -
    V * twice (twice (archiveCanonicalLaplacian n))

def productSeamDensity (n : ℕ) : ℝ := pair (productSeam n) (productSeam n)

theorem archive_seam_curvature_scope_owner (n : ℕ) :
    productSeamDensity n = if n = 0 then 324 else 16 * ((n : ℝ)+3)^2 * (n+6) := by
  have h := four_density (archiveCanonicalLaplacian (n+1))
    (archiveCanonicalLaplacian n) (archiveLiftOperator n)
  change productSeamDensity n =
    4 * pair (seamCommutator n) (seamCommutator n) *
      pair (archiveLiftOperator n) (archiveLiftOperator n) ^ 3 +
    12 * pair (seamCommutator n) (archiveLiftOperator n) ^ 2 *
      pair (archiveLiftOperator n) (archiveLiftOperator n) ^ 2 at h
  have hc : pair (seamCommutator n) (seamCommutator n) = seamCurvatureDensity n := by
    simp only [seamCurvatureDensity, pair, sq]
  rw [h, hc, seam_density, lift_density, seam_cross]
  split
  · subst n
    norm_num
  ring

theorem seamHSNormSq4D_at_two : productSeamDensity 0 = 324 :=
  archive_seam_curvature_scope_owner 0

theorem seam_4D_grows (n : ℕ) : seamCurvatureDensity n < productSeamDensity n := by
  rw [archive_seam_curvature_scope_owner, seam_density]
  split
  · norm_num
  have h : (0:ℝ) ≤ n := by positivity
  nlinarith [sq_nonneg (n:ℝ), pow_nonneg h 3]

theorem seam_1D_ne_4D_at_two : seamCurvatureDensity 0 ≠ productSeamDensity 0 :=
  (seam_4D_grows 0).ne

end

end D0.Geometry.ArchiveSeamCurvatureScope
