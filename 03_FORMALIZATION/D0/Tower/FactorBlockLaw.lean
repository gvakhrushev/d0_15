import D0.Tower.DetectionQuadratic

/-!
# Coordinate projections of three binary variables

Use the additive group of three bits. Every subgroup has size dividing
eight. Keeping k coordinates gives 2^k equal fibres. This proves a size
restriction within the chosen representation. It supplies no identification
of an observable extension with a coordinate or a direct factor.

For a comparison with the signed product, X3blockSizes is the partition
into automorphism orbits of Q8. The conjugacy classes split the last
orbit into three pairs. The finite replay of both partitions is in
04_CERTIFICATES/vp_q8_dedekind_minimality.py. The proof here takes
the three sizes as data. A bijection of carriers preserves fibre sizes.
See D0.Synthesis.FutureQuestions for general response tables.
-/

namespace D0.Tower

/-- The cardinality/coordinate model of the extension product `P = D₂ × D₂ × {±} ≅ ℤ₂³`. -/
abbrev ExtProduct := Fin 3 → Fin 2

/-- By Lagrange, a subgroup of the three-bit group has size dividing eight. -/
theorem no_subgroup_size_three_five_six (H : AddSubgroup ExtProduct) :
    Nat.card H ≠ 3 ∧ Nat.card H ≠ 5 ∧ Nat.card H ≠ 6 := by
  have hd : Nat.card H ∣ Nat.card ExtProduct := AddSubgroup.card_addSubgroup_dvd_card H
  have h8 : Nat.card ExtProduct = 8 := by
    simp [Nat.card_eq_fintype_card]
  rw [h8] at hd
  refine ⟨?_, ?_, ?_⟩ <;> intro h <;> rw [h] at hd <;> revert hd <;> decide

/-- Coordinate restriction: the projection of `x` onto the coordinate subset `s` (off-`s`
coordinates flattened to `0`). Its fibers are the coordinate fiber-partition of `s`. -/
def restrictTo (s : Finset (Fin 3)) (x : ExtProduct) : ExtProduct :=
  fun i => if i ∈ s then x i else 0

/-- **Coordinate size-set.** Every coordinate factor size `2^|s|` lies in `{1, 2, 4, 8}`. -/
theorem factor_sizes (s : Finset (Fin 3)) :
    2 ^ s.card = 1 ∨ 2 ^ s.card = 2 ∨ 2 ^ s.card = 4 ∨ 2 ^ s.card = 8 := by
  have h : s.card ≤ 3 := le_trans (Finset.card_le_univ s) (by simp)
  interval_cases h : s.card <;> simp

/-- Nonempty proper coordinate subsets give sizes two and four. -/
theorem proper_factor_sizes (s : Finset (Fin 3)) (h1 : 1 ≤ s.card) (h2 : s.card ≤ 2) :
    2 ^ s.card = 2 ∨ 2 ^ s.card = 4 := by
  interval_cases h : s.card <;> simp

/-- One and two coordinates realize the two sizes. -/
theorem ladder_coordinates_realized :
    (∃ s : Finset (Fin 3), s.card = 1 ∧ 2 ^ s.card = 2) ∧
    (∃ s : Finset (Fin 3), s.card = 2 ∧ 2 ^ s.card = 4) :=
  ⟨⟨{0}, by simp⟩, ⟨{0, 1}, by simp⟩⟩

/-- **Block-count law.** The coordinate fiber-partition of `s` has exactly `2^|s|` blocks
(kernel-checked). -/
theorem block_count (s : Finset (Fin 3)) :
    (Finset.univ.image (restrictTo s)).card = 2 ^ s.card := by
  revert s; decide

/-- **Uniformity.** Every block of a coordinate fiber-partition has the same size `2^(3−|s|)`:
coordinate projections are UNIFORM partitions (kernel-checked). -/
theorem coord_fibers_uniform (s : Finset (Fin 3)) :
    ∀ y ∈ Finset.univ.image (restrictTo s),
      (Finset.univ.filter (fun x => restrictTo s x = y)).card = 2 ^ (3 - s.card) := by
  revert s; decide

/-- Sizes of the three orbits under all automorphisms, supplied as data. -/
def X3blockSizes : Multiset ℕ := {1, 1, 6}

/-- The orbit sizes differ from those of every coordinate projection. -/
theorem X3_not_factor_shape :
    ∀ k ∈ Finset.range 4, X3blockSizes ≠ Multiset.replicate (2 ^ k) (2 ^ (3 - k)) := by
  decide

/-- The two specified alphabets have coordinate factor sizes. -/
theorem owned_alphabets_factor_shaped :
    ({2, 2, 2, 2} : Multiset ℕ) = Multiset.replicate (2 ^ 2) (2 ^ (3 - 2)) ∧
    ({4, 4} : Multiset ℕ) = Multiset.replicate (2 ^ 1) (2 ^ (3 - 1)) := by
  decide

/-- Subgroup and coordinate bounds, and the comparison with the given sizes. -/
theorem factor_block_law :
    (∀ H : AddSubgroup ExtProduct, Nat.card H ≠ 3 ∧ Nat.card H ≠ 5 ∧ Nat.card H ≠ 6) ∧
    (∀ s : Finset (Fin 3), 1 ≤ s.card → s.card ≤ 2 → 2 ^ s.card = 2 ∨ 2 ^ s.card = 4) ∧
    (∀ k ∈ Finset.range 4, X3blockSizes ≠ Multiset.replicate (2 ^ k) (2 ^ (3 - k))) :=
  ⟨no_subgroup_size_three_five_six, proper_factor_sizes, X3_not_factor_shape⟩

end D0.Tower
