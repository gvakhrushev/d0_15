import D0.Geometry.ToralIntegralConjugacy

/-! Label ambiguity in §06.30a.1. The 3-state example is an elementary
strong shift equivalence. No toral rectangles are constructed here. -/

namespace D0.Geometry.ToralSeedMarkovMaximalityNoGo

open Matrix

abbrev Mphi := D0.Geometry.ToralIntegralConjugacy.Mphi
def M2 : Matrix (Fin 2) (Fin 2) ℤ := !![0, 1; 1, 1]
def A3 : Matrix (Fin 3) (Fin 3) ℤ := !![1, 1, 0; 1, 0, 0; 0, 1, 0]

theorem Mphi_golden : Mphi ^ 2 = Mphi + 1 := by decide +kernel

theorem M2_distinct_same_invariants :
    M2 ≠ Mphi ∧ Matrix.trace M2 = Matrix.trace Mphi ∧ Matrix.det M2 = Matrix.det Mphi := by
  refine ⟨?_, ?_, ?_⟩ <;> decide +kernel

theorem A3_golden : A3 ^ 3 = A3 ^ 2 + A3 := by decide +kernel

/-- R deletes the last column of A3. S keeps the first two rows. -/
def R : Matrix (Fin 3) (Fin 2) ℤ := !![1, 1; 1, 0; 0, 1]
def S : Matrix (Fin 2) (Fin 3) ℤ := !![1, 0, 0; 0, 1, 0]

theorem elementary_step :
    (∀ i j, 0 ≤ R i j) ∧ (∀ i j, 0 ≤ S i j) ∧ R * S = A3 ∧ S * R = Mphi := by
  decide +kernel

theorem no_third_state (x : ℤ → Fin 3) (h : ∀ k, 0 < A3 (x k) (x (k+1))) (k : ℤ) :
    x k ≠ 2 := by
  have zero : ∀ i, A3 i 2 = 0 := by decide +kernel
  have step := h (k-1)
  intro hx
  rw [sub_add_cancel, hx, zero] at step
  exact lt_irrefl _ step

theorem toral_seed_markov_maximality_nogo :
    (Mphi ^ 2 = Mphi + 1)
      ∧ (A3 ^ 3 = A3 ^ 2 + A3)
      ∧ (M2 ≠ Mphi ∧ Matrix.trace M2 = Matrix.trace Mphi ∧ Matrix.det M2 = Matrix.det Mphi)
      ∧ (2 : ℕ) ≠ 3 :=
  ⟨Mphi_golden, A3_golden, M2_distinct_same_invariants, by decide⟩

end D0.Geometry.ToralSeedMarkovMaximalityNoGo
