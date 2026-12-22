import D0.SelfReading.RawSceneGraph
import D0.Representation.FinitePathRepresentation
import Mathlib.Tactic

/-!
# D0-RAW-COMMUTANT-WEDDERBURN-001 — checking the proposed block dimensions

Use the multiplicities of FinitePathRepresentation. Compare the sum of
squares with the pair-class count and the first block with the diagonal
class count. See Book 04 for the representation argument identifying the
algebra. Equal total dimensions alone would not imply that identification.
-/

namespace D0.Extensions.RawCommutantWedderburn

open D0.SelfReading.RawSceneGraph

/-- Number of diagonal pair-orbit classes `(a,a,true)` = the part-projectors = trivial-isotype multiplicity. -/
def diagonalClasses : ℕ :=
  ((Finset.univ.image pairClass).filter (fun c => c.2.2 = true)).card

/-- The three diagonal classes (the part-constant projectors): `diagonalClasses = 3`. -/
theorem diagonal_classes_three : diagonalClasses = 3 := by
  rw [diagonalClasses, pair_class_image]
  decide

/-- Isotype multiplicities: trivial mult `3` (= the three parts), `std₉/std₁₁/std₁₃` mult `1` each. -/
def isotypeMults : List ℕ := D0.Representation.FinitePathRepresentation.isotypes.map Prod.fst

/-- Wedderburn block dimensions `mᵢ²`. -/
def blockDims : List ℕ := isotypeMults.map (fun m => m * m)

/-- Number of simple blocks = center dimension = 4. -/
def numBlocks : ℕ := isotypeMults.length

theorem num_blocks_four : numBlocks = 4 := by decide
theorem block_dims_eq : blockDims = [9, 1, 1, 1] := by decide
theorem wedderburn_dim : blockDims.sum = 12 := by decide

/-- The Wedderburn dimension equals the frozen raw commutant dimension. -/
theorem wedderburn_eq_commutant : blockDims.sum = commutantDim := by
  rw [wedderburn_dim, commutant_dim_raw]

/-- **The `M₃` block is derived, not stipulated**: its dimension `9` is `(diagonal-class count)² = 3²`. -/
theorem M3_block_from_diagonal : blockDims.head! = diagonalClasses ^ 2 := by
  rw [diagonal_classes_three, block_dims_eq]
  decide

/-- The three standard blocks are `1`-dimensional (multiplicity-free; the part sizes `9,11,13` are distinct,
so `std₉,std₁₁,std₁₃` are pairwise non-isomorphic). -/
theorem standards_simple : blockDims.tail = [1, 1, 1] := by decide

/-- Block arithmetic with both counts checked against the image of pairClass. -/
theorem raw_commutant_wedderburn :
    numBlocks = 4 ∧ blockDims = [9, 1, 1, 1] ∧ blockDims.sum = commutantDim ∧
      blockDims.head! = diagonalClasses ^ 2 :=
  ⟨num_blocks_four, block_dims_eq, wedderburn_eq_commutant, M3_block_from_diagonal⟩

end D0.Extensions.RawCommutantWedderburn
