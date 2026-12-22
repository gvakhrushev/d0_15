import Mathlib.Data.Matrix.Block
import Mathlib.LinearAlgebra.Matrix.Hermitian
import Mathlib.Analysis.Complex.Basic
import Mathlib.Tactic

/-!
# D0-HIGGS-YUKAWA-001

Hermitian pairing works for every finite complex leg. The image test,
the commutant of the two doublet matrices and the number of scales in
a specified linear section are separate questions. The rational example
uses the two-component leg in Book 04 §04.CVFT.
-/

namespace D0.Claims

open Matrix

section ComplexBlocks
open scoped Matrix
variable {r l : Type}

/-- Hermiticity follows from how the two off-diagonal entries are paired. -/
theorem paired_hermitian (Y : Matrix l r ℂ) :
    (fromBlocks 0 Yᴴ Y 0).IsHermitian := by
  simp [IsHermitian, fromBlocks_conjTranspose]

variable [Fintype r] [Fintype l] [DecidableEq r] [DecidableEq l]

/-- For arbitrary finite dimensions compression from the left checks only
whether the image of Y is fixed by P. -/
theorem supported_iff (Y : Matrix l r ℂ) (P : Matrix l l ℂ) :
    fromBlocks (1 : Matrix r r ℂ) 0 0 P * fromBlocks 0 Yᴴ Y 0 =
      fromBlocks 0 Yᴴ Y 0 ↔ P * Y = Y := by
  simp [fromBlocks_multiply]

/-- With multiplicity l, X and Z act on the outer doublet. Everything
on the copy space remains free. -/
theorem doublet_commutant (M : Matrix (l ⊕ l) (l ⊕ l) ℂ) :
    let X := fromBlocks (0 : Matrix l l ℂ) (1 : Matrix l l ℂ) 1 0
    let Z := fromBlocks (1 : Matrix l l ℂ) 0 0 (-1 : Matrix l l ℂ)
    M * X = X * M ∧ M * Z = Z * M ↔
    ∃ A : Matrix l l ℂ, M = fromBlocks A 0 0 A := by
  dsimp only
  constructor
  · intro h
    rw [← fromBlocks_toBlocks M] at h
    simp only [fromBlocks_multiply, fromBlocks_inj, zero_mul, mul_zero, one_mul, mul_one,
      zero_add, add_zero, mul_neg, neg_mul] at h
    rcases h with ⟨⟨h1,h2,_,_⟩,⟨_,h3,_,_⟩⟩
    have hz : M.toBlocks₁₂ = 0 := by
      ext i j
      have he := congrArg (fun A => A i j) h3
      simp only [neg_apply] at he
      rw [zero_apply]
      linear_combination -he / 2
    use M.toBlocks₁₁
    nth_rw 1 [← fromBlocks_toBlocks M]
    rw [← h1, hz, ← h2]
  · rintro ⟨A,rfl⟩
    simp [fromBlocks_multiply]
end ComplexBlocks


/-- Full Yukawa block `[[0, Yᵀ],[Y, 0]]` on `R ⊕ (L ⊗ φ)` (R first, then the 2D φ leg). -/
def yukawaBlock : Matrix (Fin 3) (Fin 3) ℚ := !![0, 1, 1/2; 1, 0, 0; 1/2, 0, 0]

/-- The rank-2 scalar projector on the φ leg. -/
def pPhi : Matrix (Fin 2) (Fin 2) ℚ := !![1, 0; 0, 1]

/-- The Yukawa leg `Y : R → φ`. -/
def yLeg : Matrix (Fin 2) (Fin 1) ℚ := !![1; 1/2]

/-- The block operator is Hermitian (symmetric over `ℝ`/`ℚ`). -/
theorem yukawa_block_hermitian : yukawaBlock = yukawaBlockᵀ := by decide +kernel

/-- Scalar-projector compatibility: `P_φ · Y = Y`. -/
theorem yukawa_projector_compatible : pPhi * yLeg = yLeg := by decide +kernel

/-- A rank-1 projector that kills the second φ component breaks compatibility (control). -/
theorem yukawa_rank1_projector_breaks : (!![1, 0; 0, 0] : Matrix (Fin 2) (Fin 2) ℚ) * yLeg ≠ yLeg := by
  decide +kernel

/-- **D0-HIGGS-YUKAWA-001.** The finite Yukawa block is Hermitian and compatible with the
rank-2 scalar projector, and a specific coordinate projector is rejected. -/
theorem higgs_yukawa_block :
    yukawaBlock = yukawaBlockᵀ ∧ pPhi * yLeg = yLeg ∧
    (!![1, 0; 0, 0] : Matrix (Fin 2) (Fin 2) ℚ) * yLeg ≠ yLeg :=
  ⟨yukawa_block_hermitian, yukawa_projector_compatible, yukawa_rank1_projector_breaks⟩

/-- This is the precise one-scale test for a declared two-term section.
It does not determine either the dimensionless entries or the scale. -/
theorem single_scale_iff {m n : Type} (Y Z : Matrix m n ℚ) :
    (∀ a b : ℚ, a • Y + b • Z = a • Y) ↔ Z = 0 := by
  constructor
  · intro h
    simpa using h 0 1
  · rintro rfl a b
    simp

/-- A rank-one projection onto the particular Yukawa column fixes it.
Keeping a single vector cannot replace the gauge-commutation test. -/
theorem rank_one_fixes_leg :
    let P := (!![4/5, 2/5; 2/5, 1/5] : Matrix (Fin 2) (Fin 2) ℚ)
    P * P = P ∧ P.det = 0 ∧ P * yLeg = yLeg ∧ P ≠ 1 := by
  dsimp only
  refine ⟨?_, ?_, ?_, ?_⟩
  · ext i j
    fin_cases i <;> fin_cases j <;> norm_num [mul_apply, Fin.sum_univ_two]
  · norm_num [det_fin_two]
  · ext i j
    fin_cases i <;> fin_cases j <;> norm_num [mul_apply, Fin.sum_univ_two, yLeg]
  · intro h
    have hh := congrArg (fun P => P 0 0) h
    norm_num at hh

end D0.Claims
