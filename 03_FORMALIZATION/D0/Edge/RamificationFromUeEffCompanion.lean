import Mathlib.Data.Matrix.Basic
import Mathlib.LinearAlgebra.Matrix.Determinant.Basic
import Mathlib.Tactic

/-!
# D0-EDGE-RAMIFICATION-001 — companion identities

The matrices below are supplied. Specialising their cyclic identities
at `λ = 0` proves nilpotence. The diagonal control has nonzero fourth
power. See `04_CERTIFICATES/vp_ramification_edge_ueff_companion.py`
for the characteristic polynomials. Applying these blocks to the physical
edge resolvent, including the assignment of generations, remains open.
-/

namespace D0.Edge

open Matrix

/-- 4-cycle terminal-capacity companion block (charpoly `x⁴ − λ`). -/
def companionC4 (lam : ℚ) : Matrix (Fin 4) (Fin 4) ℚ :=
  !![0, 1, 0, 0; 0, 0, 1, 0; 0, 0, 0, 1; lam, 0, 0, 0]

/-- 3-cycle scene-rank companion block (charpoly `x³ − λ`). -/
def companionR3 (lam : ℚ) : Matrix (Fin 3) (Fin 3) ℚ :=
  !![0, 1, 0; 0, 0, 1; lam, 0, 0]

/-- Diagonal negative control with 4 distinct sheets. -/
def diagControl : Matrix (Fin 4) (Fin 4) ℚ :=
  !![1, 0, 0, 0; 0, 2, 0, 0; 0, 0, 3, 0; 0, 0, 0, 4]

/-- **4-cycle relation:** `C4⁴ = λ·I` (the companion satisfies its charpoly `x⁴ − λ`). -/
theorem companionC4_cyclic (lam : ℚ) :
    (companionC4 lam) ^ 4 = lam • (1 : Matrix (Fin 4) (Fin 4) ℚ) := by
  simp only [pow_succ, pow_zero, one_mul]
  unfold companionC4
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [Matrix.mul_apply, Fin.sum_univ_four, Matrix.smul_apply]

/-- **3-cycle relation:** `R3³ = λ·I` (the companion satisfies its charpoly `x³ − λ`). -/
theorem companionR3_cyclic (lam : ℚ) :
    (companionR3 lam) ^ 3 = lam • (1 : Matrix (Fin 3) (Fin 3) ℚ) := by
  simp only [pow_succ, pow_zero, one_mul]
  unfold companionR3
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [Matrix.mul_apply, Fin.sum_univ_three, Matrix.smul_apply]

/-- At zero `C4` becomes nilpotent (`C4⁴ = 0`). -/
theorem companionC4_nilpotent_at_zero : (companionC4 0) ^ 4 = 0 := by
  rw [companionC4_cyclic, zero_smul]

/-- At zero `R3` becomes nilpotent (`R3³ = 0`). -/
theorem companionR3_nilpotent_at_zero : (companionR3 0) ^ 3 = 0 := by
  rw [companionR3_cyclic, zero_smul]

/-- The diagonal control retains its first entry in the fourth power. -/
theorem diagControl_not_nilpotent : (diagControl) ^ 4 ≠ 0 := by
  have d : diagControl = diagonal ![1, 2, 3, 4] := by
    ext i j
    fin_cases i <;> fin_cases j <;> rfl
  rw [d, diagonal_pow]
  intro h
  have e := congrArg (fun A : Matrix (Fin 4) (Fin 4) ℚ => A 0 0) h
  norm_num at e

/-- The 4 control sheets are distinct (`1,2,3,4` pairwise distinct). -/
theorem diagControl_distinct_sheets :
    (1 : ℚ) ≠ 2 ∧ (1 : ℚ) ≠ 3 ∧ (1 : ℚ) ≠ 4 ∧ (2 : ℚ) ≠ 3 ∧ (2 : ℚ) ≠ 4 ∧ (3 : ℚ) ≠ 4 := by
  norm_num

/-- The two cyclic relations and their comparison with the diagonal control. -/
theorem ramification_companion_cover_cert :
    (∀ lam : ℚ, (companionC4 lam) ^ 4 = lam • (1 : Matrix (Fin 4) (Fin 4) ℚ)) ∧
    (∀ lam : ℚ, (companionR3 lam) ^ 3 = lam • (1 : Matrix (Fin 3) (Fin 3) ℚ)) ∧
    (companionC4 0) ^ 4 = 0 ∧
    (companionR3 0) ^ 3 = 0 ∧
    (diagControl) ^ 4 ≠ 0 :=
  ⟨companionC4_cyclic, companionR3_cyclic, companionC4_nilpotent_at_zero,
   companionR3_nilpotent_at_zero, diagControl_not_nilpotent⟩

end D0.Edge
