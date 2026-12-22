import Mathlib.Data.Matrix.Basic
import Mathlib.Tactic
import D0.Algebra.AlbertTrilinearInvariant
import D0.Matter.YukawaShellOverlapMatrix

/-!
# Which traces see a shell coupling?

In the chosen frame the three diagonal idempotents are orthogonal.
The real off-diagonal entries are supplied by the shell matrix. A
single insertion gives no transition. Two insertions recover the binary
entries by squaring them. Neither the choice of frame nor physical
Yukawa couplings follow from this calculation.
-/

namespace D0.Matter.AlbertYukawaIntertwiner

open D0.Algebra.AlbertTrilinearInvariant
open D0.Matter

/-- Zero octonion. -/
def octZero : OctonionR := ⟨0, 0, 0, 0, 0, 0, 0, 0⟩

/-- The three canonical Peirce diagonal projectors in $J_3(\mathbb{O})$. -/
def pierceIdempotent (i : Fin 3) : AlbertElement :=
  if i = 0 then { d1 := 1, d2 := 0, d3 := 0, x := octZero, y := octZero, z := octZero }
  else if i = 1 then { d1 := 0, d2 := 1, d3 := 0, x := octZero, y := octZero, z := octZero }
  else { d1 := 0, d2 := 0, d3 := 1, x := octZero, y := octZero, z := octZero }

/-- Diagonal components of the Peirce idempotents. -/
def pierceDiag (i : Fin 3) : ℝ × ℝ × ℝ :=
  if i = 0 then (1, 0, 0)
  else if i = 1 then (0, 1, 0)
  else (0, 0, 1)

/-- Trace of each Peirce idempotent is 1. -/
theorem pierce_trace_one (i : Fin 3) : albertTrace (pierceIdempotent i) = 1 := by
  fin_cases i <;> norm_num [pierceIdempotent, albertTrace]

/-- Sum of the traces of the three Peirce idempotents is 3. -/
theorem pierce_trace_sum_three :
    albertTrace (pierceIdempotent 0) +
    albertTrace (pierceIdempotent 1) +
    albertTrace (pierceIdempotent 2) = 3 := by
  simp [pierceIdempotent, albertTrace]
  norm_num

/-- Diagonal Jordan multiplication of Peirce idempotents is orthogonal and idempotent:
$E_i \circ E_j = \delta_{ij} E_i$. -/
theorem pierce_diag_mul_orthogonal (i j : Fin 3) :
    diagJordanMul (pierceDiag i) (pierceDiag j) =
      if i = j then pierceDiag i else (0, 0, 0) := by
  fin_cases i <;> fin_cases j <;> norm_num [pierceDiag, diagJordanMul]

/-- Generation trilinear form evaluated on Peirce idempotents gives the Kronecker delta:
$T(E_i, E_j, E_k) = 1$ if $i = j = k$, else $0$. -/
theorem pierce_trilinear_diagonal (i j k : Fin 3) :
    generationTrilinear (pierceDiag i) (pierceDiag j) (pierceDiag k) =
      if i = j ∧ j = k then 1 else 0 := by
  fin_cases i <;> fin_cases j <;> fin_cases k <;> norm_num [pierceDiag, generationTrilinear]

/-- Place the supplied shell entries in the three real slots. -/
def shellOverlapAlbertElement : AlbertElement :=
  { d1 := 0
    d2 := 0
    d3 := 0
    x := ⟨(yukawaShellOverlap 1 2 : ℝ), 0, 0, 0, 0, 0, 0, 0⟩  -- (2,3) slot = 1
    y := ⟨(yukawaShellOverlap 0 2 : ℝ), 0, 0, 0, 0, 0, 0, 0⟩  -- (1,3) slot = 0
    z := ⟨(yukawaShellOverlap 0 1 : ℝ), 0, 0, 0, 0, 0, 0, 0⟩  -- (1,2) slot = 1
  }

