import Mathlib.LinearAlgebra.Matrix.Determinant.Basic
import Mathlib.LinearAlgebra.Matrix.Nondegenerate
import Mathlib.LinearAlgebra.Matrix.Rank
import Mathlib.Tactic

/-!
# The metric-null Hessian complex owned by #270

This file formalizes the exact polarized symbol family in the repository's
unscaled symmetric-coordinate convention.  The four coefficient matrices are
the rational tables recorded by the merged #292 coefficientwise ledger; the
pointwise rank cover is the independent four-chart certificate from #270.

This is a finite symbol theorem.  It asserts neither a nonlinear gauge
symmetry nor a stress, infrared-germ, continuum, or global polynomial-module
claim.
-/

namespace D0.Geometry

open Matrix

noncomputable section

abbrev MetricNullInput := Fin 4 → ℂ
abbrev MetricNullQ := Fin 10 → ℂ
abbrev MetricNullOutput := Fin 24 → ℂ

/-- The ten symmetric slots `(00,01,02,03,11,12,13,22,23,33)`, with no
off-diagonal `sqrt 2` scaling. -/
def metricNullSymSlot : Fin 10 → Fin 4 × Fin 4
  | 0 => (0, 0)
  | 1 => (0, 1)
  | 2 => (0, 2)
  | 3 => (0, 3)
  | 4 => (1, 1)
  | 5 => (1, 2)
  | 6 => (1, 3)
  | 7 => (2, 2)
  | 8 => (2, 3)
  | 9 => (3, 3)

/-- Exact rational entries of the four coefficient matrices `C_r` from #292.
Rows are the 24 output slots; columns use `metricNullSymSlot`. -/
def metricNullCoeff (r : Fin 4) (i : Fin 24) (j : Fin 10) : ℚ :=
  match r.val, i.val, j.val with
  | 0, 6, 7 => -(1 : ℚ) / 2
  | 0, 6, 9 => -(1 : ℚ) / 2
  | 0, 7, 5 => (1 : ℚ) / 2
  | 0, 8, 6 => (1 : ℚ) / 2
  | 0, 9, 2 => (1 : ℚ) / 2
  | 0, 10, 3 => (1 : ℚ) / 2
  | 0, 12, 5 => (1 : ℚ) / 2
  | 0, 13, 4 => -(1 : ℚ) / 2
  | 0, 13, 9 => -(1 : ℚ) / 2
  | 0, 14, 8 => (1 : ℚ) / 2
  | 0, 15, 1 => -(1 : ℚ) / 2
  | 0, 17, 3 => (1 : ℚ) / 2
  | 0, 18, 6 => (1 : ℚ) / 2
  | 0, 19, 8 => (1 : ℚ) / 2
  | 0, 20, 4 => -(1 : ℚ) / 2
  | 0, 20, 7 => -(1 : ℚ) / 2
  | 0, 22, 1 => -(1 : ℚ) / 2
  | 0, 23, 2 => -(1 : ℚ) / 2
  | 1, 0, 7 => (1 : ℚ) / 2
  | 1, 0, 9 => (1 : ℚ) / 2
  | 1, 1, 5 => -(1 : ℚ) / 2
  | 1, 2, 6 => -(1 : ℚ) / 2
  | 1, 3, 2 => -(1 : ℚ) / 2
  | 1, 4, 3 => -(1 : ℚ) / 2
  | 1, 12, 2 => -(1 : ℚ) / 2
  | 1, 13, 1 => (1 : ℚ) / 2
  | 1, 15, 0 => (1 : ℚ) / 2
  | 1, 15, 9 => -(1 : ℚ) / 2
  | 1, 16, 8 => (1 : ℚ) / 2
  | 1, 17, 6 => -(1 : ℚ) / 2
  | 1, 18, 3 => -(1 : ℚ) / 2
  | 1, 20, 1 => (1 : ℚ) / 2
  | 1, 21, 8 => (1 : ℚ) / 2
  | 1, 22, 0 => (1 : ℚ) / 2
  | 1, 22, 7 => -(1 : ℚ) / 2
  | 1, 23, 5 => (1 : ℚ) / 2
  | 2, 0, 5 => -(1 : ℚ) / 2
  | 2, 1, 4 => (1 : ℚ) / 2
  | 2, 1, 9 => (1 : ℚ) / 2
  | 2, 2, 8 => -(1 : ℚ) / 2
  | 2, 3, 1 => (1 : ℚ) / 2
  | 2, 5, 3 => -(1 : ℚ) / 2
  | 2, 6, 2 => (1 : ℚ) / 2
  | 2, 7, 1 => -(1 : ℚ) / 2
  | 2, 9, 0 => -(1 : ℚ) / 2
  | 2, 9, 9 => (1 : ℚ) / 2
  | 2, 10, 8 => -(1 : ℚ) / 2
  | 2, 11, 6 => (1 : ℚ) / 2
  | 2, 19, 3 => -(1 : ℚ) / 2
  | 2, 20, 2 => (1 : ℚ) / 2
  | 2, 21, 6 => -(1 : ℚ) / 2
  | 2, 22, 5 => (1 : ℚ) / 2
  | 2, 23, 0 => (1 : ℚ) / 2
  | 2, 23, 4 => -(1 : ℚ) / 2
  | 3, 0, 6 => -(1 : ℚ) / 2
  | 3, 1, 8 => -(1 : ℚ) / 2
  | 3, 2, 4 => (1 : ℚ) / 2
  | 3, 2, 7 => (1 : ℚ) / 2
  | 3, 4, 1 => (1 : ℚ) / 2
  | 3, 5, 2 => (1 : ℚ) / 2
  | 3, 6, 3 => (1 : ℚ) / 2
  | 3, 8, 1 => -(1 : ℚ) / 2
  | 3, 9, 8 => -(1 : ℚ) / 2
  | 3, 10, 0 => -(1 : ℚ) / 2
  | 3, 10, 7 => (1 : ℚ) / 2
  | 3, 11, 5 => -(1 : ℚ) / 2
  | 3, 13, 3 => (1 : ℚ) / 2
  | 3, 14, 2 => -(1 : ℚ) / 2
  | 3, 15, 6 => (1 : ℚ) / 2
  | 3, 16, 5 => -(1 : ℚ) / 2
  | 3, 17, 0 => -(1 : ℚ) / 2
  | 3, 17, 4 => (1 : ℚ) / 2
  | _, _, _ => 0

/-- The exact complex 24-by-10 symbol `C(d)=Σᵣ dᵣ Cᵣ`. -/
def metricNullSymbol (d : MetricNullInput) : Matrix (Fin 24) (Fin 10) ℂ :=
  fun i j => ∑ r : Fin 4, d r * (metricNullCoeff r i j : ℂ)

/-- Unscaled coordinates of `d dᵀ` in the owner order. -/
def metricNullQ0 (d : MetricNullInput) : MetricNullQ :=
  fun j => let p := metricNullSymSlot j; d p.1 * d p.2

/-- First arrow of the fiber complex, `φ ↦ φ d dᵀ`. -/
def metricNullFirstArrow (d : MetricNullInput) : ℂ →ₗ[ℂ] MetricNullQ where
  toFun φ := φ • metricNullQ0 d
  map_add' φ ψ := by
    ext j
    simp only [Pi.add_apply, Pi.smul_apply, smul_eq_mul]
    ring
  map_smul' c φ := by
    ext j
    simp only [Pi.smul_apply, smul_eq_mul, RingHom.id_apply]
    ring_nf

/-- Second arrow of the fiber complex. -/
def metricNullSecondArrow (d : MetricNullInput) : MetricNullQ →ₗ[ℂ] MetricNullOutput :=
  (metricNullSymbol d).mulVecLin

/-- Expand only the ten-coordinate matrix-vector sum.  Keeping this separate
from the coefficient-table reduction prevents the finite table normalizer
from unfolding all 24 output rows at once. -/
private theorem metricNullMulVec_expand (M : Matrix (Fin 24) (Fin 10) ℂ)
    (v : MetricNullQ) (i : Fin 24) :
    (M *ᵥ v) i =
      M i 0 * v 0 + M i 1 * v 1 + M i 2 * v 2 + M i 3 * v 3 +
      M i 4 * v 4 + M i 5 * v 5 + M i 6 * v 6 + M i 7 * v 7 +
      M i 8 * v 8 + M i 9 * v 9 := by
  simp [Matrix.mulVec, dotProduct, Fin.sum_univ_succ]
  ring

/-- Expand the four linear character coefficients without unfolding the
24-by-10 sparse coefficient table. -/
private theorem metricNullSymbol_entry_expand (d : MetricNullInput)
    (i : Fin 24) (j : Fin 10) :
    metricNullSymbol d i j =
      d 0 * (metricNullCoeff 0 i j : ℂ) +
      d 1 * (metricNullCoeff 1 i j : ℂ) +
      d 2 * (metricNullCoeff 2 i j : ℂ) +
      d 3 * (metricNullCoeff 3 i j : ℂ) := by
  simp [metricNullSymbol, Fin.sum_univ_succ]
  ring

/-- The coefficientwise identity `C(d) vec_sym(d dᵀ)=0`, valid for all `d`. -/
theorem metricNullSymbol_q0 (d : MetricNullInput) :
    metricNullSecondArrow d (metricNullQ0 d) = 0 := by
  ext i
  change ((metricNullSymbol d) *ᵥ metricNullQ0 d) i = 0
  rw [metricNullMulVec_expand]
  fin_cases i <;>
    simp [metricNullSymbol_entry_expand, metricNullCoeff, metricNullQ0,
      metricNullSymSlot] <;> ring

/-- Normalize a nonzero projective chart by setting its selected coordinate
to one. The other coordinates remain free complex variables. -/
def metricNullChartInput (chart : Fin 4) (x : MetricNullInput) : MetricNullInput :=
  fun i => if i = chart then 1 else x i

