import Mathlib.LinearAlgebra.Dimension.Constructions
import Mathlib.Tactic

/-!
# D0-FROBENIUS-DIVISION-3D-001

For the integral Hamilton coordinates check multiplication and compute
the rank of the imaginary factor. The external classification concerns
finite-dimensional associative real division algebras. This computation
does not use that classification or identify space and time.
-/

namespace D0.Foundation

abbrev ImaginaryCoordinates := ℤ × ℤ × ℤ
abbrev Quat := ℤ × ImaginaryCoordinates

/-- Hamilton multiplication on the chosen integral coordinates. -/
def qmul (x y : Quat) : Quat :=
  (x.1 * y.1 - x.2.1 * y.2.1 - x.2.2.1 * y.2.2.1 - x.2.2.2 * y.2.2.2,
   x.1 * y.2.1 + x.2.1 * y.1 + x.2.2.1 * y.2.2.2 - x.2.2.2 * y.2.2.1,
   x.1 * y.2.2.1 - x.2.1 * y.2.2.2 + x.2.2.1 * y.1 + x.2.2.2 * y.2.1,
   x.1 * y.2.2.2 + x.2.1 * y.2.2.1 - x.2.2.1 * y.2.1 + x.2.2.2 * y.1)

def qi : Quat := (0, 1, 0, 0)
def qj : Quat := (0, 0, 1, 0)
def qk : Quat := (0, 0, 0, 1)
def qNegOne : Quat := (-1, 0, 0, 0)

/-- Rank of the imaginary factor over ℤ. -/
noncomputable def imaginaryDim : Nat := Module.finrank ℤ ImaginaryCoordinates

theorem i_sq : qmul qi qi = qNegOne := by decide
theorem j_sq : qmul qj qj = qNegOne := by decide
theorem k_sq : qmul qk qk = qNegOne := by decide
theorem ij_eq_k : qmul qi qj = qk := by decide
theorem hamilton_ijk : qmul (qmul qi qj) qk = qNegOne := by decide

theorem frobenius_division_3d :
    qmul qi qi = qNegOne ∧ qmul qj qj = qNegOne ∧ qmul qk qk = qNegOne ∧
    qmul qi qj = qk ∧ qmul (qmul qi qj) qk = qNegOne ∧ imaginaryDim = 3 :=
  ⟨i_sq, j_sq, k_sq, ij_eq_k, hamilton_ijk, by
    simp [imaginaryDim, ImaginaryCoordinates, Module.finrank_prod]⟩

end D0.Foundation
