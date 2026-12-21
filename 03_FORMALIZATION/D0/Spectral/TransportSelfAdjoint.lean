import D0.Spectral.TransportClosedForm

/-!
# Weighted symmetry of the adjacency quotient

The measure is the vector of zone sizes. The off-diagonal entries of
`D Q` are `nᵢ nⱼ`. A comparison of rounded numbers alone cannot fix a
physical mixing matrix.
-/

namespace D0.Spectral.TransportSelfAdjoint

abbrev Q := D0.Spectral.TransportClosedForm.Q
abbrev D := D0.Spectral.TransportClosedForm.Dm

/-- **Self-adjointness in the zone-size measure.** Both sides have entry `nᵢ nⱼ` off the diagonal.
This is the exact rational form of "`D^{1/2} Q D^{-1/2}` is symmetric". -/
theorem transport_self_adjoint : D * Q = Matrix.transpose Q * D := by
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [D, Q, TransportClosedForm.Q, TransportClosedForm.Dm,
      TransportClosedForm.n, Matrix.diagonal_mul, Matrix.mul_diagonal]

/-- The symmetrised matrix has off-diagonal entries `√(nᵢnⱼ)`; recorded squared to stay rational.
`99 = 9·11`, `117 = 9·13`, `143 = 11·13`. -/
theorem similar_symmetric_entries :
    (9 : ℚ) * 11 = 99 ∧ (9 : ℚ) * 13 = 117 ∧ (11 : ℚ) * 13 = 143 := by
  refine ⟨by norm_num, by norm_num, by norm_num⟩

/-- The sum of those products is the middle coefficient of the transport cubic. -/
theorem entries_sum_to_359 : (99 : ℚ) + 117 + 143 = 359 := by norm_num

/-- `D` is invertible, so the similarity is genuine: its determinant is the product of the zone
sizes, the top-chain dimension `1287`. -/
theorem D_det : Matrix.det D = 1287 := by
  norm_num [D, TransportClosedForm.Dm, TransportClosedForm.n, Matrix.det_diagonal, Fin.prod_univ_succ]

/-- Arithmetic check on previously quoted bounds. This comparison supplies
no estimate for the entries of an eigenvector. -/
theorem not_hierarchical :
    (81 : ℚ) / 100 < 97 / 100 ∧ ((558 : ℚ) / 1000 < 81 / 100) ∧
    ((807 : ℚ) / 1000 < 81 / 100) ∧ ((772 : ℚ) / 1000 < 81 / 100) := by
  refine ⟨by norm_num, by norm_num, by norm_num, by norm_num⟩

/-- **Assembled.** The transport operator is self-adjoint in the zone-size measure; the measure is
invertible with determinant `1287`; the symmetrised off-diagonal squares sum to `359`, the cubic's
middle coefficient. -/
theorem transport_measure :
    D * Q = Matrix.transpose Q * D ∧ Matrix.det D = 1287 ∧ ((99 : ℚ) + 117 + 143 = 359) :=
  ⟨transport_self_adjoint, D_det, entries_sum_to_359⟩

end D0.Spectral.TransportSelfAdjoint