/-- The row selectors for the exact nine-by-nine minors listed in the merged
#270 pointwise-rank certificate. -/
def metricNullChartMinorRows (chart : Fin 4) (minor : Fin 3) : Fin 9 → Fin 24 :=
  match chart.val, minor.val with
  | 0, 0 => ![6, 7, 8, 9, 10, 13, 14, 15, 20]
  | 0, 1 => ![0, 1, 2, 4, 5, 6, 7, 10, 13]
  | 1, 0 => ![0, 1, 2, 3, 4, 13, 15, 16, 22]
  | 1, 1 => ![0, 1, 2, 3, 4, 6, 9, 10, 15]
  | 1, 2 => ![0, 1, 2, 3, 4, 7, 9, 10, 15]
  | 2, 0 => ![0, 1, 2, 3, 5, 6, 9, 11, 23]
  | 2, 1 => ![0, 1, 2, 3, 4, 7, 9, 10, 15]
  | 2, 2 => ![0, 1, 2, 3, 5, 9, 13, 15, 17]
  | 3, 0 => ![0, 1, 2, 4, 5, 6, 10, 11, 17]
  | 3, 1 => ![0, 1, 2, 3, 4, 7, 9, 10, 15]
  | 3, 2 => ![0, 1, 2, 3, 5, 9, 13, 15, 17]
  | _, _ => ![6, 7, 8, 9, 10, 13, 14, 15, 20]

/-- The column selectors paired with `metricNullChartMinorRows`. -/
def metricNullChartMinorCols (chart : Fin 4) (minor : Fin 3) : Fin 9 → Fin 10 :=
  match chart.val, minor.val with
  | 0, 0 => ![1, 2, 3, 4, 5, 6, 7, 8, 9]
  | 0, 1 => ![0, 1, 2, 3, 4, 5, 6, 7, 8]
  | 1, 0 => ![0, 1, 2, 3, 5, 6, 7, 8, 9]
  | 1, 1 => ![0, 1, 2, 3, 4, 5, 6, 7, 8]
  | 1, 2 => ![0, 1, 2, 3, 4, 5, 6, 7, 8]
  | 2, 0 => ![0, 1, 2, 3, 4, 5, 6, 8, 9]
  | 2, 1 => ![0, 1, 2, 3, 4, 5, 6, 7, 8]
  | 2, 2 => ![0, 1, 2, 3, 4, 5, 6, 7, 8]
  | 3, 0 => ![0, 1, 2, 3, 4, 5, 6, 7, 8]
  | 3, 1 => ![0, 1, 2, 3, 4, 5, 6, 7, 8]
  | 3, 2 => ![0, 1, 2, 3, 4, 5, 6, 7, 8]
  | _, _ => ![1, 2, 3, 4, 5, 6, 7, 8, 9]

/-- The selected nine-by-nine submatrix of the normalized chart symbol. -/
def metricNullChartMinorMatrix (chart : Fin 4) (minor : Fin 3) (x : MetricNullInput) :
    Matrix (Fin 9) (Fin 9) ℂ :=
  (metricNullSymbol (metricNullChartInput chart x)).submatrix
    (metricNullChartMinorRows chart minor) (metricNullChartMinorCols chart minor)

/-- The explicit determinant polynomials recorded by the #270 chart cover.
There are two minors on chart zero and three on each other chart; the unused
third chart-zero slot repeats the first minor. -/
def metricNullChartMinorFormula (chart : Fin 4) (minor : Fin 3) (x : MetricNullInput) : ℂ :=
  let d := metricNullChartInput chart x
  match chart.val, minor.val with
  | 0, 0 => -((d 3 - 1) ^ 2 * (d 3 + 1) ^ 2) / 256
  | 0, 1 => (d 3) ^ 7 / 256
  | 1, 0 => -((d 3) ^ 2 + 1) ^ 2 / 256
  | 1, 1 => (d 3) ^ 4 * ((d 2) ^ 2 + (d 3) ^ 2) / 256
  | 1, 2 => -(d 2) * (d 3) ^ 4 / 256
  | 2, 0 => ((d 3) ^ 2 + 1) ^ 2 / 256
  | 2, 1 => -(d 1) ^ 4 * (d 3) ^ 4 / 256
  | 2, 2 => (d 3) ^ 4 * ((d 1) ^ 2 + (d 3) ^ 2) / 256
  | 3, 0 => -((d 2) ^ 2 + 1) ^ 2 / 256
  | 3, 1 => -(d 1) ^ 4 * d 2 / 256
  | 3, 2 => (d 2) ^ 3 * ((d 1) ^ 2 + 1) / 256
  | _, _ => -((d 3 - 1) ^ 2 * (d 3 + 1) ^ 2) / 256

