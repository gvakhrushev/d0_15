import Mathlib.Tactic

/-!
# Zone sums and the kernel of the tripartite adjacency

For K(9,11,13), a rational vector is killed by the adjacency exactly when
all three zone sums are zero. A zone-constant vector in this kernel is zero.
A linear covector formed from the zone sums vanishes on the kernel. A general
permutation-invariant measurement can still see it, for instance the squared
norm. The assignment of physical states and charges is a separate question.
-/

namespace D0.Spectral.DarkArchiveStructure

open scoped BigOperators

/-- The `9 | 11 | 13` zone label. -/
def zone (i : Fin 33) : Fin 3 :=
  if i.val < 9 then 0 else if i.val < 20 then 1 else 2

/-- The adjacency of `K(9,11,13)`: adjacent iff in different zones. -/
def adj (i j : Fin 33) : ℚ := if zone j = zone i then 0 else 1

/-- The zone sum of a vector. -/
noncomputable def zoneSum (v : Fin 33 → ℚ) (z : Fin 3) : ℚ :=
  ∑ w ∈ Finset.univ.filter (fun w => zone w = z), v w

/-- The total sum. -/
noncomputable def total (v : Fin 33 → ℚ) : ℚ := ∑ w, v w

/-- The row of the adjacency against `v` is the total minus the own-zone sum. -/
theorem adj_row (v : Fin 33 → ℚ) (u : Fin 33) :
    ∑ w, adj u w * v w = total v - zoneSum v (zone u) := by
  have hsplit :
      (∑ w ∈ Finset.univ.filter (fun w => zone w = zone u), v w)
        + (∑ w ∈ Finset.univ.filter (fun w => ¬ zone w = zone u), v w) = total v :=
    Finset.sum_filter_add_sum_filter_not _ _ _
  have hrow : ∑ w, adj u w * v w
      = ∑ w ∈ Finset.univ.filter (fun w => ¬ zone w = zone u), v w := by
    rw [Finset.sum_filter]
    refine Finset.sum_congr rfl ?_
    intro w _
    unfold adj
    by_cases h : zone w = zone u
    · simp [h]
    · simp [h]
  rw [hrow]
  unfold zoneSum
  linarith [hsplit]

theorem total_eq_zone_sum (v : Fin 33 → ℚ) : total v = ∑ z, zoneSum v z := by
  unfold total zoneSum
  rw [← Finset.sum_fiberwise Finset.univ zone v]

theorem balanced_mem_ker (v : Fin 33 → ℚ) (h : ∀ z, zoneSum v z = 0) :
    ∀ u, ∑ w, adj u w * v w = 0 := by
  intro u
  simp [adj_row, total_eq_zone_sum, h]

/-- First each zone sum equals the total. -/
theorem ker_imp_balanced (v : Fin 33 → ℚ) (hk : ∀ u, ∑ w, adj u w * v w = 0) :
    ∀ z, zoneSum v z = total v := by
  intro z
  have hz : ∃ u : Fin 33, zone u = z := by
    fin_cases z
    · exact ⟨⟨0, by omega⟩, by decide⟩
    · exact ⟨⟨9, by omega⟩, by decide⟩
    · exact ⟨⟨20, by omega⟩, by decide⟩
  obtain ⟨u, hu⟩ := hz
  have := hk u
  rw [adj_row, hu] at this
  linarith

/-- The three equal zone sums add to the same total. Over ℚ the total must be zero. -/
theorem kernel_iff_balanced (v : Fin 33 → ℚ) :
    (∀ u, ∑ w, adj u w * v w = 0) ↔ ∀ z, zoneSum v z = 0 := by
  refine ⟨fun h z => ?_, balanced_mem_ker v⟩
  have hb := ker_imp_balanced v h
  have ht := total_eq_zone_sum v
  simp [hb] at ht
  rw [hb z]
  linarith

/-- Each zone is non-empty, with the stated cardinalities. -/
theorem zone_card :
    (Finset.univ.filter (fun w : Fin 33 => zone w = 0)).card = 9 ∧
    (Finset.univ.filter (fun w : Fin 33 => zone w = 1)).card = 11 ∧
    (Finset.univ.filter (fun w : Fin 33 => zone w = 2)).card = 13 := by
  refine ⟨by decide, by decide, by decide⟩

/-- **The archive carries no `Aut`-invariant vector.** A zone-constant, zone-balanced vector is
zero, because each zone is non-empty. -/
theorem no_invariant_vector_in_archive (v : Fin 33 → ℚ) (c : Fin 3 → ℚ)
    (hconst : ∀ u, v u = c (zone u)) (hbal : ∀ z, zoneSum v z = 0) : ∀ u, v u = 0 := by
  have hz : ∀ z : Fin 3, (Finset.univ.filter (fun w : Fin 33 => zone w = z)).card ≠ 0 := by
    intro z
    fin_cases z <;> decide
  intro u
  have hzs : zoneSum v (zone u)
      = ((Finset.univ.filter (fun w : Fin 33 => zone w = zone u)).card : ℚ) * c (zone u) := by
    unfold zoneSum
    rw [Finset.sum_congr rfl (fun w hw => by
      rw [hconst w, (Finset.mem_filter.mp hw).2])]
    simp [mul_comm]
  rw [hbal (zone u)] at hzs
  have hcard : ((Finset.univ.filter (fun w : Fin 33 => zone w = zone u)).card : ℚ) ≠ 0 := by
    exact Nat.cast_ne_zero.mpr (hz (zone u))
  have : c (zone u) = 0 := by
    rcases mul_eq_zero.mp hzs.symm with h | h
    · exact absurd h hcard
    · exact h
  rw [hconst u, this]

end D0.Spectral.DarkArchiveStructure
