import Mathlib.Data.Matrix.Basic
import Mathlib.Tactic

/-! Exact finite counterexample: a normalized matrix trace can equal μ₂ while
its product with a finite Laplacian pseudoinverse stays finite rank. This file
does not construct an AF limit, singular trace, or a D0 Feshbach operator. -/
namespace DixmierFiniteControl

open Matrix

def lap : Matrix (Fin 3) (Fin 3) ℚ := !![2, -1, -1; -1, 2, -1; -1, -1, 2]
def pinv : Matrix (Fin 3) (Fin 3) ℚ := !![2/9, -1/9, -1/9; -1/9, 2/9, -1/9; -1/9, -1/9, 2/9]
def mu : ℚ := 12288/5

theorem lap_pinv_lap : lap * pinv * lap = lap := by
  ext i j
  fin_cases i <;> fin_cases j <;>
    norm_num [lap, pinv, Matrix.mul_apply, Fin.sum_univ_three, Matrix.cons_val_two]

theorem pinv_lap_pinv : pinv * lap * pinv = pinv := by
  ext i j
  fin_cases i <;> fin_cases j <;>
    norm_num [lap, pinv, Matrix.mul_apply, Fin.sum_univ_three, Matrix.cons_val_two]

theorem lap_pinv_symmetric : (lap * pinv).transpose = lap * pinv := by
  ext i j
  fin_cases i <;> fin_cases j <;>
    norm_num [lap, pinv, Matrix.mul_apply, Fin.sum_univ_three, Matrix.cons_val_two]

theorem pinv_lap_symmetric : (pinv * lap).transpose = pinv * lap := by
  ext i j
  fin_cases i <;> fin_cases j <;>
    norm_num [lap, pinv, Matrix.mul_apply, Fin.sum_univ_three, Matrix.cons_val_two]

theorem state_value_and_weighted_pinv_trace :
    (mu + mu + mu) / 3 = mu ∧
    (mu * pinv 0 0 + mu * pinv 1 1 + mu * pinv 2 2) = 8192 / 5 ∧
    0 < mu := by
  norm_num [mu, pinv, Matrix.cons_val_two]

#print axioms DixmierFiniteControl.lap_pinv_lap
#print axioms DixmierFiniteControl.state_value_and_weighted_pinv_trace
end DixmierFiniteControl