/-- Sparse exact entries of the selected chart minors. This table is the
literal coefficient-table reduction of the #270 row and column selectors;
it keeps the determinant proof independent of recursive expansion of C_r. -/
private def metricNullChartMinorSparseEntryRaw (chart : Fin 4) (minor : Fin 3)
    (x : MetricNullInput) (i j : Fin 9) : ℂ :=
  match chart.val, minor.val, i.val, j.val with
  | 0, 0, 0, 1 => (x 2)/2
  | 0, 0, 0, 2 => (x 3)/2
  | 0, 0, 0, 6 => -1/2
  | 0, 0, 0, 8 => -1/2
  | 0, 0, 1, 0 => -(x 2)/2
  | 0, 0, 1, 4 => 1/2
  | 0, 0, 2, 0 => -(x 3)/2
  | 0, 0, 2, 5 => 1/2
  | 0, 0, 3, 1 => 1/2
  | 0, 0, 3, 7 => -(x 3)/2
  | 0, 0, 3, 8 => (x 2)/2
  | 0, 0, 4, 2 => 1/2
  | 0, 0, 4, 6 => (x 3)/2
  | 0, 0, 4, 7 => -(x 2)/2
  | 0, 0, 5, 0 => (x 1)/2
  | 0, 0, 5, 2 => (x 3)/2
  | 0, 0, 5, 3 => -1/2
  | 0, 0, 5, 8 => -1/2
  | 0, 0, 6, 1 => -(x 3)/2
  | 0, 0, 6, 7 => 1/2
  | 0, 0, 7, 0 => -1/2
  | 0, 0, 7, 5 => (x 3)/2
  | 0, 0, 7, 8 => -(x 1)/2
  | 0, 0, 8, 0 => (x 1)/2
  | 0, 0, 8, 1 => (x 2)/2
  | 0, 0, 8, 3 => -1/2
  | 0, 0, 8, 6 => -1/2
  | 0, 1, 0, 5 => -(x 2)/2
  | 0, 1, 0, 6 => -(x 3)/2
  | 0, 1, 0, 7 => (x 1)/2
  | 0, 1, 1, 4 => (x 2)/2
  | 0, 1, 1, 5 => -(x 1)/2
  | 0, 1, 1, 8 => -(x 3)/2
  | 0, 1, 2, 4 => (x 3)/2
  | 0, 1, 2, 6 => -(x 1)/2
  | 0, 1, 2, 7 => (x 3)/2
  | 0, 1, 2, 8 => -(x 2)/2
  | 0, 1, 3, 1 => (x 3)/2
  | 0, 1, 3, 3 => -(x 1)/2
  | 0, 1, 4, 2 => (x 3)/2
  | 0, 1, 4, 3 => -(x 2)/2
  | 0, 1, 5, 2 => (x 2)/2
  | 0, 1, 5, 3 => (x 3)/2
  | 0, 1, 5, 7 => -1/2
  | 0, 1, 6, 1 => -(x 2)/2
  | 0, 1, 6, 5 => 1/2
  | 0, 1, 7, 0 => -(x 3)/2
  | 0, 1, 7, 3 => 1/2
  | 0, 1, 7, 7 => (x 3)/2
  | 0, 1, 7, 8 => -(x 2)/2
  | 0, 1, 8, 1 => (x 1)/2
  | 0, 1, 8, 3 => (x 3)/2
  | 0, 1, 8, 4 => -1/2
  | 1, 0, 0, 4 => -(x 2)/2
  | 1, 0, 0, 5 => -(x 3)/2
  | 1, 0, 0, 6 => 1/2
  | 1, 0, 0, 8 => 1/2
  | 1, 0, 1, 4 => -1/2
  | 1, 0, 1, 7 => -(x 3)/2
  | 1, 0, 1, 8 => (x 2)/2
  | 1, 0, 2, 5 => -1/2
  | 1, 0, 2, 6 => (x 3)/2
  | 1, 0, 2, 7 => -(x 2)/2
  | 1, 0, 3, 1 => (x 2)/2
  | 1, 0, 3, 2 => -1/2
  | 1, 0, 4, 1 => (x 3)/2
  | 1, 0, 4, 3 => -1/2
  | 1, 0, 5, 1 => 1/2
  | 1, 0, 5, 3 => (x 3)/2
  | 1, 0, 5, 8 => -(x 0)/2
  | 1, 0, 6, 0 => 1/2
  | 1, 0, 6, 1 => -(x 0)/2
  | 1, 0, 6, 5 => (x 3)/2
  | 1, 0, 6, 8 => -1/2
  | 1, 0, 7, 4 => -(x 3)/2
  | 1, 0, 7, 7 => 1/2
  | 1, 0, 8, 0 => 1/2
  | 1, 0, 8, 1 => -(x 0)/2
  | 1, 0, 8, 4 => (x 2)/2
  | 1, 0, 8, 6 => -1/2
  | 1, 1, 0, 5 => -(x 2)/2
  | 1, 1, 0, 6 => -(x 3)/2
  | 1, 1, 0, 7 => 1/2
  | 1, 1, 1, 4 => (x 2)/2
  | 1, 1, 1, 5 => -1/2
  | 1, 1, 1, 8 => -(x 3)/2
  | 1, 1, 2, 4 => (x 3)/2
  | 1, 1, 2, 6 => -1/2
  | 1, 1, 2, 7 => (x 3)/2
  | 1, 1, 2, 8 => -(x 2)/2
  | 1, 1, 3, 1 => (x 2)/2
  | 1, 1, 3, 2 => -1/2
  | 1, 1, 4, 1 => (x 3)/2
  | 1, 1, 4, 3 => -1/2
  | 1, 1, 5, 2 => (x 2)/2
  | 1, 1, 5, 3 => (x 3)/2
  | 1, 1, 5, 7 => -(x 0)/2
  | 1, 1, 6, 0 => -(x 2)/2
  | 1, 1, 6, 2 => (x 0)/2
  | 1, 1, 6, 8 => -(x 3)/2
  | 1, 1, 7, 0 => -(x 3)/2
  | 1, 1, 7, 3 => (x 0)/2
  | 1, 1, 7, 7 => (x 3)/2
  | 1, 1, 7, 8 => -(x 2)/2
  | 1, 1, 8, 0 => 1/2
  | 1, 1, 8, 1 => -(x 0)/2
  | 1, 1, 8, 6 => (x 3)/2
  | 1, 2, 0, 5 => -(x 2)/2
  | 1, 2, 0, 6 => -(x 3)/2
  | 1, 2, 0, 7 => 1/2
  | 1, 2, 1, 4 => (x 2)/2
  | 1, 2, 1, 5 => -1/2
  | 1, 2, 1, 8 => -(x 3)/2
  | 1, 2, 2, 4 => (x 3)/2
  | 1, 2, 2, 6 => -1/2
  | 1, 2, 2, 7 => (x 3)/2
  | 1, 2, 2, 8 => -(x 2)/2
  | 1, 2, 3, 1 => (x 2)/2
  | 1, 2, 3, 2 => -1/2
  | 1, 2, 4, 1 => (x 3)/2
  | 1, 2, 4, 3 => -1/2
  | 1, 2, 5, 1 => -(x 2)/2
  | 1, 2, 5, 5 => (x 0)/2
  | 1, 2, 6, 0 => -(x 2)/2
  | 1, 2, 6, 2 => (x 0)/2
  | 1, 2, 6, 8 => -(x 3)/2
  | 1, 2, 7, 0 => -(x 3)/2
  | 1, 2, 7, 3 => (x 0)/2
  | 1, 2, 7, 7 => (x 3)/2
  | 1, 2, 7, 8 => -(x 2)/2
  | 1, 2, 8, 0 => 1/2
  | 1, 2, 8, 1 => -(x 0)/2
  | 1, 2, 8, 6 => (x 3)/2
  | 2, 0, 0, 5 => -1/2
  | 2, 0, 0, 6 => -(x 3)/2
  | 2, 0, 0, 8 => (x 1)/2
  | 2, 0, 1, 4 => 1/2
  | 2, 0, 1, 5 => -(x 1)/2
  | 2, 0, 1, 7 => -(x 3)/2
  | 2, 0, 1, 8 => 1/2
  | 2, 0, 2, 4 => (x 3)/2
  | 2, 0, 2, 6 => -(x 1)/2
  | 2, 0, 2, 7 => -1/2
  | 2, 0, 3, 1 => 1/2
  | 2, 0, 3, 2 => -(x 1)/2
  | 2, 0, 4, 2 => (x 3)/2
  | 2, 0, 4, 3 => -1/2
  | 2, 0, 5, 2 => 1/2
  | 2, 0, 5, 3 => (x 3)/2
  | 2, 0, 5, 8 => -(x 0)/2
  | 2, 0, 6, 0 => -1/2
  | 2, 0, 6, 2 => (x 0)/2
  | 2, 0, 6, 7 => -(x 3)/2
  | 2, 0, 6, 8 => 1/2
  | 2, 0, 7, 5 => -(x 3)/2
  | 2, 0, 7, 6 => 1/2
  | 2, 0, 8, 0 => 1/2
  | 2, 0, 8, 2 => -(x 0)/2
  | 2, 0, 8, 4 => -1/2
  | 2, 0, 8, 5 => (x 1)/2
  | 2, 1, 0, 5 => -1/2
  | 2, 1, 0, 6 => -(x 3)/2
  | 2, 1, 0, 7 => (x 1)/2
  | 2, 1, 1, 4 => 1/2
  | 2, 1, 1, 5 => -(x 1)/2
  | 2, 1, 1, 8 => -(x 3)/2
  | 2, 1, 2, 4 => (x 3)/2
  | 2, 1, 2, 6 => -(x 1)/2
  | 2, 1, 2, 7 => (x 3)/2
  | 2, 1, 2, 8 => -1/2
  | 2, 1, 3, 1 => 1/2
  | 2, 1, 3, 2 => -(x 1)/2
  | 2, 1, 4, 1 => (x 3)/2
  | 2, 1, 4, 3 => -(x 1)/2
  | 2, 1, 5, 1 => -1/2
  | 2, 1, 5, 5 => (x 0)/2
  | 2, 1, 6, 0 => -1/2
  | 2, 1, 6, 2 => (x 0)/2
  | 2, 1, 6, 8 => -(x 3)/2
  | 2, 1, 7, 0 => -(x 3)/2
  | 2, 1, 7, 3 => (x 0)/2
  | 2, 1, 7, 7 => (x 3)/2
  | 2, 1, 7, 8 => -1/2
  | 2, 1, 8, 0 => (x 1)/2
  | 2, 1, 8, 1 => -(x 0)/2
  | 2, 1, 8, 6 => (x 3)/2
  | 2, 2, 0, 5 => -1/2
  | 2, 2, 0, 6 => -(x 3)/2
  | 2, 2, 0, 7 => (x 1)/2
  | 2, 2, 1, 4 => 1/2
  | 2, 2, 1, 5 => -(x 1)/2
  | 2, 2, 1, 8 => -(x 3)/2
  | 2, 2, 2, 4 => (x 3)/2
  | 2, 2, 2, 6 => -(x 1)/2
  | 2, 2, 2, 7 => (x 3)/2
  | 2, 2, 2, 8 => -1/2
  | 2, 2, 3, 1 => 1/2
  | 2, 2, 3, 2 => -(x 1)/2
  | 2, 2, 4, 2 => (x 3)/2
  | 2, 2, 4, 3 => -1/2
  | 2, 2, 5, 0 => -1/2
  | 2, 2, 5, 2 => (x 0)/2
  | 2, 2, 5, 8 => -(x 3)/2
  | 2, 2, 6, 1 => (x 1)/2
  | 2, 2, 6, 3 => (x 3)/2
  | 2, 2, 6, 4 => -(x 0)/2
  | 2, 2, 7, 0 => (x 1)/2
  | 2, 2, 7, 1 => -(x 0)/2
  | 2, 2, 7, 6 => (x 3)/2
  | 2, 2, 8, 0 => -(x 3)/2
  | 2, 2, 8, 3 => (x 0)/2
  | 2, 2, 8, 4 => (x 3)/2
  | 2, 2, 8, 6 => -(x 1)/2
  | 3, 0, 0, 5 => -(x 2)/2
  | 3, 0, 0, 6 => -1/2
  | 3, 0, 0, 7 => (x 1)/2
  | 3, 0, 1, 4 => (x 2)/2
  | 3, 0, 1, 5 => -(x 1)/2
  | 3, 0, 1, 8 => -1/2
  | 3, 0, 2, 4 => 1/2
  | 3, 0, 2, 6 => -(x 1)/2
  | 3, 0, 2, 7 => 1/2
  | 3, 0, 2, 8 => -(x 2)/2
  | 3, 0, 3, 1 => 1/2
  | 3, 0, 3, 3 => -(x 1)/2
  | 3, 0, 4, 2 => 1/2
  | 3, 0, 4, 3 => -(x 2)/2
  | 3, 0, 5, 2 => (x 2)/2
  | 3, 0, 5, 3 => 1/2
  | 3, 0, 5, 7 => -(x 0)/2
  | 3, 0, 6, 0 => -1/2
  | 3, 0, 6, 3 => (x 0)/2
  | 3, 0, 6, 7 => 1/2
  | 3, 0, 6, 8 => -(x 2)/2
  | 3, 0, 7, 5 => -1/2
  | 3, 0, 7, 6 => (x 2)/2
  | 3, 0, 8, 0 => -1/2
  | 3, 0, 8, 3 => (x 0)/2
  | 3, 0, 8, 4 => 1/2
  | 3, 0, 8, 6 => -(x 1)/2
  | 3, 1, 0, 5 => -(x 2)/2
  | 3, 1, 0, 6 => -1/2
  | 3, 1, 0, 7 => (x 1)/2
  | 3, 1, 1, 4 => (x 2)/2
  | 3, 1, 1, 5 => -(x 1)/2
  | 3, 1, 1, 8 => -1/2
  | 3, 1, 2, 4 => 1/2
  | 3, 1, 2, 6 => -(x 1)/2
  | 3, 1, 2, 7 => 1/2
  | 3, 1, 2, 8 => -(x 2)/2
  | 3, 1, 3, 1 => (x 2)/2
  | 3, 1, 3, 2 => -(x 1)/2
  | 3, 1, 4, 1 => 1/2
  | 3, 1, 4, 3 => -(x 1)/2
  | 3, 1, 5, 1 => -(x 2)/2
  | 3, 1, 5, 5 => (x 0)/2
  | 3, 1, 6, 0 => -(x 2)/2
  | 3, 1, 6, 2 => (x 0)/2
  | 3, 1, 6, 8 => -1/2
  | 3, 1, 7, 0 => -1/2
  | 3, 1, 7, 3 => (x 0)/2
  | 3, 1, 7, 7 => 1/2
  | 3, 1, 7, 8 => -(x 2)/2
  | 3, 1, 8, 0 => (x 1)/2
  | 3, 1, 8, 1 => -(x 0)/2
  | 3, 1, 8, 6 => 1/2
  | 3, 2, 0, 5 => -(x 2)/2
  | 3, 2, 0, 6 => -1/2
  | 3, 2, 0, 7 => (x 1)/2
  | 3, 2, 1, 4 => (x 2)/2
  | 3, 2, 1, 5 => -(x 1)/2
  | 3, 2, 1, 8 => -1/2
  | 3, 2, 2, 4 => 1/2
  | 3, 2, 2, 6 => -(x 1)/2
  | 3, 2, 2, 7 => 1/2
  | 3, 2, 2, 8 => -(x 2)/2
  | 3, 2, 3, 1 => (x 2)/2
  | 3, 2, 3, 2 => -(x 1)/2
  | 3, 2, 4, 2 => 1/2
  | 3, 2, 4, 3 => -(x 2)/2
  | 3, 2, 5, 0 => -(x 2)/2
  | 3, 2, 5, 2 => (x 0)/2
  | 3, 2, 5, 8 => -1/2
  | 3, 2, 6, 1 => (x 1)/2
  | 3, 2, 6, 3 => 1/2
  | 3, 2, 6, 4 => -(x 0)/2
  | 3, 2, 7, 0 => (x 1)/2
  | 3, 2, 7, 1 => -(x 0)/2
  | 3, 2, 7, 6 => 1/2
  | 3, 2, 8, 0 => -1/2
  | 3, 2, 8, 3 => (x 0)/2
  | 3, 2, 8, 4 => 1/2
  | 3, 2, 8, 6 => -(x 1)/2
  | 0, 2, 0, 1 => (x 2)/2
  | 0, 2, 0, 2 => (x 3)/2
  | 0, 2, 0, 6 => -1/2
  | 0, 2, 0, 8 => -1/2
  | 0, 2, 1, 0 => -(x 2)/2
  | 0, 2, 1, 4 => 1/2
  | 0, 2, 2, 0 => -(x 3)/2
  | 0, 2, 2, 5 => 1/2
  | 0, 2, 3, 1 => 1/2
  | 0, 2, 3, 7 => -(x 3)/2
  | 0, 2, 3, 8 => (x 2)/2
  | 0, 2, 4, 2 => 1/2
  | 0, 2, 4, 6 => (x 3)/2
  | 0, 2, 4, 7 => -(x 2)/2
  | 0, 2, 5, 0 => (x 1)/2
  | 0, 2, 5, 2 => (x 3)/2
  | 0, 2, 5, 3 => -1/2
  | 0, 2, 5, 8 => -1/2
  | 0, 2, 6, 1 => -(x 3)/2
  | 0, 2, 6, 7 => 1/2
  | 0, 2, 7, 0 => -1/2
  | 0, 2, 7, 5 => (x 3)/2
  | 0, 2, 7, 8 => -(x 1)/2
  | 0, 2, 8, 0 => (x 1)/2
  | 0, 2, 8, 1 => (x 2)/2
  | 0, 2, 8, 3 => -1/2
  | 0, 2, 8, 6 => -1/2
  | _, _, _, _ => 0