/-- The shell overlap trace vanishes (purely off-diagonal coupling). -/
theorem shell_overlap_trace_zero : albertTrace shellOverlapAlbertElement = 0 := by
  simp [albertTrace, shellOverlapAlbertElement]

/-- The nearest-neighbor couplings are non-trivial in the Albert representation. -/
theorem shell_overlap_nearest_couplings :
    shellOverlapAlbertElement.z.c0 = 1 ∧
    shellOverlapAlbertElement.x.c0 = 1 ∧
    shellOverlapAlbertElement.y.c0 = 0 := by
  simp [shellOverlapAlbertElement, yukawaShellOverlap]

/-- D0-ALBERT-TO-YUKAWA-INTERTWINER-001. Diagonal products and three real slots. -/
theorem albert_to_yukawa_intertwiner_owner :
    (∀ i : Fin 3, albertTrace (pierceIdempotent i) = 1) ∧
    (∀ i j : Fin 3, diagJordanMul (pierceDiag i) (pierceDiag j) =
      if i = j then pierceDiag i else (0, 0, 0)) ∧
    (∀ i j k : Fin 3, generationTrilinear (pierceDiag i) (pierceDiag j) (pierceDiag k) =
      if i = j ∧ j = k then 1 else 0) ∧
    shellOverlapAlbertElement.z.c0 = 1 ∧
    shellOverlapAlbertElement.x.c0 = 1 ∧
    shellOverlapAlbertElement.y.c0 = 0 := by
  refine ⟨pierce_trace_one,
          pierce_diag_mul_orthogonal,
          pierce_trilinear_diagonal,
          shell_overlap_nearest_couplings.1,
          shell_overlap_nearest_couplings.2.1,
          shell_overlap_nearest_couplings.2.2⟩

/-- The symmetric real matrix recorded by the six scalar slots. -/
def realPart (A : AlbertElement) : Matrix (Fin 3) (Fin 3) ℝ :=
  !![A.d1, A.z.c0, A.y.c0; A.z.c0, A.d2, A.x.c0; A.y.c0, A.x.c0, A.d3]

open Matrix

abbrev RealShell := Matrix (Fin 3) (Fin 3) ℝ

def frame (i : Fin 3) : RealShell := single i i 1

theorem real_frame (i : Fin 3) : realPart (pierceIdempotent i) = frame i := by
  ext j k
  fin_cases i <;> fin_cases j <;> fin_cases k <;>
    simp (config := { decide := true }) [realPart, pierceIdempotent, octZero, frame]

theorem real_overlap : realPart shellOverlapAlbertElement =
    (yukawaShellOverlap.map fun x => (x : ℝ)) := by
  ext i j
  fin_cases i <;> fin_cases j <;>
    norm_num [realPart, shellOverlapAlbertElement, yukawaShellOverlap,
      show (![1, 0, 1] : Fin 3 → ℚ) 2 = 1 from rfl,
      show (![0, 1, 0] : Fin 3 → ℚ) 2 = 0 from rfl]

/-- A single insertion only sees the diagonal. With two insertions one
gets the product of the forward and reverse entries. -/
theorem frame_trace (M : RealShell) (i j : Fin 3) :
    (frame i * M * frame j).trace = (if i = j then M i i else 0) ∧
    (frame i * M * frame j * M).trace = M i j * M j i := by
  simp only [frame, single_mul_mul_single, one_mul, mul_one, trace_single_mul, smul_eq_mul]
  by_cases h : i = j
  · subst j
    simp [trace, single, ite_and]
  · simp [h, Ne.symm h, trace, single, ite_and]

theorem overlap_trace (i j : Fin 3) :
    let S := realPart shellOverlapAlbertElement
    (frame i * S * frame j).trace = 0 ∧
    (frame i * S * frame j * S).trace = (yukawaShellOverlap i j : ℝ) := by
  rw [real_overlap]
  simp only [(frame_trace _ _ _).1, (frame_trace _ _ _).2, map_apply]
  fin_cases i <;> fin_cases j <;> norm_num [yukawaShellOverlap]

end D0.Matter.AlbertYukawaIntertwiner
