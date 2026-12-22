import Mathlib.Tactic
import Mathlib.Data.Matrix.Basic
import Mathlib.LinearAlgebra.Matrix.Notation

/-!
# The degree commutant on three lines

The scene supplies the diagonal operator in
D0.Synthesis.IntrinsicDegreeFibreFrame. Here its centralizer is linearly
equivalent to three independent diagonal entries. Neither a pairing with
terminal sectors nor a choice of signs follows from this dimension.
-/

namespace D0.Representation.TypedRepresentationFunctor

open Matrix

/-- The typed degree operator on the 3 generation lines (zone degrees `24,22,20`). -/
def degreeOp : Matrix (Fin 3) (Fin 3) ℚ :=
  !![24, 0, 0; 0, 22, 0; 0, 0, 20]

/-- Q₈ terminal branch-order ranks `(1,4,3)` (reused as data; proved in `Q8Terminal`). -/
def q8Ranks : Fin 3 → ℕ
  | 0 => 1
  | 1 => 4
  | 2 => 3

/-- Zone degrees as a tag function. -/
def zoneDegree : Fin 3 → ℕ
  | 0 => 24
  | 1 => 22
  | 2 => 20

/-- The three degrees are pairwise distinct. -/
theorem degrees_distinct :
    zoneDegree 0 ≠ zoneDegree 1 ∧ zoneDegree 0 ≠ zoneDegree 2 ∧ zoneDegree 1 ≠ zoneDegree 2 := by
  refine ⟨?_, ?_, ?_⟩ <;> decide

/-- The three Q₈ ranks are pairwise distinct. -/
theorem q8_ranks_distinct :
    q8Ranks 0 ≠ q8Ranks 1 ∧ q8Ranks 0 ≠ q8Ranks 2 ∧ q8Ranks 1 ≠ q8Ranks 2 := by
  refine ⟨?_, ?_, ?_⟩ <;> decide

theorem degreeOp_diagonal : degreeOp = diagonal (fun i => (zoneDegree i : ℚ)) := by
  ext i j
  fin_cases i <;> fin_cases j <;> rfl

theorem degree_commutant_diagonal
    (X : Matrix (Fin 3) (Fin 3) ℚ) (h : X * degreeOp = degreeOp * X) :
    ∀ i j, i ≠ j → X i j = 0 := by
  intro i j hij
  have inj : Function.Injective zoneDegree := by unfold Function.Injective; decide
  have different : (zoneDegree j : ℚ) ≠ zoneDegree i := by
    exact_mod_cast (mt (@inj j i) hij.symm)
  have he := congrArg (fun A => A i j) h
  rw [degreeOp_diagonal] at he
  simp only [mul_diagonal, diagonal_mul] at he
  exact (mul_eq_zero.mp (show X i j * ((zoneDegree j : ℚ) - zoneDegree i) = 0 by
    rw [mul_sub, he, mul_comm (zoneDegree i : ℚ), sub_self])).resolve_right (sub_ne_zero.mpr different)

abbrev Block := Matrix (Fin 3) (Fin 3) ℚ

def degreeCentralizer : Submodule ℚ Block where
  carrier := {X | X * degreeOp = degreeOp * X}
  zero_mem' := by simp
  add_mem' {X Y} h k := by
    change X * degreeOp = degreeOp * X at h
    change Y * degreeOp = degreeOp * Y at k
    simp only [Set.mem_setOf_eq, add_mul, mul_add, h, k]
  smul_mem' a X h := by
    change X * degreeOp = degreeOp * X at h
    simp only [Set.mem_setOf_eq, smul_mul_assoc, mul_smul_comm, h]

def degreeCentralizerEquiv : degreeCentralizer ≃ₗ[ℚ] (Fin 3 → ℚ) where
  toFun X := X.val.diag
  invFun v := ⟨diagonal v, by
    change diagonal v * degreeOp = degreeOp * diagonal v
    rw [degreeOp_diagonal, diagonal_mul_diagonal, diagonal_mul_diagonal]
    simp [mul_comm]⟩
  left_inv X := by
    apply Subtype.ext
    change diagonal X.val.diag = X.val
    ext i j
    by_cases e : i = j
    · simp [e]
    · simp [e, degree_commutant_diagonal X.val X.property i j e]
  right_inv v := by simp
  map_add' _ _ := rfl
  map_smul' _ _ := rfl

noncomputable def rawCommutantDim := Module.finrank ℚ Block
noncomputable def typedCommutantDim := Module.finrank ℚ degreeCentralizer

theorem commutant_dimensions : rawCommutantDim = 9 ∧ typedCommutantDim = 3 := by
  simp [rawCommutantDim, typedCommutantDim, degreeCentralizerEquiv.finrank_eq,
    Module.finrank_matrix, Block]

theorem typed_frame_reduces_commutant : typedCommutantDim < rawCommutantDim := by
  rw [commutant_dimensions.1, commutant_dimensions.2]
  decide

end D0.Representation.TypedRepresentationFunctor