/-- Structural column support of each row of the sparse minor tables.
The sets depend only on the exact zero pattern, not on values of the
remaining complex variables. -/
def metricNullChartMinorSparseRowSupport (chart : Fin 4) (minor : Fin 3)
    (i : Fin 9) : Finset (Fin 9) :=
  match chart.val, minor.val, i.val with
  | 0, 0, 0 => {1, 2, 6, 8}
  | 0, 0, 1 => {0, 4}
  | 0, 0, 2 => {0, 5}
  | 0, 0, 3 => {1, 7, 8}
  | 0, 0, 4 => {2, 6, 7}
  | 0, 0, 5 => {0, 2, 3, 8}
  | 0, 0, 6 => {1, 7}
  | 0, 0, 7 => {0, 5, 8}
  | 0, 0, 8 => {0, 1, 3, 6}
  | 0, 1, 0 => {5, 6, 7}
  | 0, 1, 1 => {4, 5, 8}
  | 0, 1, 2 => {4, 6, 7, 8}
  | 0, 1, 3 => {1, 3}
  | 0, 1, 4 => {2, 3}
  | 0, 1, 5 => {2, 3, 7}
  | 0, 1, 6 => {1, 5}
  | 0, 1, 7 => {0, 3, 7, 8}
  | 0, 1, 8 => {1, 3, 4}
  | 1, 0, 0 => {4, 5, 6, 8}
  | 1, 0, 1 => {4, 7, 8}
  | 1, 0, 2 => {5, 6, 7}
  | 1, 0, 3 => {1, 2}
  | 1, 0, 4 => {1, 3}
  | 1, 0, 5 => {1, 3, 8}
  | 1, 0, 6 => {0, 1, 5, 8}
  | 1, 0, 7 => {4, 7}
  | 1, 0, 8 => {0, 1, 4, 6}
  | 1, 1, 0 => {5, 6, 7}
  | 1, 1, 1 => {4, 5, 8}
  | 1, 1, 2 => {4, 6, 7, 8}
  | 1, 1, 3 => {1, 2}
  | 1, 1, 4 => {1, 3}
  | 1, 1, 5 => {2, 3, 7}
  | 1, 1, 6 => {0, 2, 8}
  | 1, 1, 7 => {0, 3, 7, 8}
  | 1, 1, 8 => {0, 1, 6}
  | 1, 2, 0 => {5, 6, 7}
  | 1, 2, 1 => {4, 5, 8}
  | 1, 2, 2 => {4, 6, 7, 8}
  | 1, 2, 3 => {1, 2}
  | 1, 2, 4 => {1, 3}
  | 1, 2, 5 => {1, 5}
  | 1, 2, 6 => {0, 2, 8}
  | 1, 2, 7 => {0, 3, 7, 8}
  | 1, 2, 8 => {0, 1, 6}
  | 2, 0, 0 => {5, 6, 8}
  | 2, 0, 1 => {4, 5, 7, 8}
  | 2, 0, 2 => {4, 6, 7}
  | 2, 0, 3 => {1, 2}
  | 2, 0, 4 => {2, 3}
  | 2, 0, 5 => {2, 3, 8}
  | 2, 0, 6 => {0, 2, 7, 8}
  | 2, 0, 7 => {5, 6}
  | 2, 0, 8 => {0, 2, 4, 5}
  | 2, 1, 0 => {5, 6, 7}
  | 2, 1, 1 => {4, 5, 8}
  | 2, 1, 2 => {4, 6, 7, 8}
  | 2, 1, 3 => {1, 2}
  | 2, 1, 4 => {1, 3}
  | 2, 1, 5 => {1, 5}
  | 2, 1, 6 => {0, 2, 8}
  | 2, 1, 7 => {0, 3, 7, 8}
  | 2, 1, 8 => {0, 1, 6}
  | 2, 2, 0 => {5, 6, 7}
  | 2, 2, 1 => {4, 5, 8}
  | 2, 2, 2 => {4, 6, 7, 8}
  | 2, 2, 3 => {1, 2}
  | 2, 2, 4 => {2, 3}
  | 2, 2, 5 => {0, 2, 8}
  | 2, 2, 6 => {1, 3, 4}
  | 2, 2, 7 => {0, 1, 6}
  | 2, 2, 8 => {0, 3, 4, 6}
  | 3, 0, 0 => {5, 6, 7}
  | 3, 0, 1 => {4, 5, 8}
  | 3, 0, 2 => {4, 6, 7, 8}
  | 3, 0, 3 => {1, 3}
  | 3, 0, 4 => {2, 3}
  | 3, 0, 5 => {2, 3, 7}
  | 3, 0, 6 => {0, 3, 7, 8}
  | 3, 0, 7 => {5, 6}
  | 3, 0, 8 => {0, 3, 4, 6}
  | 3, 1, 0 => {5, 6, 7}
  | 3, 1, 1 => {4, 5, 8}
  | 3, 1, 2 => {4, 6, 7, 8}
  | 3, 1, 3 => {1, 2}
  | 3, 1, 4 => {1, 3}
  | 3, 1, 5 => {1, 5}
  | 3, 1, 6 => {0, 2, 8}
  | 3, 1, 7 => {0, 3, 7, 8}
  | 3, 1, 8 => {0, 1, 6}
  | 3, 2, 0 => {5, 6, 7}
  | 3, 2, 1 => {4, 5, 8}
  | 3, 2, 2 => {4, 6, 7, 8}
  | 3, 2, 3 => {1, 2}
  | 3, 2, 4 => {2, 3}
  | 3, 2, 5 => {0, 2, 8}
  | 3, 2, 6 => {1, 3, 4}
  | 3, 2, 7 => {0, 1, 6}
  | 3, 2, 8 => {0, 3, 4, 6}
  | 0, 2, 0 => {1, 2, 6, 8}
  | 0, 2, 1 => {0, 4}
  | 0, 2, 2 => {0, 5}
  | 0, 2, 3 => {1, 7, 8}
  | 0, 2, 4 => {2, 6, 7}
  | 0, 2, 5 => {0, 2, 3, 8}
  | 0, 2, 6 => {1, 7}
  | 0, 2, 7 => {0, 5, 8}
  | 0, 2, 8 => {0, 1, 3, 6}
  | _, _, _ => ∅

/-- The structural support guard makes every omitted entry definitionally zero.
The raw coefficient cases are retained verbatim from the exact #270 minor
table; the guard is also checked against the original symbol below. -/
def metricNullChartMinorSparseEntry (chart : Fin 4) (minor : Fin 3)
    (x : MetricNullInput) (i j : Fin 9) : ℂ :=
  if j ∈ metricNullChartMinorSparseRowSupport chart minor i then
    metricNullChartMinorSparseEntryRaw chart minor x i j
  else 0

private theorem metricNullChartMinorSparseEntry_zero_of_not_supported
    (chart : Fin 4) (minor : Fin 3) (x : MetricNullInput)
    (i j : Fin 9)
    (h : j ∉ metricNullChartMinorSparseRowSupport chart minor i) :
    metricNullChartMinorSparseEntry chart minor x i j = 0 := by
  classical
  simp [metricNullChartMinorSparseEntry, h]

private def metricNullDeletedSupport {n : ℕ}
    (S : Fin (n + 1) → Finset (Fin (n + 1))) (j : Fin (n + 1)) :
    Fin n → Finset (Fin n) := by
  classical
  exact fun i => Finset.univ.filter (fun k => j.succAbove k ∈ S i.succ)

/-- Recursive Laplace evaluation which visits only columns in the structural
support of the current first row. This evaluator avoids generating zero
branches of a dense determinant expression while remaining definitionally
the same signed Laplace expansion. -/
private def metricNullSparseDet : (n : ℕ) →
    Matrix (Fin n) (Fin n) ℂ → (Fin n → Finset (Fin n)) → ℂ
  | 0, _, _ => 1
  | n + 1, A, S =>
      ∑ j : Fin (n + 1),
        if j ∈ S 0 then
          (-1 : ℂ) ^ j.val * A 0 j *
            metricNullSparseDet n (A.submatrix Fin.succ j.succAbove)
              (metricNullDeletedSupport S j)
        else 0

