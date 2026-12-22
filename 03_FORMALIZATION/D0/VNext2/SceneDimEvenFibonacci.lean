import D0.VNext.AFD0LaplacianComparisonNoGo
import D0.VNext.AFSceneAnchorDimensionAudit

/-!
# Even Fibonacci sums and the dimension after removing one line

The recurrence for the two matrix blocks is the one in FibonacciAFTower.
Equality of sums leaves both the zone partition and the spectral
multiplicities to be compared separately (Book 02 §02.15.3).
-/

namespace D0.VNext2.SceneDimEvenFibonacci

open D0.Algebra.FibonacciAFTower D0.VNext.AFD0LaplacianComparisonNoGo

def sceneDim : ℕ := D0.VNext.AFSceneAnchorDimensionAudit.dimScene
def evenFibSum : ℕ := Nat.fib 2 + Nat.fib 4 + Nat.fib 6 + Nat.fib 8
def afAlgebraDim : ℕ := dimA 3

theorem scene_dim_eq : sceneDim = 33 := by decide

/-- Telescoping accounts for the initial scalar, at every level. -/
theorem even_fib_sum (n : ℕ) :
    (∑ k ∈ Finset.range n, Nat.fib (2*k + 2)) + 1 = Nat.fib (2*n + 1) := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [Finset.sum_range_succ, add_right_comm, ih,
      show 2*(n+1)+1 = (2*n+1)+2 by omega]
    exact Nat.fib_add_two.symm

theorem even_sum_eq_level (n : ℕ) :
    (∑ k ∈ Finset.range (n+1), Nat.fib (2*k + 2)) + 1 = dimA n := by
  rw [even_fib_sum, dimA_eq_fib, show 2*(n+1)+1 = 2*n+3 by omega]

/-- The prescribed total picks the level uniquely for this reduction. -/
theorem reduced_level_iff (n : ℕ) :
    (∑ k ∈ Finset.range (n+1), Nat.fib (2*k + 2)) = sceneDim ↔ n = 3 := by
  constructor
  · intro h
    apply dimA_strictMono.injective
    rw [← even_sum_eq_level n, h]
    decide
  · rintro rfl
    decide

theorem even_fib_sum_eq : evenFibSum = 33 := by decide

theorem f9_minus_one_eq : Nat.fib 9 - 1 = 33 := by decide

theorem scene_dim_even_fibonacci_forcing :
    sceneDim = evenFibSum ∧ evenFibSum = Nat.fib 9 - 1 := by decide

theorem even_fib_partial_sums :
    Nat.fib 2 = Nat.fib 3 - 1 ∧
    Nat.fib 2 + Nat.fib 4 = Nat.fib 5 - 1 ∧
    Nat.fib 2 + Nat.fib 4 + Nat.fib 6 = Nat.fib 7 - 1 ∧
    Nat.fib 2 + Nat.fib 4 + Nat.fib 6 + Nat.fib 8 = Nat.fib 9 - 1 := by decide

theorem algebra_is_eigenspace_plus_one :
    afAlgebraDim = Nat.fib 9 ∧ afAlgebraDim = sceneDim + 1 := by decide

end D0.VNext2.SceneDimEvenFibonacci
