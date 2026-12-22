import D0.Dynamics.ToralAutomorphism
import D0.Core.FiniteTypes

/-!
# Comparing the middle capacity with the fifth toral return

The two counts agree. This is a comparison at a chosen level. The general
uniqueness statement for a Lucas centre in the given interval is in
SceneTripleUnique. Physical independence of the two choices is a separate
question.
-/

namespace D0.VNext2.SceneCenterSpacetimeConvergence

open Matrix

abbrev T := D0.Dynamics.T

def Mφ : Matrix (Fin 2) (Fin 2) ℤ := !![0, 1; 1, 1]

theorem T_trace_det : Matrix.trace T = -1 ∧ T.det = -1 :=
  ⟨D0.Dynamics.trace_T1, D0.Dynamics.det_T⟩

theorem T_ne_fibonacci : Matrix.trace T ≠ Matrix.trace Mφ := by decide

theorem trace_T5 : Matrix.trace (T ^ 5) = -11 := D0.Dynamics.trace_T5

/-- Spatial cardinality and the signed return compared on the supplied level. -/
theorem card_v11_eq_negative_fifth_trace :
    (Fintype.card D0.V11 : ℤ) = -Matrix.trace (T ^ 5) := by
  rw [D0.card_v11, trace_T5]
  decide

/-- `L₅ = 11` (5th Lucas number). -/
theorem lucas_five : Nat.fib 4 + Nat.fib 6 = 11 := by decide

/-- The three neighbouring odd levels give 4, 11 and 29. -/
theorem unique_center_in_window :
    (Nat.fib 2 + Nat.fib 4 = 4) ∧ (Nat.fib 4 + Nat.fib 6 = 11) ∧ (Nat.fib 6 + Nat.fib 8 = 29)
    ∧ ¬(9 ≤ 4 ∧ 4 ≤ 13) ∧ (9 ≤ 11 ∧ 11 ≤ 13) ∧ ¬(9 ≤ 29 ∧ 29 ≤ 13) := by
  refine ⟨by decide, by decide, by decide, by decide, by decide, by decide⟩

/-- Level 5 is forced: the smallest odd `n` with `L_n > Ω₈ = 8` (`L₁=1, L₃=4, L₅=11 > 8`). -/
theorem level_five_forced :
    (Nat.fib 0 + Nat.fib 2 = 1) ∧ (Nat.fib 2 + Nat.fib 4 = 4) ∧ ¬(1 > 8) ∧ ¬(4 > 8) ∧ (11 > 8) := by
  refine ⟨by decide, by decide, by decide, by decide, by decide⟩

/-- The triple is the `+2` window centred on `L₅ = 11`: `{L₅−2, L₅, L₅+2} = {9,11,13}`. -/
theorem centred_window : (11 - 2, 11, 11 + 2) = (9, 11, 13) := by decide

/-- The spatial and temporal centre agree: `|V₁₁| = 11 = |Tr(T⁵)|`. -/
theorem spacetime_center_convergence :
    (11 : ℤ) = -(Matrix.trace (T ^ 5)) ∧ (11 : ℕ) = Nat.fib 4 + Nat.fib 6 := by
  have hc := card_v11_eq_negative_fifth_trace.{0}
  rw [D0.card_v11] at hc
  exact ⟨hc, lucas_five.symm⟩

end D0.VNext2.SceneCenterSpacetimeConvergence