private theorem metricNullSparseDet_succ {n : ℕ}
    (A : Matrix (Fin (n + 1)) (Fin (n + 1)) ℂ)
    (S : Fin (n + 1) → Finset (Fin (n + 1))) :
    metricNullSparseDet (n + 1) A S =
      ∑ j : Fin (n + 1),
        if j ∈ S 0 then
          (-1 : ℂ) ^ j.val * A 0 j *
            metricNullSparseDet n (A.submatrix Fin.succ j.succAbove)
              (metricNullDeletedSupport S j)
        else 0 := rfl

private theorem metricNullSparseDet_zero
    (A : Matrix (Fin 0) (Fin 0) ℂ) (S : Fin 0 → Finset (Fin 0)) :
    metricNullSparseDet 0 A S = 1 := rfl

private theorem metricNullSparseDet_eq_det (n : ℕ)
    (A : Matrix (Fin n) (Fin n) ℂ) (S : Fin n → Finset (Fin n))
    (hS : ∀ i j, j ∉ S i → A i j = 0) :
    metricNullSparseDet n A S = A.det := by
  induction n generalizing A S with
  | zero => simp [metricNullSparseDet]
  | succ n ih =>
      rw [metricNullSparseDet, Matrix.det_succ_row_zero]
      apply Finset.sum_congr rfl
      intro j hj
      by_cases hmem : j ∈ S 0
      · simp only [if_pos hmem]
        have hS' : ∀ i k, k ∉ metricNullDeletedSupport S j i →
            (A.submatrix Fin.succ j.succAbove) i k = 0 := by
          intro i k hk
          apply hS i.succ (j.succAbove k)
          intro hmem'
          apply hk
          simpa [metricNullDeletedSupport, Finset.mem_filter] using hmem'
        rw [ih (A.submatrix Fin.succ j.succAbove)
          (metricNullDeletedSupport S j) hS']
      · simp [hmem, hS 0 j hmem]

def metricNullChartMinorSparseMatrix (chart : Fin 4) (minor : Fin 3)
    (x : MetricNullInput) : Matrix (Fin 9) (Fin 9) ℂ :=
  fun i j => metricNullChartMinorSparseEntry chart minor x i j

+set_option maxHeartbeats 1000000 in
private theorem metricNullChartMinorMatrix_eq_sparse_00 (x : MetricNullInput) :
    metricNullChartMinorMatrix 0 0 x =
      metricNullChartMinorSparseMatrix 0 0 x := by
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [metricNullChartMinorMatrix, metricNullChartInput,
      metricNullChartMinorRows, metricNullChartMinorCols,
      metricNullChartMinorSparseMatrix, metricNullChartMinorSparseEntry,
      metricNullChartMinorSparseEntryRaw, metricNullChartMinorSparseRowSupport,
      metricNullSymbol_entry_expand, metricNullCoeff] <;> ring

set_option maxHeartbeats 1000000 in
private theorem metricNullChartMinorMatrix_eq_sparse_01 (x : MetricNullInput) :
    metricNullChartMinorMatrix 0 1 x =
      metricNullChartMinorSparseMatrix 0 1 x := by
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [metricNullChartMinorMatrix, metricNullChartInput,
      metricNullChartMinorRows, metricNullChartMinorCols,
      metricNullChartMinorSparseMatrix, metricNullChartMinorSparseEntry,
      metricNullChartMinorSparseEntryRaw, metricNullChartMinorSparseRowSupport,
      metricNullSymbol_entry_expand, metricNullCoeff] <;> ring

set_option maxHeartbeats 1000000 in
private theorem metricNullChartMinorMatrix_eq_sparse_02 (x : MetricNullInput) :
    metricNullChartMinorMatrix 0 2 x =
      metricNullChartMinorSparseMatrix 0 2 x := by
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [metricNullChartMinorMatrix, metricNullChartInput,
      metricNullChartMinorRows, metricNullChartMinorCols,
      metricNullChartMinorSparseMatrix, metricNullChartMinorSparseEntry,
      metricNullChartMinorSparseEntryRaw, metricNullChartMinorSparseRowSupport,
      metricNullSymbol_entry_expand, metricNullCoeff] <;> ring

set_option maxHeartbeats 1000000 in
private theorem metricNullChartMinorMatrix_eq_sparse_10 (x : MetricNullInput) :
    metricNullChartMinorMatrix 1 0 x =
      metricNullChartMinorSparseMatrix 1 0 x := by
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [metricNullChartMinorMatrix, metricNullChartInput,
      metricNullChartMinorRows, metricNullChartMinorCols,
      metricNullChartMinorSparseMatrix, metricNullChartMinorSparseEntry,
      metricNullChartMinorSparseEntryRaw, metricNullChartMinorSparseRowSupport,
      metricNullSymbol_entry_expand, metricNullCoeff] <;> ring

set_option maxHeartbeats 1000000 in
private theorem metricNullChartMinorMatrix_eq_sparse_11 (x : MetricNullInput) :
    metricNullChartMinorMatrix 1 1 x =
      metricNullChartMinorSparseMatrix 1 1 x := by
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [metricNullChartMinorMatrix, metricNullChartInput,
      metricNullChartMinorRows, metricNullChartMinorCols,
      metricNullChartMinorSparseMatrix, metricNullChartMinorSparseEntry,
      metricNullChartMinorSparseEntryRaw, metricNullChartMinorSparseRowSupport,
      metricNullSymbol_entry_expand, metricNullCoeff] <;> ring

set_option maxHeartbeats 1000000 in
private theorem metricNullChartMinorMatrix_eq_sparse_12 (x : MetricNullInput) :
    metricNullChartMinorMatrix 1 2 x =
      metricNullChartMinorSparseMatrix 1 2 x := by
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [metricNullChartMinorMatrix, metricNullChartInput,
      metricNullChartMinorRows, metricNullChartMinorCols,
      metricNullChartMinorSparseMatrix, metricNullChartMinorSparseEntry,
      metricNullChartMinorSparseEntryRaw, metricNullChartMinorSparseRowSupport,
      metricNullSymbol_entry_expand, metricNullCoeff] <;> ring

set_option maxHeartbeats 1000000 in
private theorem metricNullChartMinorMatrix_eq_sparse_20 (x : MetricNullInput) :
    metricNullChartMinorMatrix 2 0 x =
      metricNullChartMinorSparseMatrix 2 0 x := by
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [metricNullChartMinorMatrix, metricNullChartInput,
      metricNullChartMinorRows, metricNullChartMinorCols,
      metricNullChartMinorSparseMatrix, metricNullChartMinorSparseEntry,
      metricNullChartMinorSparseEntryRaw, metricNullChartMinorSparseRowSupport,
      metricNullSymbol_entry_expand, metricNullCoeff] <;> ring

set_option maxHeartbeats 1000000 in
private theorem metricNullChartMinorMatrix_eq_sparse_21 (x : MetricNullInput) :
    metricNullChartMinorMatrix 2 1 x =
      metricNullChartMinorSparseMatrix 2 1 x := by
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [metricNullChartMinorMatrix, metricNullChartInput,
      metricNullChartMinorRows, metricNullChartMinorCols,
      metricNullChartMinorSparseMatrix, metricNullChartMinorSparseEntry,
      metricNullChartMinorSparseEntryRaw, metricNullChartMinorSparseRowSupport,
      metricNullSymbol_entry_expand, metricNullCoeff] <;> ring

set_option maxHeartbeats 1000000 in
private theorem metricNullChartMinorMatrix_eq_sparse_22 (x : MetricNullInput) :
    metricNullChartMinorMatrix 2 2 x =
      metricNullChartMinorSparseMatrix 2 2 x := by
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [metricNullChartMinorMatrix, metricNullChartInput,
      metricNullChartMinorRows, metricNullChartMinorCols,
      metricNullChartMinorSparseMatrix, metricNullChartMinorSparseEntry,
      metricNullChartMinorSparseEntryRaw, metricNullChartMinorSparseRowSupport,
      metricNullSymbol_entry_expand, metricNullCoeff] <;> ring

set_option maxHeartbeats 1000000 in
private theorem metricNullChartMinorMatrix_eq_sparse_30 (x : MetricNullInput) :
    metricNullChartMinorMatrix 3 0 x =
      metricNullChartMinorSparseMatrix 3 0 x := by
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [metricNullChartMinorMatrix, metricNullChartInput,
      metricNullChartMinorRows, metricNullChartMinorCols,
      metricNullChartMinorSparseMatrix, metricNullChartMinorSparseEntry,
      metricNullChartMinorSparseEntryRaw, metricNullChartMinorSparseRowSupport,
      metricNullSymbol_entry_expand, metricNullCoeff] <;> ring

set_option maxHeartbeats 1000000 in
private theorem metricNullChartMinorMatrix_eq_sparse_31 (x : MetricNullInput) :
    metricNullChartMinorMatrix 3 1 x =
      metricNullChartMinorSparseMatrix 3 1 x := by
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [metricNullChartMinorMatrix, metricNullChartInput,
      metricNullChartMinorRows, metricNullChartMinorCols,
      metricNullChartMinorSparseMatrix, metricNullChartMinorSparseEntry,
      metricNullChartMinorSparseEntryRaw, metricNullChartMinorSparseRowSupport,
      metricNullSymbol_entry_expand, metricNullCoeff] <;> ring

set_option maxHeartbeats 1000000 in
private theorem metricNullChartMinorMatrix_eq_sparse_32 (x : MetricNullInput) :
    metricNullChartMinorMatrix 3 2 x =
      metricNullChartMinorSparseMatrix 3 2 x := by
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [metricNullChartMinorMatrix, metricNullChartInput,
      metricNullChartMinorRows, metricNullChartMinorCols,
      metricNullChartMinorSparseMatrix, metricNullChartMinorSparseEntry,
      metricNullChartMinorSparseEntryRaw, metricNullChartMinorSparseRowSupport,
      metricNullSymbol_entry_expand, metricNullCoeff] <;> ring


theorem metricNullChartMinorMatrix_eq_sparse (chart : Fin 4) (minor : Fin 3)
    (x : MetricNullInput) :
    metricNullChartMinorMatrix chart minor x = metricNullChartMinorSparseMatrix chart minor x := by
  fin_cases chart
  · fin_cases minor
    · exact metricNullChartMinorMatrix_eq_sparse_00 x
    · exact metricNullChartMinorMatrix_eq_sparse_01 x
    · exact metricNullChartMinorMatrix_eq_sparse_02 x
  · fin_cases minor
    · exact metricNullChartMinorMatrix_eq_sparse_10 x
    · exact metricNullChartMinorMatrix_eq_sparse_11 x
    · exact metricNullChartMinorMatrix_eq_sparse_12 x
  · fin_cases minor
    · exact metricNullChartMinorMatrix_eq_sparse_20 x
    · exact metricNullChartMinorMatrix_eq_sparse_21 x
    · exact metricNullChartMinorMatrix_eq_sparse_22 x
  · fin_cases minor
    · exact metricNullChartMinorMatrix_eq_sparse_30 x
    · exact metricNullChartMinorMatrix_eq_sparse_31 x
    · exact metricNullChartMinorMatrix_eq_sparse_32 x

/-- On each normalized chart, the selected nine-by-nine minors generate the
unit ideal. These are explicit Bezout identities, not a sampled no-common-zero
claim. The determinant-to-polynomial identities are proved below. -/
theorem metricNullChart0_unitIdeal (x : MetricNullInput) :
    1 = (-256 * (1 + 2 * (x 3) ^ 2 + 3 * (x 3) ^ 4 + 4 * (x 3) ^ 6)) *
          metricNullChartMinorFormula 0 0 x +
        (256 * (5 * (x 3) - 4 * (x 3) ^ 3)) * metricNullChartMinorFormula 0 1 x := by
  simp [metricNullChartMinorFormula, metricNullChartInput] <;> ring

theorem metricNullChart1_unitIdeal (x : MetricNullInput) :
    1 = (-256 * (1 - 2 * (x 3) ^ 2 + 3 * (x 3) ^ 4)) *
          metricNullChartMinorFormula 1 0 x +
        (256 * (-4 - 3 * (x 3) ^ 2)) *
          (metricNullChartMinorFormula 1 1 x + (x 2) * metricNullChartMinorFormula 1 2 x) := by
  simp [metricNullChartMinorFormula, metricNullChartInput] <;> ring

theorem metricNullChart2_unitIdeal (x : MetricNullInput) :
    1 = (256 * (4 * (x 3) ^ 4 * (x 1) ^ 2 + 3 * (x 3) ^ 4 - 2 * (x 3) ^ 2 + 1)) *
          metricNullChartMinorFormula 2 0 x +
        (256 * (-1 - 4 * ((x 3) ^ 2 + 1))) * metricNullChartMinorFormula 2 1 x +
        (256 * (-(x 1) ^ 2 - 1 - ((x 3) ^ 2 + 1) * (4 * (x 1) ^ 2 + 3))) *
          metricNullChartMinorFormula 2 2 x := by
  simp [metricNullChartMinorFormula, metricNullChartInput] <;> ring

theorem metricNullChart3_unitIdeal (x : MetricNullInput) :
    1 = (256 * (x 2) * (1 + (x 2) ^ 2 + 1)) *
          metricNullChartMinorFormula 3 1 x +
        (-256 * (x 2) * ((x 1) ^ 2 - 1) * (1 + (x 2) ^ 2 + 1) ^ 2) *
          metricNullChartMinorFormula 3 2 x +
        (-256 * ((x 2) ^ 4 * (x 1) ^ 4 - (x 2) ^ 4 +
          2 * (x 2) ^ 2 * (x 1) ^ 4 - 2 * (x 2) ^ 2 + 1)) *
          metricNullChartMinorFormula 3 0 x := by
  simp [metricNullChartMinorFormula, metricNullChartInput] <;> ring

private theorem metricNullChartMinorSparseDetFormula_00 (x : MetricNullInput) :
    (metricNullChartMinorSparseMatrix 0 0 x).det =
      metricNullChartMinorFormula 0 0 x := by
  rw [← metricNullSparseDet_eq_det 9 (metricNullChartMinorSparseMatrix 0 0 x)
    (metricNullChartMinorSparseRowSupport 0 0) (by
      intro i j hj
      exact metricNullChartMinorSparseEntry_zero_of_not_supported 0 0 x i j hj)]
  repeat
    (rw [metricNullSparseDet_succ] <;>
      simp only [Fin.sum_univ_succ, metricNullDeletedSupport,
        metricNullChartMinorSparseMatrix, metricNullChartMinorSparseEntry,
        metricNullChartMinorSparseRowSupport, Finset.mem_filter,
        Matrix.submatrix_apply])
  simp only [metricNullSparseDet_zero]
  ring

private theorem metricNullChartMinorSparseDetFormula_01 (x : MetricNullInput) :
    (metricNullChartMinorSparseMatrix 0 1 x).det =
      metricNullChartMinorFormula 0 1 x := by
  rw [← metricNullSparseDet_eq_det 9 (metricNullChartMinorSparseMatrix 0 1 x)
    (metricNullChartMinorSparseRowSupport 0 1) (by
      intro i j hj
      exact metricNullChartMinorSparseEntry_zero_of_not_supported 0 1 x i j hj)]
  repeat
    (rw [metricNullSparseDet_succ] <;>
      simp only [Fin.sum_univ_succ, metricNullDeletedSupport,
        metricNullChartMinorSparseMatrix, metricNullChartMinorSparseEntry,
        metricNullChartMinorSparseRowSupport, Finset.mem_filter,
        Matrix.submatrix_apply])
  simp only [metricNullSparseDet_zero]
  ring

private theorem metricNullChartMinorSparseDetFormula_02 (x : MetricNullInput) :
    (metricNullChartMinorSparseMatrix 0 2 x).det =
      metricNullChartMinorFormula 0 2 x := by
  rw [← metricNullSparseDet_eq_det 9 (metricNullChartMinorSparseMatrix 0 2 x)
    (metricNullChartMinorSparseRowSupport 0 2) (by
      intro i j hj
      exact metricNullChartMinorSparseEntry_zero_of_not_supported 0 2 x i j hj)]
  repeat
    (rw [metricNullSparseDet_succ] <;>
      simp only [Fin.sum_univ_succ, metricNullDeletedSupport,
        metricNullChartMinorSparseMatrix, metricNullChartMinorSparseEntry,
        metricNullChartMinorSparseRowSupport, Finset.mem_filter,
        Matrix.submatrix_apply])
  simp only [metricNullSparseDet_zero]
  ring

private theorem metricNullChartMinorSparseDetFormula_10 (x : MetricNullInput) :
    (metricNullChartMinorSparseMatrix 1 0 x).det =
      metricNullChartMinorFormula 1 0 x := by
  rw [← metricNullSparseDet_eq_det 9 (metricNullChartMinorSparseMatrix 1 0 x)
    (metricNullChartMinorSparseRowSupport 1 0) (by
      intro i j hj
      exact metricNullChartMinorSparseEntry_zero_of_not_supported 1 0 x i j hj)]
  repeat
    (rw [metricNullSparseDet_succ] <;>
      simp only [Fin.sum_univ_succ, metricNullDeletedSupport,
        metricNullChartMinorSparseMatrix, metricNullChartMinorSparseEntry,
        metricNullChartMinorSparseRowSupport, Finset.mem_filter,
        Matrix.submatrix_apply])
  simp only [metricNullSparseDet_zero]
  ring

private theorem metricNullChartMinorSparseDetFormula_11 (x : MetricNullInput) :
    (metricNullChartMinorSparseMatrix 1 1 x).det =
      metricNullChartMinorFormula 1 1 x := by
  rw [← metricNullSparseDet_eq_det 9 (metricNullChartMinorSparseMatrix 1 1 x)
    (metricNullChartMinorSparseRowSupport 1 1) (by
      intro i j hj
      exact metricNullChartMinorSparseEntry_zero_of_not_supported 1 1 x i j hj)]
  repeat
    (rw [metricNullSparseDet_succ] <;>
      simp only [Fin.sum_univ_succ, metricNullDeletedSupport,
        metricNullChartMinorSparseMatrix, metricNullChartMinorSparseEntry,
        metricNullChartMinorSparseRowSupport, Finset.mem_filter,
        Matrix.submatrix_apply])
  simp only [metricNullSparseDet_zero]
  ring

private theorem metricNullChartMinorSparseDetFormula_12 (x : MetricNullInput) :
    (metricNullChartMinorSparseMatrix 1 2 x).det =
      metricNullChartMinorFormula 1 2 x := by
  rw [← metricNullSparseDet_eq_det 9 (metricNullChartMinorSparseMatrix 1 2 x)
    (metricNullChartMinorSparseRowSupport 1 2) (by
      intro i j hj
      exact metricNullChartMinorSparseEntry_zero_of_not_supported 1 2 x i j hj)]
  repeat
    (rw [metricNullSparseDet_succ] <;>
      simp only [Fin.sum_univ_succ, metricNullDeletedSupport,
        metricNullChartMinorSparseMatrix, metricNullChartMinorSparseEntry,
        metricNullChartMinorSparseRowSupport, Finset.mem_filter,
        Matrix.submatrix_apply])
  simp only [metricNullSparseDet_zero]
  ring

private theorem metricNullChartMinorSparseDetFormula_20 (x : MetricNullInput) :
    (metricNullChartMinorSparseMatrix 2 0 x).det =
      metricNullChartMinorFormula 2 0 x := by
  rw [← metricNullSparseDet_eq_det 9 (metricNullChartMinorSparseMatrix 2 0 x)
    (metricNullChartMinorSparseRowSupport 2 0) (by
      intro i j hj
      exact metricNullChartMinorSparseEntry_zero_of_not_supported 2 0 x i j hj)]
  repeat
    (rw [metricNullSparseDet_succ] <;>
      simp only [Fin.sum_univ_succ, metricNullDeletedSupport,
        metricNullChartMinorSparseMatrix, metricNullChartMinorSparseEntry,
        metricNullChartMinorSparseRowSupport, Finset.mem_filter,
        Matrix.submatrix_apply])
  simp only [metricNullSparseDet_zero]
  ring

private theorem metricNullChartMinorSparseDetFormula_21 (x : MetricNullInput) :
    (metricNullChartMinorSparseMatrix 2 1 x).det =
      metricNullChartMinorFormula 2 1 x := by
  rw [← metricNullSparseDet_eq_det 9 (metricNullChartMinorSparseMatrix 2 1 x)
    (metricNullChartMinorSparseRowSupport 2 1) (by
      intro i j hj
      exact metricNullChartMinorSparseEntry_zero_of_not_supported 2 1 x i j hj)]
  repeat
    (rw [metricNullSparseDet_succ] <;>
      simp only [Fin.sum_univ_succ, metricNullDeletedSupport,
        metricNullChartMinorSparseMatrix, metricNullChartMinorSparseEntry,
        metricNullChartMinorSparseRowSupport, Finset.mem_filter,
        Matrix.submatrix_apply])
  simp only [metricNullSparseDet_zero]
  ring

private theorem metricNullChartMinorSparseDetFormula_22 (x : MetricNullInput) :
    (metricNullChartMinorSparseMatrix 2 2 x).det =
      metricNullChartMinorFormula 2 2 x := by
  rw [← metricNullSparseDet_eq_det 9 (metricNullChartMinorSparseMatrix 2 2 x)
    (metricNullChartMinorSparseRowSupport 2 2) (by
      intro i j hj
      exact metricNullChartMinorSparseEntry_zero_of_not_supported 2 2 x i j hj)]
  repeat
    (rw [metricNullSparseDet_succ] <;>
      simp only [Fin.sum_univ_succ, metricNullDeletedSupport,
        metricNullChartMinorSparseMatrix, metricNullChartMinorSparseEntry,
        metricNullChartMinorSparseRowSupport, Finset.mem_filter,
        Matrix.submatrix_apply])
  simp only [metricNullSparseDet_zero]
  ring

private theorem metricNullChartMinorSparseDetFormula_30 (x : MetricNullInput) :
    (metricNullChartMinorSparseMatrix 3 0 x).det =
      metricNullChartMinorFormula 3 0 x := by
  rw [← metricNullSparseDet_eq_det 9 (metricNullChartMinorSparseMatrix 3 0 x)
    (metricNullChartMinorSparseRowSupport 3 0) (by
      intro i j hj
      exact metricNullChartMinorSparseEntry_zero_of_not_supported 3 0 x i j hj)]
  repeat
    (rw [metricNullSparseDet_succ] <;>
      simp only [Fin.sum_univ_succ, metricNullDeletedSupport,
        metricNullChartMinorSparseMatrix, metricNullChartMinorSparseEntry,
        metricNullChartMinorSparseRowSupport, Finset.mem_filter,
        Matrix.submatrix_apply])
  simp only [metricNullSparseDet_zero]
  ring

private theorem metricNullChartMinorSparseDetFormula_31 (x : MetricNullInput) :
    (metricNullChartMinorSparseMatrix 3 1 x).det =
      metricNullChartMinorFormula 3 1 x := by
  rw [← metricNullSparseDet_eq_det 9 (metricNullChartMinorSparseMatrix 3 1 x)
    (metricNullChartMinorSparseRowSupport 3 1) (by
      intro i j hj
      exact metricNullChartMinorSparseEntry_zero_of_not_supported 3 1 x i j hj)]
  repeat
    (rw [metricNullSparseDet_succ] <;>
      simp only [Fin.sum_univ_succ, metricNullDeletedSupport,
        metricNullChartMinorSparseMatrix, metricNullChartMinorSparseEntry,
        metricNullChartMinorSparseRowSupport, Finset.mem_filter,
        Matrix.submatrix_apply])
  simp only [metricNullSparseDet_zero]
  ring

private theorem metricNullChartMinorSparseDetFormula_32 (x : MetricNullInput) :
    (metricNullChartMinorSparseMatrix 3 2 x).det =
      metricNullChartMinorFormula 3 2 x := by
  rw [← metricNullSparseDet_eq_det 9 (metricNullChartMinorSparseMatrix 3 2 x)
    (metricNullChartMinorSparseRowSupport 3 2) (by
      intro i j hj
      exact metricNullChartMinorSparseEntry_zero_of_not_supported 3 2 x i j hj)]
  repeat
    (rw [metricNullSparseDet_succ] <;>
      simp only [Fin.sum_univ_succ, metricNullDeletedSupport,
        metricNullChartMinorSparseMatrix, metricNullChartMinorSparseEntry,
        metricNullChartMinorSparseRowSupport, Finset.mem_filter,
        Matrix.submatrix_apply])
  simp only [metricNullSparseDet_zero]
  ring


/-- Each recorded chart polynomial is the determinant of its selected
nine-by-nine submatrix of the exact coefficient table. Repeated sparse
Laplace expansion is used instead of a generic-rank oracle. -/
theorem metricNullChartMinorMatrix_det (chart : Fin 4) (minor : Fin 3)
    (x : MetricNullInput) :
    (metricNullChartMinorMatrix chart minor x).det =
      metricNullChartMinorFormula chart minor x := by
  rw [metricNullChartMinorMatrix_eq_sparse]
  fin_cases chart
  · fin_cases minor
    · exact metricNullChartMinorSparseDetFormula_00 x
    · exact metricNullChartMinorSparseDetFormula_01 x
    · exact metricNullChartMinorSparseDetFormula_02 x
  · fin_cases minor
    · exact metricNullChartMinorSparseDetFormula_10 x
    · exact metricNullChartMinorSparseDetFormula_11 x
    · exact metricNullChartMinorSparseDetFormula_12 x
  · fin_cases minor
    · exact metricNullChartMinorSparseDetFormula_20 x
    · exact metricNullChartMinorSparseDetFormula_21 x
    · exact metricNullChartMinorSparseDetFormula_22 x
  · fin_cases minor
    · exact metricNullChartMinorSparseDetFormula_30 x
    · exact metricNullChartMinorSparseDetFormula_31 x
    · exact metricNullChartMinorSparseDetFormula_32 x

/-- The explicit unit-ideal identities imply that at least one listed minor
is nonzero at every complex point of its normalized chart. -/
theorem metricNullChart0_minor_ne_zero (x : MetricNullInput) :
    metricNullChartMinorFormula 0 0 x ≠ 0 ∨ metricNullChartMinorFormula 0 1 x ≠ 0 := by
  by_contra h
  push_neg at h
  have hu := metricNullChart0_unitIdeal x
  rw [h.1, h.2] at hu
  norm_num at hu

theorem metricNullChart1_minor_ne_zero (x : MetricNullInput) :
    metricNullChartMinorFormula 1 0 x ≠ 0 ∨
      metricNullChartMinorFormula 1 1 x ≠ 0 ∨
      metricNullChartMinorFormula 1 2 x ≠ 0 := by
  by_contra h
  push_neg at h
  rcases h with ⟨h0, ⟨h1, h2⟩⟩
  have hu := metricNullChart1_unitIdeal x
  rw [h0, h1, h2] at hu
  norm_num at hu

theorem metricNullChart2_minor_ne_zero (x : MetricNullInput) :
    metricNullChartMinorFormula 2 0 x ≠ 0 ∨
      metricNullChartMinorFormula 2 1 x ≠ 0 ∨
      metricNullChartMinorFormula 2 2 x ≠ 0 := by
  by_contra h
  push_neg at h
  rcases h with ⟨h0, ⟨h1, h2⟩⟩
  have hu := metricNullChart2_unitIdeal x
  rw [h0, h1, h2] at hu
  norm_num at hu

theorem metricNullChart3_minor_ne_zero (x : MetricNullInput) :
    metricNullChartMinorFormula 3 0 x ≠ 0 ∨
      metricNullChartMinorFormula 3 1 x ≠ 0 ∨
      metricNullChartMinorFormula 3 2 x ≠ 0 := by
  by_contra h
  push_neg at h
  rcases h with ⟨h0, ⟨h1, h2⟩⟩
  have hu := metricNullChart3_unitIdeal x
  rw [h0, h1, h2] at hu
  norm_num at hu

/-- The two arrows compose to zero for every fiber. -/
theorem metricNullSymbol_smul (c : ℂ) (d : MetricNullInput) :
    metricNullSymbol (fun i => c * d i) = c • metricNullSymbol d := by
  ext i j
  simp [metricNullSymbol, Finset.mul_sum, mul_assoc]

theorem metricNullChartInput_eq_self (chart : Fin 4) (x : MetricNullInput)
    (hx : x chart = 1) : metricNullChartInput chart x = x := by
  funext i
  by_cases hi : i = chart <;> simp [metricNullChartInput, hi, hx]

/-- The chart covers apply to every nonzero complex covector, including points
on coordinate divisors: normalize any one nonzero coordinate. -/
private theorem metricNullChartMinor_exists (d : MetricNullInput) (hd : d ≠ 0) :
    ∃ chart : Fin 4, d chart ≠ 0 ∧
      ∃ minor : Fin 3,
        metricNullChartMinorFormula chart minor (fun i => d i / d chart) ≠ 0 := by
  have hsome : ∃ chart : Fin 4, d chart ≠ 0 := by
    by_contra h
    push_neg at h
    apply hd
    funext i
    exact h i
  obtain ⟨chart, hchart⟩ := hsome
  refine ⟨chart, hchart, ?_⟩
  fin_cases chart
  · rcases metricNullChart0_minor_ne_zero (fun i => d i / d 0) with h | h
    · exact ⟨0, h⟩
    · exact ⟨1, h⟩
  · rcases metricNullChart1_minor_ne_zero (fun i => d i / d 1) with h | h | h
    · exact ⟨0, h⟩
    · exact ⟨1, h⟩
    · exact ⟨2, h⟩
  · rcases metricNullChart2_minor_ne_zero (fun i => d i / d 2) with h | h | h
    · exact ⟨0, h⟩
    · exact ⟨1, h⟩
    · exact ⟨2, h⟩
  · rcases metricNullChart3_minor_ne_zero (fun i => d i / d 3) with h | h | h
    · exact ⟨0, h⟩
    · exact ⟨1, h⟩
    · exact ⟨2, h⟩

/-- Every nonzero covector has a nonzero nine-by-nine minor, so the pointwise
rank is at least nine. The determinant scales by the ninth power under chart
normalization. -/
theorem metricNullSymbol_rank_ge_nine (d : MetricNullInput) (hd : d ≠ 0) :
    9 ≤ (metricNullSymbol d).rank := by
  obtain ⟨chart, hchart, minor, hformula⟩ := metricNullChartMinor_exists d hd
  let x : MetricNullInput := fun i => d i / d chart
  have hxchart : x chart = 1 := by
    dsimp [x]
    field_simp
  have hchartInput : metricNullChartInput chart x = x :=
    metricNullChartInput_eq_self chart x hxchart
  have hdscale : d = fun i => d chart * x i := by
    funext i
    dsimp [x]
    field_simp
  have hsymbol : metricNullSymbol d = d chart • metricNullSymbol x := by
    calc
      metricNullSymbol d = metricNullSymbol (fun i => d chart * x i) :=
        congrArg metricNullSymbol hdscale
      _ = d chart • metricNullSymbol x := metricNullSymbol_smul (d chart) x
  have hminorScale :
      (metricNullSymbol d).submatrix (metricNullChartMinorRows chart minor)
          (metricNullChartMinorCols chart minor) =
        d chart • metricNullChartMinorMatrix chart minor x := by
    ext i j
    simp [metricNullChartMinorMatrix, hchartInput, hsymbol]
  have hdetChart : (metricNullChartMinorMatrix chart minor x).det ≠ 0 := by
    rw [metricNullChartMinorMatrix_det]
    exact hformula
  have hdet :
      ((metricNullSymbol d).submatrix (metricNullChartMinorRows chart minor)
          (metricNullChartMinorCols chart minor)).det ≠ 0 := by
    rw [hminorScale, Matrix.det_smul]
    simp only [Fintype.card_fin]
    exact mul_ne_zero (pow_ne_zero 9 hchart) hdetChart
  have hli := Matrix.linearIndependent_cols_of_det_ne_zero hdet
  have hminorRank :
      ((metricNullSymbol d).submatrix (metricNullChartMinorRows chart minor)
          (metricNullChartMinorCols chart minor)).rank = 9 := by
    rw [Matrix.rank_eq_finrank_span_cols, finrank_span_eq_card hli, Fintype.card_fin]
  exact hminorRank.symm.le.trans <| Matrix.rank_submatrix_le (metricNullSymbol d)
    (metricNullChartMinorRows chart minor) (metricNullChartMinorCols chart minor)

def metricNullDiagSlot : Fin 4 → Fin 10
  | 0 => 0
  | 1 => 4
  | 2 => 7
  | 3 => 9

theorem metricNullQ0_ne_zero (d : MetricNullInput) (hd : d ≠ 0) :
    metricNullQ0 d ≠ 0 := by
  intro hq
  have hsome : ∃ i : Fin 4, d i ≠ 0 := by
    by_contra h
    push_neg at h
    apply hd
    funext i
    exact h i
  obtain ⟨i, hi⟩ := hsome
  have hdiag := congrFun hq (metricNullDiagSlot i)
  have hslot : metricNullSymSlot (metricNullDiagSlot i) = (i, i) := by
    fin_cases i <;> rfl
  have hsq : d i * d i = 0 := by
    simpa [metricNullQ0, hslot] using hdiag
  exact hi (mul_self_eq_zero.mp hsq)

/-- Matrix rank equals the finite dimension of the second-arrow image. -/
theorem metricNullSymbol_rank_eq_range_finrank (d : MetricNullInput) :
    (metricNullSymbol d).rank =
      Module.finrank ℂ (LinearMap.range (metricNullSecondArrow d)) := by
  simpa [metricNullSecondArrow] using
    Matrix.rank_eq_finrank_range_toLin (metricNullSymbol d)
      (Pi.basisFun ℂ (Fin 24)) (Pi.basisFun ℂ (Fin 10))

/-- The null vector forces rank at most nine. -/
theorem metricNullSymbol_rank_le_nine (d : MetricNullInput) :
    (metricNullSymbol d).rank ≤ 9 := by
  by_cases hd : d = 0
  · subst d
    have hzero : metricNullSymbol 0 = 0 := by
      ext i j
      simp [metricNullSymbol]
    rw [hzero]
    simp
  · have hranknull := LinearMap.finrank_range_add_finrank_ker (metricNullSecondArrow d)
    have hdim : Module.finrank ℂ MetricNullQ = 10 := by
      simp [MetricNullQ]
    have hker_nebot : LinearMap.ker (metricNullSecondArrow d) ≠ ⊥ := by
      intro hbot
      have hmem : metricNullQ0 d ∈ LinearMap.ker (metricNullSecondArrow d) := by
        rw [LinearMap.mem_ker]
        exact metricNullSymbol_q0 d
      rw [hbot] at hmem
      simp only [Submodule.mem_bot] at hmem
      exact metricNullQ0_ne_zero d hd hmem
    have hker : 1 ≤ Module.finrank ℂ (LinearMap.ker (metricNullSecondArrow d)) :=
      Submodule.one_le_finrank_iff.mpr hker_nebot
    rw [← metricNullSymbol_rank_eq_range_finrank d, hdim] at hranknull
    omega

/-- The exact pointwise rank on every nonzero complex covector. -/
theorem metricNullSymbol_rank_eq_nine (d : MetricNullInput) (hd : d ≠ 0) :
    (metricNullSymbol d).rank = 9 := by
  exact le_antisymm (metricNullSymbol_rank_le_nine d)
    (metricNullSymbol_rank_ge_nine d hd)

theorem metricNullKernel_finrank_one (d : MetricNullInput) (hd : d ≠ 0) :
    Module.finrank ℂ (LinearMap.ker (metricNullSecondArrow d)) = 1 := by
  have hranknull := LinearMap.finrank_range_add_finrank_ker (metricNullSecondArrow d)
  have hdim : Module.finrank ℂ MetricNullQ = 10 := by
    simp [MetricNullQ]
  rw [← metricNullSymbol_rank_eq_range_finrank d,
    metricNullSymbol_rank_eq_nine d hd, hdim] at hranknull
  omega

/-- Away from the origin the fiber kernel is precisely the Veronese line. -/
theorem metricNullKernel_eq_span (d : MetricNullInput) (hd : d ≠ 0) :
    LinearMap.ker (metricNullSecondArrow d) = ℂ ∙ metricNullQ0 d := by
  symm
  apply Submodule.eq_of_le_of_finrank_eq
  · have hqker : metricNullQ0 d ∈ LinearMap.ker (metricNullSecondArrow d) :=
      LinearMap.mem_ker.mpr (metricNullSymbol_q0 d)
    exact (Submodule.span_singleton_le_iff_mem (metricNullQ0 d)
      (LinearMap.ker (metricNullSecondArrow d))).mpr hqker
  · rw [finrank_span_singleton (metricNullQ0_ne_zero d hd),
      metricNullKernel_finrank_one d hd]

theorem metricNullComplex (d : MetricNullInput) :
    (metricNullSecondArrow d).comp (metricNullFirstArrow d) = 0 := by
  ext φ
  simp [metricNullFirstArrow, LinearMap.comp_apply, LinearMap.zero_apply,
    metricNullSymbol_q0]

/-- At the trivial character parameter the first arrow is zero. -/
theorem metricNullFirstArrow_zero : metricNullFirstArrow 0 = 0 := by
  ext φ
  simp [metricNullFirstArrow, metricNullQ0]

/-- At the origin the second symbol is the zero matrix. -/
theorem metricNullSymbol_zero : metricNullSymbol 0 = 0 := by
  ext i j
  simp [metricNullSymbol]

/-- Thus the origin middle fiber is the full ten-dimensional symmetric slot. -/
theorem metricNullOriginKernel_finrank :
    Module.finrank ℂ (LinearMap.ker (metricNullSecondArrow 0)) = 10 := by
  have hzero : metricNullSecondArrow 0 = 0 := by
    ext x i
    simp [metricNullSecondArrow, metricNullSymbol_zero]
  rw [hzero, LinearMap.ker_zero, finrank_top, Module.finrank_pi]
  simp

/-- The first arrow with codomain restricted to the second-arrow kernel. -/
def metricNullFirstArrowToKernel (d : MetricNullInput) :
    ℂ →ₗ[ℂ] LinearMap.ker (metricNullSecondArrow d) :=
  (metricNullFirstArrow d).codRestrict (LinearMap.ker (metricNullSecondArrow d))
    (fun φ => by
      rw [LinearMap.mem_ker]
      have h := congrArg (fun F : ℂ →ₗ[ℂ] MetricNullOutput => F φ) (metricNullComplex d)
      simpa [LinearMap.comp_apply] using h)

/-- Fiber homology of the finite three-term symbol complex. This is a fiber
quotient only; it asserts no global polynomial-module exactness. -/
abbrev metricNullFiberHomology (d : MetricNullInput) :=
  (LinearMap.ker (metricNullSecondArrow d)) ⧸
    LinearMap.range (metricNullFirstArrowToKernel d)

theorem metricNullFirstArrowToKernel_zero : metricNullFirstArrowToKernel 0 = 0 := by
  ext φ
  simp [metricNullFirstArrowToKernel, metricNullFirstArrow_zero]

theorem metricNullOriginHomology_finrank :
    Module.finrank ℂ (metricNullFiberHomology 0) = 10 := by
  change Module.finrank ℂ
    ((LinearMap.ker (metricNullSecondArrow 0)) ⧸
      LinearMap.range (metricNullFirstArrowToKernel 0)) = 10
  rw [metricNullFirstArrowToKernel_zero, LinearMap.range_zero]
  have hquot :
      Module.finrank ℂ
          ((LinearMap.ker (metricNullSecondArrow 0)) ⧸
            (⊥ : Submodule ℂ (LinearMap.ker (metricNullSecondArrow 0)))) =
        Module.finrank ℂ (LinearMap.ker (metricNullSecondArrow 0)) := by
    have h :=
      (⊥ : Submodule ℂ (LinearMap.ker (metricNullSecondArrow 0))).finrank_quotient_add_finrank
    simpa using h
  rw [hquot, metricNullOriginKernel_finrank]

end

end D0.Geometry
