import Mathlib.Data.Fintype.BigOperators
import Mathlib.Data.Finset.Image
import Mathlib.Tactic

/-!
# D0-RAW-SCENE-GRAPH-001 — K(9,11,13)

Compute three possible row sums, then use symmetry and binary entries to
obtain the adjacency-square trace. A pair label is realizable precisely when
its equality flag implies equal parts. Two representatives per part suffice.
The group action argument for interpreting labels as orbits is in Book 04.
-/

namespace D0.SelfReading.RawSceneGraph

/-- Part label of a vertex, from the partition `(9,11,13)` index ranges. -/
def lab (i : Fin 33) : Fin 3 := if i.val < 9 then 0 else if i.val < 20 then 1 else 2

/-- Raw tripartite adjacency: `1` iff the two vertices lie in different parts. -/
def Aadj (i j : Fin 33) : ℕ := if lab i = lab j then 0 else 1

/-- Raw degree = row sum of the adjacency. -/
def degree (i : Fin 33) : ℕ := ∑ j : Fin 33, Aadj i j

theorem adjacency_symmetric : ∀ i j : Fin 33, Aadj i j = Aadj j i := by
  intro i j
  simp [Aadj, eq_comm]

/-- Only the part label affects the row sum. -/
theorem degree_by_part (i : Fin 33) : degree i = ![24,22,20] (lab i) := by
  have sums : ∀ a : Fin 3, (∑ j : Fin 33, if a = lab j then 0 else 1) =
      (![24,22,20] a : ℕ) := by decide
  exact sums (lab i)

theorem degree_part0 : ∀ i : Fin 33, i.val < 9 → degree i = 24 := by
  intro i h
  rw [degree_by_part, lab, if_pos h]
  rfl

theorem degree_part1 : ∀ i : Fin 33, 9 ≤ i.val → i.val < 20 → degree i = 22 := by
  intro i h k
  rw [degree_by_part, lab, if_neg (not_lt.mpr h), if_pos k]
  rfl

theorem degree_part2 : ∀ i : Fin 33, 20 ≤ i.val → degree i = 20 := by
  intro i h
  rw [degree_by_part, lab, if_neg (by omega), if_neg (not_lt.mpr h)]
  rfl

theorem two_edges : (∑ i : Fin 33, degree i) = 718 := by
  simp_rw [degree_by_part]
  decide

theorem edges : (∑ i : Fin 33, degree i) / 2 = 359 := by rw [two_edges]

theorem trace_A_sq : (∑ i : Fin 33, ∑ k : Fin 33, Aadj i k * Aadj k i) = 718 := by
  have binary (i k : Fin 33) : Aadj i k * Aadj k i = Aadj i k := by
    rw [adjacency_symmetric k i]
    unfold Aadj
    split <;> decide
  simp_rw [binary]
  exact two_edges

/-- The `Aut`-class of an index pair: `(lab i, lab j, [i = j])` (a complete invariant of the `S₉×S₁₁×S₁₃` orbit). -/
def pairClass (p : Fin 33 × Fin 33) : Fin 3 × Fin 3 × Bool := (lab p.1, lab p.2, decide (p.1 = p.2))

/-- The commutant dimension = number of `Aut`-orbits of index pairs. -/
def commutantDim : ℕ := (Finset.univ.image pairClass).card

/-- Diagonal classes need equal parts. For distinct vertices choose the
first vertex in one part and the second vertex in the other (possibly same) part. -/
theorem pair_class_image :
    Finset.univ.image pairClass =
      Finset.univ.filter (fun p : Fin 3 × Fin 3 × Bool => p.2.2 = false ∨ p.1 = p.2.1) := by
  let first : Fin 3 → Fin 33 := ![0,9,20]
  have diag : ∀ a, pairClass (first a, first a) = (a,a,true) := by decide
  have off : ∀ a b, pairClass (first a, first b + 1) = (a,b,false) := by decide
  ext ⟨a,b,e⟩
  simp only [Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_image]
  constructor
  · rintro ⟨⟨i,j⟩, h⟩
    change (lab i, lab j, decide (i = j)) = (a,b,e) at h
    cases h
    by_cases h' : i = j
    · exact Or.inr (congrArg lab h')
    · exact Or.inl (by simp [h'])
  · rintro (rfl | rfl)
    · exact ⟨_, off a b⟩
    · cases e
      · exact ⟨_, off a a⟩
      · exact ⟨_, diag a⟩

theorem commutant_dim_raw : commutantDim = 12 := by
  rw [commutantDim, pair_class_image]
  decide

/-- First part degree, directed edges, trace and pair-class count. -/
theorem raw_scene_invariants :
    (∀ i : Fin 33, i.val < 9 → degree i = 24) ∧ (∑ i : Fin 33, degree i) = 718 ∧
      (∑ i : Fin 33, ∑ k : Fin 33, Aadj i k * Aadj k i) = 718 ∧ commutantDim = 12 :=
  ⟨degree_part0, two_edges, trace_A_sq, commutant_dim_raw⟩

end D0.SelfReading.RawSceneGraph
