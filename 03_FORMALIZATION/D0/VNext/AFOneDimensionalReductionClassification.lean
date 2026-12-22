import D0.VNext.AFSceneAnchorDimensionAudit

/-!
# Two blocks after subtraction of one trace line

Book 02 §02.15.4 compares the proposed traceless parts and the remaining
central line with the three zones. All statements concern their dimensions.
Other maps need their own preservation conditions.
-/

namespace D0.VNext.AFOneDimensionalReductionClassification

open D0.VNext.AFSceneAnchorDimensionAudit

def reducedParts : List ℕ := [5 ^ 2 - 1, 3 ^ 2 - 1, 1]

theorem canonical_line_classification :
    reducedParts = [24, 8, 1] ∧ reducedParts.sum = 33 := by decide

theorem trace_line_admissible_reduction_dim : reducedParts.sum = dimScene := by decide

/-- A residual line precludes matching even after arbitrary relabelling.
The dimensions of the other two blocks play no role. -/
theorem residual_line_obstruction (a b : ℕ) {parts : List ℕ}
    (h : 1 ∉ parts) : ¬ List.Perm [a, b, 1] parts := by
  intro e
  exact h (e.mem_iff.mp (by simp))

theorem no_permuted_match : ¬ reducedParts.Perm sceneParts :=
  residual_line_obstruction _ _ (by decide)

theorem canonical_one_dimensional_reduction_no_go :
    reducedParts.sum = 33 ∧ sceneParts.sum = 33 ∧
    reducedParts ≠ sceneParts ∧ afBlocks.length ≠ sceneParts.length := by
  exact ⟨canonical_line_classification.2, by decide,
    fun h => no_permuted_match (List.Perm.of_eq h), by decide⟩

end D0.VNext.AFOneDimensionalReductionClassification
