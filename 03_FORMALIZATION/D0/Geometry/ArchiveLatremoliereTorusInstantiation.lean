import D0.Geometry.ArchiveHodgeCARDiracKernel
import Mathlib.Analysis.Normed.Algebra.MatrixExponential
import Mathlib.LinearAlgebra.Matrix.Kronecker

/-!
# Finite input to the proposed torus limit

We evaluate the actual counting-space Hodge operator from Book 06.
The other operator in `ArchiveCARDirac` is a hopping matrix. Its square
is not the premise used here.

The trace identity is finite. It supplies neither the hypotheses of an
external comparison theorem nor a spectral propinquity estimate.
-/

namespace D0.Geometry

open D0 NormedSpace
open scoped Kronecker

noncomputable section

theorem archive_latremoliere_torus_instantiation_owner (N : ℕ) :
    Fintype.card Role = 4 ∧ Fintype.card ArchiveFockState = 16 ∧
      Module.finrank ℝ (LinearMap.ker (hodgeCarDiracₗ N)) = 16 :=
  ⟨card_role, card_archive_fock_state, hodgeCarDirac_kernel_finrank N⟩

def hodgeMatrix (N : ℕ) : Matrix (ArchiveCochainBasis N) (ArchiveCochainBasis N) ℝ :=
  LinearMap.toMatrix' (hodgeCarDiracₗ N)

def scalarDifferenceMatrix (N : ℕ) :
    Matrix (ArchiveRolePhaseGroup N) (ArchiveRolePhaseGroup N) ℝ :=
  fun x y => scalarDifferenceLaplacian N (Pi.single y 1) x

private abbrev FockId := (1 : Matrix ArchiveFockState ArchiveFockState ℝ)

/-- Read both sides on each actual basis vector. -/
theorem hodgeMatrix_sq (N : ℕ) :
    hodgeMatrix N ^ 2 = scalarDifferenceMatrix N ⊗ₖ FockId := by
  unfold hodgeMatrix
  rw [pow_two, ← LinearMap.toMatrix'_comp]
  ext ⟨x, i⟩ ⟨y, j⟩
  rw [LinearMap.toMatrix'_apply, LinearMap.comp_apply]
  change hodgeCarDirac N (hodgeCarDirac N _) (x, i) = _
  rw [hodgeCarDirac_sq_fibre]
  by_cases h : i = j
  · subst j
    simp [scalarDifferenceMatrix, FockId, Matrix.kroneckerMap_apply, Pi.single_apply]
    congr 1
    funext z
    simp [Pi.single_apply]
  · simp [scalarDifferenceLaplacian, backwardDifference, forwardDifference,
      FockId, Matrix.kroneckerMap_apply, h]

section
variable {X : Type} [Fintype X] [DecidableEq X]

private def fockCopies :
    Matrix X X ℝ →ₐ[ℝ] Matrix (X × ArchiveFockState) (X × ArchiveFockState) ℝ where
  toFun A := A ⊗ₖ FockId
  map_one' := Matrix.one_kronecker_one
  map_zero' := Matrix.zero_kronecker _
  map_add' A B := Matrix.add_kronecker A B _
  map_mul' A B := by simpa [FockId] using Matrix.mul_kronecker_mul A B FockId FockId
  commutes' c := by
    rw [Algebra.algebraMap_eq_smul_one, Matrix.smul_kronecker,
      show (1 : Matrix X X ℝ) ⊗ₖ FockId = 1 from Matrix.one_kronecker_one,
      Algebra.algebraMap_eq_smul_one]

/-- Exponentiating a direct sum preserves its multiplicity. -/
theorem trace_exp_fock_copies (A : Matrix X X ℝ) :
    Matrix.trace (exp (A ⊗ₖ FockId)) = 16 * Matrix.trace (exp A) := by
  have hm : fockCopies (exp A) = exp (fockCopies A) := by
    open scoped Matrix.Norms.Operator in
      exact NormedSpace.map_exp fockCopies fockCopies.toLinearMap.continuous_of_finiteDimensional A
  change Matrix.trace (exp (fockCopies A)) = _
  rw [← hm]
  change Matrix.trace (exp A ⊗ₖ FockId) = _
  rw [Matrix.trace_kronecker, Matrix.trace_one, card_archive_fock_state]
  push_cast
  exact mul_comm _ _

end

theorem hodge_heat_trace (N : ℕ) (u : ℝ) :
    Matrix.trace (exp ((-u) • (hodgeMatrix N ^ 2))) =
      16 * Matrix.trace (exp ((-u) • scalarDifferenceMatrix N)) := by
  rw [hodgeMatrix_sq, ← Matrix.smul_kronecker, trace_exp_fock_copies]

inductive TraceScope where
  | scalar
  | full_fock
  | normalized_fock
  deriving DecidableEq, Repr

def traceMultiplicityFactor : TraceScope → ℕ
  | .scalar | .normalized_fock => 1
  | .full_fock => Fintype.card ArchiveFockState

theorem trace_multiplicity_guard_owner :
    traceMultiplicityFactor .scalar = 1 ∧ traceMultiplicityFactor .full_fock = 16 ∧
      traceMultiplicityFactor .normalized_fock = 1 :=
  ⟨rfl, card_archive_fock_state, rfl⟩

end
end D0.Geometry
