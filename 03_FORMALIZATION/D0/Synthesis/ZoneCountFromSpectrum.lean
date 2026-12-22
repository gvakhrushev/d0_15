import Mathlib.Tactic

/-! Book 01 §01.8.1. Products for multipartite sizes.
The finite table here illustrates the H values of eleven lists.
For arbitrary lists use D0.Synthesis.ZoneCountCompleteness.scene_from_products,
which derives membership of the forced parts directly from divisibility. -/

namespace D0.Synthesis.ZoneCountFromSpectrum

/-- `D`, the top-chain dimension: the product of the zone sizes. -/
def dimTop (sizes : List ℕ) : ℕ := sizes.prod

/-- `H`, the top Betti number: the product of the reduced zone sizes. -/
def betti (sizes : List ℕ) : ℕ := (sizes.map (fun n => n - 1)).prod

/-- The scene. -/
def scene : List ℕ := [9, 11, 13]

theorem scene_coords : dimTop scene = 1287 ∧ betti scene = 960 ∧ scene.length = 3 := by
  refine ⟨by decide, by decide, by decide⟩

/-- Examples for the fixed product, listed up to permutation. -/
def factorisations : List (List ℕ) :=
  [[1287], [3, 429], [9, 143], [11, 117], [13, 99], [33, 39],
   [3, 3, 143], [3, 11, 39], [3, 13, 33], [9, 11, 13], [3, 3, 11, 13]]

/-- Each listed multiset really does multiply to `1287`. -/
theorem factorisations_prod : ∀ l ∈ factorisations, dimTop l = 1287 := by decide

/-- **Only the scene has `H = 960`.** Every other factorisation misses it. -/
theorem unique_betti : ∀ l ∈ factorisations, betti l = 960 → l = scene := by decide

/-- The tabulated Betti values, so the exclusions are visible rather than implicit. -/
theorem factorisations_and_H :
    betti [1287] = 1286 ∧ betti [3, 429] = 856 ∧ betti [9, 143] = 1136 ∧
    betti [11, 117] = 1160 ∧ betti [13, 99] = 1176 ∧ betti [33, 39] = 1216 ∧
    betti [3, 3, 143] = 568 ∧ betti [3, 11, 39] = 760 ∧ betti [3, 13, 33] = 768 ∧
    betti [9, 11, 13] = 960 ∧ betti [3, 3, 11, 13] = 480 := by
  refine ⟨by decide, by decide, by decide, by decide, by decide, by decide,
    by decide, by decide, by decide, by decide, by decide⟩

/-- Table lookup for the supplied ordered representative. -/
theorem zone_count_forced (l : List ℕ) (hl : l ∈ factorisations)
    (_hD : dimTop l = 1287) (hH : betti l = 960) : l = scene ∧ l.length = 3 := by
  have h := unique_betti l hl hH
  exact ⟨h, by rw [h]; decide⟩

/-- **A part of size one is impossible**, which is why the search may assume parts `≥ 2`. -/
theorem no_unit_part (l : List ℕ) (h : (1 : ℕ) ∈ l) : betti l = 0 := by
  unfold betti
  exact List.prod_eq_zero (by simpa using List.mem_map_of_mem h)

/-- Replacing the product by the sum permits a fourth part. -/
theorem additive_pair_is_weaker :
    ([3, 5, 9, 16] : List ℕ).sum = scene.sum ∧
    betti [3, 5, 9, 16] = betti scene ∧
    dimTop [3, 5, 9, 16] ≠ dimTop scene := by
  refine ⟨by decide, by decide, by decide⟩

end D0.Synthesis.ZoneCountFromSpectrum
