import Mathlib.LinearAlgebra.Matrix.PosDef
import Mathlib.Data.Real.StarOrdered
import Mathlib.Tactic

/-! Book 06. A nested pair of orthogonal projections has a positive
difference. All statements work over real and complex matrices. -/

namespace D0.Metrology

open Matrix

variable {n : ℕ} {K : Type*} [CommRing K] [StarRing K]
  (U P Q : Matrix (Fin n) (Fin n) K)

theorem psd_purification_inequality [PartialOrder K] (U Pi R : Matrix (Fin n) (Fin n) K)
    (hPih : Piᴴ = Pi) (hR : R.PosSemidef) :
    (Pi * Uᴴ * R * U * Pi).PosSemidef := by
  simpa only [conjTranspose_mul, hPih, mul_assoc] using hR.conjTranspose_mul_mul_same (U * Pi)

/-- The two directions of nesting agree by taking the adjoint. -/
theorem nesting_adjoint (hp : Pᴴ = P) (hq : Qᴴ = Q) (h : Q * P = Q) : P * Q = Q := by
  simpa only [conjTranspose_mul, hp, hq] using congrArg conjTranspose h

theorem nested_difference_gram (hp : Pᴴ = P) (hi : P * P = P) (hq : Qᴴ = Q)
    (hj : Q * Q = Q) (h : Q * P = Q) : (P - Q)ᴴ * (P - Q) = P - Q := by
  rw [conjTranspose_sub, hp, hq, sub_mul, mul_sub, mul_sub, hi, hj, h,
    nesting_adjoint P Q hp hq h, sub_self, sub_zero]

theorem proj_diff_posSemidef [PartialOrder K] [StarOrderedRing K] (PN Pi : Matrix (Fin n) (Fin n) K)
    (hPNh : PNᴴ = PN) (hPNi : PN * PN = PN) (hPih : Piᴴ = Pi) (hPii : Pi * Pi = Pi)
    (hsub : Pi * PN = Pi) : (PN - Pi).PosSemidef := by
  rw [← nested_difference_gram PN Pi hPNh hPNi hPih hPii hsub]
  exact posSemidef_conjTranspose_mul_self _

end D0.Metrology
