import D0.Dynamics.ToralAutomorphism
import D0.Geometry.FibonacciBratteliRefinement

/-! Integral conjugacy in §01.14. For the eigenvalue calculation see
D0.Synthesis.UnitySplitSpacetime. No partition or entropy theorem is used. -/

namespace D0.Geometry.ToralIntegralConjugacy

open Matrix

abbrev T := D0.Dynamics.T
abbrev Mphi := D0.Geometry.FibonacciBratteliRefinement.Mphi
def C : Matrix (Fin 2) (Fin 2) ℤ := !![0, -1; 1, 0]

theorem toral_matrix_integral_conjugate_to_negative_golden_matrix :
    C * T = (-Mphi) * C ∧ Matrix.det C = 1 := by decide +kernel

theorem toral_eigenvalues_exact : Matrix.trace T = -1 ∧ Matrix.det T = -1 :=
  ⟨D0.Dynamics.trace_T1, D0.Dynamics.det_T⟩

theorem negative_golden_not_adjacency : (-Mphi) 0 0 < 0 := by decide +kernel

end D0.Geometry.ToralIntegralConjugacy
