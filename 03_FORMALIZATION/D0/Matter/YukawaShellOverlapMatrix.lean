import Mathlib.LinearAlgebra.Matrix.Rank
import Mathlib.Tactic

/-!
# D0-YUKAWA-SHELL-OVERLAP-MATRIX-001 — three shells and a rank-two matrix

Book 04 §04.16.7. The path adjacency is an input. The characteristic
polynomial and tensor-factor comparison are checked separately by
`04_CERTIFICATES/vp_yukawa_shell_overlap_matrix.py`. A scalar order
parameter and a physical mass hierarchy remain open.
-/

namespace D0.Matter

open Matrix

/-- The space has one coordinate for each of V9, V11 and V13. -/
structure ShellSpace where
  d : Nat
  h_d : d = 3

def shellSpace : ShellSpace := ⟨3, rfl⟩

def yukawaShellOverlap : Matrix (Fin 3) (Fin 3) ℚ :=
  !![0, 1, 0; 1, 0, 1; 0, 1, 0]

theorem shell_dim_three : shellSpace.d = 3 := shellSpace.h_d

theorem yukawa_shell_symmetric : yukawaShellOverlap.transpose = yukawaShellOverlap := by
  ext i j
  fin_cases i <;> fin_cases j <;> rfl

theorem yukawa_shell_nonzero_overlap : yukawaShellOverlap 0 1 ≠ 0 := by
  change (1 : ℚ) ≠ 0
  exact one_ne_zero

theorem yukawa_shell_not_diagonal : yukawaShellOverlap 0 1 ≠ yukawaShellOverlap 0 0 :=
  yukawa_shell_nonzero_overlap

/-- The first and third rows coincide. Taking rows 0,1 and columns 1,0
recovers the identity, so the factorization through two coordinates is minimal. -/
theorem yukawa_shell_rank : yukawaShellOverlap.rank = 2 := by
  apply le_antisymm
  · let A : Matrix (Fin 3) (Fin 2) ℚ := !![1, 0; 0, 1; 1, 0]
    let B : Matrix (Fin 2) (Fin 3) ℚ := !![0, 1, 0; 1, 0, 1]
    have h : yukawaShellOverlap = A * B := by
      ext i j
      fin_cases i <;> fin_cases j <;>
        norm_num [A, B, yukawaShellOverlap, Matrix.mul_apply, Fin.sum_univ_two]
    rw [h]
    exact (rank_mul_le_left A B).trans (rank_le_width A)
  · let r : Fin 2 → Fin 3 := ![0, 1]
    let c : Fin 2 → Fin 3 := ![1, 0]
    have h : yukawaShellOverlap.submatrix r c = 1 := by
      ext i j
      fin_cases i <;> fin_cases j <;> rfl
    have lower := rank_submatrix_le yukawaShellOverlap r c
    simpa [h] using lower

/-- Symmetry and a nonzero adjacent entry in the specified basis. -/
theorem yukawa_shell_overlap_scaffold :
    shellSpace.d = 3
      ∧ yukawaShellOverlap.transpose = yukawaShellOverlap
      ∧ yukawaShellOverlap 0 1 ≠ 0
      ∧ yukawaShellOverlap 0 1 ≠ yukawaShellOverlap 0 0 :=
  ⟨shell_dim_three, yukawa_shell_symmetric, yukawa_shell_nonzero_overlap, yukawa_shell_not_diagonal⟩

end D0.Matter
