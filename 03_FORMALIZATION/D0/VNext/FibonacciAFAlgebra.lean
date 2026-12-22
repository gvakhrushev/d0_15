import D0.Algebra.FibonacciAFTower

/-!
# Finite Fibonacci AF levels

Book 02 §02.15 distinguishes the word dimension from the sum of squares.
These names retain the public interface for the comparison theorems.
The recurrence is defined once in `D0.Algebra.FibonacciAFTower`, where
the original algebra and source proofs also use its unfolding equations.
-/

namespace D0.VNext.FibonacciAFAlgebra

open Matrix D0.Algebra

abbrev Mphi := FibonacciAFTower.Mphi
abbrev pc := FibonacciAFTower.pathCount
abbrev dimA := FibonacciAFTower.dimA

theorem fibonacci_af_level_defined :
    dimA 0 = 2 ∧ dimA 1 = 5 ∧ dimA 2 = 13 ∧ dimA 3 = 34 ∧ dimA 4 = 89 :=
  FibonacciAFTower.af_dimensions_initial

theorem cylinder_refinement_inclusion_defined : Mphi = !![1, 1; 1, 0] := rfl

theorem two_step_refinement : Mphi * Mphi = !![2, 1; 1, 1] :=
  FibonacciAFTower.two_step_bratteli_matrix

theorem dimA_increasing_initial :
    dimA 0 < dimA 1 ∧ dimA 1 < dimA 2 ∧ dimA 2 < dimA 3 ∧
    dimA 3 < dimA 4 ∧ dimA 4 < dimA 5 := by decide

end D0.VNext.FibonacciAFAlgebra
