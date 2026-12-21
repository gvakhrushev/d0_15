import Mathlib.Data.Fin.VecNotation
import Mathlib.Logic.Function.Iterate
import Mathlib.Data.List.Permutation
import Mathlib.Tactic

/-!
# D0-LEPTON-BRANCH-ROW-MINIMAL-EXTENSION-001

Among the fifteen listed cycle types on seven points only (4,3) has
order twelve. Marking point zero distinguishes two examples but leaves
twenty choices of the four-element subset. Even a complete placement
leaves the cycles within each block undetermined. The certificate
`d0_branch_row_minimal_extension_verify.py` enumerates every permutation.

The assignment test adds a constant block and an explicit rule pairing
ranks with exponents. It checks uniqueness under that rule.
-/

namespace D0.LeptonClosure.BranchRowMinimalExtension

/-- Cycle types in descending order within each partition. -/
def partitionsOf7 : List (List ℕ) :=
  [[7],[6,1],[5,2],[5,1,1],[4,3],[4,2,1],[4,1,1,1],[3,3,1],[3,2,2],[3,2,1,1],
   [3,1,1,1,1],[2,2,2,1],[2,2,1,1,1],[2,1,1,1,1,1],[1,1,1,1,1,1,1]]

def lcmList (p : List ℕ) : ℕ := p.foldr Nat.lcm 1

theorem return_orders_forced :
    partitionsOf7.filter (fun p => decide (lcmList p = 12)) = [[4,3]] := by decide

def sigmaA : Fin 7 → Fin 7 := ![1, 2, 3, 0, 5, 6, 4]
def sigmaB : Fin 7 → Fin 7 := ![1, 2, 0, 4, 5, 6, 3]

theorem completions_order12 : (∀ i, sigmaA^[12] i = i) ∧ (∀ i, sigmaB^[12] i = i) := by
  refine ⟨?_, ?_⟩ <;> decide
theorem completions_distinct : ∃ i, sigmaA i ≠ sigmaB i := by decide

/-- A pair of examples within the full class. -/
def completions : List (Fin 7 → Fin 7) := [sigmaA, sigmaB]

/-- Point zero has period four. -/
def Brow (σ : Fin 7 → Fin 7) : Bool := decide (σ^[4] 0 = 0 ∧ σ^[2] 0 ≠ 0)

theorem Brow_separates : Brow sigmaA = true ∧ Brow sigmaB = false := by
  refine ⟨?_, ?_⟩ <;> decide

/-- The two examples give distinct permutations. -/
theorem necessity : 2 ≤ completions.length ∧ (∃ i, sigmaA i ≠ sigmaB i) :=
  ⟨by decide, completions_distinct⟩

theorem Brow_picks_one_of_canonical_pair : (completions.filter (fun σ => Brow σ)).length = 1 := by decide

def sigmaC : Fin 7 → Fin 7 := ![1, 2, 3, 0, 6, 4, 5]
theorem sigmaC_order12 : ∀ i, sigmaC^[12] i = i := by decide

/-- A and C even have the same two orbit sets. They differ on the 3-cycle. -/
theorem Brow_not_sufficient :
    Brow sigmaA = true ∧ Brow sigmaC = true ∧ (∃ i, sigmaA i ≠ sigmaC i) := by
  refine ⟨?_, ?_, ?_⟩ <;> decide

/-- Sizes of the placement sets before and after marking point zero. -/
theorem orbit_placement_counts : Nat.choose 7 4 = 35 ∧ Nat.choose 6 3 = 20 := by decide

/-- The constant rank-one block is supplied in addition to the two cycles. -/
def blockRanks : List ℕ := [1, 4, 3]
def exponentRow : List ℚ := [0, 1/4, 1/3]

/-- Postulated relation between rank and exponent. -/
def rankExpOk (r : ℕ) (e : ℚ) : Bool :=
  (r == 1 && e == 0) || (r == 4 && e == 1/4) || (r == 3 && e == 1/3)

def rowCompatible (perm : List ℕ) : Bool :=
  (List.zipWith (fun r i => rankExpOk r (exponentRow.getD i 0)) blockRanks perm).all id

/-- One of six assignments satisfies the given relation. -/
theorem exhaustive_row_test :
    ((List.permutations [0,1,2]).filter (fun p => rowCompatible p)).length = 1 := by native_decide

theorem branch_row_minimal_extension :
    partitionsOf7.filter (fun p => decide (lcmList p = 12)) = [[4,3]] ∧
    (2 ≤ completions.length ∧ (∃ i, sigmaA i ≠ sigmaB i)) ∧
    (Brow sigmaA = true ∧ Brow sigmaB = false) ∧
    (Brow sigmaA = true ∧ Brow sigmaC = true ∧ (∃ i, sigmaA i ≠ sigmaC i)) ∧
    (Nat.choose 7 4 = 35 ∧ Nat.choose 6 3 = 20) ∧
    ((List.permutations [0,1,2]).filter (fun p => rowCompatible p)).length = 1 :=
  ⟨return_orders_forced, necessity, Brow_separates, Brow_not_sufficient, orbit_placement_counts,
    exhaustive_row_test⟩

end D0.LeptonClosure.BranchRowMinimalExtension
