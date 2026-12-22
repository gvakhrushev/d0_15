import D0.Dynamics.ToralAutomorphism
import Mathlib.Tactic

/-! Book 01 §§01.8 and 01.17.1a. Keep the block incidence rule, supplied
sizes, trace arithmetic and the separate quadratic symmetry explicit. -/

namespace D0.Synthesis

open D0.Dynamics

theorem roles_card_four : Fintype.card (Bool × Bool) = 4 := by decide

/-- Looplessness on blocks excludes even edges between distinct sites in one
block. Site looplessness alone would still allow such edges. -/
abbrev IsAdmissible (M : Fin 3 → Fin 3 → Bool) : Prop :=
  (∀ i, M i i = false) ∧ (∀ i j, M i j = M j i) ∧ (∀ i j, i ≠ j → M i j = true)

def tripartitePattern (i j : Fin 3) : Bool := i != j

theorem tripartite_admissible : IsAdmissible tripartitePattern := by decide

/-- Symmetry follows, for any number of blocks. -/
theorem loopless_complete_pattern {ι : Type} [DecidableEq ι] (M : ι → ι → Bool)
    (hdiag : ∀ i, M i i = false) (hoff : ∀ i j, i ≠ j → M i j = true) :
    M = fun i j => decide (i ≠ j) := by
  funext i j
  by_cases h : i = j
  · subst j
    simp [hdiag]
  · simp [h, hoff i j h]

theorem admissible_unique :
    ∀ M : Fin 3 → Fin 3 → Bool, IsAdmissible M → M = tripartitePattern := by
  intro M h
  rw [loopless_complete_pattern M h.1 h.2.2]
  funext i j
  by_cases e : i = j <;> simp [tripartitePattern, e]

def blockSizes : Fin 3 → Nat := ![9, 11, 13]

theorem vertex_count_33 :
    blockSizes 0 + blockSizes 1 + blockSizes 2 = 33 := by decide

theorem edge_count_359 :
    blockSizes 0 * blockSizes 1 + blockSizes 0 * blockSizes 2 +
      blockSizes 1 * blockSizes 2 = 359 := by decide

theorem address_ladder :
    (4 + 5 = 9) ∧ (9 + 2 = 11) ∧ (11 + 2 = 13) := by decide

theorem realized_generations_three : Matrix.trace (T ^ 2) = 3 := trace_T2

/-- A quarter-turn fixes the ratio of diagonal weights in the given
quadratic class. The overall scale is free. -/
theorem symplectic_form_unique {R : Type*} [CommRing R] [IsDomain R] [CharZero R] (a b c : R)
    (h : ∀ x y : R, a * (-y) ^ 2 + b * (-y) * x + c * x ^ 2
        = a * x ^ 2 + b * x * y + c * y ^ 2) :
    a = c ∧ b = 0 := by
  refine ⟨by simpa using (h 1 0).symm, ?_⟩
  have hb : 2 * b = 0 := by linear_combination -(h 1 1)
  exact (mul_eq_zero.mp hb).resolve_left (by norm_num)

/-- Counts under the given block rule and sizes. These identities give no
upper bound on the number of physical sectors or generations. -/
theorem carrier_full_forcing :
    Fintype.card (Bool × Bool) = 4 ∧
    (∀ M : Fin 3 → Fin 3 → Bool, IsAdmissible M → M = tripartitePattern) ∧
    (blockSizes 0 + blockSizes 1 + blockSizes 2 = 33) ∧
    (blockSizes 0 * blockSizes 1 + blockSizes 0 * blockSizes 2 +
      blockSizes 1 * blockSizes 2 = 359) ∧
    ((4 + 5 = 9) ∧ (9 + 2 = 11) ∧ (11 + 2 = 13)) ∧
    Matrix.trace (T ^ 2) = 3 :=
  ⟨roles_card_four, admissible_unique, vertex_count_33, edge_count_359,
    address_ladder, realized_generations_three⟩

end D0.Synthesis
