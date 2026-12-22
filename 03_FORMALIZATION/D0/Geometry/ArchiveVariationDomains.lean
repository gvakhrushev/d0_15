import D0.Frozen.ConservedStressProjection
import D0.Geometry.ArchiveStressRepresentative
import D0.Geometry.EdgeMetricEquation
import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.Calculus.Deriv.Pow

/-!
# Which tests identify a source?

Book 07 varies only the coarse Laplacian of one seam here. Both historical
phase records test **all** symmetric matrices with zero row sums. A stored
proposition and a proof of `PhaseLocalSupport` impose no sparsity. Actual
locality needs a proof of `NearestPhaseSupport`. The separate Role × phase
test space and its edge quotient are treated in the native edge certificate.
-/

open scoped BigOperators

namespace D0

def NearestPhaseSupport {n : ℕ}
    (M : Matrix (archivePhaseIndex n) (archivePhaseIndex n) ℝ) : Prop :=
  ∀ i j, i ≠ j → ¬ archiveAdjacent n i j → M i j = 0

def LaplacianVariation.toDual {n : ℕ} (δ : LaplacianVariation n) :
    AdmissibleLaplacianVariation n :=
  ⟨δ.dL, δ.symmetric, δ.row_sum_zero, trivial⟩

/-- The last field records which property to ask for. It supplies no proof of it. -/
def AdmissibleLaplacianVariation.toField {n : ℕ} (δ : AdmissibleLaplacianVariation n) :
    LaplacianVariation n :=
  ⟨δ.dL, δ.symmetric, δ.row_sum_zero, NearestPhaseSupport δ.dL⟩

theorem variational_source_iff_equivalent (n : ℕ) (T : ArchiveStressSource n) :
    VariationalSourcedEquation n T ↔ VariationEquivalent (archiveCurvatureGradient n) T.T :=
  ⟨fun h δ => h δ.toField, fun h δ => h δ.toDual⟩

theorem seam_first_variation_eq_gradient (n : ℕ) (δ : LaplacianVariation n) :
    firstVariationSeamAction n δ = matrixInnerProduct (archiveCurvatureGradient n) δ.dL := by
  simp only [firstVariationSeamAction, seamCommutatorVariation, matrixInnerProduct,
    rectangularMatrixMul, Matrix.neg_apply, archiveCurvatureGradient, Finset.mul_sum,
    Finset.sum_mul, ← Finset.sum_neg_distrib]
  conv_lhs => rw [Finset.sum_comm]
  conv_rhs => rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun j _ => ?_
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun a _ => ?_
  ring

/-- The derivative is of the actual squared norm along the prescribed line. -/
theorem seam_action_hasDerivAt (n : ℕ) (δ : LaplacianVariation n) :
    HasDerivAt (fun t => matrixHSSquared (variedSeamCommutator n δ t))
      (matrixInnerProduct (archiveCurvatureGradient n) δ.dL) 0 := by
  simp_rw [seam_action_variation_quadratic_expansion, seam_first_variation_eq_gradient]
  have d := hasDerivAt_id' (0 : ℝ)
  simpa using ((d.mul_const (matrixInnerProduct (archiveCurvatureGradient n) δ.dL)).const_add
    (matrixHSSquared (seamCommutator n))).add
    ((d.pow 2).mul_const (matrixHSSquared (seamCommutatorVariation n δ)))

/-- The difference of two symmetric conserved sources is itself a full test. -/
theorem conserved_source_ext {n : ℕ} (S T : ArchiveStressSource n)
    (h : VariationEquivalent S.T T.T) : S.T = T.T := by
  let M := S.T - T.T
  have hs : MatrixSymmetric M := by
    intro i j
    simp only [M, Matrix.sub_apply, S.symmetric i j, T.symmetric i j]
  have hr : RowSumZero M := by
    intro i
    have s := congrFun S.conserved i
    have t := congrFun T.conserved i
    simp only [archiveDivergence, Pi.zero_apply] at s t
    simp only [M, Matrix.sub_apply, Finset.sum_sub_distrib, s, t, sub_zero]
  have hM : matrixInnerProduct S.T M = matrixInnerProduct T.T M :=
    h ⟨M, hs, hr, trivial⟩
  have hz : matrixInnerProduct M M = 0 := by
    rw [show matrixInnerProduct M M =
      matrixInnerProduct S.T M - matrixInnerProduct T.T M by
        simp only [M, matrixInnerProduct, Matrix.sub_apply, sub_mul, Finset.sum_sub_distrib]]
    exact sub_eq_zero.mpr hM
  apply sub_eq_zero.mp
  apply (Geometry.trace_transpose_mul_self_eq_zero_iff M).mp
  unfold Matrix.trace Matrix.diag
  simp only [Matrix.mul_apply, Matrix.transpose_apply]
  rw [Finset.sum_comm]
  exact hz

theorem variational_source_iff_projection (n : ℕ) (T : ArchiveStressSource n) :
    VariationalSourcedEquation n T ↔
      conservedStressProjection (archiveCurvatureGradient n) = T.T := by
  rw [variational_source_iff_equivalent]
  obtain ⟨hs, hr, hp⟩ := constrained_projection_applies_to_archive_gradient n
  constructor
  · intro h
    exact conserved_source_ext ⟨_, hs, hr⟩ T fun δ => (hp δ).trans (h δ)
  · intro h δ
    rw [← h]
    exact (hp δ).symm

theorem vacuum_iff_projection_zero (n : ℕ) :
    VacuumArchiveEquation n ↔ conservedStressProjection (archiveCurvatureGradient n) = 0 := by
  let zero : ArchiveStressSource n :=
    ⟨0, by intro i j; rfl, by ext i; simp [archiveDivergence]⟩
  change ArchiveStationary n ↔ conservedStressProjection (archiveCurvatureGradient n) = zero.T
  rw [← variational_source_iff_projection]
  simp only [ArchiveStationary, VariationalSourcedEquation, seam_first_variation_eq_gradient,
    sourcePairing, zero, matrixInnerProduct, Matrix.zero_apply, zero_mul, Finset.sum_const_zero]

end D0
