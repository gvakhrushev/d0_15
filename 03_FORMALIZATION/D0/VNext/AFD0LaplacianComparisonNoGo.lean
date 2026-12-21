import D0.VNext.FibonacciAFAlgebra
import Mathlib.Tactic

/-!
# D0-VNEXT-DIRAC-LAPLACIAN-COMPATIBILITY-OWNER-001

The AF algebra dimensions skip 33. This rules out a levelwise isomorphism to the
whole scene space. A compression, quotient or comparison of observables needs
its own test. The argument here uses dimensions alone.
-/

namespace D0.VNext.AFD0LaplacianComparisonNoGo

open D0.Algebra.FibonacciAFTower

/-- The frozen D0 K(9,11,13) Laplacian carrier dimension `= 1+12+10+8+2 = 33` (fixed scene). -/
def d0LaplacianDim : ℕ := 1 + 12 + 10 + 8 + 2

theorem d0_laplacian_dim_eq : d0LaplacianDim = 33 := by decide

/-- The dimension 33 lies strictly between two successive levels. -/
theorem af_skips_d0_dim :
    dimA 2 = 13 ∧ dimA 3 = 34 ∧ dimA 2 < d0LaplacianDim ∧ d0LaplacianDim < dimA 3 := by
  refine ⟨?_, ?_, ?_, ?_⟩ <;> decide

/-- The levels through three miss the fixed dimension 33. -/
theorem laplacian_tower_compatibility_no_go :
    d0LaplacianDim = 33
      ∧ dimA 2 < d0LaplacianDim ∧ d0LaplacianDim < dimA 3
      ∧ (∀ N, N ≤ 3 → dimA N ≠ d0LaplacianDim) := by
  refine ⟨d0_laplacian_dim_eq, (af_skips_d0_dim.2.2.1), af_skips_d0_dim.2.2.2, ?_⟩
  intro N hN
  interval_cases N <;> decide

/-- Both path counts remain positive under (a,b) ↦ (a+b,a). -/
theorem pc_pos : ∀ n, 1 ≤ (pathCount n).1 ∧ 1 ≤ (pathCount n).2 := by
  intro n
  induction n with
  | zero => exact ⟨le_refl 1, le_refl 1⟩
  | succ n ih => exact ⟨Nat.le_add_right_of_le ih.1, ih.1⟩

/-- The increment a(a+2b) is the difference of the two sums of squares. -/
theorem dimA_succ (n : ℕ) :
    dimA (n + 1) = dimA n + (pathCount n).1 * ((pathCount n).1 + 2 * (pathCount n).2) := by
  simp only [dimA, pathCount]
  ring

theorem dimA_strictMono : StrictMono dimA := by
  apply strictMono_nat_of_lt_succ
  intro n
  rw [dimA_succ n]
  have ha := (pc_pos n).1
  have : 1 ≤ (pathCount n).1 * ((pathCount n).1 + 2 * (pathCount n).2) :=
    Nat.one_le_iff_ne_zero.mpr (Nat.mul_ne_zero (by omega) (by omega))
  omega

/-- The path-count vector is the Fibonacci pair: `pathCount n = (F(n+2), F(n+1))`. -/
theorem pc_eq_fib : ∀ n, pathCount n = (Nat.fib (n + 2), Nat.fib (n + 1)) := by
  intro n
  induction n with
  | zero => rfl
  | succ n ih =>
      simp only [pathCount, ih, Prod.mk.injEq]
      refine ⟨?_, trivial⟩
      rw [Nat.fib_add_two (n := n + 1), show n + 1 + 1 = n + 2 from rfl]
      exact Nat.add_comm _ _

/-- The sum of consecutive Fibonacci squares gives the odd-indexed term. -/
theorem dimA_eq_fib (n : ℕ) : dimA n = Nat.fib (2 * n + 3) := by
  have h : 2 * n + 3 = 2 * (n + 1) + 1 := by ring
  rw [dimA, pc_eq_fib n, h, Nat.fib_two_mul_add_one]

/-- Strict growth extends the finite separation to every level. -/
theorem af_skips_d0_dim_total : ∀ N, dimA N ≠ d0LaplacianDim := by
  intro N h
  rw [d0_laplacian_dim_eq] at h
  rcases Nat.lt_or_ge N 3 with hN | hN
  · interval_cases N <;> simp_all [dimA, pathCount]
  · have h34 : dimA 3 ≤ dimA N := dimA_strictMono.monotone hN
    have : dimA 3 = 34 := by decide
    omega

/-- Strict growth and the Fibonacci identity exclude dimension 33 at every level. -/
theorem laplacian_tower_compatibility_no_go_total :
    d0LaplacianDim = 33
      ∧ StrictMono dimA
      ∧ (∀ n, dimA n = Nat.fib (2 * n + 3))
      ∧ (∀ N, dimA N ≠ d0LaplacianDim) :=
  ⟨d0_laplacian_dim_eq, dimA_strictMono, dimA_eq_fib, af_skips_d0_dim_total⟩

end D0.VNext.AFD0LaplacianComparisonNoGo
